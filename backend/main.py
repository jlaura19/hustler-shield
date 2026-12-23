import logging
import json
import os
import tempfile
import time
from collections import deque
from pathlib import Path
from threading import Lock
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from explainer import (
    GeminiConfigurationError,
    GeminiGenerationError,
    generate_explanation,
)
from licence_check import check_lender_name
from reports import REPORT_ISSUES, save_report
from scanner import InvalidAPKError, analyze_apk

app = FastAPI(title="Hustler Shield API")
logger = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")
MAX_APK_SIZE_BYTES = 50 * 1024 * 1024
UPLOAD_RATE_LIMIT_PER_MINUTE = 30
UPLOAD_RATE_WINDOW_SECONDS = 60
GEMINI_RATE_LIMIT_PER_MINUTE = 10
REPORT_RATE_LIMIT_PER_MINUTE = 10
_upload_requests: deque[float] = deque()
_gemini_requests: deque[float] = deque()
_report_requests: deque[float] = deque()
_upload_rate_lock = Lock()
LICENSED_LENDERS_PATH = (
    PROJECT_ROOT / "data" / "licensed_lenders.json"
)
DEFAULT_CORS_ORIGINS = (
    "https://hustler-shield.vercel.app",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
)


def parse_cors_origins(raw: str | None) -> list[str]:
    """Parse a comma-separated origin list; browsers send origins without a trailing slash."""
    if not raw or not raw.strip():
        return list(DEFAULT_CORS_ORIGINS)
    return [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]


def resolve_reports_path(raw: str | None) -> Path:
    path = Path(raw) if raw and raw.strip() else Path("data/reports.jsonl")
    return path if path.is_absolute() else PROJECT_ROOT / path


REPORTS_PATH = resolve_reports_path(os.getenv("REPORTS_PATH"))


class LoanInput(BaseModel):
    principal: float = Field(gt=0, description="Loan amount the app advertises (KES)")
    upfront_fees: float = Field(ge=0, default=0, description="Fees deducted at disbursement (KES)")
    interest: float = Field(ge=0, default=0, description="Interest/fees paid at repayment (KES)")
    days: int = Field(gt=0, description="Loan term in days")


class LenderNameRequest(BaseModel):
    lender_name: str = Field(min_length=1, max_length=200)

    @field_validator("lender_name")
    @classmethod
    def lender_name_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Enter a lender name to check.")
        return cleaned


class CostSummary(BaseModel):
    amount_received: float = Field(ge=0)
    total_repaid: float = Field(ge=0)
    total_cost: float = Field(ge=0)
    cost_percent_over_term: float = Field(ge=0)
    annualised_cost_percent: float = Field(ge=0)
    risk_level: Literal["low", "high", "very_high", "extremely_high"]


class FlaggedPermissionSummary(BaseModel):
    short_name: str = Field(min_length=1, max_length=100)
    explanation: str = Field(max_length=500)


class ScanSummary(BaseModel):
    app_name: str | None = Field(default=None, max_length=150)
    package_name: str | None = Field(default=None, max_length=200)
    risk_score: int = Field(ge=0, le=100)
    risk_level: Literal["low", "moderate", "high", "very_high"]
    combination_bonus: int = Field(default=0, ge=0, le=100)
    flagged_permissions: list[FlaggedPermissionSummary] = Field(max_length=30)


ReportIssue = Literal[REPORT_ISSUES]


class AppReport(BaseModel):
    app_name: str = Field(min_length=1, max_length=150)
    package_name: str | None = Field(
        default=None,
        max_length=200,
        pattern=r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$",
    )
    lender_name: str | None = Field(default=None, max_length=200)
    issues: list[ReportIssue] = Field(min_length=1, max_length=len(REPORT_ISSUES))
    description: str | None = Field(default=None, max_length=1000)

    @field_validator("app_name", "package_name", "lender_name", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value


class ExplainRequest(BaseModel):
    cost_result: CostSummary
    scan_result: ScanSummary
    licence_result: LenderNameRequest
    language: Literal["en", "sw"] = "en"


def calculate_cost(principal: float, upfront_fees: float, interest: float, days: int) -> dict:
    received = principal - upfront_fees
    if received <= 0:
        raise ValueError("Upfront fees cannot be equal to or greater than the principal")
    total_repaid = principal + interest
    total_cost = total_repaid - received            # = upfront_fees + interest
    period_rate = total_cost / received             # cost over the loan term
    annualised_cost = period_rate * (365 / days) * 100

    if annualised_cost < 36:
        level = "low"
    elif annualised_cost < 100:
        level = "high"
    elif annualised_cost < 300:
        level = "very_high"
    else:
        level = "extremely_high"

    return {
        "amount_received": round(received, 2),
        "total_repaid": round(total_repaid, 2),
        "total_cost": round(total_cost, 2),
        "cost_percent_over_term": round(period_rate * 100, 1),
        "annualised_cost_percent": round(annualised_cost, 1),
        "risk_level": level,
    }


@app.post("/api/cost")
def cost(loan: LoanInput):
    try:
        return calculate_cost(loan.principal, loan.upfront_fees, loan.interest, loan.days)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e


@app.get("/")
def root():
    return {"status": "Hustler Shield API running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/licensed-lenders/status")
def licensed_lender_status():
    with LICENSED_LENDERS_PATH.open(encoding="utf-8") as directory_file:
        directory = json.load(directory_file)

    return {
        "last_updated": directory["last_updated"],
        "last_updated_label": directory["last_updated_label"],
        "scope_notice": directory["scope_notice"],
        "not_found_message": directory["not_found_message"],
    }


@app.post("/api/licence-check")
def licence_check(request: LenderNameRequest):
    try:
        return check_lender_name(request.lender_name, LICENSED_LENDERS_PATH)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


@app.post("/api/explain")
def explain(request: ExplainRequest):
    try:
        licence_result = check_lender_name(
            request.licence_result.lender_name,
            LICENSED_LENDERS_PATH,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    evidence = {
        "cost_result": request.cost_result.model_dump(),
        "scan_result": request.scan_result.model_dump(),
        "licence_result": licence_result,
    }
    try:
        verdict = generate_explanation(evidence, request.language)
    except GeminiConfigurationError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except GeminiGenerationError as error:
        logger.exception("Gemini failed to generate an explanation.")
        raise HTTPException(status_code=502, detail=str(error)) from error

    return {
        "verdict": verdict,
        "language": request.language,
        "licence_result": licence_result,
    }


@app.post("/api/report", status_code=201)
def report_app(report: AppReport):
    try:
        reference = save_report(report.model_dump(), REPORTS_PATH)
    except OSError:
        logger.exception("Could not save the app report.")
        raise HTTPException(
            status_code=503,
            detail="Reports cannot be saved right now. Try again later.",
        ) from None
    return {"status": "received", **reference}


def allow_report(now: float | None = None) -> bool:
    return allow_rate_limited_request(
        _report_requests,
        REPORT_RATE_LIMIT_PER_MINUTE,
        now,
    )


def allow_apk_upload(now: float | None = None) -> bool:
    return allow_rate_limited_request(
        _upload_requests,
        UPLOAD_RATE_LIMIT_PER_MINUTE,
        now,
    )


def allow_gemini_request(now: float | None = None) -> bool:
    return allow_rate_limited_request(
        _gemini_requests,
        GEMINI_RATE_LIMIT_PER_MINUTE,
        now,
    )


def allow_rate_limited_request(
    requests: deque[float],
    limit: int,
    now: float | None = None,
) -> bool:
    current_time = time.monotonic() if now is None else now
    with _upload_rate_lock:
        while (
            requests
            and current_time - requests[0] >= UPLOAD_RATE_WINDOW_SECONDS
        ):
            requests.popleft()
        if len(requests) >= limit:
            return False
        requests.append(current_time)
        return True


@app.middleware("http")
async def limit_api_requests(request: Request, call_next):
    if request.url.path == "/api/scan" and request.method == "POST":
        if not allow_apk_upload():
            return JSONResponse(
                status_code=429,
                content={"detail": "Upload limit reached. Try again in a minute."},
                headers={"Retry-After": str(UPLOAD_RATE_WINDOW_SECONDS)},
            )

        content_length = request.headers.get("content-length")
        if content_length and content_length.isdigit():
            if int(content_length) > MAX_APK_SIZE_BYTES + 1024 * 1024:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "APK exceeds the 50 MB upload limit."},
                )

    if request.url.path == "/api/explain" and request.method == "POST":
        if not allow_gemini_request():
            return JSONResponse(
                status_code=429,
                content={"detail": "Explanation limit reached. Try again in a minute."},
                headers={"Retry-After": str(UPLOAD_RATE_WINDOW_SECONDS)},
            )

    if request.url.path == "/api/report" and request.method == "POST":
        if not allow_report():
            return JSONResponse(
                status_code=429,
                content={"detail": "Report limit reached. Try again in a minute."},
                headers={"Retry-After": str(UPLOAD_RATE_WINDOW_SECONDS)},
            )

    return await call_next(request)


# Registered after the rate-limit middleware so CORS is the outermost layer and
# 429/413 responses still carry CORS headers for a cross-origin frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(os.getenv("CORS_ORIGINS")),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.post("/api/scan")
async def scan_apk(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".apk":
        raise HTTPException(status_code=415, detail="Upload an Android APK file.")

    temp_path: str | None = None
    total_bytes = 0
    try:
        with tempfile.NamedTemporaryFile(suffix=".apk", delete=False) as temp_file:
            temp_path = temp_file.name
            while chunk := await file.read(1024 * 1024):
                total_bytes += len(chunk)
                if total_bytes > MAX_APK_SIZE_BYTES:
                    raise HTTPException(
                        status_code=413,
                        detail="APK exceeds the 50 MB upload limit.",
                    )
                temp_file.write(chunk)

        if total_bytes == 0:
            raise HTTPException(status_code=400, detail="The uploaded APK is empty.")

        try:
            result = analyze_apk(Path(temp_path))
        except InvalidAPKError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        except (MemoryError, OSError):
            logger.exception("APK analysis failed due to a server resource error.")
            raise HTTPException(
                status_code=503,
                detail="APK analysis is temporarily unavailable.",
            ) from None

        return {
            "file_size_bytes": total_bytes,
            **result,
        }
    finally:
        if temp_path is not None:
            try:
                os.remove(temp_path)
            except FileNotFoundError:
                pass
            except OSError:
                logger.exception("Could not delete the temporary APK file.")
                raise HTTPException(
                    status_code=500,
                    detail="The temporary APK could not be deleted.",
                ) from None
        await file.close()