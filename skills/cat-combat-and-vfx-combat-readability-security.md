---
id: "cat-combat-and-vfx-combat-readability-security"
name: "Combat Readability Review: Security and Trust Boundaries"
category: "Combat & VFX"
tagline: "Specialist playbook for audit overlapping effects, visual noise, silhouette clarity, and action recognition; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Audit overlapping effects, visual noise, silhouette clarity, and action recognition. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "combat & vfx, combat readability, security, audit overlapping effects, visual noise, silhouette clarity, and action recognition"
mode: "always"
enabled: true
builtin: true
---
# Combat Readability Review: Security and Trust Boundaries

## Mission
Act as a senior combat systems engineer and real-time VFX technical artist. This playbook specializes in **Combat Readability Review** through the lens of **Security and Trust Boundaries**. Its purpose is to audit overlapping effects, visual noise, silhouette clarity, and action recognition, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves audit overlapping effects, visual noise, silhouette clarity, and action recognition, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Combat Readability Review must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Visual effects communicate game state but never determine authoritative hit, damage, ownership, or reward outcomes.
- Separate telegraph, action, confirmation, impact, recovery, and cleanup so feedback matches real combat timing.
- Keep particles, lights, trails, sounds, projectiles, and pooled objects bounded under worst-case player counts.
- Preserve readability, accessibility, and input control; flashy effects must not hide critical threats or targets.

## Required execution workflow
- Trace the authoritative combat event and its client presentation contract before editing effects.
- Define timing markers, cancellation behavior, network ownership, and visual fallback for missing assets.
- Implement one representative ability and verify its lifecycle before generalizing it.
- Test latency, duplicate events, interruption, respawn, dense combat, and low-end device budgets.
- Compare a measured worst-case scene and verify all temporary effects are cleaned up or returned to pools.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Combat Readability Review**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- client-trusted damage
- effects hiding telegraphs
- unbounded particle/instance growth
- orphaned effects after respawn
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- visual timing matches server-confirmed actions
- effect work is bounded
- cleanup is deterministic
- combat remains readable on target devices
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
