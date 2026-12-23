---
id: "code-review-regression-triage"
name: "Code review and regression triage"
category: "AI Engineering"
tagline: "When reviewing large diffs or diagnosing a test regression."
description: "When reviewing large diffs or diagnosing a test regression."
keywords: "code, review, regression, triage"
mode: "always"
enabled: true
builtin: true
---

# Code review and regression triage

## Trigger
When reviewing large diffs or diagnosing a test regression.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Read diff and call sites; inspect invariants; map failures to changed behavior; reproduce; separate regression from baseline failure; add targeted tests; review rollback.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Findings ordered by severity with path/line; regression reproduces; fix has test; no unsupported claim of full coverage.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Never conceal failing tests or label flaky tests as passed.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
