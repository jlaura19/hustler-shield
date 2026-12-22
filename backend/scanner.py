import struct
import zipfile
from pathlib import Path

from androguard.core.apk import APK, Error as AndroguardError
from androguard.core.axml import ResParserError
from loguru import logger as androguard_logger

from permission_risk import PermissionAnalysis, score_permissions

androguard_logger.disable("androguard")


class InvalidAPKError(ValueError):
    pass


def analyze_apk(path: Path) -> dict[str, object]:
    try:
        apk = APK(str(path))
        if not apk.is_valid_APK():
            raise InvalidAPKError("The uploaded file does not contain a valid Android manifest.")

        permissions = apk.get_permissions()
        analysis: PermissionAnalysis = score_permissions(permissions)
        package_name = apk.get_package()
        app_name = apk.get_app_name() or package_name or "Unknown app"
    except InvalidAPKError:
        raise
    except (
        AndroguardError,
        ResParserError,
        OSError,
        ValueError,
        zipfile.BadZipFile,
        struct.error,
    ) as error:
        raise InvalidAPKError(
            "The uploaded file could not be parsed as an Android APK."
        ) from error

    return {
        "app_name": app_name,
        "package_name": package_name,
        **analysis,
    }
