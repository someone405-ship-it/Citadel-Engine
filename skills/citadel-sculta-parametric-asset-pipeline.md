---
id: "sculta-parametric-asset-pipeline"
name: "Sculta parametric asset pipeline"
category: "3D / CAD Engineering"
tagline: "When generating reusable geometry for Roblox, Blender or manufacturing export."
description: "When generating reusable geometry for Roblox, Blender or manufacturing export."
keywords: "sculta, parametric, asset, pipeline"
mode: "always"
enabled: true
builtin: true
---

# Sculta parametric asset pipeline

## Trigger
When generating reusable geometry for Roblox, Blender or manufacturing export.

## Required inputs
- Current task, acceptance criteria and owner constraints.
- Relevant project source, runtime state and matching Obsidian notes.
- Required permissions, provider/tool availability and target environment.

## Procedure
1. Read the current Citadel task, dashboard and live `Vault-Index.md`; refresh the vault index before resuming work.
2. Search the exact task subject and read the full relevant notes. Inspect the current code/config/runtime before proposing changes.
3. Define dimensions/material parameters; model with named operations; checkpoint; build strict geometry; inspect normals/topology; export intended format; validate scale/origin/import round-trip.
4. Implement in small, reversible steps. Keep changes inside the assigned project area and communicate ownership through the shared task/handoff.
5. Validate with narrow tests first, then the relevant regression suite. Record exact commands, outputs and environment limitations.
6. Save a dated Obsidian note with task ID, sources, decisions, changed paths, evidence, risks and next step. Update agent/task status and refresh the vault index.

## Acceptance gates
- Parametric source retained; export opens in target consumer; topology/lint clean; dimensions and units documented.
- No unrelated source files or user data are changed.
- Every material claim is traceable to code, a test, a source note or an observed runtime result.

## Security and failure handling
- Keep writes inside the Sculta workspace; document native runtime limitations.
- If a required tool or environment is unavailable, stop that branch safely, record it as BLOCKED, and do not invent a successful result.
- Preserve the last known-good artifact and explain how to roll back. Never expose credentials, tokens, cookies or secrets in notes or logs.
