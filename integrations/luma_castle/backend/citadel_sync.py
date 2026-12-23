# SPDX-License-Identifier: GPL-3.0-or-later
"""Best-effort synchronization from the LUMA CASTLE local UI into Citadel.

Citadel is the local project-system-of-record. Castle task/note edits are
mirrored into its Obsidian-compatible vault. A Castle 'done' status maps to
Citadel 'review' until verification evidence is supplied; this intentionally
preserves Citadel's evidence-gated completion rule.
"""
from __future__ import annotations

import json
import re
import sys
import threading
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import citadel_workspace as cw  # noqa: E402

_LOCK = threading.RLock()


def _mapping_path() -> Path:
    path = cw.data_home() / "LumaCastle" / "citadel-sync-map.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def _load_map() -> dict[str, Any]:
    path = _mapping_path()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {"tasks": {}, "notes": {}}
    except Exception:
        return {"tasks": {}, "notes": {}}


def _save_map(data: dict[str, Any]) -> None:
    path = _mapping_path()
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


def sync_task(task: dict[str, Any]) -> dict[str, Any]:
    task_id = str(task.get("id", ""))
    title = str(task.get("title", "Untitled Castle task"))[:160]
    description = str(task.get("description", ""))[:5000]
    status = str(task.get("status", "backlog"))
    priority = {"critical": "critical", "high": "high", "normal": "medium", "low": "low"}.get(str(task.get("priority", "normal")), "medium")
    status_map = {"backlog": "pending", "in_progress": "in_progress", "blocked": "blocked", "done": "review"}
    mapped_status = status_map.get(status, "pending")
    progress = 95 if status == "done" else (65 if status == "in_progress" else (20 if status == "blocked" else 0))
    with _LOCK:
        mapping = _load_map()
        target_id = mapping.setdefault("tasks", {}).get(task_id)
        state = cw.get_state()
        exists = any(item.get("id") == target_id for item in state.get("tasks", [])) if target_id else False
        note = "Mirrored from LUMA CASTLE task board."
        if status == "done":
            note += " Castle marks this complete; Citadel keeps it in Review until verification evidence is attached."
        if exists:
            cw.update_task(target_id, status=mapped_status, progress=progress, note=note,
                           title=title, description=description, actor="luma-castle")
        else:
            created = cw.create_task(title, description, "Review the LUMA CASTLE task result and attach verifiable evidence.", priority, "both")
            target_id = created["id"]
            if mapped_status != "pending" or progress:
                cw.update_task(target_id, status=mapped_status, progress=progress, note=note, actor="luma-castle")
            mapping["tasks"][task_id] = target_id
            _save_map(mapping)
        return {"castle_task_id": task_id, "citadel_task_id": target_id, "citadel_status": mapped_status}


def delete_task(task_id: str) -> None:
    # Citadel task history is deliberately retained; deleting Castle records
    # does not erase the shared audit trail. The mapping is marked archived.
    with _LOCK:
        mapping = _load_map()
        target = mapping.get("tasks", {}).get(str(task_id))
        if target:
            try:
                cw.update_task(target, status="blocked", note="Source LUMA CASTLE task was deleted. Retained in Citadel history for audit.", actor="luma-castle")
            except Exception:
                pass


def sync_note(note: dict[str, Any]) -> dict[str, str] | None:
    note_id = str(note.get("id", ""))
    title = str(note.get("title", "Untitled note"))[:140]
    content = str(note.get("content", ""))[:250_000]
    relative = f"Notes/Luma-Castle-{re.sub(r'[^a-zA-Z0-9_-]+', '-', note_id)[:64]}.md"
    markdown = f"# {title}\n\n{content}\n\n---\n_Source: LUMA CASTLE local workspace · ID: `{note_id}`_\n"
    try:
        result = cw.vault_write(relative, markdown, "luma-castle")
        return {"path": result["path"], "note_id": note_id}
    except Exception:
        # Vault policy blocks secret-like note contents. The Castle DB write is
        # still valid, but the UI will not pretend the note mirrored.
        return None


def delete_note(note_id: str) -> None:
    relative = f"Notes/Luma-Castle-{re.sub(r'[^a-zA-Z0-9_-]+', '-', str(note_id))[:64]}.md"
    try:
        cw.vault_delete(relative, "luma-castle")
    except Exception:
        return None


def current_context() -> str:
    try:
        base_context = cw.prompt_context()
        base_context = base_context.replace(
            "Always inspect and update the shared task/vault through the citadel_* MCP tools.",
            "Use the local Citadel JSON tool protocol below only when the user explicitly requests a shared-workspace action."
        )
        lines = [base_context, "\nSHARED OBSIDIAN VAULT SNAPSHOT:"]
        notes = [item for item in cw.vault_list() if item.get("path", "").startswith(("Notes/", "Research/", "Design/"))]
        for item in notes[-5:]:
            try:
                value = cw.vault_read(item["path"])
                content = value.get("content", "")
                if cw._contains_secret(content):
                    continue
                lines.append(f"\n## {item['path']}\n{content[:900]}")
            except Exception:
                continue
        try:
            projects = __import__("citadel_unified").sculta_projects()["projects"][:10]
            lines.append("\nSHARED SCULTA PROJECTS: " + ", ".join(p["name"] for p in projects))
        except Exception:
            pass
        lines.append("\nThese are read-only context facts. Use the local Citadel tools below only when the user explicitly requests a task, note or Sculta action.")
        return "\n".join(lines)[:14_000]
    except Exception:
        return ""


CITADEL_TOOL_SPEC = r"""
LOCAL CITADEL TOOL PROTOCOL (one action maximum per user turn)
When a user explicitly asks you to inspect or change the shared workspace, respond with ONLY one JSON object in this exact shape:
{"citadel_tool_call":{"name":"citadel_get_workspace_state","arguments":{}}}
Allowed tool names and arguments:
- citadel_get_workspace_state {}
- citadel_list_vault_notes {}
- citadel_read_note {"path":"Notes/example.md"}
- citadel_search_capabilities {"query":"combat","category":"","limit":10}
- citadel_create_task {"title":"...","description":"...","acceptance":"...","priority":"high|critical|medium|low","assignee":"architect|builder|both|unassigned"}
- citadel_update_task {"task_id":"...","status":"pending|in_progress|blocked|review|done","progress":0,"note":"...","evidence":"..."}
- citadel_set_current_task {"task_id":"..."}
- citadel_write_note {"path":"Notes/example.md","content":"..."}
- citadel_update_agent {"agent_id":"architect|builder","status":"idle|starting|working|waiting|review|complete|blocked|error","progress":0,"message":"...","task_id":"..."}
- citadel_sculta_status {}
- citadel_sculta_projects {}
- citadel_sculta_build {"project":"...","script":"..."}
Never request or expose application source files, credentials, API keys, settings secrets, or arbitrary filesystem access. Do not write system-managed task/agent notes. Task completion requires real verification evidence. If no workspace action is needed, answer normally without JSON.
"""


def execute_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute a narrow, local-only allowlist for LUMA CASTLE model actions."""
    args = arguments if isinstance(arguments, dict) else {}
    if name == "citadel_get_workspace_state":
        state = cw.get_state()
        return {"current_task": state.get("summary", {}).get("current_task"), "tasks": state.get("tasks", [])[-30:], "agents": state.get("agents", {}), "summary": state.get("summary", {})}
    if name == "citadel_list_vault_notes":
        return {"notes": cw.vault_list()}
    if name == "citadel_read_note":
        value = cw.vault_read(str(args.get("path", "")))
        if cw._contains_secret(value.get("content", "")):
            raise ValueError("This note contains secret-like data and cannot be provided to the model.")
        return value
    if name == "citadel_search_capabilities":
        return cw.search_capabilities(str(args.get("query", "")), str(args.get("category", "")), int(args.get("limit", 10)))
    if name == "citadel_create_task":
        task = cw.create_task(str(args.get("title", "")), str(args.get("description", "")), str(args.get("acceptance", "")), str(args.get("priority", "high")), str(args.get("assignee", "both")))
        return {"task": task, "current_task_note": "01-Current-Task.md has been synchronized."}
    if name == "citadel_update_task":
        task = cw.update_task(str(args.get("task_id", "")), status=args.get("status"), progress=args.get("progress"), note=args.get("note"), evidence=args.get("evidence"), actor="luma-castle-ai")
        return {"task": task, "current_task_note": "01-Current-Task.md has been synchronized."}
    if name == "citadel_set_current_task":
        task = cw.set_current_task(str(args.get("task_id", "")), "luma-castle-ai")
        return {"task": task, "current_task_note": "01-Current-Task.md has been synchronized."}
    if name == "citadel_write_note":
        result = cw.vault_write(str(args.get("path", "")), str(args.get("content", "")), "luma-castle-ai")
        return {**result, "saved_in_shared_obsidian_vault": True}
    if name == "citadel_update_agent":
        agent = cw.update_agent(str(args.get("agent_id", "")), status=args.get("status"), progress=args.get("progress"), message=args.get("message"), task_id=args.get("task_id"), actor="luma-castle-ai")
        return {"agent": agent, "current_task_note": "01-Current-Task.md has been synchronized."}
    if name == "citadel_sculta_status":
        return cw.sculta_status()
    if name == "citadel_sculta_projects":
        return __import__("citadel_unified").sculta_projects()
    if name == "citadel_sculta_build":
        return __import__("citadel_unified").sculta_build(str(args.get("project", "Castle-AI-Project")), str(args.get("script", "")), 180)
    raise ValueError("That Citadel workspace tool is not in the local allowlist.")
