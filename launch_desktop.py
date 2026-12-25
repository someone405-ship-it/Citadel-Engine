# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop entry used by CitadelEngine.vbs (pythonw, no console).

Delegates to app.main so the VBS launcher and CitadelEngine.cmd share one runtime path.
Applies UI static-route patch, local agent API, and decodes cinematic intro before the server starts.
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
        import patch_static_routes

        patch_static_routes.apply()
    except Exception as exc:
        try:
            sys.stderr.write(f"static patch skipped: {exc}\n")
        except Exception:
            pass

    try:
        import local_agent

        local_agent.apply()
    except Exception as exc:
        try:
            sys.stderr.write(f"local agent patch skipped: {exc}\n")
        except Exception:
            pass

    app.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
