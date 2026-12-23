---
id: "roblox-network-authority-replication"
name: "Roblox network authority and replication"
category: "Roblox Engineering"
tagline: "When building remote events, combat, movement, NPC replication or multiplayer state."
description: "When building remote events, combat, movement, NPC replication or multiplayer state."
keywords: "roblox, network, authority, replication"
mode: "always"
enabled: true
builtin: true
---

# Roblox network authority and replication

## Trigger
When building remote events, combat, movement, NPC replication or multiplayer state.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define server-owned state; validate all client inputs; clamp ranges/rates; minimize replicated payloads; use interest management; model latency and packet loss; test race/replay/ownership transfer.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Server remains authoritative; malformed/spam input rejected; network budget measured; latency tests pass.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never trust client hit claims, prices, cooldowns or ownership flags.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
