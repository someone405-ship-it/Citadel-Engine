# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop entry used by CitadelEngine.vbs (pythonw, no console).

The launcher stays deliberately thin: it prepares the optional cinematic intro,
points the engine at the VERSION file and then hands over to ``app.main()``.
Every runtime patch (static assets, /api/local/*, capability bridge) is applied
inside ``app.py`` itself, so the engine behaves the same no matter which entry
point started it.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8", errors="replace")
    if sys.stderr is None:
        try:
            log_dir = os.path.join(here, "logs")
            os.makedirs(log_dir, exist_ok=True)
            sys.stderr = open(os.path.join(log_dir, "desktop_launch.log"), "a", encoding="utf-8", errors="replace")
        except Exception:
            sys.stderr = open(os.devnull, "w", encoding="utf-8", errors="replace")

    try:
        from ensure_media import ensure_cinematic_intro

        path = ensure_cinematic_intro(Path(here))
        if path:
            sys.stderr.write(f"cinematic intro ready: {path}\n")
    except Exception as exc:
        try:
            sys.stderr.write(f"media ensure skipped: {exc}\n")
        except Exception:
            pass

    import app  # noqa: E402

    try:
        vf = os.path.join(here, "VERSION")
        ver = open(vf, encoding="utf-8").read().strip()
        if ver:
            app.APP_VERSION = ver
    except Exception as exc:
        try:
            sys.stderr.write(f"version sync skipped: {exc}\n")
        except Exception:
            pass

    app.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
