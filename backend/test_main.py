import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import app, calculate_cost

client = TestClient(app)


def test_typical_digital_loan():
    r = calculate_cost(principal=5000, upfront_fees=750, interest=500, days=30)
    assert r["amount_received"] == 4250
    assert r["total_repaid"] == 5500
    assert r["total_cost"] == 1250
    assert round(r["annualised_cost_percent"]) == 358
    assert r["risk_level"] == "extremely_high"


@pytest.mark.parametrize("upfront_fees", [5000, 5000.01])
def test_fees_equal_to_or_greater_than_principal_are_rejected(upfront_fees):
    with pytest.raises(ValueError, match="cannot be equal to or greater"):
        calculate_cost(
            principal=5000,
            upfront_fees=upfront_fees,
            interest=100,
            days=30,
        )


def test_cost_for_tiny_loan():
    result = calculate_cost(
        principal=1,
        upfront_fees=0.1,
        interest=0.05,
        days=30,
    )

    assert result == {
        "amount_received": 0.9,
        "total_repaid": 1.05,
        "total_cost": 0.15,
        "cost_percent_over_term": 16.7,
        "annualised_cost_percent": 202.8,
        "risk_level": "very_high",
    }


def test_one_day_loan_annualises_using_365_days():
    result = calculate_cost(
        principal=1000,
        upfront_fees=0,
        interest=1,
        days=1,
    )

    assert result["cost_percent_over_term"] == 0.1
    assert result["annualised_cost_percent"] == 36.5
    assert result["risk_level"] == "high"


def test_365_day_loan_has_same_period_cost_and_annualised_rate():
    result = calculate_cost(
        principal=1000,
        upfront_fees=100,
        interest=200,
        days=365,
    )

    assert result["amount_received"] == 900
    assert result["total_repaid"] == 1200
    assert result["total_cost"] == 300
    assert result["cost_percent_over_term"] == 33.3
    assert result["annualised_cost_percent"] == 33.3
    assert result["risk_level"] == "low"


@pytest.mark.parametrize(
    ("principal", "upfront_fees", "interest", "days", "expected"),
    [
        pytest.param(
            40000,
            4000,
            4000,
            30,
            {
                "amount_received": 36000,
                "total_repaid": 44000,
                "total_cost": 8000,
                "cost_percent_over_term": 22.2,
                "annualised_cost_percent": 270.4,
                "risk_level": "very_high",
            },
            id="amina",
        ),
        pytest.param(
            15000,
            0,
            1200,
            30,
            {
                "amount_received": 15000,
                "total_repaid": 16200,
                "total_cost": 1200,
                "cost_percent_over_term": 8.0,
                "annualised_cost_percent": 97.3,
                "risk_level": "high",
            },
            id="brian",
        ),
        pytest.param(
            80000,
            8000,
            12000,
            30,
            {
                "amount_received": 72000,
                "total_repaid": 92000,
                "total_cost": 20000,
                "cost_percent_over_term": 27.8,
                "annualised_cost_percent": 338.0,
                "risk_level": "extremely_high",
            },
            id="neema",
        ),
        pytest.param(
            50000,
            5000,
            2500,
            365,
            {
                "amount_received": 45000,
                "total_repaid": 52500,
                "total_cost": 7500,
                "cost_percent_over_term": 16.7,
                "annualised_cost_percent": 16.7,
                "risk_level": "low",
            },
            id="otieno",
        ),
    ],
)
def test_persona_loans_match_calculator(
    principal, upfront_fees, interest, days, expected
):
    assert calculate_cost(principal, upfront_fees, interest, days) == expected


def test_cost_endpoint_rejects_fees_that_consume_principal():
    response = client.post(
        "/api/cost",
        json={
            "principal": 5000,
            "upfront_fees": 5000,
            "interest": 100,
            "days": 30,
        },
    )

    assert response.status_code == 422
    assert "cannot be equal to or greater" in response.json()["detail"]


def test_cost_endpoint_returns_annualised_cost_field():
    response = client.post(
        "/api/cost",
        json={
            "principal": 5000,
            "upfront_fees": 750,
            "interest": 500,
            "days": 30,
        },
    )

    assert response.status_code == 200
    assert response.json()["annualised_cost_percent"] == 357.8
    assert "apr_percent" not in response.json()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_licensed_lender_status_uses_directory_update_and_careful_wording():
    response = client.get("/api/licensed-lenders/status")

    assert response.status_code == 200
    assert response.json() == {
        "last_updated": "2026-09-29",
        "last_updated_label": "List last updated: September 29, 2026",
        "scope_notice": (
            "This directory covers CBK digital credit providers only. Banks, "
            "SACCOs, and microfinance institutions are regulated separately."
        ),
        "not_found_message": (
            "Not found in the CBK digital credit provider directory."
        ),
    }


def test_licensed_lender_data_preserves_flashpesa_trading_name():
    data_path = Path(__file__).resolve().parent.parent / "data" / "licensed_lenders.json"
    directory = json.loads(data_path.read_text(encoding="utf-8"))
    flashpesa = next(
        provider
        for provider in directory["providers"]
        if provider["company_name"] == "Ambush Capital Limited"
    )

    assert len(directory["providers"]) == 281
    assert flashpesa["trading_name"] == "FlashPesa"
    assert flashpesa["date_licensed"] == "2024-10-01"