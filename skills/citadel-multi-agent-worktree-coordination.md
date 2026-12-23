---
id: "multi-agent-worktree-coordination"
name: "Multi-agent worktree coordination"
category: "AI Engineering"
tagline: "When Architect and Builder share one codebase, multiple modules, or overlapping release goals."
description: "When Architect and Builder share one codebase, multiple modules, or overlapping release goals."
keywords: "multi, agent, worktree, coordination"
mode: "always"
enabled: true
builtin: true
---

# Multi-agent worktree coordination

## Trigger
When Architect and Builder share one codebase, multiple modules, or overlapping release goals.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Inspect working tree and ownership; claim files/modules in the task handoff; assign a single writer per file; use separate branches/worktrees when concurrent implementation is genuinely needed; integrate by small reviewed commits; rebase/merge only after tests.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- No concurrent writes to the same file; clean diff; dependency order documented; integration tests pass; handoff includes commit IDs and unresolved conflicts.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never overwrite uncommitted user work or force-push. Preserve a recovery branch and document conflict resolution.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
