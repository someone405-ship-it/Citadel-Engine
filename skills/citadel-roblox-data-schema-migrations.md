---
id: "roblox-data-schema-migrations"
name: "Roblox data schema and migrations"
category: "Roblox Engineering"
tagline: "When changing DataStore/ProfileStore schemas, player records or persistent progression."
description: "When changing DataStore/ProfileStore schemas, player records or persistent progression."
keywords: "roblox, data, schema, migrations"
mode: "always"
enabled: true
builtin: true
---

# Roblox data schema and migrations

## Trigger
When changing DataStore/ProfileStore schemas, player records or persistent progression.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Inventory current schema; define versioned typed records; add idempotent migrations; preserve unknown fields; validate bounds/types; use staged rollout and rollback; test old/new record compatibility and failure recovery.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Migration is repeat-safe; backups/rollback documented; old records load; new records round-trip; no data loss in simulated partial failures.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never wipe player data or change key formats without explicit plan, migration and recovery path.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
