# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Voice Studio (2.4.0) — original built-in voice studio.

Inspired by the feature set of upstream open-source voice studios
(voice cloning/design, narration batching, local engines, MCP access),
but every line here is original Citadel code: no upstream code, models
or binaries are vendored (upstream VoiceStudio is AGPL-3.0; see
REBRAND-NOTES.md). Engines are whatever TTS the user's machine already
has — Piper (offline neural), Edge TTS (online neural), or the OS
system voice (SAPI / say / espeak-ng / festival / flite).

Every action (generate, batch, record, import, rename, tag, delete,
voice-design match) writes a journal log line naming the part, e.g.
"🎙 AI generated part 'GoblinWarning' with Piper (en_US-lessac-medium) ·
platforms 18 words · 6.4s · 312 KB". Agents reach the same functions
through citadel_mcp_server.py tools.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path
from typing import Any

import citadel_workspace as cw

AUDIO_EXTS = {".wav", ".mp3", ".ogg", ".webm", ".m4a", ".aiff", ".flac"}
TAGS = ["VO", "NPC", "SFX", "Music", "System", "Untagged"]

# Original preset catalog. Piper voice filenames are the well-known public
# piper-voices names the user downloads into the voices folder; edge/system
# voices map the same character onto neural/system voices.
PRESETS: list[dict[str, Any]] = [
    {"id": "narrator", "name": "🎙 Narrator", "describe": "deep warm storyteller voice",
     "piper": "en_US-lessac-medium", "edge": "en-US-ChristopherNeural", "system": "default", "rate": 0.95, "pitch": 0},
    {"id": "newsreader", "name": "📰 Newsreader", "describe": "clear professional news presenter",
     "piper": "en_US-amy-medium", "edge": "en-US-AriaNeural", "system": "default", "rate": 1.05, "pitch": 0},
    {"id": "shopkeeper", "name": "🧙 Shopkeeper", "describe": "cheerful friendly shopkeeper, slightly older",
     "piper": "en_GB-alan-medium", "edge": "en-GB-RyanNeural", "system": "default", "rate": 1.1, "pitch": 2},
    {"id": "goblin", "name": "👺 Goblin", "describe": "fast squeaky high-pitched goblin",
     "piper": "en_US-amy-medium", "edge": "en-US-EricNeural", "system": "en+m7", "rate": 1.45, "pitch": 28},
    {"id": "villain", "name": "😈 Villain", "describe": "dark slow menacing villain",
     "piper": "en_GB-northern_english_male-medium", "edge": "en-GB-RyanNeural", "system": "en+m1", "rate": 0.82, "pitch": -18},
    {"id": "princess", "name": "👑 Royal", "describe": "bright royal princess, elegant and clear",
     "piper": "en_US-amy-medium", "edge": "en-US-AnaNeural", "system": "default", "rate": 1.0, "pitch": 6},
    {"id": "grandma", "name": "👵 Grandma", "describe": "kind slow grandmother voice",
     "piper": "en_GB-alan-medium", "edge": "en-GB-SoniaNeural", "system": "default", "rate": 0.85, "pitch": 4},
    {"id": "kid", "name": "🧒 Kid", "describe": "excited child voice, very high and fast",
     "piper": "en_US-amy-medium", "edge": "en-US-AnaNeural", "system": "en+f3", "rate": 1.3, "pitch": 38},
    {"id": "robot", "name": "🤖 Robot", "describe": "flat robotic computer voice",
     "piper": "en_US-lessac-medium", "edge": "en-US-ChristopherNeural", "system": "en+m7", "rate": 0.9, "pitch": 10},
    {"id": "hero", "name": "🦸 Hero", "describe": "confident heroic adventurer",
     "piper": "en_US-lessac-medium", "edge": "en-US-ChristopherNeural", "system": "default", "rate": 1.08, "pitch": -4},
]

_DESIGN_RULES = [
    (("goblin", "squeak", "gremlin", "high-pitched fast", "maniac"), "goblin", "fast + high pitch"),
    (("robot", "computer", "android", "flat", "synthetic"), "robot", "flat robotic voice"),
    (("villain", "evil", "dark", "menacing", "demon", "boss"), "villain", "low + slow"),
    (("grandma", "grandmother", "old lady", "elderly", "wise old"), "grandma", "warm + slow"),
    (("kid", "child", "young", "little boy", "little girl", "cute"), "kid", "very high pitch"),
    (("news", "presenter", "reporter", "announcer"), "newsreader", "clear broadcast delivery"),
    (("shop", "merchant", "innkeeper", "friendly", "cheerful"), "shopkeeper", "cheerful + friendly"),
    (("princess", "royal", "queen", "elegant", "noble lady"), "princess", "bright + elegant"),
    (("hero", "adventure", "warrior", "brave", "knight"), "hero", "confident + heroic"),
    (("narrator", "story", "deep", "warm", "male", "man", "old man"), "narrator", "deep + warm"),
    (("female", "woman", "lady", "girl"), "newsreader", "clear female voice"),
]


def design_voice(description: str) -> dict[str, Any]:
    """Describe-a-voice: map free text to a preset (original heuristic)."""
    text = str(description or "").lower()
    for keywords, preset_id, why in _DESIGN_RULES:
        if any(k in text for k in keywords):
            preset = next(p for p in PRESETS if p["id"] == preset_id)
            return {"ok": True, "preset": preset, "matched": why, "description": description}
    return {"ok": True, "preset": PRESETS[0], "matched": "default narrator", "description": description}


# ---------------------------------------------------------------- dirs/index
def _audio_dir() -> Path:
    d = cw.workspace_dir() / "AudioLab" / "Generated"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _voices_dir() -> Path:
    d = cw.workspace_dir() / "AudioLab" / "Voices"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _index_path() -> Path:
    return _audio_dir() / "parts.json"


def _load_index() -> dict[str, Any]:
    try:
        data = json.loads(_index_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_index(index: dict[str, Any]) -> None:
    path = _index_path()
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def _slug(name: str, fallback: str = "Part") -> str:
    slug = re.sub(r"[^A-Za-z0-9 _-]+", "", str(name or "")).strip().replace(" ", "")
    slug = re.sub(r"[_\-\s]+", "-", slug).strip("-")[:48]
    return slug or fallback


def _auto_name(text: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", str(text or ""))
    base = "".join(w.capitalize() for w in words[:4]) or "Clip"
    return _slug(base)


def _unique_name(base: str, ext: str = ".wav") -> str:
    existing = {p.stem.casefold() for p in _audio_dir().iterdir() if p.is_file()}
    name, n = base, 2
    while name.casefold() in existing:
        name = f"{base}-{n}"
        n += 1
    return name


def _log(action: str, part: str, detail: str, actor: str = "voice-studio") -> dict[str, Any]:
    message = f"🎙 {action} part '{part}' — {detail}"
    entry: dict[str, Any] = {"action": action, "part": part, "detail": detail, "message": message,
                             "at": int(time.time()), "actor": actor}
    try:
        cw.append_journal(message, actor=actor, kind="voice")
    except Exception:
        pass  # journal is best-effort; the API response also carries the log line
    return entry


def _duration(path: Path) -> float | None:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate() or 1
                return round(frames / rate, 2)
        except Exception:
            return None
    return None


def _register(path: Path, meta: dict[str, Any]) -> None:
    index = _load_index()
    index[path.name] = {**meta, "file": path.name, "createdAt": int(time.time()),
                        "bytes": path.stat().st_size if path.exists() else 0,
                        "durationSec": _duration(path)}
    _save_index(index)


# ---------------------------------------------------------------- engines
def _piper_bin() -> str | None:
    configured = os.environ.get("CITADEL_PIPER_BIN") or ""
    for cand in [configured, shutil.which("piper"), shutil.which("piper.exe")]:
        if cand and Path(cand).is_file():
            return str(Path(cand))
    return None


def _piper_voice_dirs() -> list[Path]:
    dirs = []
    for env in ("CITADEL_PIPER_VOICES",):
        if os.environ.get(env):
            dirs.append(Path(os.environ[env]).expanduser())
    home = Path.home()
    dirs += [_voices_dir(), cw.workspace_dir() / "AudioLab" / "piper-voices",
             home / ".local" / "share" / "piper" / "voices", home / "piper-voices"]
    return [d for d in dirs if d.is_dir()]


def _piper_voices() -> list[dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for directory in _piper_voice_dirs():
        for onnx in sorted(directory.glob("*.onnx")):
            if onnx.name.endswith(".onnx.json"):
                continue
            config = onnx.with_suffix(".onnx.json") if onnx.with_suffix(".onnx.json").exists() else None
            if config is None and (directory / (onnx.name + ".json")).is_file():
                config = directory / (onnx.name + ".json")
            found[onnx.stem] = {"id": onnx.stem, "model": str(onnx),
                                "config": str(config) if config else "", "ready": bool(config)}
    # Presets whose piper voice is not downloaded yet are listed as missing.
    wanted = {p["piper"] for p in PRESETS}
    for voice_id in sorted(wanted - set(found)):
        found[voice_id] = {"id": voice_id, "model": "", "config": "", "ready": False, "missing": True}
    return sorted(found.values(), key=lambda v: v["id"])


def _edge_available() -> bool:
    return bool(shutil.which("edge-tts")) or _run_module_available("edge_tts")


def _run_module_available(name: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(name) is not None


def _system_engine() -> str | None:
    if sys.platform == "win32":
        return "sapi"
    if sys.platform == "darwin":
        return "say"
    for cand in ("espeak-ng", "espeak", "festival", "flite"):
        if shutil.which(cand):
            return cand
    return None


def discover_engines() -> dict[str, Any]:
    piper_bin = _piper_bin()
    voices = _piper_voices() if piper_bin else _piper_voices()
    ready_voices = [v for v in voices if v.get("ready")]
    edge = _edge_available()
    system = _system_engine()
    engines = [
        {"id": "piper", "name": "Piper (offline neural)", "available": bool(piper_bin),
         "detail": piper_bin or "install piper-tts and drop voices into AudioLab/Voices",
         "voices_ready": len(ready_voices)},
        {"id": "edge", "name": "Edge TTS (online neural)", "available": edge,
         "detail": "pip install edge-tts" if not edge else "ready"},
        {"id": "system", "name": "System voice", "available": bool(system),
         "detail": system or "no system TTS found (SAPI/say/espeak)"},
    ]
    available = [e["id"] for e in engines if e["available"]]
    return {"ok": True, "engines": engines, "auto_engine": available[0] if available else None,
            "piper_voices": voices, "presets": PRESETS, "tags": TAGS,
            "voices_dir": str(_voices_dir()),
            "hint": ("Put .onnx + .onnx.json voice files in AudioLab/Voices for offline Piper voices."
                     if not ready_voices else "")}


def _run(cmd: list[str], stdin_text: str | None = None, timeout: float = 180.0) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, input=stdin_text, capture_output=True, text=True,
                          timeout=timeout, shell=False)


def _gen_piper(text: str, out: Path, voice_id: str, rate: float) -> None:
    binary = _piper_bin()
    if not binary:
        raise FileNotFoundError("Piper is not installed (set CITADEL_PIPER_BIN or install piper-tts).")
    voices = {v["id"]: v for v in _piper_voices() if v.get("ready")}
    voice = voices.get(voice_id) or next(iter(voices.values()), None)
    if not voice:
        raise FileNotFoundError("No ready Piper voice (.onnx + .onnx.json) in AudioLab/Voices.")
    cmd = [binary, "--model", voice["model"], "--output_file", str(out)]
    if voice.get("config"):
        cmd += ["--config", voice["config"]]
    length_scale = round(1.0 / max(0.3, rate), 3) if rate else 1.0
    if length_scale != 1.0:
        cmd += ["--length-scale", str(length_scale)]
    proc = _run(cmd, stdin_text=text)
    if proc.returncode != 0:
        raise RuntimeError(f"Piper failed: {(proc.stderr or proc.stdout or '')[-400:]}")


def _gen_edge(text: str, out: Path, voice_id: str, rate: float, pitch: int) -> None:
    rate_pct = int(round((max(0.3, rate) - 1.0) * 100))
    cmd = [sys.executable, "-m", "edge_tts", "--voice", voice_id or "en-US-ChristopherNeural",
           "--rate", f"{rate_pct:+d}%", "--pitch", f"{int(pitch):+d}Hz",
           "--write-media", str(out)]
    if not _run_module_available("edge_tts") and shutil.which("edge-tts"):
        cmd = ["edge-tts", "--voice", voice_id or "en-US-ChristopherNeural",
               "--rate", f"{rate_pct:+d}%", "--pitch", f"{int(pitch):+d}Hz", "--write-media", str(out)]
    # edge-tts reads --text; pass via stdin file arg is not supported, use --text with full string
    cmd += ["--text", text[:4000]]
    proc = _run(cmd)
    if proc.returncode != 0:
        raise RuntimeError(f"Edge TTS failed: {(proc.stderr or proc.stdout or '')[-400:]}")


def _gen_system(text: str, out: Path, voice_id: str, rate: float, pitch: int) -> None:
    kind = _system_engine()
    if kind == "sapi":
        script = (
            "Add-Type -AssemblyName System.Speech; "
            "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
            f"$s.Rate = {max(-10, min(10, int(round((rate - 1) * 10))))}; "
            "$s.SetOutputToWaveFile($args[0]); $s.Speak($args[1]); $s.Dispose()"
        )
        proc = _run(["powershell", "-NoProfile", "-Command", script, str(out), text], timeout=120)
        if proc.returncode != 0:
            raise RuntimeError(f"System voice (SAPI) failed: {(proc.stderr or '')[-400:]}")
        return
    if kind == "say":
        out_aiff = out.with_suffix(".aiff")
        cmd = ["say", "-o", str(out_aiff), "-r", str(int(175 * rate))]
        if voice_id and voice_id != "default":
            cmd += ["-v", voice_id]
        proc = _run(cmd, stdin_text=text)
        if proc.returncode != 0:
            raise RuntimeError(f"say failed: {(proc.stderr or '')[-400:]}")
        out_aiff.replace(out)  # keep .wav name; macOS `say` aiff-in-wav plays in most players
        return
    if kind in ("espeak-ng", "espeak"):
        binary = shutil.which(kind)
        cmd = [binary, "-w", str(out), "-s", str(int(175 * rate)), "-p", str(max(0, min(99, 50 + int(pitch))))]
        if voice_id and voice_id != "default":
            cmd += ["-v", voice_id]
        proc = _run(cmd, stdin_text=text)
        if proc.returncode != 0:
            raise RuntimeError(f"{kind} failed: {(proc.stderr or '')[-400:]}")
        return
    if kind == "flite":
        proc = _run(["flite", "-t", text[:4000], "-o", str(out)])
        if proc.returncode != 0:
            raise RuntimeError(f"flite failed: {(proc.stderr or '')[-400:]}")
        return
    if kind == "festival":
        proc = _run(["text2wave", "-o", str(out)], stdin_text=text)
        if proc.returncode != 0:
            raise RuntimeError(f"text2wave failed: {(proc.stderr or '')[-400:]}")
        return
    raise FileNotFoundError("No system TTS engine found on this machine.")


def _generate_one(text: str, name: str, engine: str, voice: str, rate: float, pitch: int,
                  preset_id: str, actor: str) -> dict[str, Any]:
    engines = discover_engines()
    order = [engine] if engine and engine != "auto" else [e["id"] for e in engines["engines"] if e["available"]]
    if not order:
        raise RuntimeError("No voice engine available. Install Piper (+ a voice), edge-tts, or espeak-ng — see Voice Studio hints.")
    preset = next((p for p in PRESETS if p["id"] == preset_id), None)
    errors: list[str] = []
    for eng in order:
        ext = ".mp3" if eng == "edge" else ".wav"
        part_base = _unique_name(_slug(name or _auto_name(text)), ext)
        out = _audio_dir() / (part_base + ext)
        try:
            if eng == "piper":
                _gen_piper(text, out, voice or (preset["piper"] if preset else ""), rate)
            elif eng == "edge":
                _gen_edge(text, out, voice or (preset["edge"] if preset else ""), rate, pitch)
            else:
                _gen_system(text, out, voice or (preset["system"] if preset else ""), rate, pitch)
        except Exception as exc:
            errors.append(f"{eng}: {exc}")
            continue
        if not out.is_file() or out.stat().st_size < 100:
            errors.append(f"{eng}: produced no audio file")
            continue
        words = len(text.split())
        used_voice = voice or (preset["id"] if preset else "default")
        _register(out, {"tag": "VO", "engine": eng, "voice": used_voice, "preset": preset_id or "",
                        "source": actor, "textPreview": text[:160], "words": words})
        log = _log("🎙 generated", out.stem,
                   f"{actor} · {eng} ({used_voice}) · {words} words · {_duration(out) or '?'}s · "
                   f"{round(out.stat().st_size / 1024)} KB · \"{text[:60].strip()}…\"", actor=actor)
        return {"ok": True, "part": out.stem, "file": out.name, "engine": eng, "voice": used_voice,
                "bytes": out.stat().st_size, "durationSec": _duration(out), "words": words, "log": log}
    raise RuntimeError("All voice engines failed — " + " | ".join(errors)[:600])


def generate(payload: dict[str, Any]) -> dict[str, Any]:
    """Generate one part, or a batch when `lines` is given. Always logs."""
    actor = str(payload.get("actor") or "user").strip() or "user"
    label = "🤖 AI" if actor not in ("user", "voice-studio") else "You"
    actor_label = f"{label} ({actor})" if actor not in ("user", "voice-studio") else "You"
    engine = str(payload.get("engine") or "auto")
    voice = str(payload.get("voice") or "")
    preset_id = str(payload.get("preset") or "")
    rate = float(payload.get("rate") or 0) or None
    pitch = int(payload.get("pitch") or 0)
    preset = next((p for p in PRESETS if p["id"] == preset_id), None)
    if preset:
        rate = rate or float(preset.get("rate") or 1.0)
        if not payload.get("pitch"):
            pitch = int(preset.get("pitch") or 0)
    rate = float(rate or 1.0)
    lines = payload.get("lines")
    if isinstance(lines, list) and lines:
        base = _slug(str(payload.get("name") or "Narration"))
        results = []
        for i, line in enumerate(lines, 1):
            text = str(line or "").strip()
            if not text:
                continue
            results.append(_generate_one(text, f"{base}-{i:02d}", engine, voice, rate, pitch, preset_id, actor_label))
        log = _log("📚 batch-generated", base, f"{actor_label} · {len(results)} parts", actor=actor)
        return {"ok": True, "batch": True, "parts": results, "count": len(results), "log": log}
    text = str(payload.get("text") or "").strip()
    if not text:
        raise ValueError("text is required")
    name = str(payload.get("name") or "") or _auto_name(text)
    return _generate_one(text[:8000], name, engine, voice, rate, pitch, preset_id, actor_label)


# ---------------------------------------------------------------- parts CRUD
def list_parts() -> dict[str, Any]:
    index = _load_index()
    parts = []
    for path in sorted(_audio_dir().iterdir(), key=lambda p: p.stat().st_mtime if p.exists() else 0, reverse=True):
        if not path.is_file() or path.suffix.lower() not in AUDIO_EXTS or path.name == "parts.json":
            continue
        meta = index.get(path.name, {})
        parts.append({"name": path.stem, "file": path.name, "tag": meta.get("tag") or "Untagged",
                      "engine": meta.get("engine") or "imported", "voice": meta.get("voice") or "",
                      "source": meta.get("source") or "file", "bytes": path.stat().st_size,
                      "durationSec": meta.get("durationSec") or _duration(path),
                      "textPreview": meta.get("textPreview") or "", "createdAt": meta.get("createdAt")})
    return {"ok": True, "parts": parts, "tags": TAGS}


def _safe_part_path(filename: str) -> Path:
    name = Path(str(filename or "")).name
    if not name or Path(name).suffix.lower() not in AUDIO_EXTS:
        raise ValueError("Unknown audio part.")
    path = (_audio_dir() / name).resolve()
    if _audio_dir().resolve() not in path.parents or not path.is_file():
        raise ValueError("Audio part not found.")
    return path


def part_file(filename: str) -> Path:
    return _safe_part_path(filename)


def _decode_upload(name: str, data_b64: str) -> tuple[str, bytes]:
    raw = str(data_b64 or "")
    if "," in raw and raw.lstrip().startswith("data:"):
        raw = raw.split(",", 1)[1]
    try:
        data = base64.b64decode(raw, validate=False)
    except Exception as exc:
        raise ValueError(f"audio data is not valid base64: {exc}") from exc
    if not data or len(data) > 25 * 1024 * 1024:
        raise ValueError("audio is empty or larger than 25 MB")
    ext = Path(str(name or "")).suffix.lower()
    if ext not in AUDIO_EXTS:
        # sniff common containers
        if data[:4] == b"RIFF":
            ext = ".wav"
        elif data[:3] == b"ID3" or data[:2] in (b"\xff\xfb", b"\xff\xf3"):
            ext = ".mp3"
        elif data[:4] == b"OggS":
            ext = ".ogg"
        elif data[:4] in (b"\x1a\x45\xdf\xa3",):
            ext = ".webm"
        else:
            ext = ".wav"
    return ext, data


def save_upload(payload: dict[str, Any], source: str) -> dict[str, Any]:
    name = str(payload.get("name") or "Recording")
    ext, data = _decode_upload(name, str(payload.get("data") or payload.get("dataUrl") or ""))
    base = _unique_name(_slug(Path(name).stem or source), ext)
    out = _audio_dir() / (base + ext)
    out.write_bytes(data)
    _register(out, {"tag": str(payload.get("tag") or "Untagged"), "engine": source,
                    "voice": "", "source": source, "textPreview": str(payload.get("text") or "")[:160]})
    actor = str(payload.get("actor") or source)
    log = _log(f"{'🎤 recorded' if source == 'record' else '📥 imported'}", out.stem,
               f"{actor} · {round(len(data) / 1024)} KB · {_duration(out) or '?'}s", actor=actor)
    return {"ok": True, "part": out.stem, "file": out.name, "bytes": len(data),
            "durationSec": _duration(out), "log": log}


def rename_part(payload: dict[str, Any]) -> dict[str, Any]:
    old = _safe_part_path(str(payload.get("file") or payload.get("old") or ""))
    new_base = _unique_name(_slug(str(payload.get("new") or payload.get("name") or old.stem)), old.suffix)
    new_path = _audio_dir() / (new_base + old.suffix)
    old.replace(new_path)
    index = _load_index()
    meta = index.pop(old.name, {})
    meta["file"] = new_path.name
    index[new_path.name] = meta
    _save_index(index)
    actor = str(payload.get("actor") or "user")
    log = _log("✏️ renamed", new_path.stem, f"{actor} renamed '{old.stem}' → '{new_path.stem}'", actor=actor)
    return {"ok": True, "part": new_path.stem, "file": new_path.name, "log": log}


def delete_part(payload: dict[str, Any]) -> dict[str, Any]:
    path = _safe_part_path(str(payload.get("file") or payload.get("name") or ""))
    stem = path.stem
    path.unlink()
    index = _load_index()
    index.pop(path.name, None)
    _save_index(index)
    actor = str(payload.get("actor") or "user")
    log = _log("🗑 deleted", stem, f"{actor} deleted the part", actor=actor)
    return {"ok": True, "part": stem, "log": log}


def tag_part(payload: dict[str, Any]) -> dict[str, Any]:
    path = _safe_part_path(str(payload.get("file") or payload.get("name") or ""))
    tag = str(payload.get("tag") or "Untagged")
    if tag not in TAGS:
        tag = "Untagged"
    index = _load_index()
    meta = index.get(path.name, {"file": path.name, "tag": tag})
    meta["tag"] = tag
    index[path.name] = meta
    _save_index(index)
    actor = str(payload.get("actor") or "user")
    log = _log("🏷 tagged", path.stem, f"{actor} tagged it {tag}", actor=actor)
    return {"ok": True, "part": path.stem, "tag": tag, "log": log}


def recent_logs(limit: int = 40) -> dict[str, Any]:
    """Voice journal entries, newest first (state events store actor/kind)."""
    try:
        state = cw.get_state()
        events = [e for e in (state.get("events") or []) if e.get("kind") == "voice"]
        # state events are stored newest-first already
        return {"ok": True, "logs": events[: max(1, min(120, int(limit or 40))) ]}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "logs": []}
