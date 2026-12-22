import logging
import json
import os
import tempfile
import time
from collections import deque
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from scanner import InvalidAPKError, analyze_apk

app = FastAPI(title="Hustler Shield API")
logger = logging.getLogger(__name__)
MAX_APK_SIZE_BYTES = 50 * 1024 * 1024
UPLOAD_RATE_LIMIT_PER_MINUTE = 30
UPLOAD_RATE_WINDOW_SECONDS = 60
_upload_requests: deque[float] = deque()
_upload_rate_lock = Lock()
LICENSED_LENDERS_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "licensed_lenders.json"
)
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


class LoanInput(BaseModel):
    principal: float = Field(gt=0, description="Loan amount the app advertises (KES)")
    upfront_fees: float = Field(ge=0, default=0, description="Fees deducted at disbursement (KES)")
    interest: float = Field(ge=0, default=0, description="Interest/fees paid at repayment (KES)")
    days: int = Field(gt=0, description="Loan term in days")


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


def allow_apk_upload(now: float | None = None) -> bool:
    current_time = time.monotonic() if now is None else now
    with _upload_rate_lock:
        while (
            _upload_requests
            and current_time - _upload_requests[0] >= UPLOAD_RATE_WINDOW_SECONDS
        ):
            _upload_requests.popleft()
        if len(_upload_requests) >= UPLOAD_RATE_LIMIT_PER_MINUTE:
            return False
        _upload_requests.append(current_time)
        return True


@app.middleware("http")
async def limit_apk_uploads(request: Request, call_next):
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

    return await call_next(request)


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