# Contributing

## Branch strategy

- `main` — protected, always deployable
- feature branches — `feature/<short-desc>`, `fix/<short-desc>`
- open a PR into `main`, no direct pushes to `main`

## PR flow

1. Branch off `main`
2. Push, open PR
3. CI (`.github/workflows/ci.yml`) must pass
4. At least 1 review approval required
5. Squash merge

## Branch protection (apply on GitHub, `main` branch)

Set under repo Settings → Branches → Add rule for `main`:

- Require a pull request before merging (no direct pushes)
- Require approvals: 1
- Require status checks to pass before merging: select the CI job(s) from `.github/workflows/ci.yml`
- Require branches to be up to date before merging
- Include administrators
- Do not allow force pushes
- Do not allow deletions

This cannot be configured from this environment (no GitHub credentials available here) — apply manually via GitHub UI/API, or via `gh api repos/<org>/<repo>/branches/main/protection` once repo exists and `gh` is authenticated.

## CI

`.github/workflows/ci.yml` runs on every PR into `main`. It lints/builds/tests `android/` and `backend/` when those subprojects exist; jobs no-op safely until real project files (Gradle/Node/etc.) are added, so the pipeline stays green as a baseline and starts enforcing real checks as code lands.
