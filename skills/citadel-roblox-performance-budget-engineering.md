---
id: "roblox-performance-budget-engineering"
name: "Roblox performance budget engineering"
category: "Roblox Engineering"
tagline: "When frame rate, server heartbeat, memory, replication or load time regresses."
description: "When frame rate, server heartbeat, memory, replication or load time regresses."
keywords: "roblox, performance, budget, engineering"
mode: "always"
enabled: true
builtin: true
---

# Roblox performance budget engineering

## Trigger
When frame rate, server heartbeat, memory, replication or load time regresses.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Measure baseline on target devices; profile CPU/GPU/network/memory; set subsystem budgets; optimize largest measured costs; benchmark before/after; test crowded scenes and low-end clients.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Repeatable benchmark data; target budgets stated; no material functional regression; performance gain attributable to measured changes.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Avoid speculative optimization and unsupported claims based on one device or one short run.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
