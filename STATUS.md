> **Historical development log.** Checkpoints, pending tasks and artifact paths refer to the local builds described below. Files mentioned here may be absent from this checkout. See the [README](README.md) for usage instructions and notes on reconstructed dates.

# 14 · Building

Read the portfolio and approval row, verified the app was planned and completed the initial design self-review. Using an isolated environment with pinned runtime manifests.

## Integrated verification

verify.bat full exited 0 with 8 tests, including tests/test_engine.py for the numerical model, tests/test_settings.py for SQLite failure handling and tests/test_ui.py for settings reload. scripts/browser.py launched run.bat twice, saved by keyboard and reopened the stored revision. Visually inspected light, dark and mobile screenshots from browser-gmfjrop7. Initial numerical run passed seven tests. scripts/audit.py returned 1 for Pillow only.

## Next action

Run scripts/release.ps1 -Online -StageBase ../../.. and verify all source hashes. Queue an independent review after clean checks.
