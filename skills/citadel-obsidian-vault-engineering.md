---
id: citadel-obsidian-vault-engineering
name: "Obsidian Vault Engineering"
category: "Knowledge Management"
tagline: "Persistent Markdown workflow for AI-assisted engineering."
enabled: true
mode: always
builtin: true
---
# Obsidian Vault Engineering

## Vault rules
Treat `Obsidian-Vault/` as the local project memory and shared handoff system. Always read `00-Dashboard.md` and `01-Current-Task.md` before substantive work. Use `Tasks/` and `Agents/` as generated read-only records. Use `Notes/`, `Research/`, `Design/`, and `Journal/` for collaborative notes.

## Updates
Use `citadel_update_task` for every task title, status, progress, scope, evidence, handoff or assignment change; the service synchronizes the current task note. Use `citadel_update_agent` for progress and blockers. Use `citadel_append_journal` for decisions and significant events. Do not directly overwrite system-managed Markdown files or `.obsidian/` settings.

## Writing quality
Use clear titles, source links, dates, assumptions, decisions, test evidence and open questions. Separate verified facts from hypotheses. Avoid credentials and personal secrets. Keep notes concise and link related tasks with stable IDs. Do not store binary assets in Markdown; link to safe workspace artifacts.

## Durability
Create workspace backups before large migrations. Verify the backup ZIP opens. The vault is local-first and is not cloud-synced unless the owner configures an external synchronization method.


## 4.1 agent knowledge obligations
- `Vault-Index.md` is generated and excludes itself. Do not manually edit it.
- Refresh the live filesystem inventory at task start/resume and after direct Obsidian edits.
- Search full text, open source notes, record provenance/date/task ID, and mark facts verified/inferred/stale.
- Obsidian is a Markdown knowledge system; it does not train model weights. Context becomes available through retrieval tools at runtime.
