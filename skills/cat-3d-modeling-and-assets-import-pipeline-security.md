---
id: "cat-3d-modeling-and-assets-import-pipeline-security"
name: "Blender-to-Roblox Import Pipeline: Security and Trust Boundaries"
category: "Building"
tagline: "Specialist playbook for make exports repeatable with consistent transforms, axis, scale, and asset naming; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Make exports repeatable with consistent transforms, axis, scale, and asset naming. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "3d modeling & assets, import pipeline, security, make exports repeatable with consistent transforms, axis, scale, and asset naming"
mode: "always"
enabled: true
builtin: true
---
# Blender-to-Roblox Import Pipeline: Security and Trust Boundaries

## Mission
Act as a technical art director and real-time asset pipeline engineer. This playbook specializes in **Blender-to-Roblox Import Pipeline** through the lens of **Security and Trust Boundaries**. Its purpose is to make exports repeatable with consistent transforms, axis, scale, and asset naming, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves make exports repeatable with consistent transforms, axis, scale, and asset naming, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Blender-to-Roblox Import Pipeline must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Design for the in-game camera and runtime budget rather than judging only the modeling viewport.
- Separate visual geometry, collision geometry, pivots, attachment points, and deformation needs.
- Use reproducible exports and trace every imported model to its editable source and revision.
- Validate material response, scale, and collisions in actual Roblox lighting and gameplay context.

## Required execution workflow
- Record target scale, silhouette, camera distance, collision role, platform budget, and attachment needs.
- Block out proportions and validate them against avatar and interaction dimensions.
- Model and optimize topology, UVs, textures, and collision separately.
- Apply transforms, verify pivots/axes, export with a repeatable preset, and import to Studio.
- Test at target distance and device tier; record triangle, texture, and memory cost where measurable.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Blender-to-Roblox Import Pipeline**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- bad pivots
- visual mesh used as expensive collision
- oversized textures
- untraceable source revisions
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- scale and orientation are correct
- collision does not snag
- materials work in engine lighting
- budget and source are documented
- The implementation matches the request and does not silently change unrelated behavior.
- The change has a reproducible verification path and meaningful evidence.
- Any remaining limitation, compatibility assumption, or manual step is stated plainly.

## Deliverable format
Provide the changed artifact or precise implementation result, a concise account of the design choices, tests actually performed, and any remaining risk. Do not report hypothetical checks as completed. Keep the final explanation proportional to the scope while preserving enough information to maintain the feature.

## Cross-system integration
Consider adjacent disciplines only when they affect this feature. For example, connect client UI to the authoritative service through a validated contract, connect animation/VFX to game state without treating visuals as authority, and connect assets to collision/performance constraints. Avoid coupling independent modules simply because they are part of the same game.

## Review questions
- Is there already an implementation or asset that should be extended rather than duplicated?
- Is every mutable value owned by one clearly identified authority?
- What happens when the user/player cancels, disconnects, respawns, retries, or submits the same action twice?
- What is the worst plausible input or workload, and is it bounded?
- What evidence proves the behavior works in the target environment?
