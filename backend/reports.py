"""Community app reports, stored locally as JSON lines for later review.

Reports are not published or shown to other users. They hold no account,
contact or network details; phone numbers and email addresses typed into the
free-text description are redacted before anything is written to disk.
"""

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

REPORT_ISSUES = (
    "hidden_fees",
    "harassment",
    "contacts_access",
    "not_in_directory",
    "data_misuse",
    "other",
)

_EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Candidate phone numbers: +254 712 345 678, 0712-345-678, 0712345678, etc.
_PHONE_CANDIDATE = re.compile(r"(?<!\w)\+?\d[\d \-()]*\d(?!\w)")
_MIN_PHONE_DIGITS = 9  # Kenyan subscriber numbers have 9 digits after 0/+254.
_REDACTED = "[removed]"
_write_lock = Lock()


def _redact_phone(match: re.Match) -> str:
    digits = sum(character.isdigit() for character in match.group())
    return _REDACTED if digits >= _MIN_PHONE_DIGITS else match.group()


def redact_personal_details(text: str) -> str:
    """Remove email addresses and phone-number-like digit runs."""
    text = _EMAIL_PATTERN.sub(_REDACTED, text)
    return _PHONE_CANDIDATE.sub(_redact_phone, text)


def save_report(report: dict, reports_path: Path) -> dict:
    """Append a sanitized report and return its reference."""
    record = {
        "id": uuid.uuid4().hex[:12],
        # Day precision only, to avoid creating a fine-grained activity log.
        "submitted_on": datetime.now(timezone.utc).date().isoformat(),
        "app_name": report["app_name"],
        "package_name": report.get("package_name"),
        "lender_name": report.get("lender_name"),
        "issues": sorted(set(report["issues"])),
        "description": redact_personal_details(report.get("description") or ""),
    }

    reports_path.parent.mkdir(parents=True, exist_ok=True)
    with _write_lock, reports_path.open("a", encoding="utf-8") as reports_file:
        reports_file.write(json.dumps(record, ensure_ascii=False) + "\n")

    return {"id": record["id"], "submitted_on": record["submitted_on"]}
