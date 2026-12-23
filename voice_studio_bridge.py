# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel ↔ VoiceStudio bridge (local API + MCP on port 3900).

VoiceStudio (debpalash/VoiceStudio, AGPL-3.0) is a companion app — we do not
vendor its full source tree. When VoiceStudio is running, Citadel talks to:
  http://127.0.0.1:3900/health
  http://127.0.0.1:3900/v1/audio/speech   (OpenAI-compatible TTS)
  http://127.0.0.1:3900/mcp/             (agent MCP)

AI agents use generate_speech / generate_sfx via this module and MCP tools.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any, Optional

import citadel_paths

DEFAULT_PORT = int(os.environ.get("OMNIVOICE_PORT") or os.environ.get("VOICESTUDIO_PORT") or "3900")
BASE = f"http://127.0.0.1:{DEFAULT_PORT}"
API_KEY = os.environ.get("VOICESTUDIO_API_KEY") or os.environ.get("OMNIVOICE_API_KEY") or "local"


def _http_json(method: str, path: str, body: Optional[dict] = None, timeout: float = 30.0) -> Any:
    url = BASE + path
    data = None
    headers = {"Accept": "application/json", "Authorization": f"Bearer {API_KEY}"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if not raw:
            return {"ok": True, "status": resp.status}
        try:
            return json.loads(raw.decode("utf-8", errors="replace"))
        except json.JSONDecodeError:
            return {"ok": True, "raw_bytes": len(raw), "content_type": resp.headers.get("Content-Type")}


def _http_bytes(method: str, path: str, body: Optional[dict] = None, timeout: float = 120.0) -> tuple[bytes, str]:
    url = BASE + path
    data = None
    headers = {"Authorization": f"Bearer {API_KEY}"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), str(resp.headers.get("Content-Type") or "application/octet-stream")


def health() -> dict[str, Any]:
    try:
        with urllib.request.urlopen(BASE + "/health", timeout=2.0) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                payload = {"raw": raw[:200]}
            return {"ok": True, "running": True, "port": DEFAULT_PORT, "base": BASE, "detail": payload}
    except Exception as exc:
        return {"ok": False, "running": False, "port": DEFAULT_PORT, "base": BASE, "error": str(exc)}


def mcp_url() -> str:
    return f"{BASE}/mcp/"


def find_voicestudio_exe() -> Optional[str]:
    env = os.environ.get("CITADEL_VOICESTUDIO") or os.environ.get("VOICESTUDIO_EXE") or ""
    if env and Path(env).is_file():
        return env
    candidates: list[Path] = []
    if sys.platform == "win32":
        roots = [
            Path(os.environ.get("LOCALAPPDATA", "")),
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")),
            Path.home() / "AppData" / "Local",
        ]
        patterns = [
            "Programs/VoiceStudio/VoiceStudio.exe",
            "VoiceStudio/VoiceStudio.exe",
            "VoiceStudio*/VoiceStudio.exe",
            "Yupcha*/VoiceStudio.exe",
        ]
        for root in roots:
            if not root or not root.exists():
                continue
            for pat in patterns:
                candidates.extend(root.glob(pat))
        which = shutil.which("VoiceStudio") or shutil.which("voicestudio")
        if which:
            candidates.append(Path(which))
    elif sys.platform == "darwin":
        for base in (Path("/Applications"), Path.home() / "Applications"):
            candidates.extend(base.glob("VoiceStudio.app/Contents/MacOS/VoiceStudio"))
    else:
        which = shutil.which("voicestudio") or shutil.which("VoiceStudio")
        if which:
            candidates.append(Path(which))
    for c in candidates:
        if c.is_file():
            return str(c.resolve())
    return None


def launch_app() -> dict[str, Any]:
    """Start VoiceStudio desktop if installed; otherwise return install hint."""
    h = health()
    if h.get("running"):
        return {"ok": True, "already_running": True, **h}

    exe = find_voicestudio_exe()
    if not exe:
        return {
            "ok": False,
            "error": "VoiceStudio is not installed or not on PATH.",
            "install": "https://voicestudio.sh / https://github.com/debpalash/VoiceStudio",
            "hint": "Install VoiceStudio, open it once, then use Voice Studio in Citadel. Set CITADEL_VOICESTUDIO to the .exe path if needed.",
            "mcp": mcp_url(),
        }
    try:
        subprocess.Popen([exe], cwd=str(Path(exe).parent), close_fds=(os.name != "nt"))
    except Exception as exc:
        return {"ok": False, "error": f"Failed to launch VoiceStudio: {exc}", "executable": exe}

    for _ in range(40):
        time.sleep(0.5)
        h = health()
        if h.get("running"):
            return {"ok": True, "launched": True, "executable": exe, **h}
    return {
        "ok": True,
        "launched": True,
        "executable": exe,
        "running": False,
        "note": "Process started; API not answering yet. Open VoiceStudio window and wait for models to load.",
        "mcp": mcp_url(),
    }


def _out_dir() -> Path:
    try:
        import citadel_workspace as cw

        d = cw.workspace_dir() / "VoiceStudio-Output"
    except Exception:
        d = Path(citadel_paths.install_root()) / "workspace" / "VoiceStudio-Output"
    d.mkdir(parents=True, exist_ok=True)
    return d


def generate_speech(
    text: str,
    *,
    voice: str = "alloy",
    format: str = "mp3",
    filename: Optional[str] = None,
) -> dict[str, Any]:
    """TTS via VoiceStudio OpenAI-compatible endpoint. Saves under workspace."""
    text = (text or "").strip()
    if not text:
        return {"ok": False, "error": "Empty text"}
    h = health()
    if not h.get("running"):
        return {
            "ok": False,
            "error": "VoiceStudio is not running. Open Voice Studio from Citadel or launch VoiceStudio first.",
            "health": h,
        }
    body = {
        "model": "tts-1",
        "voice": voice or "alloy",
        "input": text[:8000],
        "response_format": format if format in {"mp3", "wav", "opus", "aac", "flac"} else "mp3",
    }
    try:
        raw, ctype = _http_bytes("POST", "/v1/audio/speech", body, timeout=180.0)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:500]
        return {"ok": False, "error": f"HTTP {exc.code}: {err_body}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}

    ext = "mp3" if "mpeg" in ctype or body["response_format"] == "mp3" else body["response_format"]
    safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in (filename or f"speech_{int(time.time())}"))[:80]
    out = _out_dir() / f"{safe}.{ext}"
    out.write_bytes(raw)
    return {
        "ok": True,
        "path": str(out),
        "bytes": len(raw),
        "voice": voice,
        "format": ext,
        "source": "voicestudio",
    }


def generate_sfx(
    description: str,
    *,
    intensity: str = "medium",
    filename: Optional[str] = None,
) -> dict[str, Any]:
    """Generate a short sound-effect style clip via VoiceStudio TTS prompt.

    True sample-based SFX models are optional upstream; this uses a tight
    onomatopoeia / Foley-style speech prompt so agents can still produce
    usable game SFX wav/mp3 into the workspace.
    """
    description = (description or "").strip()
    if not description:
        return {"ok": False, "error": "Empty SFX description"}

    intensity = (intensity or "medium").lower()
    style = {
        "soft": "soft, quiet, subtle, short",
        "medium": "clear, punchy, short",
        "loud": "loud, impactful, dramatic, short",
    }.get(intensity, "clear, punchy, short")

    prompt = (
        f"[sound effect only, no words, no narration] "
        f"Foley SFX: {description}. Style: {style}. "
        f"One short clip under two seconds."
    )
    result = generate_speech(prompt, voice="alloy", format="mp3", filename=filename or f"sfx_{int(time.time())}")
    if result.get("ok"):
        result["kind"] = "sfx"
        result["description"] = description
        result["intensity"] = intensity
        result["note"] = (
            "Generated through VoiceStudio TTS as Foley-style SFX. "
            "For sample-accurate SFX libraries, import into your DAW or Roblox SoundService."
        )
    return result


def status() -> dict[str, Any]:
    h = health()
    return {
        "ok": True,
        "product": "VoiceStudio",
        "running": bool(h.get("running")),
        "port": DEFAULT_PORT,
        "api": f"{BASE}/v1",
        "mcp": mcp_url(),
        "executable": find_voicestudio_exe(),
        "output_dir": str(_out_dir()),
        "install_url": "https://voicestudio.sh",
        "upstream": "https://github.com/debpalash/VoiceStudio",
        "health": h,
    }
