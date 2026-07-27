# Cutting a release (signed APK via GitHub Releases)

`.github/workflows/release-apk.yml` builds a signed release APK and attaches
it to a GitHub Release whenever a tag matching `v*.*.*` (e.g. `v0.1.0`) is
pushed. This doc covers one-time setup and the actual release steps.

## One-time setup: signing key + repo secrets

Needs a human with repo admin access (agents don't hold signing keys or
GitHub secrets).

1. **Generate a release keystore** (skip if one already exists — never
   regenerate for an app already installed on devices, it'll break updates):

   ```
   keytool -genkeypair -v -keystore release.jks -alias lusortipse-assistant \
     -keyalg RSA -keysize 2048 -validity 10000
   ```

   Store `release.jks` and its passwords somewhere durable outside the repo
   (password manager). It must never be committed — `.gitignore` already
   excludes `android/*.jks`.

2. **Base64-encode the keystore** for the CI secret:

   ```
   base64 -w0 release.jks > release.jks.b64   # Linux
   base64 -i release.jks -o release.jks.b64   # macOS
   ```

   (Windows PowerShell: `[Convert]::ToBase64String([IO.File]::ReadAllBytes("release.jks")) | Out-File release.jks.b64`)

3. **Add repo secrets** (Settings → Secrets and variables → Actions → New
   repository secret):

   | Secret | Value |
   | --- | --- |
   | `ANDROID_RELEASE_KEYSTORE_BASE64` | contents of `release.jks.b64` |
   | `ANDROID_RELEASE_KEYSTORE_PASSWORD` | keystore password |
   | `ANDROID_RELEASE_KEY_ALIAS` | key alias used in `keytool -genkeypair` |
   | `ANDROID_RELEASE_KEY_PASSWORD` | key password (often same as keystore password) |

   These four map directly to the env vars the workflow sets and that
   `android/app/build.gradle.kts` reads to build the `release` signing
   config. Without all four present, `assembleRelease` produces an unsigned
   APK (fine for local dev, not installable as-is on a device that hasn't
   disabled signature checks).

## Cutting a release

1. Bump `versionCode` (must strictly increase) and `versionName` in
   `android/app/build.gradle.kts`. Commit to `main` via the normal PR flow
   (see `docs/CONTRIBUTING.md`).
2. Tag the merge commit and push the tag:

   ```
   git tag v0.2.0
   git push origin v0.2.0
   ```

3. GitHub Actions builds the signed APK and publishes a Release named after
   the tag with the APK attached — watch progress under the repo's Actions
   tab. Release notes are auto-generated from merged PRs since the previous
   tag.

## Install steps for end users

See the "Install the app" section in the root `README.md`.
