# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine direct browser connection (no extension).

Uses Chrome/Edge DevTools Protocol when available, otherwise opens provider
tabs via the system browser. Agents launch from the desktop app itself.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any, Optional

DEFAULT_CDP_PORT = int(os.environ.get("CITADEL_CDP_PORT") or "9222")
CDP_HOST = "127.0.0.1"


def _browser_candidates() -> list[str]:
    env = os.environ.get("CITADEL_BROWSER") or os.environ.get("LUMA_BROWSER") or ""
    out: list[str] = []
    if env and Path(env).is_file():
        out.append(env)
    if sys.platform == "win32":
        roots = [
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
            os.environ.get("LOCALAPPDATA", ""),
        ]
        rels = [
            r"Microsoft\Edge\Application\msedge.exe",
            r"Google\Chrome\Application\chrome.exe",
            r"BraveSoftware\Brave-Browser\Application\brave.exe",
        ]
        for root in roots:
            if not root:
                continue
            for rel in rels:
                p = Path(root) / rel
                if p.is_file():
                    out.append(str(p))
    elif sys.platform == "darwin":
        for p in (
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ):
            if Path(p).is_file():
                out.append(p)
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
            found = shutil.which(name)
            if found:
                out.append(found)
    # de-dupe
    seen = set()
    uniq = []
    for p in out:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return uniq


def cdp_port_open(port: int = DEFAULT_CDP_PORT) -> bool:
    try:
        with socket.create_connection((CDP_HOST, port), timeout=0.35):
            return True
    except OSError:
        return False


def _cdp_get(path: str, port: int = DEFAULT_CDP_PORT, timeout: float = 3.0) -> Any:
    url = f"http://{CDP_HOST}:{port}{path}"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        if not raw:
            return None
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw


def list_tabs(port: int = DEFAULT_CDP_PORT) -> list[dict[str, Any]]:
    if not cdp_port_open(port):
        return []
    try:
        data = _cdp_get("/json/list", port=port)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def ensure_debug_browser(port: int = DEFAULT_CDP_PORT) -> dict[str, Any]:
    """Attach to an existing CDP browser or launch Edge/Chrome with remote debugging."""
    if cdp_port_open(port):
        tabs = list_tabs(port)
        return {"ok": True, "mode": "attached", "port": port, "tabs": len(tabs), "executable": None}

    candidates = _browser_candidates()
    if not candidates:
        return {"ok": False, "error": "No Chrome/Edge/Brave found. Set CITADEL_BROWSER to the executable path."}

    exe = candidates[0]
    user_data = Path(os.environ.get("TEMP") or os.environ.get("TMPDIR") or "/tmp") / f"citadel-engine-cdp-{port}"
    user_data.mkdir(parents=True, exist_ok=True)
    args = [
        exe,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={user_data}",
        "--no-first-run",
        "--no-default-browser-check",
        "about:blank",
    ]
    try:
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=(os.name != "nt"))
    except Exception as exc:
        return {"ok": False, "error": f"Failed to launch browser: {exc}"}

    for _ in range(40):
        time.sleep(0.15)
        if cdp_port_open(port):
            return {"ok": True, "mode": "launched", "port": port, "tabs": len(list_tabs(port)), "executable": exe}
    return {"ok": False, "error": f"Browser started but CDP port {port} did not open."}


def open_url(url: str, port: int = DEFAULT_CDP_PORT) -> dict[str, Any]:
    """Open a URL in a new tab via CDP, or fall back to system browser."""
    url = (url or "").strip()
    if not url:
        return {"ok": False, "error": "Empty URL"}

    if cdp_port_open(port) or ensure_debug_browser(port).get("ok"):
        try:
            # Chrome accepts /json/new?{url}
            encoded = urllib.request.quote(url, safe=":/?&=#%")
            data = _cdp_get(f"/json/new?{encoded}", port=port, timeout=5.0)
            if isinstance(data, dict) and data.get("id"):
                return {"ok": True, "method": "cdp", "tab": data}
            # some builds want POST
            req = urllib.request.Request(
                f"http://{CDP_HOST}:{port}/json/new?{encoded}",
                method="PUT",
                headers={"Accept": "application/json"},
            )
            try:
                with urllib.request.urlopen(req, timeout=5.0) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace") or "{}")
                    if data.get("id"):
                        return {"ok": True, "method": "cdp", "tab": data}
            except Exception:
                pass
        except Exception as exc:
            # fall through to webbrowser
            fallback_err = str(exc)
        else:
            fallback_err = "cdp new tab failed"
    else:
        fallback_err = "cdp unavailable"

    try:
        webbrowser.open_new_tab(url)
        return {"ok": True, "method": "system_browser", "note": fallback_err}
    except Exception as exc:
        return {"ok": False, "error": f"Could not open browser ({fallback_err}; {exc})"}


def build_agent_prompt(agent: dict[str, Any]) -> str:
    role = str(agent.get("role") or "agent").title()
    title = agent.get("task_title") or "Untitled task"
    desc = agent.get("task_description") or ""
    accept = agent.get("task_acceptance") or ""
    lines = [
        f"[Citadel Engine · {role}]",
        f"Task: {title}",
    ]
    if desc:
        lines.append(f"Description: {desc}")
    if accept:
        lines.append(f"Acceptance: {accept}")
    lines.append(
        "You are connected through Citadel Engine direct browser mode (no extension). "
        "Work on this Roblox Studio task. Prefer concrete Luau, DataModel edits, and verification steps."
    )
    return "\n".join(lines)


def launch_agents(agents: list[dict[str, Any]], port: int = DEFAULT_CDP_PORT) -> dict[str, Any]:
    """Open one browser tab per agent provider. No extension required."""
    boot = ensure_debug_browser(port)
    results = []
    opened = 0
    for agent in agents:
        url = str(agent.get("url") or "").strip()
        if not url or url.startswith("http://127.0.0.1"):
            results.append({
                "role": agent.get("role"),
                "provider": agent.get("provider"),
                "ok": False,
                "error": "Provider has no public chat URL (local-only).",
            })
            continue
        res = open_url(url, port=port)
        entry = {
            "role": agent.get("role"),
            "provider": agent.get("provider"),
            "provider_name": agent.get("provider_name"),
            "url": url,
            "prompt": build_agent_prompt(agent),
            **res,
        }
        if res.get("ok"):
            opened += 1
        results.append(entry)
        time.sleep(0.35)
    return {
        "ok": opened > 0,
        "opened": opened,
        "boot": boot,
        "port": port,
        "mode": "direct",
        "agents": results,
        "note": "Tabs opened by Citadel Engine directly (no browser extension).",
    }


def status(port: int = DEFAULT_CDP_PORT) -> dict[str, Any]:
    open_ = cdp_port_open(port)
    tabs = list_tabs(port) if open_ else []
    browsers = _browser_candidates()
    return {
        "ok": True,
        "mode": "direct",
        "cdp_port": port,
        "cdp_open": open_,
        "tabs": len(tabs),
        "tab_titles": [str(t.get("title") or "")[:80] for t in tabs[:12]],
        "browser_found": bool(browsers),
        "browser_path": browsers[0] if browsers else None,
        "extension_required": False,
    }
