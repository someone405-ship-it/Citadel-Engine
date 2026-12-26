# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine desktop app - local MCP bridge and engineering workspace."""
import asyncio
import base64
import binascii
import json
import mimetypes
import os
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote, quote

import citadel_paths  # noqa: E402
HERE = citadel_paths.install_root()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
for _root in citadel_paths.search_roots():
    if _root not in sys.path:
        sys.path.insert(0, _root)

# pythonw.exe starts with sys.stdout / sys.stderr set to None; redirect safely
# before importing bridge so print() / sys.stdout.reconfigure never crash.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8", errors="replace")
if sys.stderr is None:
    try:
        _logs_dir = os.path.join(HERE, "logs")
        os.makedirs(_logs_dir, exist_ok=True)
        sys.stderr = open(os.path.join(_logs_dir, "app_error.log"), "a", encoding="utf-8", errors="replace")
    except Exception:
        sys.stderr = open(os.devnull, "w", encoding="utf-8", errors="replace")

def _boot_fail(message: str) -> None:
    try:
        log_dir = os.path.join(HERE, "logs")
        os.makedirs(log_dir, exist_ok=True)
        with open(os.path.join(log_dir, "app_error.log"), "a", encoding="utf-8") as handle:
            handle.write("\n" + message + "\n")
    except Exception:
        pass
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, str(message)[:1200], "Citadel Engine", 0x10)
        except Exception:
            pass

try:
    import bridge  # noqa: E402
    import macos_extras  # noqa: E402
    import skills_manager  # noqa: E402
    import skill_bundle_importer  # noqa: E402
    import skill_quality  # noqa: E402
    import citadel_kit  # noqa: E402
    import citadel_workspace  # noqa: E402
    import citadel_unified  # noqa: E402
    import engine_registry  # noqa: E402
    import studio_access  # noqa: E402
    import direct_browser  # noqa: E402
    import advanced_integrations  # noqa: E402
    import citadel_forge  # noqa: E402  (2.1.0: seeded procedural generators)
    import citadel_health  # noqa: E402  (2.1.0: deep health checks)
    import opencode_bridge  # noqa: E402  (2.2.0: OpenCode server + MCP install)
    import citadel_graph  # noqa: E402  (2.2.0: vault connections with purposes)
    import citadel_report  # noqa: E402  (2.3.0: session report markdown)
    import voice_studio  # noqa: E402  (2.4.0: built-in voice studio)
    try:
        import figma_bridge  # noqa: E402
    except Exception:
        figma_bridge = None  # type: ignore
except Exception as _boot_exc:
    _boot_fail(f"Citadel Engine could not load its modules.\n\n{_boot_exc}")
    raise

APP_NAME = "Citadel Engine"
APP_VERSION = "2.4.0"  # kept in sync with ./VERSION by launch_desktop.py

bridge.EMBEDDED_MODE = True

UI_DIR = citadel_paths.data_dir("app_ui")
from citadel_providers import CITADEL_PROVIDERS
EXT_DIR = os.path.join(HERE, "citadel-extension")  # optional legacy; direct mode does not need it
if not os.path.isdir(EXT_DIR):
    EXT_DIR = ""
ICON_PATH = os.path.join(HERE, "assets", "brand.png")

AI_PROVIDERS = [
    # Frontier
    {"id": "claude", "name": "Claude", "url": "https://claude.ai/new", "tag": "Frontier", "category": "Coding", "vision": True, "badge": "CL", "color": "#d97757", "desc": "Anthropic Claude for Luau architecture and multi-step Studio edits.", "automatable": True},
    {"id": "chatgpt", "name": "ChatGPT", "url": "https://chatgpt.com/", "tag": "Popular", "category": "Coding", "vision": True, "badge": "OA", "color": "#10a37f", "desc": "OpenAI models with CodeMirror reading and Studio persistence.", "automatable": True},
    {"id": "gemini", "name": "Google Gemini", "url": "https://gemini.google.com/app", "tag": "Vision", "category": "Vision", "vision": True, "badge": "GM", "color": "#60a5fa", "desc": "Multimodal Gemini with Studio screenshots.", "automatable": True},
    {"id": "aistudio", "name": "Google AI Studio", "url": "https://aistudio.google.com/prompts/new_chat", "tag": "Free Pro", "category": "Coding", "vision": True, "badge": "AS", "color": "#4285f4", "desc": "Gemini Pro/Flash with large context and vision.", "automatable": True},
    {"id": "grok", "name": "Grok", "url": "https://grok.com/", "tag": "Fast", "category": "Fast", "vision": True, "badge": "GK", "color": "#e5e7eb", "desc": "xAI Grok streaming with Studio execution.", "automatable": True},
    {"id": "mistral", "name": "Mistral Le Chat", "url": "https://chat.mistral.ai/", "tag": "Coding", "category": "Fast", "vision": True, "badge": "MS", "color": "#fb923c", "desc": "Fast Mistral coding agent wired to Roblox Studio.", "automatable": True},
    {"id": "perplexity", "name": "Perplexity", "url": "https://www.perplexity.ai/", "tag": "Research", "category": "Research", "vision": False, "badge": "PX", "color": "#20b8cd", "desc": "Research-oriented answers with citations.", "automatable": True},
    {"id": "copilot", "name": "Microsoft Copilot", "url": "https://copilot.microsoft.com/", "tag": "Frontier", "category": "Coding", "vision": True, "badge": "CP", "color": "#0078d4", "desc": "Microsoft Copilot browser agent.", "automatable": True},
    # Open / regional
    {"id": "kimi", "name": "Kimi", "url": "https://www.kimi.ai/", "tag": "Agentic", "category": "Coding", "vision": True, "badge": "KM", "color": "#38bdf8", "desc": "Moonshot multi-step tool execution.", "automatable": True},
    {"id": "glm", "name": "GLM (Z.ai)", "url": "https://chat.z.ai/", "tag": "Multimodal", "category": "Vision", "vision": True, "badge": "GL", "color": "#a78bfa", "desc": "Zhipu GLM code and vision.", "automatable": True},
    {"id": "qwen", "name": "Qwen", "url": "https://chat.qwen.ai/", "tag": "Coding", "category": "Coding", "vision": True, "badge": "QW", "color": "#6366f1", "desc": "Alibaba Qwen for long-context coding.", "automatable": True},
    {"id": "deepseek", "name": "DeepSeek", "url": "https://chat.deepseek.com/", "tag": "Coding", "category": "Coding", "vision": True, "badge": "DS", "color": "#4f7cff", "desc": "DeepSeek web; prefer API for heavy automation.", "automatable": True},
    {"id": "mimo", "name": "Xiaomi MiMo", "url": "https://aistudio.xiaomimimo.com/", "tag": "Studio", "category": "Coding", "vision": True, "badge": "MM", "color": "#ff6900", "desc": "Xiaomi MiMo AI Studio.", "automatable": True},
    {"id": "yi", "name": "Yi / 01.AI", "url": "https://www.01.ai/", "tag": "Manual", "category": "Coding", "vision": False, "badge": "YI", "color": "#94a3b8", "desc": "01.AI Yi models (manual browser).", "automatable": False},
    # Aggregators
    {"id": "openrouter", "name": "OpenRouter", "url": "https://openrouter.ai/chat", "tag": "Router", "category": "Aggregator", "vision": True, "badge": "OR", "color": "#a855f7", "desc": "Multi-model router in the browser.", "automatable": True},
    {"id": "arena", "name": "LMSYS Arena", "url": "https://arena.ai/text/direct", "tag": "Compare", "category": "Aggregator", "vision": False, "badge": "AR", "color": "#f472b6", "desc": "Side-by-side model arena.", "automatable": True},
    {"id": "poe", "name": "Poe", "url": "https://poe.com/", "tag": "Bots", "category": "Aggregator", "vision": True, "badge": "PO", "color": "#7c3aed", "desc": "Quora Poe multi-bot workspace.", "automatable": True},
    {"id": "you", "name": "You.com", "url": "https://you.com/", "tag": "Search", "category": "Research", "vision": False, "badge": "YU", "color": "#0ea5e9", "desc": "You.com research assistant.", "automatable": True},
    {"id": "huggingchat", "name": "HuggingChat", "url": "https://huggingface.co/chat/", "tag": "Open", "category": "Aggregator", "vision": False, "badge": "HF", "color": "#ffd21e", "desc": "Hugging Face open chat.", "automatable": True},
    # Privacy / local
    {"id": "duckai", "name": "Duck.ai", "url": "https://duck.ai/", "tag": "Privacy", "category": "Privacy", "vision": False, "badge": "DK", "color": "#de5833", "desc": "DuckDuckGo private AI chat.", "automatable": True},
    {"id": "ollama", "name": "Ollama (local)", "url": "http://127.0.0.1:11434", "tag": "Local", "category": "Local", "vision": False, "badge": "OL", "color": "#22c55e", "desc": "Local Ollama OpenAI-compatible endpoint.", "automatable": False},
    {"id": "lmstudio", "name": "LM Studio (local)", "url": "http://127.0.0.1:1234", "tag": "Local", "category": "Local", "vision": False, "badge": "LM", "color": "#16a34a", "desc": "Local LM Studio server.", "automatable": False},
    # Experimental / dev
    {"id": "deepai", "name": "DeepAI Chat", "url": "https://deepai.org/chat", "tag": "Experimental", "category": "Coding", "vision": False, "badge": "DA", "color": "#64748b", "desc": "DeepAI chat interface.", "automatable": True},
    {"id": "freebuff", "name": "Freebuff", "url": "https://freebuff.com/app", "tag": "Manual", "category": "Coding", "vision": False, "badge": "FB", "color": "#94a3b8", "desc": "Manual-only free chat surface.", "automatable": False},
    {"id": "v0", "name": "v0 (Vercel)", "url": "https://v0.dev/", "tag": "UI Gen", "category": "Design", "vision": True, "badge": "V0", "color": "#000000", "desc": "Vercel v0 UI generation.", "automatable": True},
    {"id": "cursor", "name": "Cursor", "url": "https://cursor.com/", "tag": "IDE", "category": "Dev", "vision": False, "badge": "CU", "color": "#0ea5e9", "desc": "Cursor IDE (manual / external).", "automatable": False},
    {"id": "windsurf", "name": "Windsurf", "url": "https://windsurf.com/", "tag": "IDE", "category": "Dev", "vision": False, "badge": "WS", "color": "#06b6d4", "desc": "Windsurf IDE (manual / external).", "automatable": False},
]


_bridge_loop = None
_bridge_ready = False
_http_server = None
_webview_window = None
_discord_rpc = None
_shutdown_requested = threading.Event()
_app_port = 17614

_studio_cache = {"place": None, "app": None, "proc": None, "ts": 0.0}
_studio_lock = threading.Lock()
_probe_running = False

try:
    from PyQt6.QtCore import QTimer  # type: ignore
    from PyQt6.QtGui import QAction, QIcon  # type: ignore
    from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon  # type: ignore
    HAS_PYQT6 = True
except Exception:
    HAS_PYQT6 = False


def _run_studio_probe_sync():
    global _probe_running
    try:
        st = bridge.probe_studio()
        proc = bridge._roblox_studio_app_running()
        with _studio_lock:
            _studio_cache["place"] = st.get("place")
            _studio_cache["app"] = st.get("app")
            _studio_cache["proc"] = proc
            _studio_cache["ts"] = time.time()
    except Exception:
        pass
    finally:
        _probe_running = False


def _maybe_refresh_studio_async():
    global _probe_running
    with _studio_lock:
        age = time.time() - _studio_cache["ts"]
    if age > 4.0 and not _probe_running:
        _probe_running = True
        threading.Thread(target=_run_studio_probe_sync, daemon=True).start()


def _run_on_bridge_loop(coro, timeout=10.0):
    if _bridge_loop is None or not _bridge_loop.is_running():
        coro.close()
        return None
    try:
        fut = asyncio.run_coroutine_threadsafe(coro, _bridge_loop)
    except Exception:
        coro.close()
        return None
    try:
        return fut.result(timeout=timeout)
    except Exception:
        return None


def _read_manifest_version():
    try:
        if not EXT_DIR:
            return APP_VERSION if "APP_VERSION" in globals() else "1.0.9"
        mpath = os.path.join(EXT_DIR, "manifest.json")
        if os.path.isfile(mpath):
            with open(mpath, "r", encoding="utf-8") as f:
                return str(json.load(f).get("version") or "")
    except Exception:
        pass
    try:
        return APP_VERSION
    except Exception:
        return "1.0.9"


def _build_diagnostics_payload():
    checks = []
    # 1. Local Bridge & WebSocket
    checks.append({
        "id": "bridge",
        "title": "Local WebSocket Bridge",
        "status": "ok" if _bridge_ready else "warn",
        "detail": f"Listening on ws://{bridge.HOST}:{bridge.PORT} ({len(bridge.clients)} connected browser tab(s))"
        if _bridge_ready else "Bridge thread starting up...",
    })

    # 2. Direct browser connection (no extension)
    try:
        br = direct_browser.status()
        br_ok = bool(br.get("browser_found"))
        checks.append({
            "id": "browser",
            "title": "Direct Browser Connection",
            "status": "ok" if br_ok else "warn",
            "detail": (
                f"Direct mode · CDP port {br.get('cdp_port')} {'open' if br.get('cdp_open') else 'idle'} · "
                f"{br.get('tabs', 0)} tab(s) · {br.get('browser_path') or 'browser path pending'}"
            ) if br_ok else "No Chrome/Edge/Brave found. Install one or set CITADEL_BROWSER. Extension is not required.",
        })
    except Exception as exc:
        checks.append({
            "id": "browser",
            "title": "Direct Browser Connection",
            "status": "warn",
            "detail": f"Direct browser probe failed: {exc}",
        })

    # 3. StudioMCP.exe binary
    mcp_exe = bridge._current_studio_exe()
    checks.append({
        "id": "studiomcp",
        "title": "Roblox StudioMCP Binary",
        "status": "ok" if mcp_exe else "warn",
        "detail": str(mcp_exe) if mcp_exe else "StudioMCP.exe not found in default Roblox Versions directory.",
    })

    # 4. Port 13469 owner & Studio process
    proc_up = bridge._roblox_studio_app_running()
    owner = bridge._port_owner(bridge.STUDIO_MCP_PORT)
    if owner:
        pid, name, path = owner
        low_n = (name or "").lower()
        low_p = (path or "").lower()
        if "studiomcp" in low_n or "roblox" in low_n or "roblox" in low_p:
            checks.append({
                "id": "port13469",
                "title": f"Studio MCP Port ({bridge.STUDIO_MCP_PORT})",
                "status": "ok",
                "detail": f"Owned by {name} (PID {pid}). No port conflict detected.",
            })
        else:
            checks.append({
                "id": "port13469",
                "title": f"Studio MCP Port ({bridge.STUDIO_MCP_PORT})",
                "status": "fail",
                "detail": f"Conflict: port {bridge.STUDIO_MCP_PORT} is held by '{name}' (PID {pid}). Close that app or disable other Quick Connect clients.",
            })
    else:
        checks.append({
            "id": "port13469",
            "title": f"Studio MCP Port ({bridge.STUDIO_MCP_PORT})",
            "status": "warn",
            "detail": f"Port {bridge.STUDIO_MCP_PORT} is free (waiting for Studio / StudioMCP registration).",
        })

    # 5. MCP server process health. A running process is not proof that Studio
    # is attached (the separate Studio probe below remains authoritative), but
    # startup/exit errors are valuable diagnostics that should not be hidden.
    mcp_clients = list(bridge.mgr.clients.items())
    alive_clients = [(sid, client) for sid, client in mcp_clients if client.is_alive()]
    total_mcp_tools = sum(len(client.tools_cache or []) for _, client in mcp_clients)
    launch_errors = []
    for sid, client in mcp_clients:
        if client.start_error:
            launch_errors.append(f"{sid}: {client.start_error}")
        elif not client.is_alive() and client.last_exit is not None:
            tail = " | ".join((client.stderr_tail or [])[-2:])
            launch_errors.append(f"{sid}: exited ({client.last_exit})" + (f" — {tail}" if tail else ""))
    if launch_errors:
        mcp_status = "fail"
        mcp_detail = "MCP launch issue(s): " + " ; ".join(launch_errors[:3])
    elif alive_clients and total_mcp_tools:
        mcp_status = "ok"
        mcp_detail = f"{len(alive_clients)}/{len(mcp_clients)} MCP server process(es) running; {total_mcp_tools} tool(s) discovered. Studio place attachment is checked separately."
    elif alive_clients:
        mcp_status = "warn"
        mcp_detail = f"{len(alive_clients)} MCP server process(es) running, but no tools are currently discovered. Refresh the handshake and check each server's startup log."
    elif mcp_clients:
        mcp_status = "warn"
        mcp_detail = f"No MCP server process is currently running ({len(mcp_clients)} configured). Check the server command, dependencies and stderr log."
    else:
        mcp_status = "warn"
        mcp_detail = "No MCP servers are configured, so no tools can be discovered. Add the official Roblox Studio MCP server or another trusted integration."
    checks.append({
        "id": "mcp",
        "title": "MCP Server Processes & Tool Discovery",
        "status": mcp_status,
        "detail": mcp_detail,
    })

    # 6. Live Studio & Place status
    with _studio_lock:
        place = _studio_cache["place"]
        app_ok = _studio_cache["app"]
    tools_n = len(bridge.mgr.list_tools())
    if place is True and tools_n > 0:
        st_status = "ok"
        st_detail = f"Roblox Studio place attached and ready ({tools_n} live commands)."
    elif app_ok is True:
        st_status = "warn"
        st_detail = "Roblox Studio is connected, but no place is open."
    elif proc_up is True:
        st_status = "warn"
        st_detail = "Roblox Studio is running — open Assistant Settings > MCP Servers and toggle 'Enable Studio as MCP server'."
    else:
        st_status = "warn"
        st_detail = "Roblox Studio is not running yet."
    checks.append({
        "id": "studio",
        "title": "Roblox Studio Place Link",
        "status": st_status,
        "detail": st_detail,
    })

    # 7. Skills & Providers summary
    enabled_skills = sum(1 for sk in skills_manager.list_summary() if sk.get("enabled"))
    checks.append({
        "id": "skills",
        "title": "Agent Playbooks & Providers",
        "status": "ok" if enabled_skills > 0 else "warn",
        "detail": f"{enabled_skills} active skill playbook(s) synced across {len(AI_PROVIDERS)} AI providers.",
    })

    # 8. Citadel Developer Toolkit summary
    mods_count = len(citadel_kit.list_modules())
    checks.append({
        "id": "toolkit",
        "title": "Luau 60-Gate Engine & Starter Modules",
        "status": "ok" if mods_count > 0 else "warn",
        "detail": f"{len(citadel_kit.GATES)} static gates, {mods_count} Luau modules, 12 genre style guides & {len(citadel_kit.memory_list())} memory record(s) ready.",
    })

    return {
        "ok": True,
        "ts": time.strftime("%H:%M:%S"),
        "checks": checks,
    }


def _redact_doctor_text(value, limit=1200):
    """Keep useful stderr details without leaking common API-token formats."""
    text = str(value or "")
    text = re.sub(r"(?i)(authorization\s*[:=]\s*bearer\s+)\S+", r"\1[REDACTED]", text)
    text = re.sub(r"(?i)\b(sk-[A-Za-z0-9_-]{12,})\b", "[REDACTED_API_KEY]", text)
    text = re.sub(r"(?i)((?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|secret|password)\s*[=:]\s*)[^\s,;]+", r"\1[REDACTED]", text)
    return text[:limit]


def _build_connection_doctor():
    """Return a read-only, detailed connection snapshot for actionable debugging."""
    started = time.perf_counter()
    tools = bridge.mgr.list_tools()
    snapshot_ms = round((time.perf_counter() - started) * 1000, 2)

    raw_names = {}
    server_rows = []
    for server_id, client in list(bridge.mgr.clients.items()):
        cached = list(client.tools_cache or [])
        for tool in cached:
            name = str(tool.get("name") or "").strip()
            if name:
                raw_names.setdefault(name, []).append(server_id)
        server_rows.append({
            "id": server_id,
            "alive": bool(client.is_alive()),
            "tools": len(cached),
            "startError": _redact_doctor_text(client.start_error, 800) if client.start_error else "",
            "lastExit": client.last_exit,
            "stderrTail": [_redact_doctor_text(line, 500) for line in (client.stderr_tail or [])[-5:]],
        })

    collisions = [
        {"tool": name, "servers": sorted(set(server_ids))}
        for name, server_ids in sorted(raw_names.items()) if len(set(server_ids)) > 1
    ]
    with _studio_lock:
        studio_state = {
            "app": _studio_cache.get("app"),
            "place": _studio_cache.get("place"),
            "process": _studio_cache.get("proc"),
            "cacheAgeMs": round(max(0.0, time.time() - float(_studio_cache.get("ts") or 0)) * 1000),
        }

    diagnostics = _build_diagnostics_payload()
    warnings = [check for check in diagnostics.get("checks", []) if check.get("status") in ("warn", "fail")]
    recommendations = []
    if not _bridge_ready:
        recommendations.append("The local WebSocket bridge is not ready. Restart Citadel Engine before changing Studio settings.")
    if not server_rows:
        recommendations.append("Add the official Roblox Studio MCP server from Studio Assistant Settings > MCP Servers, then run a refresh.")
    elif not any(row["alive"] for row in server_rows):
        recommendations.append("No MCP child process is alive. Check the configured command, Node/Python dependencies and each server's stderr tail.")
    if not tools:
        recommendations.append("No MCP tools are indexed. Open Roblox Studio, enable 'Studio as MCP server', open a place, and refresh the MCP handshake.")
    if studio_state.get("app") is True and studio_state.get("place") is not True:
        recommendations.append("Roblox Studio appears open but no editable place is attached. Open the intended place before issuing edit commands.")
    if collisions:
        recommendations.append("Some MCP servers expose identically named tools. Citadel Engine prefixes collisions with the server ID; choose the intended server explicitly.")
    if any(row["startError"] or row["lastExit"] is not None for row in server_rows):
        recommendations.append("At least one MCP process has a startup or exit issue. Inspect the affected server's sanitized error and stderr details below.")
    if not recommendations:
        recommendations.append("No obvious connection fault detected. Run a read-only Studio state query before attempting edits.")

    activity = bridge.get_activity().get("stats", {})
    return {
        "ok": True,
        "readOnly": True,
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "snapshotMs": snapshot_ms,
        "bridge": {"ready": bool(_bridge_ready), "host": bridge.HOST, "port": bridge.PORT, "connectedTabs": len(bridge.clients)},
        "studio": studio_state,
        "toolCount": len(tools),
        "toolNames": sorted(str(tool.get("name")) for tool in tools if tool.get("name")),
        "toolNameCollisions": collisions,
        "servers": server_rows,
        "activity": {"total": activity.get("total", 0), "errors": activity.get("errors", 0), "averageMs": activity.get("avgMs", 0)},
        "warnings": warnings,
        "recommendations": recommendations,
    }


def _build_status_payload(force_probe=False):
    if force_probe:
        _run_studio_probe_sync()
    else:
        _maybe_refresh_studio_async()

    with _studio_lock:
        st_snap = {
            "place": _studio_cache["place"],
            "app": _studio_cache["app"],
            "proc": _studio_cache["proc"],
        }

    servers = []
    for sid, client in bridge.mgr.clients.items():
        servers.append({
            "id": sid,
            "alive": client.is_alive(),
            "tools": len(client.tools_cache or []),
            "command": client.command or "",
            "args": list(client.args or []),
            "startError": client.start_error,
            "lastExit": client.last_exit,
        })

    tools = []
    for t in bridge.mgr.list_tools():
        tools.append({
            "name": t.get("name", ""),
            "server": t.get("server", "roblox"),
            "description": (t.get("description") or "").split("\n")[0].strip(),
        })

    settings_obj = skills_manager.load_settings()
    d_cid = (settings_obj.get("discordClientId") or "").strip() or macos_extras.DEFAULT_DISCORD_CLIENT_ID
    return {
        "ok": True,
        "edition": "PREMIUM" if os.environ.get("LUMA_EDITION", "").upper() == "PREMIUM" else "FREE",
        "bridge": {
            "online": _bridge_ready,
            "host": bridge.HOST,
            "port": bridge.PORT,
            "clients": len(bridge.clients),
            "version": APP_VERSION,
            "product": APP_NAME,
            "extensionVersion": _read_manifest_version(),
            "uptime": max(0, int(time.time() - bridge.START_TIME)),
        },
        "studio": st_snap,
        "discord": {
            "enabled": settings_obj.get("discordRpc", True) is not False,
            "configured": bool(d_cid and d_cid.isdigit()),
            "connected": bool(_discord_rpc and _discord_rpc.connected),
        },
        "servers": servers,
        "tools": tools,
        "skills": skills_manager.list_summary(),
        "presets": skills_manager.list_presets(),
        "starterPrompts": skills_manager.BUILTIN_STARTER_PROMPTS,
        "activityStats": bridge.get_activity().get("stats", {}),
        "toolkit": {
            "gates": len(citadel_kit.GATES),
            "modules": len(citadel_kit.list_modules()),
            "genres": 12,
            "recovery": 12,
            "memoryCount": len(citadel_kit.memory_list()),
        },
        "providers": AI_PROVIDERS,
        "settings": settings_obj,
        "paths": {
            "root": HERE,
            "extension": EXT_DIR,
            "skills": skills_manager.SKILLS_DIR,
            "modules": os.path.join(HERE, "luau_modules"),
            "logs": bridge.LOGS_DIR,
        },
        "trayAvailable": HAS_PYQT6,
    }


def open_app_window(url):
    """Ask an already-running native webview to show its own window.

    This deliberately does not spawn Chrome/Edge. A second launcher instance
    must focus the existing desktop window instead of creating a browser app.
    """
    try:
        request = urllib.request.Request(
            url.rstrip("/") + "/api/window/open", data=b"{}",
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(request, timeout=2.0) as response:
            payload = json.loads(response.read().decode("utf-8", errors="replace"))
            return bool(payload.get("ok"))
    except Exception:
        return False


def run_embedded_app_window(url):
    """Run the UI in a native WebView2/WKWebView window, never a browser tab."""
    global _webview_window
    try:
        import webview
    except Exception as exc:
        message = (
            "The embedded desktop window is not installed. Run CITADEL-ENGINE.cmd "
            "again so the launcher can install pywebview, then verify Microsoft Edge WebView2 Runtime."
        )
        log_path = os.path.join(HERE, "logs", "app_error.log")
        try:
            os.makedirs(os.path.dirname(log_path), exist_ok=True)
            with open(log_path, "a", encoding="utf-8") as log_file:
                log_file.write(f"\n[desktop-window] pywebview import failed: {exc}\n")
        except Exception:
            pass
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, APP_NAME, 0x10)
            except Exception:
                pass
        raise RuntimeError(message) from exc

    _webview_window = webview.create_window(
        APP_NAME,
        url,
        width=1440,
        height=920,
        min_size=(960, 640),
        background_color="#0b0f19",
        text_select=True,
    )
    try:
        _webview_window.events.closed += lambda: request_shutdown()
    except Exception:
        pass
    # Windows explicitly uses the Chromium WebView2 engine. It is embedded in
    # this app window and does not launch a separate Edge/Chrome process window.
    engine = "edgechromium" if sys.platform == "win32" else None
    try:
        webview.start(gui=engine, debug=False)
    except Exception as exc:
        message = (
            "Citadel Engine could not initialize its embedded WebView2 window. "
            "Install or repair Microsoft Edge WebView2 Runtime, then run the launcher again. "
            "The app will not open a separate Chrome/Edge window as a fallback."
        )
        try:
            log_dir = os.path.join(HERE, "logs")
            os.makedirs(log_dir, exist_ok=True)
            with open(os.path.join(log_dir, "app_error.log"), "a", encoding="utf-8") as log_file:
                log_file.write(f"\n[desktop-window] WebView startup failed: {exc}\n")
        except Exception:
            pass
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, APP_NAME, 0x10)
            except Exception:
                pass
        raise RuntimeError(message) from exc
    finally:
        _webview_window = None


def _open_folder(which):
    mapping = {
        "skills": skills_manager.SKILLS_DIR,
        "modules": os.path.join(HERE, "luau_modules"),
        "logs": bridge.LOGS_DIR,
        "extension": EXT_DIR,
        "audiolab": os.path.join(HERE, "audiolab"),
        "root": HERE,
    }
    target = mapping.get(which)
    if not target:
        return False, f"unknown folder '{which}'"
    os.makedirs(target, exist_ok=True)
    try:
        if sys.platform == "win32":
            os.startfile(target)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", target])
        else:
            subprocess.Popen(["xdg-open", target])
        return True, None
    except Exception as e:
        return False, str(e)


def request_shutdown():
    _shutdown_requested.set()
    try:
        citadel_unified.stop_castle_service()
    except Exception:
        pass
    if _discord_rpc is not None:
        try:
            _discord_rpc.stop()
        except Exception:
            pass
    for c in list(bridge.mgr.clients.values()):
        try:
            c.stop()
        except Exception:
            pass
    if _http_server is not None:
        threading.Thread(target=_http_server.shutdown, daemon=True).start()


class _GitHubRawRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allow GitHub raw redirects only; block arbitrary redirect targets."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname != "raw.githubusercontent.com":
            raise urllib.error.HTTPError(newurl, code, "Blocked non-GitHub raw redirect", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _GitHubCodeloadRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Allow archive redirects only to GitHub's HTTPS codeload host."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname != "codeload.github.com":
            raise urllib.error.HTTPError(newurl, code, "Blocked non-GitHub archive redirect", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _normalize_github_repo_url(repo_url):
    """Normalize a public GitHub repository URL to owner, repo and one branch name."""
    value = str(repo_url or "").strip()
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.hostname != "github.com" or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Use a public HTTPS GitHub repository URL, without credentials or query strings.")
    parts = [unquote(part) for part in parsed.path.split("/") if part]
    if len(parts) == 2:
        owner, repo = parts
        branch = "main"
    elif len(parts) == 4 and parts[2] == "tree":
        owner, repo, _, branch = parts
    else:
        raise ValueError("Use https://github.com/owner/repository or https://github.com/owner/repository/tree/branch.")
    if repo.lower().endswith(".git"):
        repo = repo[:-4]
    import re
    token = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,99}$")
    if not token.fullmatch(owner) or not token.fullmatch(repo) or not token.fullmatch(branch) or ".." in (owner, repo, branch):
        raise ValueError("The GitHub owner, repository or branch contains unsupported characters.")
    return owner, repo, branch


def _fetch_github_repo_archive(repo_url):
    """Fetch a bounded public GitHub repository archive for the safe ZIP importer."""
    owner, repo, branch = _normalize_github_repo_url(repo_url)
    archive_url = (
        f"https://codeload.github.com/{quote(owner, safe='')}/{quote(repo, safe='')}/"
        f"zip/refs/heads/{quote(branch, safe='')}"
    )
    request = urllib.request.Request(
        archive_url,
        headers={"User-Agent": "CitadelEngine-Skill-Importer/1.0", "Accept": "application/zip"},
    )
    opener = urllib.request.build_opener(_GitHubCodeloadRedirectHandler())
    try:
        with opener.open(request, timeout=25) as response:
            final = urlparse(response.geturl())
            if final.scheme != "https" or final.hostname != "codeload.github.com":
                raise ValueError("GitHub redirected the repository archive to an unsupported host.")
            length = response.headers.get("Content-Length")
            if length and int(length) > skill_bundle_importer.MAX_ARCHIVE_BYTES:
                raise ValueError("GitHub repository archive exceeds the 5 MiB import limit.")
            raw = response.read(skill_bundle_importer.MAX_ARCHIVE_BYTES + 1)
    except urllib.error.HTTPError as exc:
        if exc.code == 404 and branch == "main":
            # Older repositories commonly still use master; try exactly that one
            # fixed fallback rather than following arbitrary refs supplied remotely.
            fallback = f"https://codeload.github.com/{quote(owner, safe='')}/{quote(repo, safe='')}/zip/refs/heads/master"
            fallback_request = urllib.request.Request(
                fallback,
                headers={"User-Agent": "CitadelEngine-Skill-Importer/1.0", "Accept": "application/zip"},
            )
            try:
                with opener.open(fallback_request, timeout=25) as response:
                    final = urlparse(response.geturl())
                    if final.scheme != "https" or final.hostname != "codeload.github.com":
                        raise ValueError("GitHub redirected the repository archive to an unsupported host.")
                    raw = response.read(skill_bundle_importer.MAX_ARCHIVE_BYTES + 1)
                    branch = "master"
            except Exception as fallback_exc:
                raise ValueError("Could not download that public GitHub repository (checked main and master).") from fallback_exc
        else:
            raise ValueError(f"GitHub repository download failed (HTTP {exc.code}).") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ValueError(f"Could not reach GitHub: {exc}") from exc
    if len(raw) > skill_bundle_importer.MAX_ARCHIVE_BYTES:
        raise ValueError("GitHub repository archive exceeds the 5 MiB import limit.")
    return raw, f"https://github.com/{owner}/{repo}/tree/{branch}"


def _normalize_github_raw_url(raw_url):
    value = str(raw_url or "").strip()
    parsed = urlparse(value)
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Use a plain HTTPS GitHub file URL without credentials, query strings, or fragments.")
    host = (parsed.hostname or "").lower()
    parts = [unquote(part) for part in parsed.path.split("/") if part]
    if host == "github.com":
        if len(parts) < 5 or parts[2] != "blob":
            raise ValueError("Use a GitHub file link in the form github.com/owner/repo/blob/branch/path/to/SKILL.md.")
        owner, repo, _, ref = parts[:4]
        file_parts = parts[4:]
        host = "raw.githubusercontent.com"
        path = "/" + "/".join([owner, repo, ref, *file_parts])
    elif host == "raw.githubusercontent.com":
        if len(parts) < 4:
            raise ValueError("The raw GitHub URL must include owner, repository, ref, and file path.")
        path = "/" + "/".join(parts)
    else:
        raise ValueError("Only github.com/blob/... and raw.githubusercontent.com file URLs are supported.")
    if any(part in ("", ".", "..") for part in path.split("/")[1:]):
        raise ValueError("The GitHub file path contains an invalid segment.")
    if not path.lower().endswith((".md", ".markdown", ".txt")):
        raise ValueError("Only Markdown or text skill files can be imported from GitHub.")
    return "https://raw.githubusercontent.com" + path, parts


def _fetch_github_skill_markdown(raw_url):
    normalized, parts = _normalize_github_raw_url(raw_url)
    request = urllib.request.Request(
        normalized,
        headers={"User-Agent": "CitadelEngine-Skill-Importer/1.0", "Accept": "text/plain"},
    )
    opener = urllib.request.build_opener(_GitHubRawRedirectHandler())
    with opener.open(request, timeout=20) as response:
        final = urlparse(response.geturl())
        if final.scheme != "https" or final.hostname != "raw.githubusercontent.com":
            raise ValueError("GitHub redirected the skill URL to an unsupported host.")
        raw = response.read(1_048_577)
    if len(raw) > 1_048_576:
        raise ValueError("Skill file exceeds the 1 MiB import limit.")
    content = raw.decode("utf-8-sig", errors="strict").replace("\r\n", "\n").replace("\r", "\n")
    if "\x00" in content or not content.strip():
        raise ValueError("The GitHub file is empty or is not valid text.")
    # GitHub SKILL.md files commonly carry frontmatter; retain the body and
    # translate supported metadata into Citadel Engine's own frontmatter.
    meta = {}
    body = content
    if content.startswith("---\n"):
        end = content.find("\n---\n", 4)
        if end >= 0:
            body = content[end + 5:].lstrip("\n")
            for line in content[4:end].splitlines():
                if ":" not in line:
                    continue
                key, value = line.split(":", 1)
                key = key.strip().lower()
                value = value.strip()
                if value in (">", "|", ">-", "|-"):
                    value = ""
                value = value.strip('"').strip("'")
                if key:
                    meta[key] = value
    if len(body.strip()) < 40:
        raise ValueError("The file does not look like a useful skill playbook.")
    owner = parts[0]
    repo = parts[1]
    path_hint = parts[-2] if parts[-1].lower() in ("skill.md", "readme.md") and len(parts) > 4 else os.path.splitext(parts[-1])[0]
    suggested_id = skills_manager._slugify(f"github-{owner}-{repo}-{path_hint}")
    heading = next((line.lstrip("# ").strip() for line in body.splitlines() if line.startswith("# ") and line.lstrip("# ").strip()), "")
    name = meta.get("name") or heading or path_hint.replace("-", " ").title()
    category = meta.get("category") or "Roblox Development"
    tagline = meta.get("tagline") or meta.get("description") or f"Imported from {owner}/{repo}."
    description = meta.get("description") or tagline
    keywords = meta.get("keywords") or f"GitHub import, Roblox, Studio, {owner}, {repo}"
    return {
        "id": suggested_id,
        "name": name[:120],
        "category": category[:80],
        "tagline": tagline[:240],
        "description": description[:1000],
        "keywords": keywords[:1000],
        "mode": "always",
        "enabled": True,
        "content": body.strip(),
        "source_url": normalized,
    }


class AppHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        return  # Keep logs clean

    def _send_bytes(self, code, data, content_type):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.end_headers()
        self.wfile.write(data)

    def _is_local_request(self):
        """Reject DNS-rebinding and cross-origin browser requests to localhost.

        Citadel Engine is intentionally a loopback-only desktop service. Without Host
        and Origin validation, a hostile website could submit simple POSTs to
        localhost endpoints (task writes, file opens, MCP restarts, etc.).
        Native local clients without an Origin header remain supported.
        """
        try:
            host_header = self.headers.get("Host", "")
            host = urlparse("//" + host_header)
            server_port = getattr(getattr(self, "server", None), "server_port", _app_port)
            expected_port = int(server_port or _app_port)
            if host.hostname not in ("127.0.0.1", "localhost") or host.port != expected_port:
                return False
            origin = self.headers.get("Origin")
            if origin:
                parsed_origin = urlparse(origin)
                if (parsed_origin.scheme != "http" or
                    parsed_origin.hostname not in ("127.0.0.1", "localhost") or
                    parsed_origin.port != expected_port or
                    parsed_origin.username or parsed_origin.password or
                    parsed_origin.path not in ("", "/") or parsed_origin.query or parsed_origin.fragment):
                    return False
            fetch_site = (self.headers.get("Sec-Fetch-Site") or "").lower()
            if fetch_site and fetch_site not in ("same-origin", "same-site", "none"):
                return False
            return True
        except (TypeError, ValueError):
            return False

    def _require_local_request(self):
        if self._is_local_request():
            return True
        self._send_json(403, {"ok": False, "error": "Citadel Engine accepts requests only from its local desktop origin."})
        self.close_connection = True
        return False

    def _send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send_bytes(code, body, "application/json; charset=utf-8")

    def _read_json(self):
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if length < 0 or length > 8 * 1024 * 1024:
            # Do not leave an oversized request body unread on a keep-alive
            # connection; the next request line would otherwise be parsed from
            # attacker-controlled body bytes.
            self.close_connection = True
            return {}
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8", errors="replace"))
            return data if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _serve_file(self, path):
        if not os.path.isfile(path):
            self._send_json(404, {"ok": False, "error": "not found"})
            return
        ctype, _ = mimetypes.guess_type(path)
        if path.endswith(".js"):
            ctype = "application/javascript; charset=utf-8"
        elif path.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        elif path.endswith(".html"):
            ctype = "text/html; charset=utf-8"
        elif not ctype:
            ctype = "application/octet-stream"
        with open(path, "rb") as f:
            self._send_bytes(200, f.read(), ctype)

    def do_GET(self):
        if not self._require_local_request():
            return
        parsed = urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            return self._serve_file(os.path.join(UI_DIR, "index.html"))
        if path == "/styles.css":
            return self._serve_file(os.path.join(UI_DIR, "styles.css"))
        ui_assets = {"/workspace.js": "workspace.js", "/workspace.css": "workspace.css",
                     "/brand.png": "brand.png", "/ui-font.woff2": "ui-font.woff2",
                     "/nexus-design-system.css": "nexus-design-system.css",
                     "/citadel-engine-theme.css": "citadel-engine-theme.css",
                     "/connection-theme.css": "connection-theme.css",
                     "/citadel-engine-icon.png": "citadel-engine-icon.png",
                     "/citadel-branding.js": "citadel-branding.js"}
        if path in ui_assets:
            return self._serve_file(os.path.join(UI_DIR, ui_assets[path]))
        if path == "/app.js":
            return self._serve_file(os.path.join(UI_DIR, "app.js"))
        feature_assets = {
            "/game-templates.js": "game-templates.js", "/game-templates.css": "game-templates.css",
            "/memory-vault.js": "memory-vault.js", "/memory-vault.css": "memory-vault.css",
            "/knowledge-vault.js": "knowledge-vault.js", "/knowledge-vault.css": "knowledge-vault.css",
            "/prompt-search.js": "prompt-search.js", "/prompt-search.css": "prompt-search.css",
            "/citadel.js": "citadel.js", "/citadel.css": "citadel.css",
            "/dashboard.js": "dashboard.js", "/dashboard.css": "dashboard.css",
            "/unified-modules.js": "unified-modules.js", "/unified-modules.css": "unified-modules.css",
        }
        if path in feature_assets:
            return self._serve_file(os.path.join(UI_DIR, feature_assets[path]))
        if path == "/vfx.js":
            return self._serve_file(os.path.join(UI_DIR, "vfx.js"))
        if path == "/skill-health.js":
            return self._serve_file(os.path.join(UI_DIR, "skill-health.js"))
        if path == "/connection-doctor.js":
            return self._serve_file(os.path.join(UI_DIR, "connection-doctor.js"))
        if path == "/skill-health.css":
            return self._serve_file(os.path.join(UI_DIR, "skill-health.css"))
        if path == "/icon.png":
            return self._serve_file(ICON_PATH)

        if path == "/api/status":
            return self._send_json(200, _build_status_payload(force_probe=False))

        
        if path == "/api/integrations":
            try:
                tier = None
                q = urlparse(self.path).query
                if q:
                    from urllib.parse import parse_qs
                    qs = parse_qs(q)
                    tier = (qs.get("tier") or [None])[0]
                return self._send_json(200, {"ok": True, "stack": advanced_integrations.recommended_stack(), "items": advanced_integrations.list_integrations(tier)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})
        if path == "/api/integrations/mcp-export":
            try:
                return self._send_json(200, advanced_integrations.export_mcp_json())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})
        if path == "/api/figma" or path == "/api/figma/status":
            try:
                if figma_bridge is None:
                    return self._send_json(503, {"ok": False, "error": "figma_bridge unavailable"})
                return self._send_json(200, figma_bridge.status())
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})
        if path == "/api/figma/playbook":
            try:
                if figma_bridge is None:
                    return self._send_json(503, {"ok": False, "error": "figma_bridge unavailable"})
                return self._send_json(200, figma_bridge.recommended_flow())
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})
        if path == "/api/browser/status":
            try:
                return self._send_json(200, direct_browser.status())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})
        if path == "/api/studio/capabilities" or path == "/api/studio/status":
            try:
                return self._send_json(200, studio_access.capability_report())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})
        if path == "/api/studio/playbook":
            try:
                return self._send_json(200, studio_access.recommended_playbook())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/engines":
            return self._send_json(200, {"ok": True, "engines": engine_registry.discover_engines()})

        if path == "/api/templates":
            catalog_path = os.path.join(HERE, "game-templates", "catalog.json")
            try:
                with open(catalog_path, "r", encoding="utf-8") as catalog_file:
                    entries = json.load(catalog_file)
            except Exception:
                entries = []
            for item in entries:
                item["available"] = os.path.isfile(os.path.join(HERE, "game-templates", item["file"]))
            return self._send_json(200, {"ok": True, "templates": entries})

        if path == "/api/logs":
            with bridge.LOG_LOCK:
                logs_copy = list(bridge.LOG_BUFFER)
            return self._send_json(200, {"ok": True, "logs": logs_copy})

        if path == "/api/skills":
            return self._send_json(200, {"ok": True, "skills": skills_manager.list_skills(include_content=False)})

        if path == "/api/skills/health":
            try:
                return self._send_json(200, skill_quality.audit_skill_library(max_issues=300))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"Skill health scan failed: {exc}"})

        if path == "/api/doctor":
            try:
                return self._send_json(200, _build_connection_doctor())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"Connection doctor failed: {exc}"})

        if path == "/api/settings":
            return self._send_json(200, {"ok": True, "settings": skills_manager.load_settings()})

        if path == "/api/chat/knowledge":
            try:
                return self._send_json(200, macos_extras.handle_chat_knowledge(HERE, {"action": "get"}))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"Knowledge vault failed: {exc}"})

        if path == "/api/activity":
            return self._send_json(200, {"ok": True, **bridge.get_activity()})

        if path == "/api/citadel/state":
            return self._send_json(200, {"ok": True, "state": citadel_workspace.get_state(), "providers": CITADEL_PROVIDERS, "sculta": citadel_workspace.sculta_status(), "backups": citadel_workspace.list_backups()})

        if path == "/api/unified/status":
            return self._send_json(200, {"ok": True, "castle": citadel_unified.castle_status(), "sculta": citadel_workspace.sculta_status(), "opensidian": {**citadel_workspace.opensidian_status(), "files": len(citadel_workspace.vault_list())}, "obsidian": {"vault_path": str(citadel_workspace.vault_dir()), "files": len(citadel_workspace.vault_list())}})

        if path == "/api/unified/opensidian/status":
            return self._send_json(200, {"ok": True, **citadel_workspace.opensidian_status()})

        if path == "/api/unified/castle/status":
            return self._send_json(200, {"ok": True, **citadel_unified.castle_status()})

        if path == "/api/unified/sculta/projects":
            return self._send_json(200, {"ok": True, **citadel_unified.sculta_projects()})

        if path == "/api/unified/sculta/read":
            qs = urlparse(self.path).query
            project = next((unquote(x[8:]) for x in qs.split("&") if x.startswith("project=")), "")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,59}", project):
                return self._send_json(400, {"ok": False, "error": "Invalid project name."})
            root = (citadel_workspace.workspace_dir() / "Sculta-Projects").resolve()
            project_dir = root / project
            target = project_dir / "main.sculta"
            try:
                resolved = target.resolve()
                if root not in resolved.parents or project_dir.is_symlink() or target.is_symlink() or not resolved.is_file() or resolved.stat().st_size > 250_000:
                    return self._send_json(404, {"ok": False, "error": "Sculta script not found inside the approved project workspace."})
                return self._send_json(200, {"ok": True, "project": project, "script": resolved.read_text(encoding="utf-8")})
            except OSError as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/unified/sculta/artifact":
            qs = urlparse(self.path).query
            rel = next((unquote(x[5:]) for x in qs.split("&") if x.startswith("path=")), "")
            try:
                artifact = citadel_unified.sculta_artifact(rel)
                mime, _ = mimetypes.guess_type(str(artifact))
                return self._send_bytes(200, artifact.read_bytes(), mime or "application/octet-stream")
            except Exception as exc:
                return self._send_json(404, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/list":
            return self._send_json(200, {"ok": True, "notes": citadel_workspace.vault_list(), "vault_path": str(citadel_workspace.vault_dir())})

        if path == "/api/citadel/vault/graph":
            try:
                return self._send_json(200, citadel_workspace.vault_graph())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/index":
            try:
                return self._send_json(200, citadel_workspace.vault_inventory(refresh=True))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/search":
            query = urlparse(self.path).query
            params = dict(part.split("=", 1) for part in query.split("&") if "=" in part)
            search_query = unquote(params.get("q", ""))
            try:
                return self._send_json(200, citadel_workspace.vault_search(search_query, 16))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/read":
            query = urlparse(self.path).query
            rel = ""
            for part in query.split("&"):
                if part.startswith("path="):
                    rel = unquote(part[5:])
                    break
            try:
                return self._send_json(200, {"ok": True, **citadel_workspace.vault_read(rel)})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/capabilities":
            try:
                with open(os.path.join(HERE, "capabilities", "game-dev-capabilities-120.json"), "r", encoding="utf-8") as f:
                    data = json.load(f)
                return self._send_json(200, {"ok": True, "capabilities": data})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/backups":
            return self._send_json(200, {"ok": True, "backups": citadel_workspace.list_backups()})

        if path == "/api/citadel/background":
            image_path = citadel_workspace.background_path()
            if not image_path:
                return self._send_json(404, {"ok": False, "error": "No custom background image is installed."})
            mime, _ = mimetypes.guess_type(str(image_path))
            try:
                return self._send_bytes(200, image_path.read_bytes(), mime or "application/octet-stream")
            except OSError as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/diagnostics":
            return self._send_json(200, _build_diagnostics_payload())

        if path == "/api/health/deep":
            try:
                from urllib.parse import parse_qs as _pq
                _qs = _pq(urlparse(self.path).query)
                _net = (_qs.get("network") or ["0"])[0].lower() in ("1", "true", "yes")
                from pathlib import Path as _P
                return self._send_json(200, citadel_health.deep_health(_P(HERE), APP_VERSION, include_network=_net))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"deep health failed: {exc}"})

        if path == "/api/forge/catalog":
            return self._send_json(200, citadel_forge.catalog())

        if path == "/api/voice/engines":
            try:
                return self._send_json(200, voice_studio.discover_engines())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/voice/parts":
            try:
                return self._send_json(200, voice_studio.list_parts())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/voice/log":
            try:
                from urllib.parse import parse_qs as _pq4
                _qs4 = _pq4(urlparse(self.path).query)
                return self._send_json(200, voice_studio.recent_logs(int((_qs4.get("limit") or ["40"])[0])))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc), "logs": []})

        if path == "/api/voice/file":
            try:
                from urllib.parse import parse_qs as _pq5
                _qs5 = _pq5(urlparse(self.path).query)
                _f = voice_studio.part_file((_qs5.get("name") or [""])[0])
                return self._send_bytes(200, _f.read_bytes(), mimetypes.guess_type(str(_f))[0] or "audio/wav")
            except Exception as exc:
                return self._send_json(404, {"ok": False, "error": str(exc)})

        if path == "/api/forge/daily":
            try:
                from urllib.parse import parse_qs as _pq3
                _qs3 = _pq3(urlparse(self.path).query)
                _day = (_qs3.get("date") or [None])[0]
                return self._send_json(200, citadel_forge.daily_challenge(_day))
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/report/session":
            try:
                _cap2 = studio_access.capability_report()
                _graph = citadel_graph.build_connections(
                    citadel_workspace.vault_dir(), citadel_kit.list_modules(), max_notes=60)
                return self._send_json(200, citadel_report.build_report({
                    "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "version": APP_VERSION,
                    "studio": {"connected": _cap2.get("connected"), "tool_count": _cap2.get("tool_count")},
                    "opencode": {"healthy": opencode_bridge.health().get("healthy"),
                                 "server_url": opencode_bridge.server_url()},
                    "activity": bridge.get_activity().get("items") or [],
                    "activityStats": bridge.get_activity().get("stats", {}),
                    "sculta": citadel_unified.sculta_projects(),
                    "graphStats": _graph.get("stats", {}),
                    "state": citadel_workspace.get_state(),
                }))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/status":
            try:
                return self._send_json(200, opencode_bridge.status())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/providers":
            return self._send_json(200, opencode_bridge.list_providers())

        if path == "/api/opencode/sessions":
            try:
                st = opencode_bridge.status()
                return self._send_json(200, {"ok": True, "sessions": st.get("sessions", []),
                                              "server_healthy": st.get("server_healthy")})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/mcp-config":
            return self._send_json(200, {"ok": True, "config": opencode_bridge.mcp_snippet(HERE),
                                         "config_path": str(opencode_bridge.opencode_config_path())})

        if path == "/api/vault/connections":
            try:
                from urllib.parse import parse_qs as _pq2
                _qs2 = _pq2(urlparse(self.path).query)
                _limit = int((_qs2.get("limit") or ["300"])[0])
                graph = citadel_graph.build_connections(
                    citadel_workspace.vault_dir(), citadel_kit.list_modules(), max_notes=_limit)
                return self._send_json(200, graph)
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/preview/ai-state":
            try:
                _act = bridge.get_activity()
                _cap = studio_access.capability_report()
                return self._send_json(200, {
                    "ok": True, "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S"),
                    "activity": (_act.get("items") or [])[-12:],
                    "activityStats": _act.get("stats", {}),
                    "sculta": citadel_unified.sculta_projects(),
                    "studio": {"connected": _cap.get("connected"), "studio_running": _cap.get("studio_running"),
                               "mcp_port_open": _cap.get("studio_mcp_port_open"), "tool_count": _cap.get("tool_count")},
                    "opencode": {"healthy": opencode_bridge.health().get("healthy"),
                                 "server_url": opencode_bridge.server_url()},
                    "state": {"currentTask": (citadel_workspace.get_state() or {}).get("currentTask")},
                })
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/update/check":
            return self._send_json(200, citadel_health.check_for_update(APP_VERSION))

        if path == "/api/toolkit/summary":
            sg = citadel_kit.get_style_guide()
            bug = citadel_kit.diagnose_bug("")
            return self._send_json(200, {
                "ok": True,
                "gates": citadel_kit.list_gates(),
                "demoLuau": citadel_kit.DEMO_BUGGY_LUAU,
                "modules": citadel_kit.list_modules(include_code=True),
                "styles": sg.get("vocabulary") or {},
                "genres": sg.get("genres") or [],
                "antiSlop": sg.get("antiSlop") or "",
                "recovery": bug.get("recovery") or [],
                "apiNotes": bug.get("apiNotes") or [],
                "memory": citadel_kit.memory_list(include_superseded=False),
            })

        if path == "/api/toolkit/modules":
            qs = urlparse(self.path).query
            mid = ""
            for part in qs.split("&"):
                if part.startswith("id="):
                    mid = part[3:]
                    break
            if mid:
                m = citadel_kit.get_module(mid)
                if not m:
                    return self._send_json(404, {"ok": False, "error": f"module '{mid}' not found"})
                return self._send_json(200, {"ok": True, "module": m})
            return self._send_json(200, {"ok": True, "modules": citadel_kit.list_modules(include_code=True)})

        if path == "/api/toolkit/memory":
            return self._send_json(200, {"ok": True, "records": citadel_kit.memory_list(include_superseded=False)})

        return self._send_json(404, {"ok": False, "error": f"unknown route: {path}"})

    def do_HEAD(self):
        """Header-only probe (used by the cinematic-intro check in crt-startup.js).

        Answers for files under app_ui only, with the same traversal guard
        as ui_static; everything else is 404. No body is ever written.
        """
        if not self._is_local_request():
            self.send_response(403)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        parsed = urlparse(self.path)
        rel = parsed.path.lstrip("/").replace("\\", "/")
        parts = [p for p in rel.split("/") if p]
        if not parts or any(p == ".." for p in parts):
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        ui_root = os.path.abspath(UI_DIR)
        candidate = os.path.abspath(os.path.join(ui_root, *parts))
        try:
            inside = os.path.commonpath([ui_root, candidate]) == ui_root
        except ValueError:
            inside = False
        if not inside or not os.path.isfile(candidate):
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers(); return
        ctype, _ = mimetypes.guess_type(candidate)
        if candidate.endswith(".js"):
            ctype = "application/javascript; charset=utf-8"
        elif candidate.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        elif not ctype:
            ctype = "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(os.path.getsize(candidate)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def do_POST(self):
        if not self._require_local_request():
            return
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._read_json()

        if path == "/api/engines/launch":
            engine_id = str(body.get("engine") or "").strip().lower()
            try:
                result = engine_registry.launch_engine(engine_id)
                return self._send_json(200, result)
            except FileNotFoundError as exc:
                return self._send_json(404, {"ok": False, "error": str(exc)})
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"Could not launch editor: {exc}"})


        if path == "/api/voice/generate":
            try:
                _actor = str(body.get("actor") or "user")
                if _actor == "user":
                    _actor = "voice-studio"  # panel; generate() labels it "You"
                return self._send_json(200, voice_studio.generate({**body, "actor": _actor}))
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(502, {"ok": False, "error": str(exc)})

        if path == "/api/voice/design":
            try:
                return self._send_json(200, voice_studio.design_voice(str(body.get("description") or "")))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/voice/record":
            try:
                return self._send_json(200, voice_studio.save_upload(body, "record"))
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/voice/import":
            try:
                return self._send_json(200, voice_studio.save_upload(body, "import"))
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path in ("/api/voice/rename", "/api/voice/delete", "/api/voice/tag"):
            try:
                _fn = {"/api/voice/rename": voice_studio.rename_part,
                       "/api/voice/delete": voice_studio.delete_part,
                       "/api/voice/tag": voice_studio.tag_part}[path]
                return self._send_json(200, _fn(body))
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/start":
            try:
                return self._send_json(200, opencode_bridge.start_server())
            except FileNotFoundError as exc:
                return self._send_json(404, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/stop":
            try:
                return self._send_json(200, opencode_bridge.stop_server())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/session":
            try:
                return self._send_json(200, opencode_bridge.create_session(str(body.get("title") or "")))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/message":
            try:
                _model = body.get("model") if isinstance(body.get("model"), dict) else None
                _imgs = body.get("images") if isinstance(body.get("images"), list) else []
                result = opencode_bridge.send_message(
                    str(body.get("sessionId") or ""), str(body.get("text") or ""),
                    images=_imgs, model=_model,
                    agent=str(body.get("agent") or "") or None,
                    timeout=float(body.get("timeout") or 300))
                return self._send_json(200, result)
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(502, {"ok": False, "error": str(exc)})

        if path == "/api/opencode/install-mcp":
            try:
                return self._send_json(200, opencode_bridge.install_mcp(HERE))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/studio/wait":
            try:
                result = studio_access.wait_for_mcp(timeout_s=float(body.get("timeout") or 120))
                return self._send_json(200 if result.get("ok") else 202, result)
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/forge/generate":
            try:
                result = citadel_forge.generate(
                    str(body.get("kind") or ""), body.get("seed", 1),
                    body.get("params") if isinstance(body.get("params"), dict) else {})
                return self._send_json(200, result)
            except ValueError as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/browser/launch":
            try:
                agents = body.get("agents") if isinstance(body.get("agents"), list) else None
                if not isinstance(agents, list) or not agents:
                    pid = str(body.get("provider") or "claude")
                    prov = CITADEL_PROVIDERS.get(pid) or {"name": pid, "url": body.get("url") or "https://claude.ai/new"}
                    agents = [{"role": "architect", "provider": pid, "provider_name": prov.get("name", pid), "url": prov.get("url"), "task_title": "Ad-hoc", "task_description": "", "task_acceptance": ""}]
                return self._send_json(200, direct_browser.launch_agents(agents))
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/window/open":
            window = _webview_window
            if window is None:
                return self._send_json(503, {"ok": False, "error": "The native desktop window is not active."})
            try:
                window.show()
                try:
                    window.restore()
                except Exception:
                    pass
                return self._send_json(200, {"ok": True})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/preview/studio":
            kind = str(body.get("kind") or "viewport").lower()
            if kind not in ("viewport", "screenshot"):
                return self._send_json(400, {"ok": False, "error": "Preview kind must be viewport or screenshot."})
            candidates = ("capture_viewport", "capture_screenshot") if kind == "viewport" else ("capture_screenshot", "capture_viewport")
            tools = bridge.mgr.list_tools()
            available = {str(item.get("name") or "") for item in tools}
            selected = next((name for suffix in candidates for name in sorted(available) if name == suffix or name.endswith("__" + suffix) or name.endswith("." + suffix)), None)
            if not selected:
                return self._send_json(503, {"ok": False, "error": "No Studio screenshot tool is connected. Start Roblox Studio and enable its MCP server, then refresh the bridge."})
            try:
                result = bridge.mgr.call(selected, {}, 45)
                images = result.get("images") or []
                image_item = next((item for item in images if item.get("data")), None)
                if not image_item:
                    detail = str(result.get("text") or "The connected Studio tool returned no image data.")[:1200]
                    return self._send_json(502, {"ok": False, "error": detail, "tool": selected})
                data = str(image_item.get("data") or "")
                mime = str(image_item.get("mimeType") or "image/jpeg").lower()
                if mime not in ("image/png", "image/jpeg", "image/webp"):
                    mime = "image/jpeg"
                # Cap image payloads so an unexpectedly huge screenshot cannot
                # exhaust the local HTTP handler or browser memory.
                if len(data) > 7_000_000:
                    return self._send_json(413, {"ok": False, "error": "Studio preview is too large. Reduce the viewport resolution and retry."})
                try:
                    base64.b64decode(data, validate=True)
                except (binascii.Error, ValueError):
                    return self._send_json(502, {"ok": False, "error": "Studio returned invalid base64 image data."})
                return self._send_json(200, {"ok": True, "tool": selected, "mimeType": mime, "dataUrl": f"data:{mime};base64,{data}", "capturedAt": time.strftime("%Y-%m-%d %H:%M:%S")})
            except Exception as exc:
                return self._send_json(502, {"ok": False, "error": str(exc)[:1200]})

        if path == "/api/unified/castle/start":
            try:
                result = citadel_unified.start_castle_service(_app_port)
                return self._send_json(200 if result.get("ok") else 503, result)
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/unified/castle/stop":
            return self._send_json(200, citadel_unified.stop_castle_service())

        if path == "/api/unified/opensidian/open":
            result = citadel_workspace.open_vault_in_opensidian()
            return self._send_json(200 if result.get("ok") else 409, result)

        if path == "/api/unified/sculta/build":
            try:
                result = citadel_unified.sculta_build(str(body.get("project") or "Citadel-Project"), str(body.get("script") or ""), int(body.get("timeout") or 180))
                return self._send_json(200 if result.get("ok") else 422, result)
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/unified/sculta/open":
            return self._send_json(200, {"ok": True, "inApp": True, "view": "sculta", "message": "Sculta Workbench is integrated into the Citadel Engine desktop window."})

        # Citadel Engine workspace APIs. All task/agent writes pass through
        # citadel_workspace, which locks cross-process state and re-syncs OpenSidian-compatible Markdown memory.
        if path == "/api/citadel/task/create":
            try:
                task = citadel_workspace.create_task(body.get("title"), body.get("description", ""), body.get("acceptance", ""), body.get("priority", "high"), body.get("assignee", "both"))
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {"ok": True, "task": task, "state": citadel_workspace.get_state()})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/task/update":
            try:
                task = citadel_workspace.update_task(str(body.get("task_id") or ""), status=body.get("status"), progress=body.get("progress"), note=body.get("note"), evidence=body.get("evidence"), handoff=body.get("handoff"), assignee=body.get("assignee"), actor="owner")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {"ok": True, "task": task, "state": citadel_workspace.get_state()})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/task/current":
            try:
                task = citadel_workspace.set_current_task(str(body.get("task_id") or ""), "owner")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {"ok": True, "task": task, "state": citadel_workspace.get_state()})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/agent/update":
            try:
                agent = citadel_workspace.update_agent(str(body.get("agent_id") or ""), status=body.get("status"), progress=body.get("progress"), message=body.get("message"), task_id=body.get("task_id"), actor="owner")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {"ok": True, "agent": agent, "state": citadel_workspace.get_state()})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/write":
            try:
                result = citadel_workspace.vault_write(str(body.get("path") or ""), str(body.get("content") or ""), "owner")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {"ok": True, **result})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/vault/open":
            return self._send_json(200, {"ok": True, "inApp": True, "view": "obsidian", "message": "OpenSidian Studio is integrated into the Citadel Engine desktop window."})

        if path == "/api/citadel/workspace/open":
            return self._send_json(200, citadel_workspace.open_workspace_folder())

        if path == "/api/citadel/sculta/open":
            return self._send_json(200, {"ok": True, "inApp": True, "view": "sculta", "message": "Sculta Workbench is integrated into the Citadel Engine desktop window."})

        if path == "/api/citadel/backup/create":
            try:
                return self._send_json(200, citadel_workspace.create_backup())
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/appearance":
            try:
                return self._send_json(200, {"ok": True, "preferences": citadel_workspace.save_preferences(body)})
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/background":
            try:
                result = citadel_workspace.save_background_image(body.get("data_url") or "")
                return self._send_json(200, result)
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/citadel/agents/open":
            agents_in = body.get("agents") if isinstance(body.get("agents"), list) else []
            if len(agents_in) not in (1, 2):
                return self._send_json(400, {"ok": False, "error": "Choose one solo agent or two collaborating agents."})
            current = citadel_workspace.get_state().get("summary", {}).get("current_task")
            if not current:
                return self._send_json(400, {"ok": False, "error": "Create or select a current task before launching the agents."})
            prepared = []
            used_roles = set()
            for idx, item in enumerate(agents_in):
                default_role = "architect" if idx == 0 else "builder"
                role = str(item.get("role") or default_role).lower()
                if role not in ("architect", "builder") or role in used_roles:
                    return self._send_json(400, {"ok": False, "error": "Agent roles must be unique Architect and/or Builder assignments."})
                used_roles.add(role)
                default_provider = "claude" if role == "architect" else "chatgpt"
                provider_id = str(item.get("provider") or default_provider)
                provider = CITADEL_PROVIDERS.get(provider_id)
                if not provider:
                    return self._send_json(400, {"ok": False, "error": f"Unknown AI provider: {provider_id}"})
                prepared.append({"role": role, "provider": provider_id, "provider_name": provider["name"], "url": provider["url"], "automatable": provider["automatable"], "task_id": current["id"], "task_title": current["title"], "task_description": current.get("description", ""), "task_acceptance": current.get("acceptance", "")})
            try:
                launch = direct_browser.launch_agents(prepared)
                if not launch.get("ok"):
                    return self._send_json(503, {"ok": False, "error": launch.get("error") or "Could not open provider tabs. Install Chrome or Edge, or set CITADEL_BROWSER.", "detail": launch})
                for agent in prepared:
                    citadel_workspace.update_agent(agent["role"], status="starting", progress=0,
                        message=f"Opened {agent['provider_name']} directly for {agent['role'].title()} (no extension).", task_id=current["id"], actor="owner")
                if len(prepared) == 1:
                    inactive = "builder" if prepared[0]["role"] == "architect" else "architect"
                    citadel_workspace.update_agent(inactive, status="idle", progress=0,
                        message="Solo-agent mode — second role idle.", task_id=None, actor="owner")
                try:
                    _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                except Exception:
                    pass
                return self._send_json(200, {"ok": True, "mode": "solo" if len(prepared) == 1 else "dual", "sent_to_tabs": launch.get("opened", 0), "agents": prepared, "launch": launch, "state": citadel_workspace.get_state(), "note": "Direct browser mode — no extension. Prompts are included in the launch payload for each role."})
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": str(exc)})

        if path == "/api/doctor/refresh":
            try:
                started = time.perf_counter()
                tools = bridge.mgr.list_tools(True)
                elapsed = round((time.perf_counter() - started) * 1000)
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=8.0)
                return self._send_json(200, {"ok": True, "tools": len(tools), "refreshMs": elapsed, "doctor": _build_connection_doctor()})
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})

        if path == "/api/templates/open":
            catalog_path = os.path.join(HERE, "game-templates", "catalog.json")
            try:
                with open(catalog_path, "r", encoding="utf-8") as catalog_file:
                    entries = json.load(catalog_file)
            except Exception:
                entries = []
            item = next((entry for entry in entries if entry.get("id") == body.get("id")), None)
            if not item:
                return self._send_json(404, {"ok": False, "error": "template not found"})
            base = os.path.realpath(os.path.join(HERE, "game-templates"))
            target = os.path.realpath(os.path.join(base, item["file"]))
            if os.path.commonpath([base, target]) != base or not os.path.isfile(target):
                return self._send_json(404, {"ok": False, "error": "template file is missing"})
            try:
                if sys.platform == "win32": os.startfile(target)
                elif sys.platform == "darwin": subprocess.Popen(["open", target], cwd=HERE)
                else: subprocess.Popen(["xdg-open", target], cwd=HERE)
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": f"could not open the place: {exc}"})
            return self._send_json(200, {"ok": True, "message": f"Opening {item['title']} in Roblox Studio"})

        if path == "/api/refresh":
            try:
                bridge.mgr.list_tools(True)
            except Exception as e:
                bridge.log(f"manual refresh error: {e}", "yl")
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=8.0)
            return self._send_json(200, _build_status_payload(force_probe=True))

        if path == "/api/restart_mcp":
            sid = (body.get("server") or "").strip() or None
            try:
                bridge.mgr.restart(sid)
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=8.0)
                return self._send_json(200, {"ok": True, **_build_status_payload(force_probe=True)})
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})

        if path == "/api/servers/add":
            sid = body.get("server_id") or body.get("id")
            command = body.get("command")
            raw_args = body.get("args")
            if isinstance(raw_args, str):
                try:
                    args = shlex.split(raw_args, posix=(sys.platform != "win32"))
                except Exception:
                    args = raw_args.split()
            elif isinstance(raw_args, list):
                args = [str(a) for a in raw_args]
            else:
                args = []
            env = body.get("env") if isinstance(body.get("env"), dict) else None
            ok, err = bridge.config_add_server(sid, command, args, env)
            if not ok:
                return self._send_json(400, {"ok": False, "error": err})
            bridge.reload_servers()
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=8.0)
            return self._send_json(200, {"ok": True, **_build_status_payload(force_probe=False)})

        if path == "/api/servers/remove":
            sid = body.get("server_id") or body.get("id")
            ok, err = bridge.config_remove_server(sid)
            if not ok:
                return self._send_json(400, {"ok": False, "error": err})
            bridge.reload_servers()
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=8.0)
            return self._send_json(200, {"ok": True, **_build_status_payload(force_probe=False)})

        if path == "/api/skills/read":
            sid = (body.get("id") or body.get("skill_id") or "").strip()
            skill = skills_manager.get_skill(sid)
            if not skill:
                return self._send_json(404, {"ok": False, "error": f"skill '{sid}' not found"})
            return self._send_json(200, {"ok": True, "skill": skill})

        if path == "/api/skills/read-resource":
            resource = skills_manager.read_skill_resource(
                body.get("skill_id") or body.get("id") or "",
                body.get("path") or "",
                offset=body.get("offset", 0),
                limit=body.get("limit", 10000),
            )
            if not resource:
                return self._send_json(404, {"ok": False, "error": "Skill resource not found or path is not allowed"})
            return self._send_json(200, {"ok": True, "resource": resource})

        if path == "/api/skills/import-zip":
            try:
                encoded = str(body.get("zipBase64") or "").strip()
                if not encoded:
                    return self._send_json(400, {"ok": False, "error": "No ZIP file was provided."})
                if len(encoded) > 7 * 1024 * 1024:
                    return self._send_json(413, {"ok": False, "error": "Skill ZIP upload exceeds the size limit."})
                try:
                    archive_bytes = base64.b64decode(encoded, validate=True)
                except (binascii.Error, ValueError):
                    return self._send_json(400, {"ok": False, "error": "The ZIP upload could not be decoded."})
                filename = str(body.get("filename") or "Agent Skills ZIP")[:160]
                result = skill_bundle_importer.import_skill_zip_bytes(archive_bytes, source_label=filename)
                if not result["imported_count"] and result["duplicate_count"]:
                    return self._send_json(409, {"ok": False, "error": "Every skill in this ZIP already exists in your library.", "import": result})
                bridge.log(f"Agent Skills ZIP imported: {result['imported_count']} skill(s), {result['duplicate_count']} duplicate(s)", "cy")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {
                    "ok": True,
                    "import": result,
                    "skills": skills_manager.list_skills(include_content=False),
                })
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/skills/import-github":
            try:
                github_url = str(body.get("url") or "").strip()
                parsed = urlparse(github_url)
                path_parts = [part for part in parsed.path.split("/") if part]
                is_skill_file = (
                    parsed.hostname == "raw.githubusercontent.com"
                    or (parsed.hostname == "github.com" and len(path_parts) >= 5 and path_parts[2] == "blob")
                )
                if is_skill_file:
                    payload = _fetch_github_skill_markdown(github_url)
                    existing = skills_manager.get_skill(payload["id"])
                    if existing:
                        return self._send_json(409, {"ok": False, "error": f"Skill id already exists: {payload['id']}. Import under a different repository path or rename the existing skill."})
                    ok, result = skills_manager.save_skill(payload)
                    if not ok:
                        return self._send_json(400, {"ok": False, "error": result})
                    bridge.log(f"GitHub skill imported: {result['id']}", "cy")
                    _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                    return self._send_json(200, {
                        "ok": True,
                        "skill": {key: value for key, value in result.items() if key != "content"},
                        "skills": skills_manager.list_skills(include_content=False),
                    })

                archive_bytes, source_label = _fetch_github_repo_archive(github_url)
                result = skill_bundle_importer.import_skill_zip_bytes(archive_bytes, source_label=source_label)
                if not result["imported_count"] and result["duplicate_count"]:
                    return self._send_json(409, {"ok": False, "error": "Every skill in that GitHub repository already exists in your library.", "import": result})
                bridge.log(f"GitHub skill repository imported: {result['imported_count']} skill(s), {result['duplicate_count']} duplicate(s)", "cy")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
                return self._send_json(200, {
                    "ok": True,
                    "import": result,
                    "skills": skills_manager.list_skills(include_content=False),
                })
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/skills/save":
            ok, res = skills_manager.save_skill(body)
            if not ok:
                return self._send_json(400, {"ok": False, "error": res})
            bridge.log(f"skill saved: {res['id']} ({res['mode']}, enabled={res['enabled']})", "cy")
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
            return self._send_json(200, {"ok": True, "skill": res, "skills": skills_manager.list_skills(include_content=False)})

        if path == "/api/skills/toggle":
            sid = body.get("id") or body.get("skill_id")
            ok, res = skills_manager.toggle_skill(sid, enabled=body.get("enabled"), mode=body.get("mode"))
            if not ok:
                return self._send_json(404, {"ok": False, "error": res})
            bridge.log(f"skill updated: {res['id']} (enabled={res['enabled']}, mode={res['mode']})", "cy")
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
            return self._send_json(200, {"ok": True, "skill": res, "skills": skills_manager.list_skills(include_content=False)})

        if path == "/api/skills/delete":
            sid = body.get("id") or body.get("skill_id")
            ok, err = skills_manager.delete_skill(sid)
            if not ok:
                return self._send_json(400, {"ok": False, "error": err})
            bridge.log(f"skill deleted: {sid}", "yl")
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
            return self._send_json(200, {"ok": True, "skills": skills_manager.list_skills(include_content=False)})

        if path == "/api/skills/preset":
            pid = body.get("preset") or body.get("id")
            ok, res = skills_manager.apply_preset(pid)
            if not ok:
                return self._send_json(400, {"ok": False, "error": res})
            bridge.log(f"skill preset applied: {res['id']}", "cy")
            _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
            return self._send_json(200, {"ok": True, "preset": res, "skills": skills_manager.list_skills(include_content=False)})

        if path == "/api/activity/clear":
            return self._send_json(200, {"ok": True, **bridge.clear_activity()})

        if path == "/api/toolkit/audit":
            directory = (body.get("directory") or "").strip()
            if directory:
                res = citadel_kit.audit_directory(directory)
            else:
                res = citadel_kit.audit_code(
                    body.get("code") or "",
                    filename=body.get("filename") or "Script.luau",
                    context=body.get("context") or "unknown",
                )
            code_num = 200 if res.get("ok") else 400
            return self._send_json(code_num, res)

        if path == "/api/toolkit/route":
            res = citadel_kit.route_skills(body.get("query") or "", limit=body.get("limit") or 4)
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/api/toolkit/module":
            m = citadel_kit.get_module(body.get("id") or body.get("module_id") or "")
            if not m:
                return self._send_json(404, {"ok": False, "error": "module not found"})
            return self._send_json(200, {"ok": True, "module": m})

        if path == "/api/toolkit/memory/save":
            ok, entry_or_err = citadel_kit.memory_put(
                key=body.get("key"),
                value=body.get("value"),
                kind=body.get("kind") or "decision",
                project=body.get("project") or "default",
                state=body.get("state") or "observed",
            )
            if not ok:
                return self._send_json(400, {"ok": False, "error": str(entry_or_err)})
            return self._send_json(200, {"ok": True, "record": entry_or_err, "records": citadel_kit.memory_list()})

        if path == "/api/toolkit/memory/delete":
            if body.get("clear"):
                citadel_kit.memory_clear()
                return self._send_json(200, {"ok": True, "records": []})
            ok, err = citadel_kit.memory_delete(body.get("id"))
            if not ok:
                return self._send_json(404, {"ok": False, "error": err})
            return self._send_json(200, {"ok": True, "records": citadel_kit.memory_list()})

        if path == "/api/prompts/save":
            ok, res = skills_manager.save_custom_prompt(body)
            if not ok:
                return self._send_json(400, {"ok": False, "error": res})
            return self._send_json(200, {"ok": True, "customPrompts": res, "settings": skills_manager.load_settings()})

        if path == "/api/prompts/delete":
            pid = body.get("id")
            ok, res = skills_manager.delete_custom_prompt(pid)
            if not ok:
                return self._send_json(404, {"ok": False, "error": res})
            return self._send_json(200, {"ok": True, "customPrompts": res, "settings": skills_manager.load_settings()})

        if path == "/api/settings":
            old_gp = skills_manager.load_settings().get("globalPrompt", "")
            cfg = skills_manager.save_settings(body)
            if _discord_rpc is not None:
                _discord_rpc.notify()
            if cfg.get("globalPrompt", "") != old_gp:
                bridge.log("global prompt updated", "cy")
                _run_on_bridge_loop(bridge.broadcast_status(), timeout=6.0)
            return self._send_json(200, {"ok": True, "settings": cfg})

        if path == "/api/chat/knowledge":
            try:
                return self._send_json(200, macos_extras.handle_chat_knowledge(HERE, body))
            except Exception as exc:
                return self._send_json(400, {"ok": False, "error": str(exc)})

        if path == "/api/chat/profiles":
            try:
                return self._send_json(200, macos_extras.handle_chat_profiles(HERE, body))
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/chat/models":
            try:
                return self._send_json(200, macos_extras.fetch_models(HERE, body))
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/chat/turn":
            try:
                with _studio_lock:
                    st = {"place": _studio_cache["place"], "app": _studio_cache["app"]}
                settings_obj = skills_manager.load_settings()
                res = macos_extras.send_chat_turn(
                    HERE,
                    body,
                    bridge.mgr.list_tools(),
                    skills_manager.list_skills(include_content=False),
                    settings_obj.get("globalPrompt") or "",
                    st,
                )
                return self._send_json(200, res)
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/chat/tool":
            name = str(body.get("name") or "").strip()
            args = body.get("arguments") if isinstance(body.get("arguments"), dict) else {}
            try:
                if name in ("list_commands", "list_tools"):
                    items = [{"name": t.get("name"), "description": t.get("description")} for t in bridge.mgr.list_tools()]
                    return self._send_json(200, {"ok": True, "text": json.dumps(items)[:18000]})
                if name == "list_skills":
                    enabled = [s for s in skills_manager.list_summary() if s.get("enabled", True)]
                    return self._send_json(200, {"ok": True, "text": json.dumps(enabled)[:18000]})
                if name == "list_mcp_servers":
                    return self._send_json(200, {"ok": True, "text": json.dumps(bridge.mgr.health())[:18000]})
                if name in ("audit_luau", "analyze_luau"):
                    res = citadel_kit.audit_code(args.get("code") or "", filename=args.get("filename") or "Script.luau", context=args.get("context") or "unknown")
                    return self._send_json(200, {"ok": bool(res.get("ok", True)), "text": json.dumps(res)[:18000]})
                if name == "route_skills":
                    res = citadel_kit.route_skills(args.get("query") or "", limit=args.get("limit") or 4)
                    return self._send_json(200, {"ok": bool(res.get("ok", True)), "text": json.dumps(res)[:18000]})
                if name == "read_skill":
                    sk = skills_manager.read_skill_page(
                        args.get("skill_id") or args.get("name") or "",
                        offset=args.get("offset", 0),
                        limit=args.get("limit", 10000),
                    )
                    return self._send_json(200, {"ok": bool(sk), "text": json.dumps(sk or {}, ensure_ascii=False)[:18000], "error": None if sk else "Skill not found or disabled"})
                if name == "read_skill_resource":
                    resource = skills_manager.read_skill_resource(
                        args.get("skill_id") or "",
                        args.get("path") or "",
                        offset=args.get("offset", 0),
                        limit=args.get("limit", 10000),
                    )
                    return self._send_json(200, {"ok": bool(resource), "text": json.dumps(resource or {}, ensure_ascii=False)[:18000], "error": None if resource else "Skill resource not found or path is not allowed"})
                if name == "list_luau_modules":
                    return self._send_json(200, {"ok": True, "text": json.dumps(citadel_kit.list_modules(include_code=False))[:18000]})
                if name == "get_luau_module":
                    mod = citadel_kit.get_module(args.get("module_id") or args.get("id") or "")
                    return self._send_json(200, {"ok": bool(mod), "text": json.dumps(mod or {})[:18000], "error": None if mod else "Module not found"})
                if name == "memory_read":
                    return self._send_json(200, {"ok": True, "text": json.dumps(citadel_kit.memory_list())[:18000]})
                if name == "memory_write":
                    ok, entry = citadel_kit.memory_put(key=args.get("key"), value=args.get("value"))
                    return self._send_json(200, {"ok": ok, "text": json.dumps(entry)[:18000]})
                t0 = time.time()
                res = bridge.mgr.call(name, args, 120)
                if _discord_rpc is not None:
                    _discord_rpc.notify(name)
                text = (res or {}).get("text") or ""
                return self._send_json(200, {"ok": True, "text": str(text)[:18000], "elapsedMs": int((time.time() - t0) * 1000)})
            except Exception as e:
                return self._send_json(200, {"ok": False, "text": "", "error": str(e)})

        if path == "/api/toolkit/analyze":
            res = citadel_kit.audit_code(
                body.get("code") or "",
                filename=body.get("filename") or "Script.luau",
                context=body.get("context") or "unknown",
            )
            return self._send_json(200, res)

        if path == "/api/window":
            return self._send_json(200, {"ok": True, "maximized": False})

        if path == "/api/audiolab/config":
            settings_obj = skills_manager.load_settings()
            if body.get("action") == "save":
                settings_obj = skills_manager.save_settings({"elevenLabsApiKey": str(body.get("apiKey") or "").strip()})
            resolved = macos_extras.resolve_elevenlabs_key(HERE, settings_obj)
            return self._send_json(200, {
                "ok": True,
                "hasKey": bool(resolved),
                "maskedKey": macos_extras.mask_elevenlabs_key(resolved),
                "history": macos_extras._el_read_library(HERE),
                "outputDir": macos_extras._el_library_dir(HERE),
            })

        if path == "/api/audiolab/voices":
            try:
                settings_obj = skills_manager.load_settings()
                key = macos_extras.resolve_elevenlabs_key(HERE, settings_obj, body.get("apiKey"))
                return self._send_json(200, macos_extras.audiolab_voices_and_sub(key))
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/audiolab/generate":
            try:
                settings_obj = skills_manager.load_settings()
                key = macos_extras.resolve_elevenlabs_key(HERE, settings_obj, body.get("apiKey"))
                res = macos_extras.audiolab_generate(HERE, key, body)
                if _discord_rpc is not None:
                    _discord_rpc.notify(f"AudioLab {body.get('mode') or 'sfx'}")
                return self._send_json(200, res)
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/audiolab/read":
            tid = body.get("id") or ""
            lib = macos_extras._el_read_library(HERE)
            item = next((x for x in lib if x.get("id") == tid), None)
            if not item:
                return self._send_json(404, {"ok": False, "error": "Audio item not found"})
            fname = item.get("fileName") or ""
            if "/" in fname or "\\" in fname or ".." in fname:
                return self._send_json(400, {"ok": False, "error": "Invalid filename"})
            fpath = os.path.join(macos_extras._el_library_dir(HERE), fname)
            if not os.path.isfile(fpath):
                return self._send_json(404, {"ok": False, "error": "Audio file missing on disk"})
            with open(fpath, "rb") as f:
                raw = f.read()
            return self._send_json(200, {"ok": True, "item": item, "audioBase64": base64.b64encode(raw).decode("ascii"), "mimeType": "audio/mpeg"})

        if path == "/api/audiolab/delete":
            tid = body.get("id") or ""
            lib = macos_extras._el_read_library(HERE)
            kept = []
            for x in lib:
                if x.get("id") == tid:
                    fname = x.get("fileName") or ""
                    if fname and "/" not in fname and "\\" not in fname and ".." not in fname:
                        try:
                            os.remove(os.path.join(macos_extras._el_library_dir(HERE), fname))
                        except Exception:
                            pass
                else:
                    kept.append(x)
            macos_extras._el_write_library(HERE, kept)
            return self._send_json(200, {"ok": True, "history": kept})

        if path == "/api/audiolab/open_folder":
            ok, err = _open_folder("audiolab")
            return self._send_json(200 if ok else 400, {"ok": ok, "error": err})

        if path == "/api/audiolab/import_studio":
            try:
                res = macos_extras.audiolab_import_studio(
                    HERE,
                    str(body.get("id") or ""),
                    bridge.mgr.call,
                    looped=bool(body.get("loop")),
                )
                return self._send_json(200, res)
            except Exception as e:
                return self._send_json(400, {"ok": False, "error": str(e)})

        if path == "/api/open_url":
            url = str(body.get("url") or "").strip()
            if not url.startswith("https://"):
                return self._send_json(400, {"ok": False, "error": "only https:// URLs are allowed"})
            try:
                webbrowser.open(url)
                return self._send_json(200, {"ok": True})
            except Exception as e:
                return self._send_json(500, {"ok": False, "error": str(e)})

        if path == "/api/open_folder":
            which = str(body.get("folder") or "").strip().lower()
            ok, err = _open_folder(which)
            if not ok:
                return self._send_json(400, {"ok": False, "error": err})
            return self._send_json(200, {"ok": True})

        if path == "/api/quit":
            self._send_json(200, {"ok": True})
            request_shutdown()
            return

        return self._send_json(404, {"ok": False, "error": f"unknown route: {path}"})


class _SingleHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = False


def create_http_server(host="127.0.0.1", port=17614):
    return _SingleHTTPServer((host, port), AppHandler)


def create_http_server_with_fallback(host="127.0.0.1", preferred_port=17614):
    """Bind the UI server without colliding with the extension's bridge ports.

    Keep the configured port first for compatibility. If it is occupied by a
    bridge or unrelated local service, use the app-only range 17620–17625.
    Never terminate the process that owns a busy port.
    """
    candidates = [int(preferred_port)] + [
        port for port in range(17620, 17626) if port != int(preferred_port)
    ]
    last_error = None
    for candidate in candidates:
        try:
            return create_http_server(host, candidate), candidate
        except OSError as exc:
            busy = getattr(exc, "errno", None) in (48, 98, 10048) or getattr(exc, "winerror", None) == 10048
            busy = busy or any(
                marker in str(exc).lower()
                for marker in ("address already in use", "address in use", "only one usage of each socket")
            )
            if not busy:
                raise
            last_error = exc
            print(f"[Citadel Engine] UI port {candidate} is busy; trying a safe fallback port.")
    raise OSError(
        f"No free Citadel Engine UI port found (tried {', '.join(map(str, candidates))}). "
        "Close the conflicting local service or set CITADEL_APP_PORT."
    ) from last_error


_bridge_thread = None
_bridge_start_lock = threading.Lock()


def _start_bridge_thread():
    """Own one recoverable embedded bridge worker for either app launcher."""
    global _bridge_thread
    with _bridge_start_lock:
        if _bridge_thread is not None and _bridge_thread.is_alive():
            return

        def _worker():
            global _bridge_loop, _bridge_ready
            import socket
            while not _shutdown_requested.is_set():
                # Do not terminate or steal a standalone bridge's active session.
                with socket.socket() as probe:
                    probe.settimeout(0.5)
                    occupied = probe.connect_ex((bridge.HOST, bridge.PORT)) == 0
                if occupied:
                    _shutdown_requested.wait(2)
                    continue
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                _bridge_loop = loop
                def listening():
                    global _bridge_ready
                    _bridge_ready = True
                bridge.ON_LISTENING = listening
                try:
                    loop.run_until_complete(bridge.main())
                except Exception as exc:
                    bridge.log(f"embedded bridge retry: {exc}", "rd")
                finally:
                    _bridge_ready = False
                    for task in asyncio.all_tasks(loop):
                        task.cancel()
                    loop.run_until_complete(asyncio.gather(*asyncio.all_tasks(loop), return_exceptions=True))
                    loop.run_until_complete(loop.shutdown_asyncgens())
                    loop.close()
                    _bridge_loop = None
                _shutdown_requested.wait(2)

        _bridge_thread = threading.Thread(target=_worker, name="Citadel Engine embedded bridge", daemon=True)
        _bridge_thread.start()


def _existing_instance_alive(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/status", timeout=1.5) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
            return bool(data and data.get("ok") and "bridge" in data)
    except Exception:
        return False


def _run_tray(app_url):
    qapp = QApplication(sys.argv)
    qapp.setQuitOnLastWindowClosed(False)
    icon = QIcon(ICON_PATH) if os.path.isfile(ICON_PATH) else QIcon()
    tray = QSystemTrayIcon(icon, qapp)
    tray.setToolTip(f"{APP_NAME} v{APP_VERSION} - Running")

    menu = QMenu()
    act_open = QAction("Open Citadel Engine", menu)
    act_open.triggered.connect(lambda: open_app_window(app_url))
    menu.addAction(act_open)

    act_status = QAction("Status: Starting bridge...", menu)
    act_status.setEnabled(False)
    menu.addAction(act_status)

    menu.addSeparator()

    act_refresh = QAction("Refresh Connections", menu)
    act_refresh.triggered.connect(lambda: threading.Thread(
        target=lambda: (bridge.mgr.list_tools(True), _run_studio_probe_sync(), _run_on_bridge_loop(bridge.broadcast_status(), 6.0)),
        daemon=True,
    ).start())
    menu.addAction(act_refresh)

    act_restart = QAction("Restart Roblox MCP", menu)
    act_restart.triggered.connect(lambda: threading.Thread(
        target=lambda: (bridge.mgr.restart("roblox"), _run_studio_probe_sync(), _run_on_bridge_loop(bridge.broadcast_status(), 6.0)),
        daemon=True,
    ).start())
    menu.addAction(act_restart)

    act_ext = QAction("Open Extension Folder", menu)
    act_ext.triggered.connect(lambda: _open_folder("extension"))
    menu.addAction(act_ext)

    menu.addSeparator()

    act_quit = QAction("Quit Citadel Engine", menu)
    act_quit.triggered.connect(lambda: (request_shutdown(), qapp.quit()))
    menu.addAction(act_quit)

    tray.setContextMenu(menu)
    tray.activated.connect(lambda reason: open_app_window(app_url)
                           if reason in (QSystemTrayIcon.ActivationReason.DoubleClick, QSystemTrayIcon.ActivationReason.Trigger)
                           else None)
    tray.show()

    def _sync_tray():
        if _shutdown_requested.is_set():
            qapp.quit()
            return
        with _studio_lock:
            place = _studio_cache["place"]
            app = _studio_cache["app"]
        total_tools = len(bridge.mgr.list_tools())
        if place is True:
            label = f"Studio ready ({total_tools} tools)"
        elif app is True:
            label = "Studio open (no place)"
        elif _bridge_ready:
            label = f"Bridge online ({total_tools} tools)"
        else:
            label = "Starting bridge..."
        act_status.setText(f"Status: {label}")
        tray.setToolTip(f"{APP_NAME} v{APP_VERSION} - {label}")

    timer = QTimer()
    timer.timeout.connect(_sync_tray)
    timer.start(1500)
    qapp.exec()


_INSTANCE_MUTEX = None


def _acquire_single_instance_mutex():
    global _INSTANCE_MUTEX
    if sys.platform != "win32":
        return True
    try:
        import ctypes
        k32 = ctypes.windll.kernel32
        handle = k32.CreateMutexW(None, False, "Local\\CitadelEngineDesktopAppMutex")
        if handle and k32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
            k32.CloseHandle(handle)
            return False
        _INSTANCE_MUTEX = handle
    except Exception:
        pass
    return True


def _main_body():
    global _http_server, _app_port
    settings = skills_manager.load_settings()
    # CITADEL_APP_PORT is current; ZS_APP_PORT is a legacy pre-2.1 alias kept for upgrades.
    preferred_port = int(os.environ.get("CITADEL_APP_PORT") or os.environ.get("ZS_APP_PORT") or settings.get("appPort") or 17614)
    app_url = f"http://127.0.0.1:{preferred_port}"

    if _existing_instance_alive(preferred_port):
        open_app_window(app_url)
        return
    if not _acquire_single_instance_mutex():
        raise RuntimeError("Another Citadel Engine process is already running, but its local service did not respond. Close that process from Task Manager and retry.")

    try:
        _http_server, port = create_http_server_with_fallback("127.0.0.1", preferred_port)
    except OSError:
        if _existing_instance_alive(preferred_port):
            open_app_window(app_url)
            return
        raise
    if port != preferred_port:
        skills_manager.save_settings({"appPort": port})
        print(f"[Citadel Engine] Desktop UI moved from busy port {preferred_port} to {port}.")
    app_url = f"http://127.0.0.1:{port}"
    _app_port = port

    _start_bridge_thread()
    threading.Thread(target=_http_server.serve_forever, daemon=True).start()
    global _discord_rpc
    _discord_rpc = macos_extras.DiscordRpcWorker(HERE, lambda: _build_status_payload(force_probe=False))
    if sys.platform != "win32":
        threading.Thread(target=_discord_rpc.run_forever, name="Citadel Engine Discord RPC", daemon=True).start()

    if settings.get("autoOpenWindow", True) and "--no-window" not in sys.argv:
        try:
            run_embedded_app_window(app_url)
        finally:
            request_shutdown()
    else:
        try:
            while not _shutdown_requested.is_set():
                time.sleep(0.5)
        except KeyboardInterrupt:
            request_shutdown()


def _fatal_dialog(message: str) -> None:
    try:
        log_dir = os.path.join(HERE, "logs")
        os.makedirs(log_dir, exist_ok=True)
        with open(os.path.join(log_dir, "app_error.log"), "a", encoding="utf-8") as handle:
            handle.write("\n" + message + "\n")
    except Exception:
        pass
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, str(message)[:1200], APP_NAME, 0x10)
        except Exception:
            pass


def main():
    try:
        _main_body()
    except SystemExit:
        raise
    except Exception as exc:
        _fatal_dialog(f"Citadel Engine failed to start.\n\n{exc}")
        raise


if __name__ == "__main__":
    main()
