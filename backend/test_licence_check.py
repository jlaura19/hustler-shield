from pathlib import Path

import pytest

from licence_check import check_lender_name


DIRECTORY_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "licensed_lenders.json"
)


def test_company_and_trading_name_resolve_to_the_same_directory_entry():
    company_match = check_lender_name("Ambush Capital Limited", DIRECTORY_PATH)
    trading_match = check_lender_name("FlashPesa", DIRECTORY_PATH)

    assert company_match["match_status"] == "listed"
    assert trading_match["match_status"] == "listed"
    assert company_match["best_match"]["company_name"] == "Ambush Capital Limited"
    assert trading_match["best_match"]["company_name"] == "Ambush Capital Limited"
    assert trading_match["best_match"]["trading_name"] == "FlashPesa"


def test_fuzzy_match_handles_a_small_typo():
    result = check_lender_name("FlshPesa", DIRECTORY_PATH)

    assert result["match_status"] == "listed"
    assert result["best_match"]["matched_name"] == "FlashPesa"
    assert result["best_match"]["similarity"] >= 90


def test_unmatched_name_uses_careful_directory_wording():
    result = check_lender_name("not-a-real-lender-xyz", DIRECTORY_PATH)

    assert result["match_status"] == "not_found"
    assert result["best_match"] is None
    assert result["not_found_message"] == (
        "Not found in the CBK digital credit provider directory."
    )


def test_blank_name_is_rejected():
    with pytest.raises(ValueError, match="Enter a lender name"):
        check_lender_name("   ", DIRECTORY_PATH)
