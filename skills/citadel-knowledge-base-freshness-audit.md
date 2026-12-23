---
id: "knowledge-base-freshness-audit"
name: "Knowledge-base freshness and contradiction audit"
category: "Knowledge Engineering"
tagline: "When the vault has old or conflicting notes or an agent resumes a long task."
description: "When the vault has old or conflicting notes or an agent resumes a long task."
keywords: "knowledge, base, freshness, audit"
mode: "always"
enabled: true
builtin: true
---

# Knowledge-base freshness and contradiction audit

## Trigger
When the vault has old or conflicting notes or an agent resumes a long task.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Search by objective and keywords; compare modified times and source references; mark stale claims; identify conflicting decisions; ask owner only where irreconcilable; retain provenance.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- A freshness note lists current sources, conflicts, verification date and resolution; index corresponds to live files.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never silently delete a valid historic decision. Treat latest timestamp as a clue, not proof.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
