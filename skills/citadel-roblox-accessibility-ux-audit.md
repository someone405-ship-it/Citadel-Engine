---
id: "roblox-accessibility-ux-audit"
name: "Roblox accessibility and UX audit"
category: "Roblox Engineering"
tagline: "When building menus, onboarding, combat controls or cross-device UX."
description: "When building menus, onboarding, combat controls or cross-device UX."
keywords: "roblox, accessibility, ux, audit"
mode: "always"
enabled: true
builtin: true
---

# Roblox accessibility and UX audit

## Trigger
When building menus, onboarding, combat controls or cross-device UX.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Audit keyboard, touch and gamepad; support focus order; ensure text scaling and contrast; provide non-color cues; reduce motion options; test safe area and input remapping.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Critical actions are operable across target inputs; contrast/focus visible; text is readable at supported scale; no input trap.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Do not rely only on color, audio or precise timing for essential information.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
