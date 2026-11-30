from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_android_consent_screen_contains_explicit_options() -> None:
    source = (
        ROOT / "mobile/android/app/src/main/java/ai/demopho/keon/MainActivity.kt"
    ).read_text(encoding="utf-8")

    assert "KeonXAI • DemoPHO Yapay Zeka" in source
    assert "Demopho’ya sor" in source
    assert "çalıştırmaz" in source


def test_android_manifest_does_not_request_implicit_spreading() -> None:
    manifest = (
        ROOT / "mobile/android/app/src/main/AndroidManifest.xml"
    ).read_text(encoding="utf-8")

    dangerous_permissions = (
        "android.permission.REQUEST_INSTALL_PACKAGES",
        "android.permission.MANAGE_EXTERNAL_STORAGE",
        "android.permission.BIND_DEVICE_ADMIN",
    )
    assert all(permission not in manifest for permission in dangerous_permissions)


def test_ios_consent_screen_contains_explicit_options() -> None:
    source = (
        ROOT / "mobile/ios/Keon/PermissionConsentView.swift"
    ).read_text(encoding="utf-8")

    assert "Demopho’ya sor" in source
    assert "Windows, Linux, Android, iOS" in source
    assert "çalıştırmaz" in source
