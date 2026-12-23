---
id: "cat-animation-and-vfx-cutscenes-security"
name: "Cutscene Animation Systems: Security and Trust Boundaries"
category: "Animations"
tagline: "Specialist playbook for manage camera ownership, skip, interruption, character state, and return to gameplay; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Manage camera ownership, skip, interruption, character state, and return to gameplay. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "animation & vfx, cutscenes, security, manage camera ownership, skip, interruption, character state, and return to gameplay"
mode: "always"
enabled: true
builtin: true
---
# Cutscene Animation Systems: Security and Trust Boundaries

## Mission
Act as a senior character animation and real-time VFX technical director. This playbook specializes in **Cutscene Animation Systems** through the lens of **Security and Trust Boundaries**. Its purpose is to manage camera ownership, skip, interruption, character state, and return to gameplay, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves manage camera ownership, skip, interruption, character state, and return to gameplay, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Cutscene Animation Systems must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Treat rig compatibility, animation priority, transitions, and interruption as explicit runtime contracts.
- Use visual timing to support game feel, but keep hit validation and authoritative outcomes on the server.
- Pool transient effects only with complete reset and cleanup; bound emitters and concurrent instances.
- Respect readability, accessibility, camera comfort, and lower-end device budgets.

## Required execution workflow
- Inspect rig type, joints, animation ownership, existing priorities, markers, and effect attachment points.
- Define entry/exit, blend, cancel, respawn, and network behavior for each animation state.
- Prototype the smallest readable motion/effect and synchronize only necessary events.
- Add impact, camera, and audio layers with intensity controls and pooling rules.
- Test interrupted actions, rig variants, low-end settings, and repeated spawn/despawn cycles.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Cutscene Animation Systems**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- priority conflicts
- stuck tracks
- unbounded emitters
- client markers used as damage authority
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- animation can be interrupted
- effects clean up
- rig support is explicit
- VFX scale is device-aware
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
