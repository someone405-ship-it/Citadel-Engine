# SPDX-License-Identifier: GPL-3.0-or-later
"""OpenCode bridge for Citadel Engine (2.2.0) — original code.

Two directions, deliberately separated:

1. Citadel -> OpenCode server: talk to a running ``opencode serve``
   instance (default http://127.0.0.1:4096) like any other local AI
   endpoint — health, sessions, messages, providers. Citadel can also
   start/stop that server subprocess on request.
2. OpenCode -> Citadel: ``install_mcp()`` merges two MCP servers into the
   user's ``opencode.json`` so an OpenCode agent can drive this app's
   workspace/vault/Sculta tools (``citadel_mcp_server.py``, stdio) and the
   built-in Roblox Studio MCP server, side by side.

Config: CITADEL_OPENCODE_URL (default http://127.0.0.1:4096),
CITADEL_OPENCODE_BIN, CITADEL_OPENCODE_PASSWORD / OPENCODE_SERVER_PASSWORD
(HTTP basic auth user ``opencode``, as OpenCode expects).
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
_process: subprocess.Popen | None = None

# Injectable transport for tests: fn(method, url, body_obj, headers, timeout) -> (status, parsed)
Transport = Callable[..., tuple[int, Any]]


def server_url() -> str:
    url = (os.environ.get("CITADEL_OPENCODE_URL") or os.environ.get("OPENCODE_SERVER_URL") or "").strip()
    return (url or "http://127.0.0.1:4096").rstrip("/")


def _port_of(url: str) -> int:
    from urllib.parse import urlparse

    try:
        return urlparse(url).port or (443 if url.startswith("https") else 80)
    except ValueError:
        return 4096


def find_binary() -> str | None:
    configured = (os.environ.get("CITADEL_OPENCODE_BIN") or "").strip()
    candidates = [configured] if configured else []
    found = shutil.which("opencode")
    if found:
        candidates.append(found)
    home = Path.home()
    candidates += [
        str(home / ".opencode" / "bin" / "opencode"),
        str(home / ".opencode" / "bin" / "opencode.exe"),
        "/usr/local/bin/opencode",
        "/opt/homebrew/bin/opencode",
    ]
    for cand in candidates:
        if cand and Path(cand).expanduser().is_file():
            return str(Path(cand).expanduser())
    return None


def _auth_headers() -> dict[str, str]:
    pw = (os.environ.get("CITADEL_OPENCODE_PASSWORD") or os.environ.get("OPENCODE_SERVER_PASSWORD") or "").strip()
    if not pw:
        return {}
    token = base64.b64encode(f"opencode:{pw}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def _default_transport(method: str, url: str, body: Any, headers: dict, timeout: float):
    data = None
    hdrs = {"Accept": "application/json", **headers}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, (json.loads(raw) if raw.strip() else {})
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        try:
            parsed = json.loads(raw) if raw.strip() else {}
        except ValueError:
            parsed = {"error": raw[:300]}
        return exc.code, parsed


transport: Transport = _default_transport


def _call(method: str, path: str, body: Any = None, timeout: float = 30.0):
    status, parsed = transport(method, server_url() + path, body, _auth_headers(), timeout)
    if status >= 400:
        message = ""
        if isinstance(parsed, dict):
            err = parsed.get("error") or parsed.get("message") or ""
            message = err.get("message") if isinstance(err, dict) else str(err)
        raise RuntimeError(f"OpenCode server {method} {path} -> HTTP {status}: {message or parsed}"[:500])
    return parsed


def health(timeout: float = 2.0) -> dict[str, Any]:
    """Probe the OpenCode server. Never raises; returns ok/healthy flags."""
    try:
        status_code, parsed = transport("GET", server_url() + "/global/health", None, _auth_headers(), timeout)
        if status_code < 400 and isinstance(parsed, dict):
            return {"ok": True, "healthy": bool(parsed.get("healthy", True)),
                    "version": str(parsed.get("version") or ""), "status": status_code}
        return {"ok": False, "healthy": False, "version": "", "status": status_code}
    except Exception as exc:
        return {"ok": False, "healthy": False, "version": "", "error": str(exc)[:200]}


def status() -> dict[str, Any]:
    binary = find_binary()
    probe = health()
    sessions: list = []
    if probe.get("healthy"):
        try:
            raw = _call("GET", "/session", timeout=3.0)
            sessions = raw if isinstance(raw, list) else (raw.get("data") or [])
        except Exception:
            sessions = []
    return {
        "ok": True,
        "binary": binary,
        "binary_found": bool(binary),
        "server_url": server_url(),
        "server_healthy": bool(probe.get("healthy")),
        "server_version": probe.get("version", ""),
        "server_error": probe.get("error", ""),
        "managed_by_citadel": bool(_process and _process.poll() is None),
        "session_count": len(sessions),
        "sessions": [{"id": s.get("id"), "title": s.get("title") or s.get("id")}
                     for s in sessions[:20] if isinstance(s, dict)],
        "install_hint": ("Install OpenCode: curl -fsSL https://opencode.ai/install | bash  (or npm i -g opencode-ai)"
                         if not binary else ""),
        "config_path": str(opencode_config_path()),
    }


def list_providers() -> dict[str, Any]:
    try:
        raw = _call("GET", "/config/providers", timeout=10.0)
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:300], "providers": []}
    providers = raw.get("providers") if isinstance(raw, dict) else []
    out = []
    for p in providers or []:
        if not isinstance(p, dict):
            continue
        models = p.get("models") or {}
        out.append({"id": p.get("id"), "name": p.get("name") or p.get("id"),
                    "models": list(models.keys())[:30] if isinstance(models, dict) else []})
    return {"ok": True, "providers": out}


def create_session(title: str = "") -> dict[str, Any]:
    body = {"title": title} if title else {}
    raw = _call("POST", "/session", body)
    sid = raw.get("id") if isinstance(raw, dict) else None
    if not sid:
        raise RuntimeError(f"OpenCode did not return a session id: {str(raw)[:200]}")
    return {"ok": True, "id": sid, "title": raw.get("title") or title or sid}


def _extract_text(message: Any) -> str:
    if not isinstance(message, dict):
        return str(message or "")
    parts = message.get("parts") or []
    texts = [str(pt.get("text") or "") for pt in parts
             if isinstance(pt, dict) and pt.get("type") == "text" and pt.get("text")]
    if texts:
        return "\n".join(texts)
    return str(message.get("content") or message.get("text") or "")


def send_message(session_id: str, text: str, images: list | None = None,
                 model: dict | None = None, agent: str | None = None, timeout: float = 300.0) -> dict[str, Any]:
    if not str(session_id or "").strip():
        raise ValueError("session_id is required (create a session first)")
    if not str(text or "").strip() and not images:
        raise ValueError("message text (or an attached image) is required")
    parts: list[dict[str, Any]] = []
    if str(text or "").strip():
        parts.append({"type": "text", "text": str(text)[:32000]})
    for img in images or []:
        if isinstance(img, dict) and img.get("data_url"):
            parts.append({"type": "file", "mime": img.get("mime") or "image/png",
                          "filename": img.get("name") or "image", "url": str(img["data_url"])[:8_000_000]})
    body: dict[str, Any] = {"parts": parts}
    if model and model.get("providerID") and model.get("modelID"):
        body["model"] = {"providerID": model["providerID"], "modelID": model["modelID"]}
    if agent:
        body["agent"] = agent
    raw = _call("POST", f"/session/{session_id}/message", body, timeout=timeout)
    usage = raw.get("cost") if isinstance(raw, dict) else None
    tokens = None
    if isinstance(raw, dict):
        tokens = raw.get("tokens") or raw.get("usage")
    return {"ok": True, "session_id": session_id, "text": _extract_text(raw),
            "cost": usage, "tokens": tokens, "raw_id": raw.get("id") if isinstance(raw, dict) else None}


def start_server() -> dict[str, Any]:
    global _process
    probe = health()
    if probe.get("healthy"):
        return {"ok": True, "started": False, "message": "OpenCode server already running", **status()}
    binary = find_binary()
    if not binary:
        raise FileNotFoundError(
            "opencode binary not found. Install OpenCode (curl -fsSL https://opencode.ai/install | bash "
            "or npm i -g opencode-ai), or set CITADEL_OPENCODE_BIN to its path.")
    from urllib.parse import urlparse

    parsed = urlparse(server_url())
    host = parsed.hostname or "127.0.0.1"
    port = _port_of(server_url())
    args = [binary, "serve", "--hostname", host, "--port", str(port)]
    kwargs: dict[str, Any] = {"cwd": str(ROOT), "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name != "nt":
        kwargs["close_fds"] = True
    _process = subprocess.Popen(args, **kwargs)
    deadline = time.time() + 12
    while time.time() < deadline:
        if _process.poll() is not None:
            raise RuntimeError(f"opencode serve exited early (code {_process.returncode}). "
                               "Try running `opencode serve` in a terminal to see the error.")
        if health(timeout=1.0).get("healthy"):
            return {"ok": True, "started": True, "pid": _process.pid, **status()}
        time.sleep(0.5)
    raise RuntimeError("opencode serve started but its health endpoint did not answer within 12s.")


def stop_server() -> dict[str, Any]:
    global _process
    if _process and _process.poll() is None:
        _process.terminate()
        try:
            _process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _process.kill()
        stopped = True
    else:
        stopped = False
    _process = None
    return {"ok": True, "stopped": stopped, "message": "Citadel-managed OpenCode server stopped"
            if stopped else "No Citadel-managed OpenCode server is running (an external one was left alone).",
            **status()}


def opencode_config_path() -> Path:
    configured = os.environ.get("OPENCODE_CONFIG") or os.environ.get("OPENCODE_CONFIG_DIR")
    if configured:
        p = Path(configured).expanduser()
        return p if p.suffix == ".json" else p / "opencode.json"
    env_appdata = os.environ.get("APPDATA")
    if sys.platform == "win32" and env_appdata:
        win_cfg = Path(env_appdata) / "opencode" / "opencode.json"
        xdg_cfg = Path.home() / ".config" / "opencode" / "opencode.json"
        return win_cfg  # OpenCode also reads ~/.config on Windows; either is honoured by the installer below
    return Path.home() / ".config" / "opencode" / "opencode.json"


def _studio_mcp_entry() -> dict[str, Any] | None:
    try:
        import studio_access

        exe = studio_access.find_studio_mcp_exe()
    except Exception:
        exe = None
    if exe:
        return {"type": "local", "command": [exe], "enabled": True}
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA", "")
        bat = str(Path(local) / "Roblox" / "mcp.bat") if local else r"%LOCALAPPDATA%\Roblox\mcp.bat"
        return {"type": "local", "command": ["cmd.exe", "/c", bat], "enabled": True}
    if sys.platform == "darwin":
        return {"type": "local", "command": ["/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"],
                "enabled": True}
    return None


def mcp_snippet(root: Path | None = None) -> dict[str, Any]:
    """opencode.json `mcp` block: Citadel's own MCP server + Roblox Studio MCP."""
    root = Path(root or ROOT)
    mcp: dict[str, Any] = {
        "citadel": {"type": "local",
                    "command": [sys.executable, str(root / "citadel_mcp_server.py")],
                    "enabled": True},
    }
    studio = _studio_mcp_entry()
    if studio:
        mcp["roblox_studio"] = studio
    return {"$schema": "https://opencode.ai/config.json", "mcp": mcp}


def install_mcp(root: Path | None = None, config_path: Path | None = None) -> dict[str, Any]:
    """Merge Citadel entries into the user's opencode.json (others untouched).

    On Windows both %APPDATA%\\opencode and ~/.config/opencode are written
    when they differ, because Windows OpenCode builds have read from both.
    A timestamped .bak is kept next to every file we touch.
    """
    targets = [Path(config_path)] if config_path else _install_targets()
    snippet = mcp_snippet(root)
    written = []
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        cfg: dict[str, Any] = {}
        if target.is_file():
            try:
                cfg = json.loads(target.read_text(encoding="utf-8"))
                if not isinstance(cfg, dict):
                    cfg = {}
                backup = target.with_suffix(target.suffix + f".bak-{int(time.time())}")
                backup.write_text(target.read_text(encoding="utf-8"), encoding="utf-8")
            except (ValueError, OSError) as exc:
                raise RuntimeError(f"existing {target} is not valid JSON ({exc}); refusing to overwrite it") from exc
        cfg.setdefault("$schema", snippet["$schema"])
        mcp_existing = cfg.get("mcp") if isinstance(cfg.get("mcp"), dict) else {}
        for key, value in snippet["mcp"].items():
            mcp_existing[key] = value
        cfg["mcp"] = mcp_existing
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        tmp.replace(target)
        written.append(str(target))
    return {"ok": True, "written": written, "mcp": snippet["mcp"],
            "note": "Restart OpenCode so it loads the new MCP servers."}


def _install_targets() -> list[Path]:
    targets = [opencode_config_path()]
    if sys.platform == "win32":
        xdg = Path.home() / ".config" / "opencode" / "opencode.json"
        if xdg not in targets:
            targets.append(xdg)
    return targets
