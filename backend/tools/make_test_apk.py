"""Build manifest-only APK fixtures for testing the permission scanner.

These are parser fixtures, not signed or installable Android applications.
"""

import argparse
import os
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

from androguard.core.apk import APK
from loguru import logger as androguard_logger

androguard_logger.disable("androguard")

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIRECTORY = ROOT / "data" / "test-apks"
ANDROID_NAMESPACE = "http://schemas.android.com/apk/res/android"

FIXTURES = (
    (
        "fastkash-demo-risky.apk",
        "org.hustlershield.test.fastkashdemo",
        "FastKash Demo Risky",
        (
            "android.permission.INTERNET",
            "android.permission.READ_CONTACTS",
            "android.permission.READ_SMS",
            "android.permission.READ_CALL_LOG",
            "android.permission.ACCESS_FINE_LOCATION",
            "android.permission.CAMERA",
        ),
    ),
    (
        "safe-demo.apk",
        "org.hustlershield.test.safedemo",
        "Safe Demo",
        ("android.permission.INTERNET",),
    ),
)


def version_key(path: Path) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", path.name))


def find_android_sdk(requested_root: Path | None) -> tuple[Path, Path]:
    candidates = [requested_root] if requested_root else []
    for variable in ("ANDROID_SDK_ROOT", "ANDROID_HOME"):
        value = os.environ.get(variable)
        if value:
            candidates.append(Path(value))

    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        candidates.append(Path(local_app_data) / "Android" / "Sdk")
    candidates.append(Path.home() / "Android" / "Sdk")

    for sdk_root in candidates:
        if sdk_root is None:
            continue
        build_tools = sorted(
            (path for path in (sdk_root / "build-tools").glob("*") if path.is_dir()),
            key=version_key,
            reverse=True,
        )
        platforms = sorted(
            (
                path
                for path in (sdk_root / "platforms").glob("android-*")
                if path.is_dir() and (path / "android.jar").is_file()
            ),
            key=version_key,
            reverse=True,
        )
        for build_tool_directory in build_tools:
            aapt = build_tool_directory / ("aapt.exe" if os.name == "nt" else "aapt")
            if aapt.is_file() and platforms:
                return aapt, platforms[0] / "android.jar"

    raise FileNotFoundError(
        "Android SDK not found. Set ANDROID_SDK_ROOT or pass --sdk-root."
    )


def manifest_xml(package_name: str, app_name: str, permissions: tuple[str, ...]) -> str:
    permission_tags = "\n".join(
        f'    <uses-permission android:name="{permission}" />'
        for permission in permissions
    )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="{ANDROID_NAMESPACE}" package="{package_name}">
    <uses-sdk android:minSdkVersion="21" android:targetSdkVersion="28" />
{permission_tags}
    <application android:label="{app_name}" />
</manifest>
"""


def build_fixture(
    aapt: Path,
    android_jar: Path,
    filename: str,
    package_name: str,
    app_name: str,
    permissions: tuple[str, ...],
) -> Path:
    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIRECTORY / filename

    with tempfile.TemporaryDirectory(prefix="hustlershield-apk-") as temp_dir:
        manifest_path = Path(temp_dir) / "AndroidManifest.xml"
        manifest_path.write_text(
            manifest_xml(package_name, app_name, permissions),
            encoding="utf-8",
        )
        subprocess.run(
            [
                str(aapt),
                "package",
                "-f",
                "-M",
                str(manifest_path),
                "-I",
                str(android_jar),
                "-F",
                str(output_path),
            ],
            check=True,
        )

    with zipfile.ZipFile(output_path) as apk_archive:
        if apk_archive.namelist() != ["AndroidManifest.xml"]:
            raise RuntimeError(f"{filename} contains files other than its manifest.")

    apk = APK(str(output_path))
    if not apk.is_valid_APK():
        raise RuntimeError(f"Androguard could not parse {filename}.")
    extracted_permissions = set(apk.get_permissions())
    if extracted_permissions != set(permissions):
        raise RuntimeError(
            f"Permission mismatch in {filename}: {sorted(extracted_permissions)}"
        )
    print(f"{output_path}:")
    for permission in sorted(extracted_permissions):
        print(f"  {permission}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sdk-root",
        type=Path,
        help="Android SDK root (otherwise checked from Android SDK environment variables).",
    )
    args = parser.parse_args()
    aapt, android_jar = find_android_sdk(args.sdk_root)

    for fixture in FIXTURES:
        build_fixture(aapt, android_jar, *fixture)


if __name__ == "__main__":
    main()
