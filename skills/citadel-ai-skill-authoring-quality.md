---
id: "ai-skill-authoring-quality"
name: "AI skill authoring quality"
category: "AI Engineering"
tagline: "When generating or improving skill library entries."
description: "When generating or improving skill library entries."
keywords: "ai, skill, authoring, quality"
mode: "always"
enabled: true
builtin: true
---

# AI skill authoring quality

## Trigger
When generating or improving skill library entries.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define trigger, prerequisites, inputs, ordered steps, examples, validation, error recovery, security, outputs and limitations; check overlap; use grounded references; score structure only heuristically.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Skill can be invoked as a procedure; no contradiction with global contract; examples testable; duplication reviewed.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not equate word count or heuristic completeness with technical correctness.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
