# SPDX-License-Identifier: GPL-3.0-or-later
"""Effort / Continuous / self-train runtime layered on local_agent."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import agent_modes
import polyglot_langs

ROOT = Path(__file__).resolve().parent
_last_run: dict[str, Any] = {"goal": "", "transcript": "", "outcome": ""}


def enhance_status(payload: dict[str, Any]) -> dict[str, Any]:
    payload = dict(payload or {})
    payload["modes"] = agent_modes.modes_payload()
    payload["languages"] = polyglot_langs.languages_payload().get("languages", [])
    payload["memory"] = {
        "skills": agent_modes.list_learned_skills(ROOT),
        "note": "Self-train stores skills under data/local_memory (not weight fine-tuning).",
    }
    payload["last_run"] = {"goal": _last_run.get("goal", ""), "outcome": _last_run.get("outcome", "")}
    tools = list(payload.get("tools") or [])
    extra = [
        {"id": "memory.recall", "desc": "Recall learned local skills/episodes."},
        {"id": "memory.train", "desc": "Synthesize a skill from the last run."},
    ]
    ids = {t.get("id") for t in tools}
    for t in extra:
        if t["id"] not in ids:
            tools.append(t)
    payload["tools"] = tools
    return payload


def enhanced_system_prompt(base: str, user_text: str) -> str:
    langs = polyglot_langs.detect_languages(user_text)
    lang_block = polyglot_langs.pack_prompt(langs)
    memories = agent_modes.recall_memories(user_text, ROOT, limit=4)
    mem_block = ""
    if memories:
        mem_block = "\nRelevant learned memory:\n" + "\n---\n".join(m.get("excerpt", "")[:500] for m in memories)
    return (
        base
        + "\nYou are polyglot: Luau, Lua, Python, C++, JS/TS, HTML/CSS, SQL, GLSL, shell.\n"
        + "In Continuous mode iterate until [[DONE]].\n"
        + lang_block
        + "\n"
        + mem_block
    )


def chat_with_modes(local_agent_mod, model: str, messages: list, effort: str = "medium", run_mode: str = "once") -> dict[str, Any]:
    effort = agent_modes.normalize_effort(effort)
    run_mode = agent_modes.normalize_run_mode(run_mode)
    cfg = agent_modes.effort_config(effort)

    user_text = ""
    for m in reversed(messages or []):
        if m.get("role") == "user" and m.get("content"):
            user_text = m["content"]
            break

    # First pass uses base chat tool loop with expanded rounds
    result = local_agent_mod.chat(model, messages, max_tool_rounds=int(cfg["max_tool_rounds"]))
    if not result.get("ok"):
        return result

    final = (result.get("message") or {}).get("content") or ""
    thinking = list(result.get("thinking") or [])
    thinking.append(f"effort={effort} run_mode={run_mode}")
    transcript = [final]

    outer = int(cfg["max_outer_loops"]) if run_mode in ("continuous", "debug", "research") else 1
    msgs = list(messages or [])
    msgs.append({"role": "assistant", "content": final})

    for step in range(1, outer):
        if agent_modes.continuous_stop_signal(final):
            thinking.append("[[DONE]] detected")
            break
        nudge = agent_modes.continuous_prompt_addon(run_mode, effort, step + 1, outer)
        msgs.append({"role": "user", "content": nudge + "\nContinue. If finished end with [[DONE]]."})
        more = local_agent_mod.chat(model, msgs, max_tool_rounds=int(cfg["max_tool_rounds"]))
        if not more.get("ok"):
            break
        final = (more.get("message") or {}).get("content") or ""
        transcript.append(final)
        thinking.extend(more.get("thinking") or [])
        if more.get("tools"):
            result.setdefault("tools", []).extend(more["tools"])
        msgs.append({"role": "assistant", "content": final})

    _last_run["goal"] = user_text[:500]
    _last_run["transcript"] = "\n\n".join(transcript)[-12000:]
    _last_run["outcome"] = "done" if agent_modes.continuous_stop_signal(final) else "partial"
    try:
        agent_modes.save_episode(_last_run["goal"], _last_run["transcript"], _last_run["outcome"], ROOT)
    except Exception:
        pass

    result["message"] = {"role": "assistant", "content": final}
    result["thinking"] = thinking
    result["effort"] = effort
    result["run_mode"] = run_mode
    result["stopped"] = agent_modes.continuous_stop_signal(final)
    return result


def train_from_last(local_agent_mod) -> dict[str, Any]:
    if not _last_run.get("transcript"):
        return {"ok": False, "error": "No completed run to train from yet."}

    def simple_chat(messages):
        r = local_agent_mod.chat("qwen2.5-coder:1.5b", messages, max_tool_rounds=0)
        if not r.get("ok"):
            # try any installed
            for m in local_agent_mod.list_installed_models():
                r = local_agent_mod.chat(m.get("id") or "", messages, max_tool_rounds=0)
                if r.get("ok"):
                    break
        return ((r.get("message") or {}).get("content") or "")

    return agent_modes.synthesize_skill(simple_chat, _last_run.get("goal", ""), _last_run.get("transcript", ""), ROOT)


def patch_local_agent(local_agent_mod) -> None:
    """Monkeypatch status + POST chat/train after local_agent.apply()."""
    if getattr(local_agent_mod, "_citadel_runtime_patched", False):
        return

    orig_status = local_agent_mod.status_payload

    def status_payload():
        return enhance_status(orig_status())

    local_agent_mod.status_payload = status_payload

    # Re-bind HTTP hooks by re-applying with wrappers — patch apply's handler if present
    try:
        import app as app_mod
    except Exception:
        local_agent_mod._citadel_runtime_patched = True
        return

    handler = None
    for name in dir(app_mod):
        obj = getattr(app_mod, name)
        if isinstance(obj, type) and hasattr(obj, "do_POST") and hasattr(obj, "do_GET"):
            handler = obj
            break
    if handler is None:
        local_agent_mod._citadel_runtime_patched = True
        return

    orig_get = handler.do_GET
    orig_post = handler.do_POST

    def _json(self, code, payload):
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

    def _read_json(self):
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
            if path in ("/api/local/status", "/api/local/models", "/api/local/tools"):
                return orig_get(self)
            if path == "/api/local/modes":
                return _json(self, 200, agent_modes.modes_payload())
            if path == "/api/local/languages":
                return _json(self, 200, polyglot_langs.languages_payload())
            if path == "/api/local/memory":
                return _json(self, 200, {"ok": True, "skills": agent_modes.list_learned_skills(ROOT)})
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
            if path == "/api/local/chat":
                body = _read_json(self)
                model = str(body.get("model") or "qwen2.5-coder:1.5b")
                messages = body.get("messages") if isinstance(body.get("messages"), list) else []
                effort = str(body.get("effort") or "medium")
                run_mode = str(body.get("run_mode") or body.get("mode") or "once")
                return _json(self, 200, chat_with_modes(local_agent_mod, model, messages, effort, run_mode))
            if path == "/api/local/train":
                return _json(self, 200, train_from_last(local_agent_mod))
        except Exception as exc:
            try:
                return _json(self, 500, {"ok": False, "error": str(exc)})
            except Exception:
                pass
        return orig_post(self)

    handler.do_GET = do_GET
    handler.do_POST = do_POST
    local_agent_mod._citadel_runtime_patched = True
