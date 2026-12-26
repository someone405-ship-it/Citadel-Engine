# SPDX-License-Identifier: GPL-3.0-or-later
"""MCP stdio server exposing Citadel Engine task/vault/feature-tree API."""
import json
import re
import sys

import citadel_workspace as cw
import citadel_unified as cu

try:
    import feature_tree as ft
except Exception:
    ft = None  # type: ignore

TOOLS = [
    {"name": "citadel_get_workspace_state", "description": "Read shared project state, tasks, agents.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_list_tasks", "description": "List project tasks.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_create_task", "description": "Create a task and set it current.", "inputSchema": {"type": "object", "properties": {"title": {"type": "string"}, "description": {"type": "string"}, "acceptance": {"type": "string"}, "priority": {"type": "string"}, "assignee": {"type": "string"}}, "required": ["title"]}},
    {"name": "citadel_set_current_task", "description": "Set current task id.", "inputSchema": {"type": "object", "properties": {"task_id": {"type": "string"}}, "required": ["task_id"]}},
    {"name": "citadel_update_task", "description": "Update task status/progress/notes/evidence.", "inputSchema": {"type": "object", "properties": {"task_id": {"type": "string"}, "status": {"type": "string"}, "progress": {"type": "integer"}, "note": {"type": "string"}, "evidence": {"type": "string"}, "handoff": {"type": "string"}, "assignee": {"type": "string"}}, "required": ["task_id"]}},
    {"name": "citadel_update_agent", "description": "Update architect/builder status.", "inputSchema": {"type": "object", "properties": {"agent_id": {"type": "string"}, "status": {"type": "string"}, "progress": {"type": "integer"}, "message": {"type": "string"}, "task_id": {"type": "string"}}, "required": ["agent_id"]}},
    {"name": "citadel_vault_list", "description": "List OpenSidian vault notes.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_vault_index", "description": "Refresh vault inventory.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_vault_search", "description": "Search vault notes.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["query"]}},
    {"name": "citadel_vault_read", "description": "Read a vault note.", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "citadel_vault_write", "description": "Write a safe vault note.", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
    {"name": "citadel_append_journal", "description": "Append activity journal entry.", "inputSchema": {"type": "object", "properties": {"message": {"type": "string"}, "kind": {"type": "string"}, "task_id": {"type": "string"}}, "required": ["message"]}},
    {"name": "citadel_search_capabilities", "description": "Search capability workflows.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "category": {"type": "string"}, "limit": {"type": "integer"}}}},
    {"name": "citadel_get_capability", "description": "Get capability by id.", "inputSchema": {"type": "object", "properties": {"capability_id": {"type": "string"}}, "required": ["capability_id"]}},
    {"name": "opensidian_list_notes", "description": "List OpenSidian notes.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "opensidian_search_notes", "description": "Search OpenSidian notes.", "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["query"]}},
    {"name": "opensidian_read_note", "description": "Read OpenSidian note.", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "opensidian_write_note", "description": "Write OpenSidian note.", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
    {"name": "opensidian_refresh_index", "description": "Refresh OpenSidian index.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_sculta_list_projects", "description": "List Sculta projects.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_sculta_read_script", "description": "Read Sculta main.sculta.", "inputSchema": {"type": "object", "properties": {"project": {"type": "string"}}, "required": ["project"]}},
    {"name": "citadel_sculta_write_script", "description": "Write Sculta script.", "inputSchema": {"type": "object", "properties": {"project": {"type": "string"}, "script": {"type": "string"}}, "required": ["project", "script"]}},
    {"name": "citadel_sculta_build", "description": "Build Sculta project.", "inputSchema": {"type": "object", "properties": {"project": {"type": "string"}, "script": {"type": "string"}, "timeout": {"type": "integer"}}, "required": ["project", "script"]}},
    {"name": "citadel_sculta_read_artifact", "description": "Read Sculta text artifact.", "inputSchema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "feature_tree_get", "description": "Get game feature tree (names, hierarchy, connections) synced with OpenSidian Systems-Map.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "feature_tree_add", "description": "Add a named feature that was added to the game.", "inputSchema": {"type": "object", "properties": {"name": {"type": "string"}, "category": {"type": "string"}, "description": {"type": "string"}, "parent_id": {"type": "string"}, "status": {"type": "string"}}, "required": ["name"]}},
    {"name": "feature_tree_connect", "description": "Connect two features (depends_on, uses, feeds, triggers).",
     "inputSchema": {"type": "object", "properties": {"from": {"type": "string"}, "to": {"type": "string"}, "relation": {"type": "string"}}, "required": ["from", "to"]}},
    {"name": "feature_tree_sync_vault", "description": "Write Systems-Map.md and feature notes into the OpenSidian vault.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_get_agent_context", "description": "Role-aware handoff packet for architect/builder.", "inputSchema": {"type": "object", "properties": {"agent_id": {"type": "string"}}, "required": ["agent_id"]}},
    {"name": "citadel_voice_list_engines", "description": "List built-in Voice Studio TTS engines, voices and character presets.", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_voice_generate", "description": "Generate a speech audio part with the built-in Voice Studio. Saves the file, tags it and writes a journal log naming the part. actor should identify you, e.g. 'opencode' or 'antigravity'.", "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "lines": {"type": "array", "items": {"type": "string"}}, "name": {"type": "string"}, "engine": {"type": "string", "enum": ["auto", "piper", "edge", "system"]}, "voice": {"type": "string"}, "preset": {"type": "string"}, "rate": {"type": "number"}, "pitch": {"type": "integer"}, "actor": {"type": "string"}}, "required": []}},
    {"name": "citadel_voice_list_parts", "description": "List Voice Studio audio parts (name, engine, tag, duration).", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "citadel_create_workspace_backup", "description": "Backup workspace state and vault.", "inputSchema": {"type": "object", "properties": {}}},
]


def _call(name, a):
    if name == "citadel_get_workspace_state":
        return cw.get_state()
    if name == "citadel_list_tasks":
        return cw.get_state().get("tasks", [])
    if name == "citadel_create_task":
        return cw.create_task(a.get("title"), a.get("description", ""), a.get("acceptance", ""), a.get("priority", "high"), a.get("assignee", "both"))
    if name == "citadel_set_current_task":
        return cw.set_current_task(a.get("task_id"), "agent")
    if name == "citadel_update_task":
        return cw.update_task(a.get("task_id"), status=a.get("status"), progress=a.get("progress"), note=a.get("note"), evidence=a.get("evidence"), handoff=a.get("handoff"), assignee=a.get("assignee"), actor="agent")
    if name == "citadel_update_agent":
        return cw.update_agent(a.get("agent_id"), status=a.get("status"), progress=a.get("progress"), message=a.get("message"), task_id=a.get("task_id"), actor="agent")
    if name == "citadel_vault_list":
        return cw.vault_list()
    if name == "citadel_vault_index":
        return cw.vault_inventory(refresh=True)
    if name == "citadel_vault_search":
        return cw.vault_search(a.get("query", ""), a.get("limit", 12))
    if name == "citadel_vault_read":
        return cw.vault_read(a.get("path"))
    if name == "citadel_vault_write":
        return cw.vault_write(a.get("path"), a.get("content"), "agent")
    if name == "citadel_append_journal":
        return cw.append_journal(a.get("message"), "agent", a.get("kind", "progress"), a.get("task_id"))
    if name == "citadel_search_capabilities":
        return cw.search_capabilities(a.get("query", ""), a.get("category", ""), a.get("limit", 20))
    if name == "citadel_get_capability":
        return cw.get_capability(a.get("capability_id", ""))
    if name == "opensidian_list_notes":
        return cw.vault_list()
    if name == "opensidian_search_notes":
        return cw.vault_search(a.get("query", ""), a.get("limit", 12))
    if name == "opensidian_read_note":
        return cw.vault_read(a.get("path"))
    if name == "opensidian_write_note":
        return cw.vault_write(a.get("path"), a.get("content"), "agent")
    if name == "opensidian_refresh_index":
        return cw.vault_inventory(refresh=True)
    if name == "citadel_sculta_list_projects":
        return cu.sculta_projects()
    if name == "citadel_sculta_read_script":
        project = str(a.get("project") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,59}", project):
            raise ValueError("Invalid Sculta project name.")
        root = (cw.workspace_dir() / "Sculta-Projects").resolve()
        folder = root / project
        target = folder / "main.sculta"
        resolved = target.resolve()
        if folder.is_symlink() or target.is_symlink() or root not in resolved.parents or not resolved.is_file() or resolved.stat().st_size > 250_000:
            raise ValueError("Sculta script not found inside the approved workspace.")
        return {"project": project, "script": resolved.read_text(encoding="utf-8")}
    if name == "citadel_sculta_write_script":
        return cu.sculta_write_script(a.get("project", ""), a.get("script", ""))
    if name == "citadel_sculta_build":
        return cu.sculta_build(a.get("project", "Castle-Project"), a.get("script", ""), a.get("timeout", 180))
    if name == "citadel_sculta_read_artifact":
        target = cu.sculta_artifact(a.get("path", ""))
        if target.suffix.lower() not in {".svg", ".sculta", ".log"}:
            raise ValueError("Only text artifacts (.svg, .sculta, .log) can be returned as text.")
        if target.stat().st_size > 1_000_000:
            raise ValueError("Artifact is too large to return as text.")
        return {"path": str(target.name), "content": target.read_text(encoding="utf-8", errors="replace")}
    if name == "feature_tree_get":
        if ft is None:
            raise ValueError("feature_tree module missing")
        return ft.get_tree()
    if name == "feature_tree_add":
        if ft is None:
            raise ValueError("feature_tree module missing")
        return ft.add_feature(a)
    if name == "feature_tree_connect":
        if ft is None:
            raise ValueError("feature_tree module missing")
        return ft.connect_features(a)
    if name == "feature_tree_sync_vault":
        if ft is None:
            raise ValueError("feature_tree module missing")
        return ft.sync_to_opensidian()
    if name == "citadel_get_agent_context":
        role = str(a.get("agent_id") or "").lower()
        if role not in {"architect", "builder"}:
            raise ValueError("Agent role must be architect or builder.")
        state = cw.get_state()
        current_id = state.get("current_task_id")
        task = next((item for item in state.get("tasks", []) if item.get("id") == current_id), None)
        vault = cw.vault_inventory(refresh=True)
        tree = ft.get_tree() if ft is not None else {}
        return {
            "agent_id": role,
            "project": state,
            "current_task": task,
            "vault_index": vault,
            "sculta": cu.sculta_projects(),
            "feature_tree": tree,
            "integrations": {"opensidian": cw.opensidian_status(), "sculta": cw.sculta_status()},
            "rules": [
                "Read the current task and relevant vault notes first.",
                "Architect owns design; Builder owns implementation and evidence.",
                "Log new systems with feature_tree_add and connect them; sync OpenSidian Systems-Map.",
                "Never mark a task done without verification evidence.",
            ],
        }
    if name == "citadel_voice_list_engines":
        import voice_studio as vs
        return vs.discover_engines()
    if name == "citadel_voice_generate":
        import voice_studio as vs
        return vs.generate({**a, "actor": str(a.get("actor") or "mcp-agent")})
    if name == "citadel_voice_list_parts":
        import voice_studio as vs
        return vs.list_parts()
    if name == "citadel_create_workspace_backup":
        return cw.create_backup()
    raise ValueError("Unknown Citadel MCP tool: " + str(name))


def _send(payload):
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def main():
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except Exception:
            continue
        method = msg.get("method")
        rid = msg.get("id")
        if method == "notifications/initialized":
            continue
        if method == "initialize":
            _send({"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": msg.get("params", {}).get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}, "resources": {}}, "serverInfo": {"name": "citadel-engine", "version": "1.0.0"}}})
        elif method == "ping":
            _send({"jsonrpc": "2.0", "id": rid, "result": {}})
        elif method == "tools/list":
            _send({"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            params = msg.get("params") or {}
            name = params.get("name")
            args = params.get("arguments") or {}
            try:
                result = _call(name, args)
                _send({"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}], "isError": False}})
            except Exception as exc:
                _send({"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": "ERROR: " + str(exc)}], "isError": True}})
        elif method == "resources/list":
            _send({"jsonrpc": "2.0", "id": rid, "result": {"resources": [{"uri": "citadel://current-task", "name": "Current Task", "mimeType": "text/markdown"}, {"uri": "citadel://dashboard", "name": "Workspace Dashboard", "mimeType": "text/markdown"}, {"uri": "citadel://vault-index", "name": "OpenSidian Vault Index", "mimeType": "text/markdown"}]}})
        elif method == "resources/read":
            uri = (msg.get("params") or {}).get("uri")
            try:
                if uri == "citadel://current-task":
                    value = cw.vault_read("01-Current-Task.md")["content"]
                elif uri == "citadel://dashboard":
                    value = cw.vault_read("00-Dashboard.md")["content"]
                elif uri == "citadel://vault-index":
                    value = cw.vault_read("Vault-Index.md")["content"]
                else:
                    raise ValueError("Unknown resource URI")
                _send({"jsonrpc": "2.0", "id": rid, "result": {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": value}]}})
            except Exception as exc:
                _send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": str(exc)}})
        elif rid is not None:
            _send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}})


if __name__ == "__main__":
    main()
