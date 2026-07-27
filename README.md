# Lusortipse

AI assistant project (Android app + backend).

## Repo layout

- `android/` — Android client app
- `backend/` — backend services / API
- `docs/` — project docs (architecture, setup, decisions)

## Development

See [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) for branch strategy, PR flow, and CI requirements.

## CI

GitHub Actions runs lint/build/test on every PR. See `.github/workflows/ci.yml`.

## Install the app

Signed release APKs are published to this repo's
[GitHub Releases](../../releases) page whenever a version tag (`vX.Y.Z`) is
pushed — see [`docs/RELEASE.md`](docs/RELEASE.md) for how releases are cut.

This app talks to a backend that's only reachable over Tailscale (see
[`docs/tailscale-setup.md`](docs/tailscale-setup.md)), so it's meant for
people already on that tailnet, not general public distribution.

1. Join the project's Tailscale network (ask a maintainer for an invite) so
   the app can reach the backend once installed.
2. On the Android device, open the repo's [Releases](../../releases) page
   and download the `.apk` from the latest release.
3. Android will warn about installing from an unknown source the first
   time — allow it for the browser/file manager you used
   (Settings → Apps → Special access → Install unknown apps).
4. Open the downloaded APK to install. Launch the app; it connects to the
   backend at the Tailscale address configured for this build.

To update, repeat steps 2–4 with the newer release — Android installs over
the existing app as long as the signing key hasn't changed.
