# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop entry used by CitadelEngine.vbs (pythonw, no console)."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def main() -> int:
    # In a frozen build __file__ points inside _internal/; the folder the user
    # launched from (next to the EXE) is citadel_paths.install_root().
    try:
        import citadel_paths

        here = citadel_paths.install_root()
        for root in citadel_paths.search_roots():
            if root not in sys.path:
                sys.path.insert(0, root)
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8", errors="replace")
    if sys.stderr is None:
        try:
            import citadel_paths

            log_dir = citadel_paths.logs_dir()
            sys.stderr = open(os.path.join(log_dir, "desktop_launch.log"), "a", encoding="utf-8", errors="replace")
        except Exception:
            sys.stderr = open(os.devnull, "w", encoding="utf-8", errors="replace")

    try:
        from ensure_media import ensure_cinematic_intro

        # Media belongs with the bundled UI data, not next to the EXE.
        try:
            import citadel_paths

            media_root = Path(citadel_paths.data_dir("app_ui")).parent
        except Exception:
            media_root = Path(here)
        path = ensure_cinematic_intro(media_root)
        if path:
            sys.stderr.write(f"cinematic intro ready: {path}\n")
    except Exception as exc:
        try:
            sys.stderr.write(f"media ensure skipped: {exc}\n")
        except Exception:
            pass

    import app  # noqa: E402

    try:
        import citadel_paths

        vf = citadel_paths.data_file("VERSION")
        ver = open(vf, encoding="utf-8").read().strip()
        if ver:
            app.APP_VERSION = ver
    except Exception as exc:
        try:
            sys.stderr.write(f"version sync skipped: {exc}\n")
        except Exception:
            pass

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
        try:
            import citadel_local_runtime

            citadel_local_runtime.patch_local_agent(local_agent)
        except Exception as exc2:
            sys.stderr.write(f"local runtime patch skipped: {exc2}\n")
    except Exception as exc:
        try:
            sys.stderr.write(f"local agent patch skipped: {exc}\n")
        except Exception:
            pass

    try:
        import capability_bridge

        capability_bridge.apply()
    except Exception as exc:
        try:
            sys.stderr.write(f"capability bridge skipped: {exc}\n")
        except Exception:
            pass

    app.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
