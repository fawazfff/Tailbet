"""Sign the release build with our own key when the keystore secrets exist; otherwise leave the debug key alone."""
import base64, os, pathlib, re, sys

b64 = os.environ.get("ANDROID_KEYSTORE_BASE64", "").strip()
if not b64:
    print("No release keystore secret set: building with the debug key.")
    sys.exit(0)

app = pathlib.Path("android/app")
(app / "release.keystore").write_bytes(base64.b64decode(b64))
gradle = app / "build.gradle"
s = gradle.read_text()
release_cfg = """
        release {
            storeFile file('release.keystore')
            storePassword System.getenv('ANDROID_KEYSTORE_PASSWORD')
            keyAlias System.getenv('ANDROID_KEY_ALIAS')
            keyPassword System.getenv('ANDROID_KEY_PASSWORD')
        }
"""
# add a release signing config after the debug one
s, n1 = re.subn(r"(signingConfigs \{\s*debug \{.*?\n        \})", lambda m: m.group(1) + release_cfg.rstrip("\n"), s, count=1, flags=re.S)
# point the release build type at it
s, n2 = re.subn(r"(release \{\s*(?://[^\n]*\n\s*)*)signingConfig signingConfigs\.debug", r"\1signingConfig signingConfigs.release", s, count=1)
if n1 != 1 or n2 != 1:
    sys.exit(f"Could not patch build.gradle for release signing (config={n1}, buildType={n2})")
gradle.write_text(s)
print("Release signing enabled.")
