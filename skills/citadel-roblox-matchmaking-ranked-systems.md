---
id: "roblox-matchmaking-ranked-systems"
name: "Roblox matchmaking and ranked systems"
category: "Roblox Engineering"
tagline: "When implementing queues, skill rating, parties, ranked seasons or cross-server matches."
description: "When implementing queues, skill rating, parties, ranked seasons or cross-server matches."
keywords: "roblox, matchmaking, ranked, systems"
mode: "always"
enabled: true
builtin: true
---

# Roblox matchmaking and ranked systems

## Trigger
When implementing queues, skill rating, parties, ranked seasons or cross-server matches.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define queue modes and party constraints; choose rating model; handle disconnect/requeue; implement atomic match reservation; use versioned season records; test edge cases for empty/full servers.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No double allocation; ticket expiry works; party integrity preserved; rank update idempotent and explainable.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not expose private player matchmaking metadata. Avoid rating manipulation by client-supplied values.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
