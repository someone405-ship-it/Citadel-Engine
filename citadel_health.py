# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel deep health check (v2.1.0) — original, read-only diagnostics.

``GET /api/health/deep`` uses this. Checks are deliberately cheap (no
heavy imports, no recursive scans of the skills library, at most one
0.25s TCP probe per well-known local service when ``network=true``) so
the endpoint is safe to poll from the Connection Doctor panel.
"""
from __future__ import annotations

import os
import platform
import shutil
import socket
import sys
import time
from pathlib import Path
from typing import Any

# Files the desktop app cannot boot meaningfully without.
REQUIRED_FILES = [
    "app.py", "bridge.py", "launch_desktop.py", "CitadelEngine.vbs",
    "app_ui/index.html", "app_ui/app.js", "app_ui/styles.css",
    "app_ui/engines.js", "app_ui/citadel.js", "VERSION",
]
LOCAL_SERVICES = [
    {"id": "ollama", "host": "127.0.0.1", "port": 11434, "label": "Ollama (optional, Local Chat)"},
    {"id": "lmstudio", "host": "127.0.0.1", "port": 1234, "label": "LM Studio (optional, Local Chat)"},
]


def _check(check_id: str, status: str, label: str, detail: str = "") -> dict[str, str]:
    return {"id": check_id, "status": status, "label": label, "detail": detail}


def _port_open(host: str, port: int, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def deep_health(root: Path | None = None, version: str = "", include_network: bool = False) -> dict[str, Any]:
    """Return {ok, status: pass|warn|fail, checks: [...],environ...} snapshot."""
    root = Path(root or Path(__file__).resolve().parent)
    started = time.perf_counter()
    checks: list[dict[str, str]] = []

    # Python version (app targets 3.9+; 3.11+ recommended)
    v = sys.version_info
    py_status = "pass" if v >= (3, 11) else ("warn" if v >= (3, 9) else "fail")
    checks.append(_check("python", py_status, f"Python {v.major}.{v.minor}.{v.micro}",
                         "3.11+ recommended" if py_status != "pass" else platform.python_implementation()))

    # Required files
    missing = [rel for rel in REQUIRED_FILES if not (root / rel).is_file()]
    checks.append(_check("required-files", "fail" if missing else "pass",
                         f"{len(REQUIRED_FILES) - len(missing)}/{len(REQUIRED_FILES)} required files present",
                         ", ".join(missing[:6])))

    # VERSION file sanity
    version_file = ""
    try:
        version_file = (root / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        pass
    checks.append(_check("version-file", "pass" if version_file else "warn",
                         f"VERSION = {version_file or '(unreadable)'}",
                         "matches running app" if version and version == version_file else
                         ("differs from running app version" if version_file else "file missing")))

    # UI assets are real files, not empty stubs from older builds
    ui_dir = root / "app_ui"
    tiny = []
    for name in ("index.html", "app.js", "styles.css", "base.styles.css"):
        f = ui_dir / name
        if f.is_file() and f.stat().st_size < 200:
            tiny.append(name)
    checks.append(_check("ui-assets", "fail" if tiny else "pass", "UI assets sized sanely",
                         ("suspiciously small: " + ", ".join(tiny)) if tiny else "index/app/styles present"))

    # Free disk on the install volume (unpacking/builds need headroom)
    try:
        free_mb = shutil.disk_usage(root).free / (1024 * 1024)
        checks.append(_check("disk-space", "pass" if free_mb > 500 else "warn",
                             f"{free_mb:,.0f} MB free on install drive",
                             "" if free_mb > 500 else "keep 500 MB+ free for updates and caches"))
    except OSError as exc:
        checks.append(_check("disk-space", "warn", "Disk space unknown", str(exc)[:120]))

    # Ephemeral bind proves we can still open sockets (firewall tripwire)
    try:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            checks.append(_check("loopback-bind", "pass", f"Loopback bind OK (port {sock.getsockname()[1]})"))
    except OSError as exc:
        checks.append(_check("loopback-bind", "fail", "Loopback bind failed", str(exc)[:160]))

    # Cinematic intro is optional polish; absence must never block the UI
    intro = ui_dir / "media" / "citadel-cinematic-intro.mp4"
    checks.append(_check("cinematic-intro", "pass" if intro.is_file() else "warn",
                         "Cinematic intro.mp4 present" if intro.is_file() else "No intro video — UI opens straight away",
                         "" if intro.is_file() else "drop a file at app_ui/media/citadel-cinematic-intro.mp4 to enable it"))

    # Skills library present?
    skills_dir = root / "skills"
    skill_files = sum(1 for _ in skills_dir.rglob("*.md")) if skills_dir.is_dir() else 0
    checks.append(_check("skills-library", "pass" if skill_files >= 20 else "warn",
                         f"{skill_files} skill playbooks on disk",
                         "" if skill_files >= 20 else "skills/ folder looks incomplete"))

    if include_network:
        for svc in LOCAL_SERVICES:
            open_ = _port_open(svc["host"], svc["port"])
            checks.append(_check(f"svc-{svc['id']}", "pass" if open_ else "warn",
                                 f"{svc['label']}: {'reachable' if open_ else 'not running (optional)'}",
                                 f"{svc['host']}:{svc['port']}"))

    status = "fail" if any(c["status"] == "fail" for c in checks) else (
        "warn" if any(c["status"] == "warn" for c in checks) else "pass")
    return {
        "ok": status != "fail",
        "status": status,
        "version": version_file or version,
        "platform": f"{platform.system()} {platform.release()}",
        "uptime_check_ms": round((time.perf_counter() - started) * 1000, 2),
        "checks": checks,
        "summary": {
            "pass": sum(1 for c in checks if c["status"] == "pass"),
            "warn": sum(1 for c in checks if c["status"] == "warn"),
            "fail": sum(1 for c in checks if c["status"] == "fail"),
        },
    }


def _ver_tuple(value: str) -> tuple[int, ...]:
    parts = []
    for chunk in str(value or "").strip().lstrip("vV").split("."):
        digits = "".join(ch for ch in chunk if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts) or (0,)


def is_newer(latest: str, current: str) -> bool:
    """True when `latest` is a newer dotted version than `current`."""
    a, b = _ver_tuple(latest), _ver_tuple(current)
    width = max(len(a), len(b))
    a += (0,) * (width - len(a))
    b += (0,) * (width - len(b))
    return a > b


def check_for_update(current: str, repo: str = "someone405-ship-it/Citadel-Engine", opener=None) -> dict[str, Any]:
    """Best-effort GitHub latest-release check. Never raises; downloads nothing."""
    import json as _json
    import urllib.request as _url

    url = f"https://api.github.com/repos/{repo}/releases/latest"
    try:
        req = _url.Request(url, headers={"User-Agent": "CitadelEngine-Updater/2.2",
                                         "Accept": "application/vnd.github+json"})
        open_fn = opener or _url.urlopen
        with open_fn(req, timeout=8) as resp:
            data = _json.loads(resp.read().decode("utf-8", errors="replace"))
        latest = str(data.get("tag_name") or "").lstrip("vV")
        if not latest:
            return {"ok": False, "error": "latest release has no tag", "current": current}
        return {"ok": True, "current": current, "latest": latest,
                "has_update": is_newer(latest, current),
                "url": data.get("html_url") or f"https://github.com/{repo}/releases",
                "published_at": data.get("published_at") or ""}
    except Exception as exc:
        return {"ok": False, "error": f"update check unavailable: {exc}"[:240], "current": current}
