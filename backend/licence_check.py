import json
from pathlib import Path
from typing import Any

from rapidfuzz import fuzz, process, utils


MATCH_THRESHOLD = 90
POSSIBLE_MATCH_THRESHOLD = 75


def check_lender_name(lender_name: str, directory_path: Path) -> dict[str, Any]:
    query = lender_name.strip()
    if not query:
        raise ValueError("Enter a lender name to check.")

    with directory_path.open(encoding="utf-8") as directory_file:
        directory = json.load(directory_file)

    name_entries: list[tuple[str, dict[str, Any]]] = []
    for provider in directory["providers"]:
        names = {provider["company_name"], provider.get("trading_name")}
        name_entries.extend(
            (name, provider) for name in names if isinstance(name, str) and name.strip()
        )

    matches = process.extract(
        query,
        [name for name, _ in name_entries],
        scorer=fuzz.WRatio,
        processor=utils.default_process,
        limit=10,
    )
    candidates: list[dict[str, Any]] = []
    seen_companies: set[str] = set()
    for matched_name, score, index in matches:
        provider = name_entries[index][1]
        company_name = provider["company_name"]
        if company_name in seen_companies:
            continue
        seen_companies.add(company_name)
        candidates.append(
            {
                "company_name": company_name,
                "trading_name": provider.get("trading_name"),
                "date_licensed": provider.get("date_licensed"),
                "matched_name": matched_name,
                "similarity": round(score),
            }
        )

    best_match = candidates[0] if candidates else None
    second_match = candidates[1] if len(candidates) > 1 else None
    ambiguous = (
        best_match is not None
        and second_match is not None
        and best_match["similarity"] - second_match["similarity"] <= 3
    )

    if best_match is None or best_match["similarity"] < POSSIBLE_MATCH_THRESHOLD:
        match_status = "not_found"
        best_match = None
    elif best_match["similarity"] >= MATCH_THRESHOLD and not ambiguous:
        match_status = "listed"
    else:
        match_status = "possible_match"

    return {
        "lender_name": query,
        "match_status": match_status,
        "best_match": best_match,
        "alternatives": candidates[1:4] if match_status == "possible_match" else [],
        "last_updated": directory["last_updated"],
        "last_updated_label": directory["last_updated_label"],
        "scope_notice": directory["scope_notice"],
        "not_found_message": directory["not_found_message"],
    }
