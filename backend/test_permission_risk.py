import pytest

from permission_risk import score_permissions


def test_empty_and_unrecognized_permissions_have_zero_risk():
    result = score_permissions(
        [
            "android.permission.INTERNET",
            "com.example.permission.CUSTOM",
            "com.example.permission.READ_SMS",
        ]
    )

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"
    assert result["flagged_permissions"] == []


def test_flagged_permissions_include_explanations_and_are_deduplicated():
    result = score_permissions(
        [
            "android.permission.READ_CONTACTS",
            "android.permission.READ_SMS",
            "android.permission.READ_CONTACTS",
        ]
    )

    assert result["risk_score"] == 65
    assert result["combination_bonus"] == 10
    assert result["risk_level"] == "high"
    assert [item["short_name"] for item in result["flagged_permissions"]] == [
        "READ_CONTACTS",
        "READ_SMS",
    ]
    assert all(item["explanation"] for item in result["flagged_permissions"])


def test_permission_risk_score_is_capped_at_100():
    permissions = [
        f"android.permission.{name}"
        for name in (
            "READ_SMS",
            "SEND_SMS",
            "READ_CONTACTS",
            "ACCESS_FINE_LOCATION",
            "READ_CALL_LOG",
            "RECORD_AUDIO",
        )
    ]

    result = score_permissions(permissions)

    assert result["risk_score"] == 100
    assert result["risk_level"] == "very_high"


@pytest.mark.parametrize(
    ("additional_permission", "expected_score"),
    [
        ("READ_SMS", 65),
        ("READ_CALL_LOG", 55),
    ],
)
def test_contacts_combined_with_sensitive_data_permission_adds_bonus(
    additional_permission, expected_score
):
    result = score_permissions(
        [
            "android.permission.READ_CONTACTS",
            f"android.permission.{additional_permission}",
        ]
    )

    assert result["combination_bonus"] == 10
    assert result["risk_score"] == expected_score
    assert result["risk_level"] == "high"


def test_contacts_combination_bonus_applies_only_once():
    result = score_permissions(
        [
            "android.permission.READ_CONTACTS",
            "android.permission.READ_SMS",
            "android.permission.READ_CALL_LOG",
        ]
    )

    assert result["combination_bonus"] == 10
    assert result["risk_score"] == 85
    assert result["risk_level"] == "very_high"
