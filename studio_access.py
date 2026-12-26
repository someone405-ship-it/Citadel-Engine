# SPDX-License-Identifier: GPL-3.0-or-later
"""
Citadel Engine — deep Roblox Studio access layer (v1.0.0).

Provides a stable, high-level API the desktop app and agents use to talk to
Roblox Studio via the existing MCP bridge (StudioMCP / built-in Studio MCP).

This module does NOT replace bridge.py. It:
  - documents the tool surface agents should prefer
  - normalizes common Studio operations (status, scripts, playtest, hierarchy)
  - discovers StudioMCP.exe and the official Studio MCP port
  - exposes capability metadata for the Engines / Mission Control UI

When an external MCP server (e.g. digitizables/roblox-studio-adapter or
Chrrxs/robloxstudio-mcp) is registered in config.json, the bridge already
forwards those tools. This module lists the *recommended* tool set so the UI
and dual-agent playbooks can show what Studio can do.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
from pathlib import Path
from typing import Any, Optional

# Official / common loopback port used by StudioMCP and community bridges
DEFAULT_STUDIO_MCP_PORT = 13469

# High-value Studio operations the AI should prefer (names match common MCP tools)
STUDIO_TOOL_CATALOG = [
    # Session / connection
    {"id": "studio_status", "group": "session", "desc": "Is Studio running and MCP connected?"},
    {"id": "list_studios", "group": "session", "desc": "List open Studio instances"},
    {"id": "get_place_info", "group": "session", "desc": "Current place name, ID, settings"},
    # Hierarchy / DataModel
    {"id": "get_instance_tree", "group": "explore", "desc": "Browse DataModel hierarchy"},
    {"id": "search_game_tree", "group": "explore", "desc": "Search instances by name/class"},
    {"id": "inspect_instance", "group": "explore", "desc": "Properties, attributes, children"},
    {"id": "get_selection", "group": "explore", "desc": "Current Studio selection"},
    # Scripts
    {"id": "script_read", "group": "scripts", "desc": "Read script source by path"},
    {"id": "script_search", "group": "scripts", "desc": "Fuzzy find scripts by name"},
    {"id": "script_grep", "group": "scripts", "desc": "Search text across all scripts"},
    {"id": "multi_edit", "group": "scripts", "desc": "Apply multiple script edits safely"},
    {"id": "script_create", "group": "scripts", "desc": "Create a new script instance"},
    # Luau execution
    {"id": "execute_luau", "group": "runtime", "desc": "Run Luau in Edit / Server / Client"},
    {"id": "eval_server_runtime", "group": "runtime", "desc": "Eval in live server context"},
    {"id": "eval_client_runtime", "group": "runtime", "desc": "Eval in live client context"},
    # Playtest
    {"id": "start_stop_play", "group": "playtest", "desc": "Start or stop Play Solo / Run"},
    {"id": "solo_playtest", "group": "playtest", "desc": "Full solo playtest session"},
    {"id": "multiplayer_playtest", "group": "playtest", "desc": "Multi-client playtest"},
    {"id": "get_console_output", "group": "playtest", "desc": "Studio Output window text"},
    {"id": "get_play_state", "group": "playtest", "desc": "Whether play is active"},
    # Build / assets
    {"id": "create_instance", "group": "build", "desc": "Create Instance in the tree"},
    {"id": "set_properties", "group": "build", "desc": "Set one or many properties"},
    {"id": "insert_model", "group": "build", "desc": "Insert from Creator Store"},
    {"id": "generate_mesh", "group": "build", "desc": "Generate mesh from prompt (Studio AI)"},
    {"id": "generate_animation", "group": "build", "desc": "Generate R15 animation"},
    # Capture / input
    {"id": "screen_capture", "group": "capture", "desc": "Viewport screenshot"},
    {"id": "user_keyboard_input", "group": "capture", "desc": "Simulate key input in play"},
    {"id": "user_mouse_input", "group": "capture", "desc": "Simulate mouse input in play"},
]

RECOMMENDED_EXTERNAL_MCP = [
    {
        "name": "Official Roblox Studio MCP",
        "url": "https://create.roblox.com/docs/studio/mcp",
        "note": "Built into Studio — enable under Assistant → Manage MCP Servers",
    },
    {
        "name": "digitizables/roblox-studio-adapter",
        "url": "https://github.com/digitizables/roblox-studio-adapter",
        "note": "Python adapter over official Studio MCP — best native fit",
    },
    {
        "name": "Chrrxs/robloxstudio-mcp",
        "url": "https://github.com/Chrrxs/robloxstudio-mcp",
        "note": "Playtest, screenshots, multiplayer, per-peer eval",
    },
    {
        "name": "EL4CTEO/rbx-studio-mcp",
        "url": "https://github.com/EL4CTEO/rbx-studio-mcp",
        "note": "Safe script edits, batched undo, real input",
    },
]


def studio_mcp_port() -> int:
    raw = os.environ.get("CITADEL_STUDIO_MCP_PORT") or os.environ.get("LUMA_STUDIO_MCP_PORT") or os.environ.get("ZS_STUDIO_MCP_PORT")  # legacy alias pre-2.1
    if raw:
        try:
            return int(raw)
        except ValueError:
            pass
    return DEFAULT_STUDIO_MCP_PORT


def port_open(host: str = "127.0.0.1", port: Optional[int] = None, timeout: float = 0.4) -> bool:
    port = port or studio_mcp_port()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def roblox_studio_running() -> Optional[bool]:
    """True if Studio process is visible, False if not, None if unknown (non-Windows)."""
    if sys.platform != "win32":
        # best-effort on macOS
        try:
            out = subprocess.check_output(["pgrep", "-fl", "RobloxStudio"], text=True, stderr=subprocess.DEVNULL)
            return bool(out.strip())
        except Exception:
            return None
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq RobloxStudioBeta.exe"],
            text=True,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if "RobloxStudioBeta.exe" in out:
            return True
        out2 = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq RobloxStudio.exe"],
            text=True,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return "RobloxStudio.exe" in out2
    except Exception:
        return None


def find_studio_mcp_exe() -> Optional[str]:
    """Locate newest StudioMCP.exe / StudioMCP binary."""
    override = os.environ.get("CITADEL_STUDIO_MCP_PATH") or os.environ.get("LUMA_STUDIO_MCP_PATH") or os.environ.get("ZS_STUDIO_MCP_PATH")  # legacy alias pre-2.1
    if override and Path(override).is_file():
        return str(Path(override).resolve())

    candidates: list[Path] = []
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA")
        if local:
            versions = Path(local) / "Roblox" / "Versions"
            if versions.is_dir():
                for folder in versions.iterdir():
                    exe = folder / "StudioMCP.exe"
                    if exe.is_file():
                        candidates.append(exe)
        for env in ("ProgramFiles", "ProgramFiles(x86)"):
            root = os.environ.get(env)
            if not root:
                continue
            versions = Path(root) / "Roblox" / "Versions"
            if versions.is_dir():
                for folder in versions.iterdir():
                    exe = folder / "StudioMCP.exe"
                    if exe.is_file():
                        candidates.append(exe)
    elif sys.platform == "darwin":
        app = Path("/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP")
        if app.is_file():
            candidates.append(app)

    if not candidates:
        return None
    # prefer newest mtime
    candidates.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return str(candidates[0].resolve())


def capability_report() -> dict[str, Any]:
    """Snapshot for Mission Control / Engines UI."""
    running = roblox_studio_running()
    mcp_up = port_open()
    mcp_exe = find_studio_mcp_exe()
    groups: dict[str, list[dict]] = {}
    for tool in STUDIO_TOOL_CATALOG:
        groups.setdefault(tool["group"], []).append(tool)
    return {
        "ok": True,
        "product": "Citadel Engine",
        "version": APP_VERSION if "APP_VERSION" in dir() else "2.4.0",
        "studio_running": running,
        "studio_mcp_port": studio_mcp_port(),
        "studio_mcp_port_open": mcp_up,
        "studio_mcp_executable": mcp_exe,
        "connected": bool(running and mcp_up),
        "tool_count": len(STUDIO_TOOL_CATALOG),
        "tool_groups": {k: len(v) for k, v in groups.items()},
        "tools": STUDIO_TOOL_CATALOG,
        "recommended_mcp_servers": RECOMMENDED_EXTERNAL_MCP,
        "hints": _hints(running, mcp_up, mcp_exe),
    }


def _hints(running: Optional[bool], mcp_up: bool, mcp_exe: Optional[str]) -> list[str]:
    hints = []
    if running is False:
        hints.append("Open Roblox Studio on a place, then refresh.")
    if running and not mcp_up:
        hints.append(
            "Studio is open but MCP port is closed. In Studio: Assistant → … → "
            "Manage MCP Servers → Enable Studio as MCP server, then restart the bridge."
        )
    if not mcp_exe:
        hints.append(
            "StudioMCP.exe not found. Install/update Roblox Studio, or set LUMA_STUDIO_MCP_PATH."
        )
    if running and mcp_up:
        hints.append("Studio MCP path looks healthy — agents can call script/playtest/build tools.")
    return hints


def catalog_json() -> str:
    return json.dumps(capability_report(), indent=2)


def wait_for_mcp(timeout_s: float = 120.0, poll_s: float = 1.0, probe=None) -> dict[str, Any]:
    """Block until Roblox Studio + its MCP port answer, or timeout (2.2.0).

    ``probe`` is injectable for tests; by default it checks both the Studio
    process and the MCP port via capability_report's cheap fields.
    """
    import time as _time

    timeout_s = max(1.0, min(600.0, float(timeout_s or 120)))
    poll_s = max(0.1, min(5.0, float(poll_s or 1.0)))

    def _default_probe() -> bool:
        return bool(roblox_studio_running()) and port_open()

    check = probe or _default_probe
    started = _time.perf_counter()
    checks = 0
    while True:
        checks += 1
        try:
            ready = bool(check())
        except Exception:
            ready = False
        waited = _time.perf_counter() - started
        if ready:
            return {"ok": True, "ready": True, "waited_s": round(waited, 1), "checks": checks,
                    "studio_running": roblox_studio_running(), "mcp_port_open": port_open(),
                    "mcp_port": studio_mcp_port()}
        if waited >= timeout_s:
            return {"ok": False, "ready": False, "waited_s": round(waited, 1), "checks": checks,
                    "studio_running": roblox_studio_running(), "mcp_port_open": port_open(),
                    "mcp_port": studio_mcp_port(),
                    "hint": "Open Roblox Studio on a place, then Assistant -> Manage MCP Servers -> "
                            "enable 'Studio as MCP server', and wait again."}
        _time.sleep(poll_s)


def recommended_playbook() -> dict:
    """Default agent playbook for Studio work inside Citadel Engine."""
    return {
        "ok": True,
        "name": "Citadel Engine Roblox Studio Playbook",
        "steps": [
            "Confirm Studio is open on a place (studio_status / get_place_info)",
            "Explore hierarchy (search_game_tree / inspect_instance)",
            "Read target scripts (script_read / script_grep)",
            "Apply edits with multi_edit or script-safe tools",
            "Run execute_luau in Edit context to validate",
            "Playtest with start_stop_play / solo_playtest",
            "Capture console (get_console_output) and fix findings",
            "Route skills via citadel_kit.route_skills for domain guidance",
        ],
        "tools": [t["id"] for t in STUDIO_TOOL_CATALOG],
    }
