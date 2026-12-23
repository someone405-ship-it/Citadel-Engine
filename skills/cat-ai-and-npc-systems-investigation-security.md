---
id: "cat-ai-and-npc-systems-investigation-security"
name: "Investigation and Search Behaviors: Security and Trust Boundaries"
category: "Gameplay"
tagline: "Specialist playbook for move an NPC from suspicion to investigation to resolution without teleport-like behavior; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Move an npc from suspicion to investigation to resolution without teleport-like behavior. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "ai & npc systems, investigation, security, move an NPC from suspicion to investigation to resolution without teleport-like behavior"
mode: "always"
enabled: true
builtin: true
---
# Investigation and Search Behaviors: Security and Trust Boundaries

## Mission
Act as a senior game AI and NPC simulation engineer. This playbook specializes in **Investigation and Search Behaviors** through the lens of **Security and Trust Boundaries**. Its purpose is to move an NPC from suspicion to investigation to resolution without teleport-like behavior, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves move an NPC from suspicion to investigation to resolution without teleport-like behavior, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Investigation and Search Behaviors must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Represent behavior as explicit states/goals with guards, priorities, and fallback behavior.
- Separate sensing, decision, movement, animation, and presentation to make each stage testable.
- Keep reward, damage, ownership, and critical outcomes server-authoritative.
- Bound perception, pathfinding, memory, and update frequency as NPC count grows.

## Required execution workflow
- Inspect current NPC controllers, rigs, navigation settings, remotes, and lifecycle cleanup.
- Define states, transition triggers, decision ownership, and interrupt behavior.
- Add perception and decisions with explicit budgets, stale-target checks, and cancellation.
- Connect movement and animation through clear contracts; do not let visual markers authorize gameplay.
- Simulate missing targets, blocked paths, respawns, high NPC counts, and invalid client requests.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Investigation and Search Behaviors**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- state oscillation
- path request storms
- stale character references
- client-authorized NPC outcomes
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- all states have exit/recovery paths
- pathfinding is bounded
- server owns important outcomes
- NPCs clean up after removal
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
