# Contributing

1. Keep branding as **Citadel Engine** only.
2. Prefer direct-browser paths; do not reintroduce a required browser extension.
3. Do **not** reintroduce a dependency on `pywebview` or the Microsoft Edge
   WebView2 Runtime. The desktop window lives in `desktop_window.py`.
4. Skills live under `skills/` with clear frontmatter.
5. Run `python selftest_ui.py` before PRs - it checks the required files, the
   UI wiring and that every `/api/...` route the UI calls really exists.
6. When you touched a route, also run the live check against a running
   engine - it catches handlers that raise at runtime, which the static
   selftest cannot see:

   ```bash
   python app.py --no-window      # in one terminal
   python scripts/audit_routes.py  # in another
   ```

7. `skills/` is protected content: never delete or rewrite skill files as
   part of a cleanup.
8. Windows release is produced by `.github/workflows/build-windows.yml`.
