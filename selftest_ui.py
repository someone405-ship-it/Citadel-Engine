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
    "agent_modes.py",
    "polyglot_langs.py",
    "citadel_local_runtime.py",
    "capability_bridge.py",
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
    "app_ui/advanced-hub.js",
    "app_ui/owner-bubble.js",
    "app_ui/owner-bubble.css",
    "app_ui/opensidian-graph.js",
    "app_ui/opensidian-graph.css",
    "app_ui/sculta-studio.js",
    "app_ui/sculta-studio.css",
    "app_ui/ce-hotkeys.js",
    "agent_prompt_pack.py",
    "app_ui/forge.css",
    "app_ui/forge.js",
    "preview_server.py",
    "citadel_health.py",
    "app_ui/citadel-polish.css",
    "app_ui/welcome-tour.js",
    "app_ui/ai-preview.js",
    "app_ui/opencode-panel.js",
    "citadel_graph.py",
    "app_ui/achievements.js",
    "app_ui/sounds.js",
    "citadel_report.py",
    "app_ui/voice-studio.js",
    "voice_studio.py",
    "opencode_bridge.py",
    "citadel_forge.py",
    "skills/polyglot-coding-languages.md",
    "skills/continuous-agent-loop.md",
    "skills/local-self-train-memory.md",
    "skills/advanced-citadel-operating-manual.md",
]


def main() -> int:
    failed: list[str] = []
    for rel in REQUIRED:
        p = ROOT / rel
        if not p.is_file() or p.stat().st_size < 10:
            failed.append(f"missing/empty: {rel}")

    ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if ver != "2.4.0":
        failed.append(f"VERSION is {ver!r}, expected 2.4.0")

    html = (UI / "index.html").read_text(encoding="utf-8", errors="replace")
    for token in ("/app.js", "/styles.css", "/engines.js", "/citadel.js"):
        if token not in html:
            failed.append(f"index.html missing {token}")

    sys.path.insert(0, str(ROOT))
    try:
        import agent_modes  # noqa: F401
        import polyglot_langs  # noqa: F401
        import local_agent  # noqa: F401
        import citadel_local_runtime  # noqa: F401
        import capability_bridge  # noqa: F401
        import citadel_forge  # noqa: F401
        import citadel_health  # noqa: F401
        assert citadel_forge.generate("palette", 42)["swatches"]
        assert citadel_health.deep_health(ROOT, "2.4.0")["checks"]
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
