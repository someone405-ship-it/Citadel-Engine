# SPDX-License-Identifier: GPL-3.0-or-later
"""MCP stdio server exposing the restricted Citadel Engine task/vault API."""
import json
import re
import sys
import traceback
import citadel_workspace as cw
import citadel_unified as cu

try:
    import voice_studio_bridge as vs
except Exception:
    vs = None  # type: ignore

TOOLS = [
 {"name":"citadel_get_workspace_state","description":"Read the shared Citadel Engine project, current task, two-agent status, activity and progress. Always read this before starting work.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_list_tasks","description":"List project tasks and their status, assignment, priorities and verification evidence.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_create_task","description":"Create a task in the shared project. This automatically selects it as Current Task and synchronizes OpenSidian 01-Current-Task.md.","inputSchema":{"type":"object","properties":{"title":{"type":"string"},"description":{"type":"string"},"acceptance":{"type":"string"},"priority":{"type":"string","enum":["critical","high","medium","low"]},"assignee":{"type":"string","enum":["architect","builder","both","unassigned"]}},"required":["title"]}},
 {"name":"citadel_set_current_task","description":"Change the project current task. This always updates the OpenSidian current-task note and dashboard.","inputSchema":{"type":"object","properties":{"task_id":{"type":"string"}},"required":["task_id"]}},
 {"name":"citadel_update_task","description":"Update task status, progress, notes, handoff or evidence. Done requires explicit verification evidence. Current task vault note is synchronized on every update.","inputSchema":{"type":"object","properties":{"task_id":{"type":"string"},"status":{"type":"string","enum":["pending","in_progress","blocked","review","done"]},"progress":{"type":"integer","minimum":0,"maximum":100},"note":{"type":"string"},"evidence":{"type":"string"},"handoff":{"type":"string"},"assignee":{"type":"string","enum":["architect","builder","both","unassigned"]}},"required":["task_id"]}},
 {"name":"citadel_update_agent","description":"Publish Architect or Builder live status/progress. This synchronizes OpenSidian 01-Current-Task.md, the agent note, activity journal and dashboard.","inputSchema":{"type":"object","properties":{"agent_id":{"type":"string","enum":["architect","builder"]},"status":{"type":"string","enum":["idle","starting","working","waiting","review","complete","blocked","error"]},"progress":{"type":"integer","minimum":0,"maximum":100},"message":{"type":"string"},"task_id":{"type":"string"}},"required":["agent_id"]}},
 {"name":"citadel_vault_list","description":"List the shared OpenSidian-compatible Markdown vault notes.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_vault_index","description":"Refresh and read the complete live OpenSidian Markdown inventory, including external changes made directly in OpenSidian. Call at task start/resume.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_vault_search","description":"Full-text search the current OpenSidian vault to discover relevant project knowledge before making decisions. Returns ranked notes and excerpts; read exact notes before relying on them.","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":40}},"required":["query"]}},
 {"name":"citadel_vault_refresh_index","description":"Re-scan the real OpenSidian vault and regenerate Vault-Index.md so notes edited directly in OpenSidian become visible to both AI agents.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_vault_read","description":"Read one Markdown note from the shared vault. The path must be relative to the vault.","inputSchema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
 {"name":"citadel_vault_write","description":"Create/update a Markdown note in Notes, Research, Design, Journal or another safe vault path. System-managed current task, dashboard, activity and agent status notes cannot be overwritten. Never include API keys or secrets.","inputSchema":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}},
 {"name":"citadel_append_journal","description":"Append a concise progress/decision/research entry to the shared Activity.md journal and synchronize the current task context.","inputSchema":{"type":"object","properties":{"message":{"type":"string"},"kind":{"type":"string"},"task_id":{"type":"string"}},"required":["message"]}},
 {"name":"citadel_search_capabilities","description":"Search the 120 curated Roblox/game-development engineering workflows by name, category or content. Call this to load the relevant specialist workflow before implementing a game system.","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"category":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":50}},"required":[]}},
 {"name":"citadel_get_capability","description":"Read one exact workflow by ID (for example CAP-03-02) from the 120-item game-development capability library.","inputSchema":{"type":"object","properties":{"capability_id":{"type":"string"}},"required":["capability_id"]}},
 {"name":"opensidian_list_notes","description":"OpenSidian integration: list notes in the shared local OpenSidian-compatible vault.","inputSchema":{"type":"object","properties":{}}},
 {"name":"opensidian_search_notes","description":"Search OpenSidian vault notes before making project decisions.","inputSchema":{"type":"object","properties":{"query":{"type":"string"},"limit":{"type":"integer","minimum":1,"maximum":40}},"required":["query"]}},
 {"name":"opensidian_read_note","description":"Read a note from the shared OpenSidian vault. Path must be vault-relative.","inputSchema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
 {"name":"opensidian_write_note","description":"Create or update a safe Markdown note in the shared OpenSidian vault. System-managed notes remain protected.","inputSchema":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}},
 {"name":"opensidian_refresh_index","description":"Refresh the OpenSidian vault inventory after direct edits in the desktop app.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_sculta_list_projects","description":"List local Sculta geometry projects and their generated artifacts.","inputSchema":{"type":"object","properties":{}}},
 {"name":"citadel_sculta_read_script","description":"Read the main.sculta source for a validated local Sculta project.","inputSchema":{"type":"object","properties":{"project":{"type":"string"}},"required":["project"]}},
 {"name":"citadel_sculta_write_script","description":"Create or edit a Sculta project main.sculta file without running a build. Writes are size-limited, atomic and restricted to the approved Sculta workspace.","inputSchema":{"type":"object","properties":{"project":{"type":"string"},"script":{"type":"string"}},"required":["project","script"]}},
 {"name":"citadel_sculta_build","description":"Run Sculta strict evaluation/critique and generate model, preview and blueprint artifacts in the safe project workspace.","inputSchema":{"type":"object","properties":{"project":{"type":"string"},"script":{"type":"string"},"timeout":{"type":"integer","minimum":10,"maximum":240}},"required":["project","script"]}},
 {"name":"citadel_sculta_read_artifact","description":"Read a text Sculta artifact (SVG or Sculta script/log) from the safe project artifact directory.","inputSchema":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}},
 {"name":"voicestudio_status","description":"Check whether local VoiceStudio is running (API/MCP on port 3900) and where audio output is saved.","inputSchema":{"type":"object","properties":{}}},
 {"name":"voicestudio_launch","description":"Launch the VoiceStudio desktop app if installed so TTS/SFX/MCP become available.","inputSchema":{"type":"object","properties":{}}},
 {"name":"voicestudio_generate_speech","description":"Generate speech audio via VoiceStudio (must be running). Saves a file under the Citadel workspace VoiceStudio-Output folder and returns the path.","inputSchema":{"type":"object","properties":{"text":{"type":"string"},"voice":{"type":"string"},"format":{"type":"string","enum":["mp3","wav","opus"]},"filename":{"type":"string"}},"required":["text"]}},
 {"name":"voicestudio_generate_sfx","description":"Generate a short game-style sound effect through VoiceStudio using a Foley-oriented prompt. Use for UI clicks, impacts, whooshes, etc. Returns workspace file path for Roblox SoundService or local preview.","inputSchema":{"type":"object","properties":{"description":{"type":"string","description":"What the SFX should sound like"},"intensity":{"type":"string","enum":["soft","medium","loud"]},"filename":{"type":"string"}},"required":["description"]}},
 {"name":"citadel_get_agent_context","description":"Get a compact, role-aware handoff packet for Architect or Builder: current task, acceptance criteria, project status, shared note index, available Sculta projects and integration capabilities. Call before making changes.","inputSchema":{"type":"object","properties":{"agent_id":{"type":"string","enum":["architect","builder"]}},"required":["agent_id"]}},
 {"name":"citadel_create_workspace_backup","description":"Create a timestamped backup of the shared task state and Markdown vault.","inputSchema":{"type":"object","properties":{}}}
]

def _call(name, a):
    if name == "citadel_get_workspace_state": return cw.get_state()
    if name == "citadel_list_tasks": return cw.get_state().get("tasks", [])
    if name == "citadel_create_task": return cw.create_task(a.get("title"),a.get("description", ""),a.get("acceptance", ""),a.get("priority", "high"),a.get("assignee", "both"))
    if name == "citadel_set_current_task": return cw.set_current_task(a.get("task_id"), "agent")
    if name == "citadel_update_task": return cw.update_task(a.get("task_id"),status=a.get("status"),progress=a.get("progress"),note=a.get("note"),evidence=a.get("evidence"),handoff=a.get("handoff"),assignee=a.get("assignee"),actor="agent")
    if name == "citadel_update_agent": return cw.update_agent(a.get("agent_id"),status=a.get("status"),progress=a.get("progress"),message=a.get("message"),task_id=a.get("task_id"),actor="agent")
    if name == "citadel_vault_list": return cw.vault_list()
    if name == "citadel_vault_index": return cw.vault_inventory(refresh=True)
    if name == "citadel_vault_search": return cw.vault_search(a.get("query", ""), a.get("limit", 12))
    if name == "citadel_vault_refresh_index": return cw.vault_inventory(refresh=True)
    if name == "citadel_vault_read": return cw.vault_read(a.get("path"))
    if name == "citadel_vault_write": return cw.vault_write(a.get("path"),a.get("content"),"agent")
    if name == "citadel_append_journal": return cw.append_journal(a.get("message"),"agent",a.get("kind","progress"),a.get("task_id"))
    if name == "citadel_search_capabilities": return cw.search_capabilities(a.get("query", ""), a.get("category", ""), a.get("limit", 20))
    if name == "citadel_get_capability": return cw.get_capability(a.get("capability_id", ""))
    if name == "opensidian_list_notes": return cw.vault_list()
    if name == "opensidian_search_notes": return cw.vault_search(a.get("query", ""), a.get("limit", 12))
    if name == "opensidian_read_note": return cw.vault_read(a.get("path"))
    if name == "opensidian_write_note": return cw.vault_write(a.get("path"), a.get("content"), "agent")
    if name == "opensidian_refresh_index": return cw.vault_inventory(refresh=True)
    if name == "citadel_sculta_list_projects": return cu.sculta_projects()
    if name == "citadel_sculta_read_script":
        project = str(a.get("project") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 _.-]{0,59}", project): raise ValueError("Invalid Sculta project name.")
        root = (cw.workspace_dir() / "Sculta-Projects").resolve(); folder = root / project; target = folder / "main.sculta"
        resolved = target.resolve()
        if folder.is_symlink() or target.is_symlink() or root not in resolved.parents or not resolved.is_file() or resolved.stat().st_size > 250_000: raise ValueError("Sculta script not found inside the approved workspace.")
        return {"project": project, "script": resolved.read_text(encoding="utf-8")}
    if name == "citadel_sculta_write_script": return cu.sculta_write_script(a.get("project", ""), a.get("script", ""))
    if name == "citadel_sculta_build": return cu.sculta_build(a.get("project", "Castle-Project"), a.get("script", ""), a.get("timeout", 180))
    if name == "citadel_sculta_read_artifact":
        target = cu.sculta_artifact(a.get("path", ""))
        if target.suffix.lower() not in {".svg", ".sculta", ".log"}: raise ValueError("Only text artifacts (.svg, .sculta, .log) can be returned as text.")
        if target.stat().st_size > 1_000_000: raise ValueError("Artifact is too large to return as text.")
        return {"path": str(target.name), "content": target.read_text(encoding="utf-8", errors="replace")}
    if name == "voicestudio_status":
        if vs is None: raise ValueError("voice_studio_bridge failed to import")
        return vs.status()
    if name == "voicestudio_launch":
        if vs is None: raise ValueError("voice_studio_bridge failed to import")
        return vs.launch_app()
    if name == "voicestudio_generate_speech":
        if vs is None: raise ValueError("voice_studio_bridge failed to import")
        return vs.generate_speech(a.get("text", ""), voice=a.get("voice") or "alloy", format=a.get("format") or "mp3", filename=a.get("filename"))
    if name == "voicestudio_generate_sfx":
        if vs is None: raise ValueError("voice_studio_bridge failed to import")
        return vs.generate_sfx(a.get("description", ""), intensity=a.get("intensity") or "medium", filename=a.get("filename"))
    if name == "citadel_get_agent_context":
        role = str(a.get("agent_id") or "").lower()
        if role not in {"architect", "builder"}: raise ValueError("Agent role must be architect or builder.")
        state = cw.get_state()
        current_id = state.get("current_task_id")
        task = next((item for item in state.get("tasks", []) if item.get("id") == current_id), None)
        vault = cw.vault_inventory(refresh=True)
        voice = {}
        try:
            if vs is not None: voice = vs.status()
        except Exception as exc:
            voice = {"ok": False, "error": str(exc)}
        return {"agent_id": role, "project": state, "current_task": task,
                "vault_index": vault, "sculta": cu.sculta_projects(),
                "integrations": {"opensidian": cw.opensidian_status(), "sculta": cw.sculta_status(), "voicestudio": voice},
                "rules": ["Read the current task and relevant vault notes first.",
                          "Architect owns design, decomposition and review; Builder owns implementation and evidence.",
                          "Use Sculta write/read/build tools for editable geometry projects and OpenSidian tools for shared notes.",
                          "Use voicestudio_generate_sfx / voicestudio_generate_speech when VoiceStudio is running for game audio.",
                          "Never mark a task done without concrete verification evidence."]}
    if name == "citadel_create_workspace_backup": return cw.create_backup()
    raise ValueError("Unknown Citadel MCP tool: " + str(name))

def _send(payload):
    sys.stdout.write(json.dumps(payload,ensure_ascii=False,separators=(",",":"))+"\n")
    sys.stdout.flush()

def main():
    for raw in sys.stdin:
        raw=raw.strip()
        if not raw: continue
        try: msg=json.loads(raw)
        except Exception: continue
        method=msg.get("method"); rid=msg.get("id")
        if method == "notifications/initialized": continue
        if method == "initialize":
            _send({"jsonrpc":"2.0","id":rid,"result":{"protocolVersion":msg.get("params",{}).get("protocolVersion","2024-11-05"),"capabilities":{"tools":{},"resources":{}},"serverInfo":{"name":"citadel-engine","version":"1.0.0"}}})
        elif method == "ping":
            _send({"jsonrpc":"2.0","id":rid,"result":{}})
        elif method == "tools/list":
            _send({"jsonrpc":"2.0","id":rid,"result":{"tools":TOOLS}})
        elif method == "tools/call":
            params=msg.get("params") or {}; name=params.get("name"); args=params.get("arguments") or {}
            try:
                result=_call(name,args)
                _send({"jsonrpc":"2.0","id":rid,"result":{"content":[{"type":"text","text":json.dumps(result,ensure_ascii=False,indent=2)}],"isError":False}})
            except Exception as exc:
                _send({"jsonrpc":"2.0","id":rid,"result":{"content":[{"type":"text","text":"ERROR: "+str(exc)}],"isError":True}})
        elif method == "resources/list":
            _send({"jsonrpc":"2.0","id":rid,"result":{"resources":[{"uri":"citadel://current-task","name":"Current Task","mimeType":"text/markdown"},{"uri":"citadel://dashboard","name":"Workspace Dashboard","mimeType":"text/markdown"},{"uri":"citadel://vault-index","name":"OpenSidian Vault Index","mimeType":"text/markdown"}]}})
        elif method == "resources/read":
            uri=(msg.get("params") or {}).get("uri")
            try:
                if uri=="citadel://current-task": value=cw.vault_read("01-Current-Task.md")["content"]
                elif uri=="citadel://dashboard": value=cw.vault_read("00-Dashboard.md")["content"]
                elif uri=="citadel://vault-index": value=cw.vault_read("Vault-Index.md")["content"]
                else: raise ValueError("Unknown resource URI")
                _send({"jsonrpc":"2.0","id":rid,"result":{"contents":[{"uri":uri,"mimeType":"text/markdown","text":value}]}})
            except Exception as exc:
                _send({"jsonrpc":"2.0","id":rid,"error":{"code":-32000,"message":str(exc)}})
        elif rid is not None:
            _send({"jsonrpc":"2.0","id":rid,"error":{"code":-32601,"message":"Method not found"}})

if __name__ == "__main__":
    main()
