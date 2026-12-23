---
id: "task-graph-dependency-planning"
name: "Task graph dependency planning"
category: "AI Engineering"
tagline: "When work spans several systems or agents."
description: "When work spans several systems or agents."
keywords: "task, graph, dependency, planning"
mode: "always"
enabled: true
builtin: true
---

# Task graph dependency planning

## Trigger
When work spans several systems or agents.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Break work into bounded tasks; define prerequisites, outputs, owner, risk, acceptance, test; reject cycles; surface ready queue; revise graph only with audit trail.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No dependency cycles; each task has deliverable and evidence; agent ownership non-overlapping.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never mark blocked prerequisites complete to make progress metrics look better.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
