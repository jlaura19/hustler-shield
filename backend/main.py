import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Hustler Shield API")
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