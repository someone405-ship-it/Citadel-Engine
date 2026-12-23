---
id: "roblox-observability-diagnostics"
name: "Roblox observability and diagnostics"
category: "Roblox Engineering"
tagline: "When debugging issues across client/server/MCP/AI agent layers."
description: "When debugging issues across client/server/MCP/AI agent layers."
keywords: "roblox, observability, diagnostics"
mode: "always"
enabled: true
builtin: true
---

# Roblox observability and diagnostics

## Trigger
When debugging issues across client/server/MCP/AI agent layers.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define structured event names and correlation IDs; redact secrets; capture bounded logs; create health checks; separate symptoms from causes; attach repro steps and environment.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Logs answer who/what/where/when without exposing secrets; diagnostics include timestamps and correlation; noisy high-cardinality fields controlled.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never log API tokens, passwords, session cookies or sensitive player data.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
