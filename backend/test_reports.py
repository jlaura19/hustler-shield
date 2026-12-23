import json

import pytest
from fastapi.testclient import TestClient

import main
from reports import redact_personal_details

client = TestClient(main.app)


@pytest.fixture
def reports_path(tmp_path, monkeypatch):
    path = tmp_path / "reports.jsonl"
    monkeypatch.setattr(main, "REPORTS_PATH", path)
    monkeypatch.setattr(main, "allow_report", lambda: True)
    return path


def read_reports(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def test_report_is_saved_with_redacted_description(reports_path):
    response = client.post(
        "/api/report",
        json={
            "app_name": "  Quick Cash  ",
            "package_name": "com.example.quickcash",
            "issues": ["harassment", "contacts_access", "harassment"],
            "description": "They called +254 712 345 678 and wrote to me@example.com on 2026-12-01.",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "received"
    [saved] = read_reports(reports_path)
    assert saved["id"] == body["id"]
    assert saved["app_name"] == "Quick Cash"
    assert saved["issues"] == ["contacts_access", "harassment"]
    assert "712" not in saved["description"]
    assert "example.com" not in saved["description"]
    assert "2026-12-01" in saved["description"]
    assert saved["lender_name"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {"app_name": "", "issues": ["other"]},
        {"app_name": "App", "issues": []},
        {"app_name": "App", "issues": ["not_a_category"]},
        {"app_name": "App", "issues": ["other"], "package_name": "not a package"},
        {"app_name": "App", "issues": ["other"], "description": "x" * 1001},
    ],
)
def test_invalid_reports_are_rejected(reports_path, payload):
    response = client.post("/api/report", json=payload)

    assert response.status_code == 422
    assert not reports_path.exists()


def test_report_rate_limit_returns_429(monkeypatch, reports_path):
    monkeypatch.setattr(main, "allow_report", lambda: False)

    response = client.post("/api/report", json={"app_name": "App", "issues": ["other"]})

    assert response.status_code == 429
    assert not reports_path.exists()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Call 0712345678 now", "Call [removed] now"),
        ("Call 0712-345-678", "Call [removed]"),
        ("Borrowed 4000 for 30 days", "Borrowed 4000 for 30 days"),
        ("Due 2026-12-23", "Due 2026-12-23"),
    ],
)
def test_redact_personal_details(text, expected):
    assert redact_personal_details(text) == expected


def test_parse_cors_origins_uses_defaults_and_strips_trailing_slashes():
    assert main.parse_cors_origins(None) == list(main.DEFAULT_CORS_ORIGINS)
    assert main.parse_cors_origins(" https://a.example/ , ,https://b.example") == [
        "https://a.example",
        "https://b.example",
    ]


def test_rate_limited_response_includes_cors_headers(monkeypatch):
    monkeypatch.setattr(main, "allow_report", lambda: False)
    origin = main.DEFAULT_CORS_ORIGINS[0]

    response = client.post(
        "/api/report",
        json={"app_name": "App", "issues": ["other"]},
        headers={"Origin": origin},
    )

    assert response.status_code == 429
    assert response.headers["access-control-allow-origin"] == origin
