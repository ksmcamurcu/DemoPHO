from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_android_consent_screen_contains_explicit_options() -> None:
    source = (
        ROOT / "mobile/android/app/src/main/java/ai/demopho/keon/MainActivity.kt"
    ).read_text(encoding="utf-8")

    assert "KeonXAI • DemoPHO Yapay Zeka" in source
    assert "DemoPHO’ya sor" in source
    assert "DemophoReply" not in source
    assert "sendChat" in source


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

    assert "DemoPHO’ya sor" in source
    assert "Windows, Linux, Android ve iOS" in source
    assert "çalıştırılmaz" in source


def test_mobile_app_uses_requested_identity() -> None:
    android = (ROOT / "mobile/android/app/build.gradle.kts").read_text(
        encoding="utf-8"
    )
    ios = (ROOT / "mobile/ios/Keon/Info.plist").read_text(encoding="utf-8")
    android_manifest = (
        ROOT / "mobile/android/app/src/main/AndroidManifest.xml"
    ).read_text(encoding="utf-8")

    assert 'applicationId = "com.keon.ai.x.dark"' in android
    assert "<string>com.keon.ai.x.dark</string>" in ios
    assert 'android:label="KeonXAI"' in android_manifest
