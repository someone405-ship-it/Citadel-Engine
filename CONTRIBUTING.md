# Contributing

1. Keep branding as **Citadel Engine** only.
2. Prefer direct-browser paths; do not reintroduce a required browser extension.
3. Do **not** reintroduce a dependency on `pywebview` or the Microsoft Edge
   WebView2 Runtime. The desktop window lives in `desktop_window.py`.
4. Skills live under `skills/` with clear frontmatter.
5. Run `python selftest_ui.py` before PRs - it checks the required files, the
   UI wiring and that every `/api/...` route the UI calls really exists.
6. Windows release is produced by `.github/workflows/build-windows.yml`.
