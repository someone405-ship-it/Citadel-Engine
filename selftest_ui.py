# SPDX-License-Identifier: GPL-3.0-or-later
"""Quick offline UI integrity checks for Citadel Engine."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UI = ROOT / "app_ui"

REQUIRED = [
    "CitadelEngine.vbs",
    "launch_desktop.py",
    "app.py",
    "bridge.py",
    "local_agent.py",
    "ui_static.py",
    "patch_static_routes.py",
    "ensure_media.py",
    "app_ui/index.html",
    "app_ui/app.js",
    "app_ui/styles.css",
    "app_ui/base.styles.css",
    "app_ui/crt-startup.js",
    "app_ui/crt-startup.css",
    "app_ui/engines.js",
    "app_ui/citadel.js",
    "app_ui/citadel-branding.js",
    "app_ui/agent-mode-bar.js",
    "app_ui/local-chat.js",
    "app_ui/owner-bubble.js",
    "app_ui/owner-bubble.css",
    "app_ui/opensidian-graph.js",
    "app_ui/opensidian-graph.css",
    "app_ui/sculta-studio.js",
    "app_ui/sculta-studio.css",
    "app_ui/nexus-branding.js",
    "app_ui/connection-theme.css",
    "app_ui/nexus-design-system.css",
    "app_ui/citadel-engine-theme.css",
]


def main() -> int:
    failed: list[str] = []
    for rel in REQUIRED:
        p = ROOT / rel
        if not p.is_file() or p.stat().st_size < 10:
            failed.append(f"missing/empty: {rel}")

    html = (UI / "index.html").read_text(encoding="utf-8", errors="replace")
    for token in ("/app.js", "/styles.css", "/engines.js", "/citadel.js"):
        if token not in html:
            failed.append(f"index.html missing {token}")

    styles = (UI / "styles.css").read_text(encoding="utf-8", errors="replace")
    if "base.styles.css" not in styles:
        failed.append("styles.css does not import base.styles.css")

    for rel in ("app_ui/agent-mode-bar.js", "app_ui/local-chat.js", "app_ui/owner-bubble.js"):
        text = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
        if "function" not in text and "=>" not in text:
            failed.append(f"{rel} looks empty/broken")

    sys.path.insert(0, str(ROOT))
    try:
        import ui_static  # noqa: F401
        import patch_static_routes  # noqa: F401
        import local_agent  # noqa: F401
    except Exception as exc:
        failed.append(f"import error: {exc}")

    if failed:
        print("FAIL")
        for line in failed:
            print(" -", line)
        return 1
    print("PASS", len(REQUIRED), "required files ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
