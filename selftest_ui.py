# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline integrity checks for Citadel Engine.

The checks are deliberately cheap so they can run in CI on every build:

* every file the launcher and the UI need is present and not empty
* the version is consistent across VERSION, config.json and the code
* every stylesheet/script under ``app_ui`` is actually referenced by the UI
* every ``/api/...`` route the UI calls exists in the Python backend
* the shipped code does not depend on pywebview / the WebView2 runtime
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UI = ROOT / "app_ui"

REQUIRED = [
    "CitadelEngine.vbs",
    "CitadelEngine.cmd",
    "start_app.bat",
    "launch_desktop.py",
    "app.py",
    "bridge.py",
    "desktop_window.py",
    "local_agent.py",
    "agent_modes.py",
    "polyglot_langs.py",
    "citadel_local_runtime.py",
    "capability_bridge.py",
    "ui_static.py",
    "patch_static_routes.py",
    "ensure_media.py",
    "citadel_paths.py",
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
    "app_ui/feature-tree.js",
    "app_ui/install-panel.js",
    "app_ui/window-mode.js",
    "scripts/audit_routes.py",
    "scripts/audit_all_routes.py",
    "scripts/pack_portable_zip.py",
    "app_ui/opensidian-graph.js",
    "app_ui/opensidian-graph.css",
    "app_ui/sculta-studio.js",
    "app_ui/sculta-studio.css",
    "app_ui/ce-hotkeys.js",
    "agent_prompt_pack.py",
    "skills/polyglot-coding-languages.md",
    "skills/continuous-agent-loop.md",
    "skills/local-self-train-memory.md",
    "skills/advanced-citadel-operating-manual.md",
]

EXPECTED_VERSION = "2.0.1"

# Files that must never depend on the removed WebView2 / pywebview stack.
NO_WEBVIEW_SOURCES = [
    "app.py",
    "bridge.py",
    "desktop_window.py",
    "launch_desktop.py",
    "CitadelEngine.cmd",
    "start_app.bat",
    "requirements-desktop.txt",
    "requirements-build.txt",
]

# Real code dependencies - not the prose that explains the removal.
WEBVIEW_USAGE = (
    re.compile(r"^\s*import\s+(?:webview|pywebview)\b", re.MULTILINE),
    re.compile(r"\bpip\s+install[^\n]*\bpywebview\b", re.IGNORECASE),
    re.compile(r"^\s*pywebview\s*[>=~]", re.MULTILINE | re.IGNORECASE),
    re.compile(r"\bwebview\.start\s*\(", re.MULTILINE),
    re.compile(r"gui\s*=\s*[\"']edgechromium[\"']", re.MULTILINE),
)

# /api/... literals used by the browser UI.
API_CALL_PATTERN = re.compile(r"[\"'`](/api/[A-Za-z0-9_\-/\.]*)")


def _ui_asset_references() -> set[str]:
    """Every asset path the UI pulls in (script tags, link tags, CSS imports)."""
    refs: set[str] = set()
    html = (UI / "index.html").read_text(encoding="utf-8", errors="replace")
    refs.update(re.findall(r"(?:src|href)=\"(/[A-Za-z0-9_\-/\.]+)\"", html))
    for css in sorted(UI.glob("*.css")):
        text = css.read_text(encoding="utf-8", errors="replace")
        refs.update(re.findall(r"@import\s+url\(\"?(/[A-Za-z0-9_\-/\.]+)\"?\)", text))
    return refs


def _backend_routes() -> set[str]:
    """Every /api/... path literal the Python backend knows about."""
    routes: set[str] = set()
    for py in sorted(ROOT.glob("*.py")):
        text = py.read_text(encoding="utf-8", errors="replace")
        routes.update(re.findall(r"[\"'](/api/[A-Za-z0-9_\-/\.]*)", text))
    return routes


def main() -> int:
    failed: list[str] = []

    for rel in REQUIRED:
        p = ROOT / rel
        if not p.is_file() or p.stat().st_size < 10:
            failed.append(f"missing/empty: {rel}")

    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if version != EXPECTED_VERSION:
        failed.append(f"VERSION is {version!r}, expected {EXPECTED_VERSION}")

    try:
        config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        if str(config.get("version")) != version:
            failed.append(f"config.json version {config.get('version')!r} != VERSION {version!r}")
    except Exception as exc:
        failed.append(f"config.json unreadable: {exc}")

    html = (UI / "index.html").read_text(encoding="utf-8", errors="replace")
    for token in ("/app.js", "/styles.css", "/engines.js", "/citadel.js"):
        if token not in html:
            failed.append(f"index.html missing {token}")

    # Every UI asset on disk has to be referenced by the UI, otherwise it is
    # dead weight that silently never loads.
    refs = _ui_asset_references()
    for asset in sorted(list(UI.glob("*.js")) + list(UI.glob("*.css"))):
        name = "/" + asset.name
        if name not in refs:
            failed.append(f"unused UI asset (never referenced): app_ui/{asset.name}")

    # Every API route the UI calls has to exist in the backend.
    backend = _backend_routes()
    missing_routes: set[str] = set()
    for js in sorted(UI.glob("*.js")):
        text = js.read_text(encoding="utf-8", errors="replace")
        for route in API_CALL_PATTERN.findall(text):
            if route in backend:
                continue
            missing_routes.add(route)
    for route in sorted(missing_routes):
        failed.append(f"UI calls a route the backend does not implement: {route}")

    # No dependency on the removed WebView2 / pywebview stack.
    for rel in NO_WEBVIEW_SOURCES:
        p = ROOT / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for pattern in WEBVIEW_USAGE:
            match = pattern.search(text)
            if match:
                line_no = text[: match.start()].count("\n") + 1
                failed.append(f"{rel}:{line_no} still depends on the removed webview stack: "
                             f"{match.group(0).strip()[:70]}")

    sys.path.insert(0, str(ROOT))
    try:
        import agent_modes  # noqa: F401
        import polyglot_langs  # noqa: F401
        import local_agent  # noqa: F401
        import citadel_local_runtime  # noqa: F401
        import capability_bridge  # noqa: F401
        import desktop_window  # noqa: F401
    except Exception as exc:
        failed.append(f"import error: {exc}")

    if failed:
        print("FAIL")
        for line in failed:
            print(" -", line)
        return 1
    print(f"PASS {len(REQUIRED)} required files ok · "
          f"{len(refs)} UI assets wired · {len(backend)} API routes known")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
