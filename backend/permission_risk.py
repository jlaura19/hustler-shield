from collections.abc import Iterable
from typing import Literal, TypedDict

RiskLevel = Literal["low", "moderate", "high", "very_high"]


class FlaggedPermission(TypedDict):
    permission: str
    short_name: str
    score: int
    explanation: str


class PermissionAnalysis(TypedDict):
    risk_score: int
    risk_level: RiskLevel
    combination_bonus: int
    requested_permissions: list[str]
    flagged_permissions: list[FlaggedPermission]


CONTACT_DATA_COMBINATION_BONUS = 10

PERMISSION_RISKS: dict[str, tuple[int, str]] = {
    "ACCESS_BACKGROUND_LOCATION": (
        20,
        "Can access location in the background. Check whether continuous location access is needed.",
    ),
    "ACCESS_COARSE_LOCATION": (
        10,
        "Can access approximate device location. Check why location is needed.",
    ),
    "ACCESS_FINE_LOCATION": (
        20,
        "Can access precise device location. Check why precise location is needed.",
    ),
    "CAMERA": (
        10,
        "Can use the camera when permission is granted. Check whether camera access is needed.",
    ),
    "CALL_PHONE": (
        20,
        "Can place calls from the device. Check whether this action is part of the app's stated purpose.",
    ),
    "GET_ACCOUNTS": (
        15,
        "Can access account information on some Android versions. Check why this access is requested.",
    ),
    "READ_CALL_LOG": (
        20,
        "Can read call history, including numbers and call details.",
    ),
    "READ_CONTACTS": (
        25,
        "Can read contacts saved on the device. Check why a loan app needs this access.",
    ),
    "READ_EXTERNAL_STORAGE": (
        15,
        "May read shared files on older Android versions; the exact access depends on Android version.",
    ),
    "READ_MEDIA_AUDIO": (
        8,
        "Can read audio files selected by the app on supported Android versions.",
    ),
    "READ_MEDIA_IMAGES": (
        8,
        "Can read image files selected by the app on supported Android versions.",
    ),
    "READ_MEDIA_VIDEO": (
        8,
        "Can read video files selected by the app on supported Android versions.",
    ),
    "READ_PHONE_NUMBERS": (
        15,
        "Can access phone numbers associated with the device or SIM on supported Android versions.",
    ),
    "READ_PHONE_STATE": (
        15,
        "Can access some phone and network state. Check whether this is needed.",
    ),
    "READ_SMS": (
        30,
        "Can read SMS messages, which may include personal messages or verification codes.",
    ),
    "RECEIVE_SMS": (
        25,
        "Can receive SMS broadcasts and may access incoming message details.",
    ),
    "RECORD_AUDIO": (
        15,
        "Can record audio when permission is granted. Check whether microphone access is needed.",
    ),
    "REQUEST_INSTALL_PACKAGES": (
        10,
        "Can request installation of other packages. Check why the app needs to install apps.",
    ),
    "SEND_SMS": (
        25,
        "Can send SMS messages, potentially incurring charges. Check why sending texts is needed.",
    ),
    "WRITE_EXTERNAL_STORAGE": (
        15,
        "May modify or delete shared files on older Android versions; the exact access depends on Android version.",
    ),
}


def _risk_level(score: int) -> RiskLevel:
    if score < 20:
        return "low"
    if score < 40:
        return "moderate"
    if score < 70:
        return "high"
    return "very_high"


def score_permissions(permissions: Iterable[str]) -> PermissionAnalysis:
    requested = sorted({permission.strip() for permission in permissions if permission.strip()})
    flagged: list[FlaggedPermission] = []
    seen_short_names: set[str] = set()

    for permission in requested:
        if permission.startswith("android.permission."):
            short_name = permission.removeprefix("android.permission.")
        elif "." not in permission:
            short_name = permission
        else:
            continue
        if short_name in seen_short_names or short_name not in PERMISSION_RISKS:
            continue
        seen_short_names.add(short_name)
        weight, explanation = PERMISSION_RISKS[short_name]
        flagged.append(
            {
                "permission": permission,
                "short_name": short_name,
                "score": weight,
                "explanation": explanation,
            }
        )

    flagged_names = {item["short_name"] for item in flagged}
    has_sensitive_data_combination = (
        "READ_CONTACTS" in flagged_names
        and bool({"READ_SMS", "READ_CALL_LOG"} & flagged_names)
    )
    combination_bonus = (
        CONTACT_DATA_COMBINATION_BONUS if has_sensitive_data_combination else 0
    )
    score = min(sum(item["score"] for item in flagged) + combination_bonus, 100)
    return {
        "risk_score": score,
        "risk_level": _risk_level(score),
        "combination_bonus": combination_bonus,
        "requested_permissions": requested,
        "flagged_permissions": flagged,
    }
