import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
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


def test_cors_preflight_allows_only_the_configured_vercel_origin():
    response = client.options(
        "/api/cost",
        headers={
            "Origin": "https://hustler-shield.vercel.app",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "https://hustler-shield.vercel.app"
    )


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


def test_licence_check_endpoint_matches_company_and_trading_names():
    response = client.post(
        "/api/licence-check",
        json={"lender_name": "FlashPesa"},
    )

    assert response.status_code == 200
    assert response.json()["match_status"] == "listed"
    assert response.json()["best_match"]["company_name"] == "Ambush Capital Limited"
    assert response.json()["best_match"]["trading_name"] == "FlashPesa"


def test_licence_check_endpoint_rejects_blank_names():
    response = client.post("/api/licence-check", json={"lender_name": "  "})

    assert response.status_code == 422


def test_explain_endpoint_recomputes_licence_result_from_local_directory(monkeypatch):
    captured = {}

    def fake_explanation(evidence, language):
        captured["evidence"] = evidence
        captured["language"] = language
        return "Review the high cost and requested access."

    monkeypatch.setattr(main, "generate_explanation", fake_explanation)
    response = client.post(
        "/api/explain",
        json={
            "cost_result": {
                "amount_received": 36000,
                "total_repaid": 44000,
                "total_cost": 8000,
                "cost_percent_over_term": 22.2,
                "annualised_cost_percent": 270.4,
                "risk_level": "very_high",
            },
            "scan_result": {
                "app_name": "Example app",
                "package_name": "example.app",
                "risk_score": 65,
                "risk_level": "high",
                "combination_bonus": 10,
                "flagged_permissions": [
                    {
                        "short_name": "READ_CONTACTS",
                        "explanation": "Can read contacts.",
                    }
                ],
            },
            "licence_result": {
                "lender_name": "FlashPesa",
                "match_status": "not_found",
                "best_match": None,
            },
            "language": "sw",
        },
    )

    assert response.status_code == 200
    assert response.json()["verdict"] == "Review the high cost and requested access."
    assert response.json()["licence_result"]["match_status"] == "listed"
    assert captured["evidence"]["licence_result"]["match_status"] == "listed"
    assert captured["language"] == "sw"


def test_explain_endpoint_reports_missing_gemini_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    response = client.post(
        "/api/explain",
        json={
            "cost_result": {
                "amount_received": 1000,
                "total_repaid": 1100,
                "total_cost": 100,
                "cost_percent_over_term": 10,
                "annualised_cost_percent": 100,
                "risk_level": "very_high",
            },
            "scan_result": {
                "risk_score": 0,
                "risk_level": "low",
                "flagged_permissions": [],
            },
            "licence_result": {"lender_name": "Unknown test lender"},
        },
    )

    assert response.status_code == 503
    assert "GEMINI_API_KEY" in response.json()["detail"]


def test_gemini_rate_limit_allows_ten_requests_per_minute_and_expires_old_entries():
    main._gemini_requests.clear()

    assert all(main.allow_gemini_request(now=10) for _ in range(10))
    assert not main.allow_gemini_request(now=11)
    assert main.allow_gemini_request(now=70)


def test_gemini_rate_limit_rejects_before_explanation_request_validation(monkeypatch):
    monkeypatch.setattr(main, "allow_gemini_request", lambda: False)

    response = client.post("/api/explain")

    assert response.status_code == 429
    assert response.headers["retry-after"] == "60"


def test_scan_endpoint_returns_permission_analysis_and_deletes_temporary_apk(
    monkeypatch,
):
    observed_path = None

    def fake_analyze_apk(path):
        nonlocal observed_path
        observed_path = path
        assert path.exists()
        return {
            "app_name": "Test app",
            "package_name": "example.test",
            "risk_score": 25,
            "risk_level": "moderate",
            "combination_bonus": 0,
            "requested_permissions": ["android.permission.READ_CONTACTS"],
            "flagged_permissions": [
                {
                    "permission": "android.permission.READ_CONTACTS",
                    "short_name": "READ_CONTACTS",
                    "score": 25,
                    "explanation": "Can read contacts saved on the device.",
                }
            ],
        }

    monkeypatch.setattr(main, "analyze_apk", fake_analyze_apk)
    response = client.post(
        "/api/scan",
        files={"file": ("sample.apk", b"temporary test content", "application/octet-stream")},
    )

    assert response.status_code == 200
    assert response.json()["app_name"] == "Test app"
    assert response.json()["risk_score"] == 25
    assert observed_path is not None
    assert not observed_path.exists()


def test_scan_endpoint_reports_invalid_apk():
    response = client.post(
        "/api/scan",
        files={"file": ("broken.apk", b"not an apk", "application/octet-stream")},
    )

    assert response.status_code == 400
    assert "could not be parsed" in response.json()["detail"]


def test_scan_endpoint_rejects_oversize_upload_and_deletes_temporary_file(monkeypatch):
    created_paths = []
    real_named_temporary_file = main.tempfile.NamedTemporaryFile

    def track_temporary_file(*args, **kwargs):
        temp_file = real_named_temporary_file(*args, **kwargs)
        created_paths.append(Path(temp_file.name))
        return temp_file

    monkeypatch.setattr(main, "MAX_APK_SIZE_BYTES", 3)
    monkeypatch.setattr(main.tempfile, "NamedTemporaryFile", track_temporary_file)
    response = client.post(
        "/api/scan",
        files={"file": ("large.apk", b"more than three bytes", "application/octet-stream")},
    )

    assert response.status_code == 413
    assert created_paths
    assert all(not path.exists() for path in created_paths)


def test_scan_upload_reads_one_megabyte_chunks_from_temporary_disk_file(monkeypatch):
    from starlette.datastructures import UploadFile as StarletteUploadFile

    read_sizes = []
    original_read = StarletteUploadFile.read
    payload = b"x" * (2 * 1024 * 1024 + 1)

    async def track_read(upload, size=-1):
        read_sizes.append(size)
        return await original_read(upload, size)

    def fake_analyze_apk(path):
        assert path.is_file()
        assert path.stat().st_size == len(payload)
        return {
            "app_name": "Test app",
            "package_name": "example.test",
            "risk_score": 0,
            "risk_level": "low",
            "combination_bonus": 0,
            "requested_permissions": [],
            "flagged_permissions": [],
        }

    monkeypatch.setattr(StarletteUploadFile, "read", track_read)
    monkeypatch.setattr(main, "analyze_apk", fake_analyze_apk)
    response = client.post(
        "/api/scan",
        files={"file": ("sample.apk", payload, "application/octet-stream")},
    )

    assert response.status_code == 200
    assert response.json()["file_size_bytes"] == len(payload)
    assert len(read_sizes) == 4
    assert read_sizes == [1024 * 1024] * 4


def test_scan_rate_limit_allows_thirty_uploads_per_minute_and_expires_old_entries():
    main._upload_requests.clear()

    assert all(main.allow_apk_upload(now=10) for _ in range(30))
    assert not main.allow_apk_upload(now=11)
    assert main.allow_apk_upload(now=70)


def test_scan_rate_limit_rejects_before_form_file_parsing(monkeypatch):
    monkeypatch.setattr(main, "allow_apk_upload", lambda: False)

    response = client.post("/api/scan")

    assert response.status_code == 429
    assert response.headers["retry-after"] == "60"