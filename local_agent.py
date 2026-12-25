# SPDX-License-Identifier: GPL-3.0-or-later
"""Local agent (Ollama) bridge for Citadel Engine.

Endpoints (patched onto the desktop HTTP handler):
  GET  /api/local/status
  GET  /api/local/models
  POST /api/local/pull
  POST /api/local/chat
  GET  /api/local/tools
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import urllib.error
import urllib.request
from typing import Any

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_MODELS = [
    {
        "id": "qwen2.5-coder:1.5b",
        "name": "Qwen2.5-Coder 1.5B",
        "size": "~1.0 GB",
        "desc": "Fast local coding model. Good for Luau snippets and Studio helpers.",
        "recommended": True,
    },
    {
        "id": "qwen2.5-coder:3b",
        "name": "Qwen2.5-Coder 3B",
        "size": "~1.9 GB",
        "desc": "Stronger local coder when you have more RAM.",
        "recommended": False,
    },
    {
        "id": "llama3.2:3b",
        "name": "Llama 3.2 3B",
        "size": "~2.0 GB",
        "desc": "General chat + light coding.",
        "recommended": False,
    },
]

_APPLIED = False
_pull_lock = threading.Lock()
_pull_state: dict[str, Any] = {"active": False, "model": "", "status": "", "error": ""}


def _http_json(method: str, url: str, body: dict | None = None, timeout: float = 30.0) -> tuple[int, Any]:
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                return resp.status, json.loads(raw) if raw else {}
            except Exception:
                return resp.status, {"raw": raw}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace") if exc.fp else ""
        try:
            return exc.code, json.loads(raw) if raw else {"error": str(exc)}
        except Exception:
            return exc.code, {"error": str(exc), "raw": raw}
    except Exception as exc:
        return 0, {"error": str(exc)}


def ollama_reachable() -> bool:
    code, _ = _http_json("GET", f"{OLLAMA_HOST}/api/tags", timeout=2.5)
    return code == 200


def list_installed_models() -> list[dict[str, Any]]:
    code, data = _http_json("GET", f"{OLLAMA_HOST}/api/tags", timeout=5.0)
    if code != 200 or not isinstance(data, dict):
        return []
    out = []
    for m in data.get("models") or []:
        name = m.get("name") or m.get("model") or ""
        if not name:
            continue
        out.append(
            {
                "id": name,
                "name": name,
                "size": m.get("size"),
                "modified": m.get("modified_at") or m.get("modified"),
                "installed": True,
            }
        )
    return out


def model_installed(model_id: str) -> bool:
    mid = (model_id or "").strip().lower()
    for m in list_installed_models():
        n = (m.get("id") or "").lower()
        if n == mid or n.startswith(mid + ":") or mid.startswith(n):
            return True
        # tag-less match: qwen2.5-coder:1.5b vs qwen2.5-coder:1.5b-instruct
        if mid.split(":")[0] and mid.split(":")[0] in n and mid.split(":")[-1] in n:
            return True
    return False


def status_payload() -> dict[str, Any]:
    ollama_bin = shutil.which("ollama")
    reachable = ollama_reachable()
    installed = list_installed_models() if reachable else []
    catalog = []
    for item in DEFAULT_MODELS:
        row = dict(item)
        row["installed"] = any(
            (m.get("id") or "").lower().startswith(item["id"].lower().split(":")[0])
            and item["id"].split(":")[-1] in (m.get("id") or "").lower()
            for m in installed
        ) or model_installed(item["id"])
        catalog.append(row)
    return {
        "ok": True,
        "ollama_installed": bool(ollama_bin),
        "ollama_bin": ollama_bin or "",
        "ollama_reachable": reachable,
        "ollama_host": OLLAMA_HOST,
        "pull": dict(_pull_state),
        "installed": installed,
        "catalog": catalog,
        "tools": tool_manifest(),
    }


def tool_manifest() -> list[dict[str, str]]:
    return [
        {"id": "skills.list", "desc": "List Citadel skills the agent can follow."},
        {"id": "studio.status", "desc": "Roblox Studio / MCP bridge status."},
        {"id": "sculta.projects", "desc": "List Sculta geometry projects."},
        {"id": "sculta.build", "desc": "Build / validate a Sculta project."},
        {"id": "opensidian.status", "desc": "OpenSidian vault status."},
        {"id": "opensidian.search", "desc": "Search OpenSidian notes (query)."},
        {"id": "opensidian.read", "desc": "Read an OpenSidian note path."},
    ]


def system_prompt() -> str:
    tools = "\n".join(f"- {t['id']}: {t['desc']}" for t in tool_manifest())
    return (
        "You are Citadel Local Agent, a coding assistant inside Citadel Engine for Roblox Studio.\n"
        "You can reason step-by-step. Prefer short, actionable Luau / Studio answers.\n"
        "You have access to these tools (emit a single JSON object when you need one):\n"
        "```tool\n{\"tool\": \"<id>\", \"args\": {}}\n```\n"
        f"Available tools:\n{tools}\n"
        "After tool results are provided, continue with the final answer for the user.\n"
        "Never invent Studio state — call tools when unsure.\n"
    )


def _run_tool(tool: str, args: dict[str, Any] | None = None) -> dict[str, Any]:
    args = args or {}
    try:
        if tool == "skills.list":
            try:
                import skills_manager

                skills = skills_manager.list_skills() if hasattr(skills_manager, "list_skills") else []
                if not skills and hasattr(skills_manager, "get_skills"):
                    skills = skills_manager.get_skills()
                return {"ok": True, "skills": skills[:80] if isinstance(skills, list) else skills}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
        if tool == "studio.status":
            try:
                import studio_access

                if hasattr(studio_access, "status"):
                    return {"ok": True, "status": studio_access.status()}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": True, "status": "studio module loaded"}
        if tool == "sculta.projects":
            try:
                import citadel_unified as cu

                if hasattr(cu, "sculta_projects"):
                    return {"ok": True, "projects": cu.sculta_projects()}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": True, "projects": []}
        if tool == "sculta.build":
            try:
                import citadel_unified as cu

                name = args.get("project") or args.get("name") or ""
                if hasattr(cu, "sculta_build"):
                    return {"ok": True, "result": cu.sculta_build(name)}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": False, "error": "sculta build unavailable"}
        if tool == "opensidian.status":
            try:
                import citadel_unified as cu

                if hasattr(cu, "opensidian_status"):
                    return {"ok": True, "status": cu.opensidian_status()}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": True, "status": "opensidian ready"}
        if tool == "opensidian.search":
            q = str(args.get("query") or args.get("q") or "")
            try:
                import citadel_workspace as cw

                if hasattr(cw, "vault_search"):
                    return {"ok": True, "hits": cw.vault_search(q)}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": True, "hits": [], "query": q}
        if tool == "opensidian.read":
            path = str(args.get("path") or "")
            try:
                import citadel_workspace as cw

                if hasattr(cw, "vault_read"):
                    return {"ok": True, "content": cw.vault_read(path)}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": False, "error": "read unavailable", "path": path}
        return {"ok": False, "error": f"unknown tool: {tool}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def _extract_tool_call(text: str) -> dict[str, Any] | None:
    if not text:
        return None
    marker = "```tool"
    if marker not in text:
        # soft pattern
        if '"tool"' in text and "{" in text:
            start = text.find("{")
            end = text.rfind("}")
            if start >= 0 and end > start:
                try:
                    obj = json.loads(text[start : end + 1])
                    if isinstance(obj, dict) and obj.get("tool"):
                        return obj
                except Exception:
                    return None
        return None
    i = text.find(marker)
    rest = text[i + len(marker) :]
    if rest.startswith("\n"):
        rest = rest[1:]
    j = rest.find("```")
    blob = rest if j < 0 else rest[:j]
    try:
        obj = json.loads(blob.strip())
        if isinstance(obj, dict) and obj.get("tool"):
            return obj
    except Exception:
        return None
    return None


def chat(model: str, messages: list[dict[str, str]], max_tool_rounds: int = 2) -> dict[str, Any]:
    model = (model or "qwen2.5-coder:1.5b").strip()
    if not ollama_reachable():
        return {
            "ok": False,
            "error": "Ollama is not reachable. Install from https://ollama.com and run it, then retry.",
        }
    if not model_installed(model):
        return {
            "ok": False,
            "error": f"Model '{model}' is not downloaded. Use Pull in Local Chat first.",
            "need_pull": True,
            "model": model,
        }

    msgs: list[dict[str, str]] = [{"role": "system", "content": system_prompt()}]
    for m in messages[-24:]:
        role = m.get("role") or "user"
        content = m.get("content") or ""
        if role in ("user", "assistant", "system") and content:
            msgs.append({"role": role, "content": content})

    thinking: list[str] = []
    tool_trace: list[dict[str, Any]] = []
    final_text = ""

    for _round in range(max_tool_rounds + 1):
        code, data = _http_json(
            "POST",
            f"{OLLAMA_HOST}/api/chat",
            {"model": model, "messages": msgs, "stream": False, "options": {"temperature": 0.4}},
            timeout=180.0,
        )
        if code != 200:
            return {"ok": False, "error": data.get("error") if isinstance(data, dict) else str(data), "code": code}
        msg = (data or {}).get("message") or {}
        content = msg.get("content") or ""
        final_text = content
        thinking.append(f"round {_round + 1}: model reply received ({len(content)} chars)")
        call = _extract_tool_call(content)
        if not call or _round >= max_tool_rounds:
            break
        tool = str(call.get("tool") or "")
        args = call.get("args") if isinstance(call.get("args"), dict) else {}
        thinking.append(f"calling tool {tool}")
        result = _run_tool(tool, args)
        tool_trace.append({"tool": tool, "args": args, "result": result})
        msgs.append({"role": "assistant", "content": content})
        msgs.append(
            {
                "role": "user",
                "content": "Tool result JSON:\n" + json.dumps(result)[:6000] + "\nContinue with the user answer.",
            }
        )

    return {
        "ok": True,
        "model": model,
        "message": {"role": "assistant", "content": final_text},
        "thinking": thinking,
        "tools": tool_trace,
    }


def start_pull(model: str) -> dict[str, Any]:
    model = (model or "qwen2.5-coder:1.5b").strip()
    if not shutil.which("ollama") and not ollama_reachable():
        return {
            "ok": False,
            "error": "Ollama CLI not found and daemon not reachable. Install https://ollama.com first.",
        }
    with _pull_lock:
        if _pull_state.get("active"):
            return {"ok": False, "error": "A pull is already running", "pull": dict(_pull_state)}
        _pull_state.update({"active": True, "model": model, "status": "starting", "error": ""})

    def worker() -> None:
        try:
            # Prefer HTTP pull so we don't require PATH on all shells
            req = urllib.request.Request(
                f"{OLLAMA_HOST}/api/pull",
                data=json.dumps({"name": model, "stream": False}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=3600) as resp:
                    raw = resp.read().decode("utf-8", errors="replace")
                    _pull_state["status"] = "done"
                    _pull_state["error"] = ""
                    try:
                        _pull_state["detail"] = json.loads(raw)
                    except Exception:
                        _pull_state["detail"] = raw[-500:]
            except Exception:
                # CLI fallback
                proc = subprocess.run(
                    ["ollama", "pull", model],
                    capture_output=True,
                    text=True,
                    timeout=3600,
                )
                if proc.returncode != 0:
                    _pull_state["status"] = "error"
                    _pull_state["error"] = (proc.stderr or proc.stdout or "pull failed")[-800:]
                else:
                    _pull_state["status"] = "done"
                    _pull_state["error"] = ""
        except Exception as exc:
            _pull_state["status"] = "error"
            _pull_state["error"] = str(exc)
        finally:
            _pull_state["active"] = False

    threading.Thread(target=worker, daemon=True).start()
    return {"ok": True, "pull": dict(_pull_state)}


def apply() -> None:
    """Patch desktop HTTP handler with /api/local/* routes."""
    global _APPLIED
    if _APPLIED:
        return
    try:
        import citadel_paths

        app_mod = citadel_paths.current_app_module()
    except Exception:
        return
    if app_mod is None:
        return

    handler = None
    for name in dir(app_mod):
        obj = getattr(app_mod, name)
        if isinstance(obj, type) and hasattr(obj, "do_GET") and hasattr(obj, "do_POST"):
            handler = obj
            break
    if handler is None:
        return
    if getattr(handler, "_citadel_local_patched", False):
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
            if path == "/api/local/status":
                return _json(self, 200, status_payload())
            if path == "/api/local/models":
                return _json(self, 200, {"ok": True, "catalog": status_payload()["catalog"], "installed": list_installed_models()})
            if path == "/api/local/tools":
                return _json(self, 200, {"ok": True, "tools": tool_manifest()})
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
            if path == "/api/local/pull":
                body = _read_json(self)
                return _json(self, 200, start_pull(str(body.get("model") or "qwen2.5-coder:1.5b")))
            if path == "/api/local/chat":
                body = _read_json(self)
                model = str(body.get("model") or "qwen2.5-coder:1.5b")
                messages = body.get("messages") if isinstance(body.get("messages"), list) else []
                return _json(self, 200, chat(model, messages))
        except Exception as exc:
            try:
                return _json(self, 500, {"ok": False, "error": str(exc)})
            except Exception:
                pass
        return orig_post(self)

    handler.do_GET = do_GET
    handler.do_POST = do_POST
    handler._citadel_local_patched = True
    _APPLIED = True
