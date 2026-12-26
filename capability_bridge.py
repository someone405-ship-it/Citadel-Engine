# SPDX-License-Identifier: GPL-3.0-or-later
"""Unified capability bridge — one API surface for Studio, Sculta, OpenSidian, skills, memory."""
from __future__ import annotations

import json
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent


def _safe(fn, *args, **kwargs):
    try:
        return {"ok": True, "data": fn(*args, **kwargs)}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "trace": traceback.format_exc()[-800:]}


def feature_matrix() -> dict[str, Any]:
    """Everything the app can do — for UI + agents."""
    return {
        "ok": True,
        "version": _version(),
        "surfaces": [
            {"id": "single_agent", "name": "Single Agent", "group": "Agents", "status": "ready",
             "desc": "One cloud AI tab drives Studio + skills."},
            {"id": "dual_agent", "name": "Dual Agent", "group": "Agents", "status": "ready",
             "desc": "Architect + Builder tabs with relay gate."},
            {"id": "local_chat", "name": "Local Chat", "group": "Agents", "status": "ready",
             "desc": "Ollama models with effort, continuous, self-train."},
            {"id": "effort_modes", "name": "Effort Low→Max", "group": "Agents", "status": "ready",
             "desc": "Claude-style thoroughness budgets for local runs."},
            {"id": "continuous", "name": "Continuous Mode", "group": "Agents", "status": "ready",
             "desc": "Outer loop until [[DONE]] or max steps."},
            {"id": "studio_mcp", "name": "Roblox Studio MCP", "group": "Studio", "status": "ready",
             "desc": "Scripts, hierarchy, playtest bridge."},
            {"id": "sculta", "name": "Sculta Live 3D", "group": "Geometry", "status": "ready",
             "desc": "Parametric geometry + viewport."},
            {"id": "opensidian", "name": "OpenSidian", "group": "Memory", "status": "ready",
             "desc": "Vault notes, graph, search."},
            {"id": "skills", "name": "Skills Library", "group": "Skills", "status": "ready",
             "desc": "Roblox + polyglot + continuous skills."},
            {"id": "self_train", "name": "Self-Train Memory", "group": "Training", "status": "ready",
             "desc": "Skill synthesis from successful runs."},
            {"id": "polyglot", "name": "Polyglot Languages", "group": "Coding", "status": "ready",
             "desc": "Luau, Python, C++, JS/TS, SQL, GLSL, shell…"},
            {"id": "browser_cdp", "name": "Direct Browser CDP", "group": "Connections", "status": "ready",
             "desc": "Claude/ChatGPT without extension."},
            {"id": "cinematic", "name": "Cinematic Startup", "group": "UI", "status": "ready",
             "desc": "Intro video then main shell."},
            {"id": "owner_bubble", "name": "Owner Shout-out", "group": "UI", "status": "ready",
             "desc": "@jason_d3v + Discord."},
            {"id": "forge", "name": "Citadel Forge", "group": "Generation", "status": "ready",
             "desc": "Seeded palettes, quests, loot, wave/economy curves, zone names, archetypes."},
            {"id": "deep_health", "name": "Deep Health", "group": "Connections", "status": "ready",
             "desc": "GET /api/health/deep — files, python, disk, loopback, optional local-AI probes."},
            {"id": "vault_panels", "name": "Vault Panels", "group": "UI", "status": "ready",
             "desc": "Dashboard, templates, knowledge, memory, skill-health, unified modules, doctor."},
            {"id": "opencode_server", "name": "OpenCode AI", "group": "Agents", "status": "ready",
             "desc": "Chat with a local `opencode serve` agent; install Citadel + Studio MCP into opencode.json in one click."},
            {"id": "ai_preview", "name": "AI Preview (Sculta + Vault)", "group": "UI", "status": "ready",
             "desc": "Watch what agents are building in Sculta and how vault notes/scripts connect, with each node's purpose."},
            {"id": "welcome_tour", "name": "Welcome Tour", "group": "UI", "status": "ready",
             "desc": "5-step first-run walkthrough with live Studio detection; replayable from Advanced Hub."},
            {"id": "studio_wait", "name": "Wait for Studio MCP", "group": "Connections", "status": "ready",
             "desc": "POST /api/studio/wait blocks until Roblox Studio + MCP answer (or explains what's missing)."},
            {"id": "update_check", "name": "Update Check", "group": "UI", "status": "ready",
             "desc": "GET /api/update/check — compares VERSION with the latest GitHub release. Downloads nothing."},
            {"id": "builder_badges", "name": "Builder Badges + Sounds", "group": "UI", "status": "ready",
             "desc": "Achievement toasts with confetti, synthesized UI sounds, Konami easter egg."},
            {"id": "daily_challenge", "name": "Forge Daily Challenge", "group": "Generation", "status": "ready",
             "desc": "GET /api/forge/daily — deterministic quest+palette+zones combo for the date."},
            {"id": "session_report", "name": "Session Report Export", "group": "UI", "status": "ready",
             "desc": "GET /api/report/session — Markdown report of activity, task, Sculta, vault, Studio."},
            {"id": "studio_snapshot", "name": "Studio Snapshot", "group": "Studio", "status": "ready",
             "desc": "POST /api/preview/studio captures the Studio viewport into the AI Preview gallery."},
            {"id": "voice_studio", "name": "Voice Studio (built-in)", "group": "Audio", "status": "ready",
             "desc": "Piper/Edge/system TTS, character presets, describe-a-voice, batch narration, mic record + import; citadel_voice_* MCP tools for agents; every action logged by part name."},
            {"id": "advanced_hub", "name": "Advanced Hub", "group": "UI", "status": "ready",
             "desc": "One panel to launch and verify every surface."},
        ],
        "tools": list_tools(),
    }


def _version() -> str:
    try:
        return (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    except Exception:
        return "1.3.0"


def list_tools() -> list[dict[str, str]]:
    return [
        {"id": "skills.list", "desc": "List skills"},
        {"id": "studio.status", "desc": "Studio bridge status"},
        {"id": "sculta.projects", "desc": "Sculta projects"},
        {"id": "sculta.build", "desc": "Build Sculta project"},
        {"id": "opensidian.status", "desc": "OpenSidian status"},
        {"id": "opensidian.search", "desc": "Search vault"},
        {"id": "opensidian.read", "desc": "Read note"},
        {"id": "memory.recall", "desc": "Recall learned skills"},
        {"id": "memory.train", "desc": "Train from last run"},
        {"id": "memory.auto_train", "desc": "Auto-synthesize if outcome=done"},
        {"id": "capabilities.matrix", "desc": "Full feature matrix"},
        {"id": "forge.generate", "desc": "POST /api/forge/generate {kind,seed,params}"},
        {"id": "health.deep", "desc": "GET /api/health/deep?network=1"},
        {"id": "opencode.status", "desc": "GET /api/opencode/status"},
        {"id": "opencode.message", "desc": "POST /api/opencode/message {sessionId,text,images?,model?,agent?}"},
        {"id": "opencode.install_mcp", "desc": "POST /api/opencode/install-mcp"},
        {"id": "studio.wait", "desc": "POST /api/studio/wait {timeout}"},
        {"id": "preview.ai_state", "desc": "GET /api/preview/ai-state"},
        {"id": "vault.connections", "desc": "GET /api/vault/connections"},
        {"id": "voice.generate", "desc": "POST /api/voice/generate {text|lines,name,engine,voice,preset,actor}"},
        {"id": "voice.parts", "desc": "GET /api/voice/parts + /api/voice/log"},
        {"id": "diagnostics.ping", "desc": "Health ping all subsystems"},
    ]


def diagnostics_ping() -> dict[str, Any]:
    out: dict[str, Any] = {"ok": True, "checks": {}}
    # local agent / ollama
    try:
        import local_agent

        st = local_agent.status_payload()
        out["checks"]["ollama"] = {
            "reachable": st.get("ollama_reachable"),
            "installed_models": len(st.get("installed") or []),
        }
    except Exception as exc:
        out["checks"]["ollama"] = {"error": str(exc)}
    # skills
    try:
        import skills_manager

        skills = []
        if hasattr(skills_manager, "list_skills"):
            skills = skills_manager.list_skills() or []
        out["checks"]["skills"] = {"count": len(skills) if isinstance(skills, list) else "ok"}
    except Exception as exc:
        # count markdown skills on disk
        n = len(list((ROOT / "skills").rglob("*.md"))) if (ROOT / "skills").exists() else 0
        out["checks"]["skills"] = {"count": n, "note": str(exc)}
    # memory
    try:
        import agent_modes

        out["checks"]["memory"] = {"learned_skills": len(agent_modes.list_learned_skills(ROOT))}
    except Exception as exc:
        out["checks"]["memory"] = {"error": str(exc)}
    # studio
    try:
        import studio_access

        out["checks"]["studio"] = {"module": True}
        if hasattr(studio_access, "status"):
            out["checks"]["studio"]["status"] = studio_access.status()
    except Exception as exc:
        out["checks"]["studio"] = {"error": str(exc)}
    return out


def dispatch(tool: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    if tool == "capabilities.matrix":
        return feature_matrix()
    if tool == "diagnostics.ping":
        return diagnostics_ping()
    if tool == "memory.auto_train":
        try:
            import citadel_local_runtime
            import local_agent

            return citadel_local_runtime.train_from_last(local_agent)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
    # delegate to local_agent tools when present
    try:
        import local_agent

        if hasattr(local_agent, "_run_tool"):
            return local_agent._run_tool(tool, args)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": False, "error": f"unknown tool: {tool}"}


_APPLIED = False


def apply() -> None:
    global _APPLIED
    if _APPLIED:
        return
    try:
        import app as app_mod
    except Exception:
        return
    handler = None
    for name in dir(app_mod):
        obj = getattr(app_mod, name)
        if isinstance(obj, type) and hasattr(obj, "do_GET") and hasattr(obj, "do_POST"):
            handler = obj
            break
    if handler is None or getattr(handler, "_citadel_cap_patched", False):
        _APPLIED = True
        return

    orig_get = handler.do_GET
    orig_post = handler.do_POST

    def _json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload).encode("utf-8")
        send = getattr(self, "_send_bytes", None)
        if callable(send):
            send(code, raw, "application/json; charset=utf-8")
            return
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except Exception:
            length = 0
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return {}

    def do_GET(self):
        try:
            from urllib.parse import urlparse

            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/api/capabilities":
                return _json(self, 200, feature_matrix())
            if path == "/api/diagnostics/ping":
                return _json(self, 200, diagnostics_ping())
        except Exception as exc:
            try:
                return _json(self, 500, {"ok": False, "error": str(exc)})
            except Exception:
                pass
        return orig_get(self)

    def do_POST(self):
        try:
            from urllib.parse import urlparse

            path = urlparse(self.path).path.rstrip("/") or "/"
            if path == "/api/capabilities/dispatch":
                body = _read_json(self)
                tool = str(body.get("tool") or "")
                args = body.get("args") if isinstance(body.get("args"), dict) else {}
                return _json(self, 200, dispatch(tool, args))
        except Exception as exc:
            try:
                return _json(self, 500, {"ok": False, "error": str(exc)})
            except Exception:
                pass
        return orig_post(self)

    handler.do_GET = do_GET
    handler.do_POST = do_POST
    handler._citadel_cap_patched = True
    _APPLIED = True
