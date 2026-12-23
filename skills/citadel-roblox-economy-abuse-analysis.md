---
id: "roblox-economy-abuse-analysis"
name: "Roblox economy abuse and exploit analysis"
category: "Roblox Engineering"
tagline: "When implementing currency, trading, purchases, rewards, crafting or progression."
description: "When implementing currency, trading, purchases, rewards, crafting or progression."
keywords: "roblox, economy, abuse, analysis"
mode: "always"
enabled: true
builtin: true
---

# Roblox economy abuse and exploit analysis

## Trigger
When implementing currency, trading, purchases, rewards, crafting or progression.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Model money/item flows; identify duplication, replay, race and rollback paths; make server authoritative; use idempotency keys for receipts; validate ownership and transaction state; log anomalous events safely.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No client-authoritative grants; duplicate event test passes; concurrent purchases cannot double-spend; reconciliation is documented.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not reveal exploit abuse instructions for live games; focus on defensive testing and mitigation.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
