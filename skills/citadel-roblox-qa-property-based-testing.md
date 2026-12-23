---
id: "roblox-qa-property-based-testing"
name: "Roblox property-based and fuzz testing"
category: "Roblox Engineering"
tagline: "When validating complex gameplay systems, remotes, saves or random world generation."
description: "When validating complex gameplay systems, remotes, saves or random world generation."
keywords: "roblox, qa, property, based, testing"
mode: "always"
enabled: true
builtin: true
---

# Roblox property-based and fuzz testing

## Trigger
When validating complex gameplay systems, remotes, saves or random world generation.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define invariants; generate bounded random inputs; fuzz malformed payloads; test state sequences; capture seeds for reproduction; minimize failing cases.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Failures are reproducible; invariants cover critical state; fuzzing is bounded and does not corrupt production data.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Run against isolated test environments and fake stores, never production player data.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
