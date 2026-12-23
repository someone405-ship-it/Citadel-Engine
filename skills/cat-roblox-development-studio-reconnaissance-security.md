---
id: "cat-roblox-development-studio-reconnaissance-security"
name: "Studio Project Reconnaissance: Security and Trust Boundaries"
category: "Game Cloning"
tagline: "Specialist playbook for inspect the live DataModel, scripts, assets, settings, and existing conventions before changing anything; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Inspect the live datamodel, scripts, assets, settings, and existing conventions before changing anything. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "roblox development, studio reconnaissance, security, inspect the live DataModel, scripts, assets, settings, and existing conventions before changing anything"
mode: "always"
enabled: true
builtin: true
---
# Studio Project Reconnaissance: Security and Trust Boundaries

## Mission
Act as a senior Roblox platform architect and Studio workflow engineer. This playbook specializes in **Studio Project Reconnaissance** through the lens of **Security and Trust Boundaries**. Its purpose is to inspect the live DataModel, scripts, assets, settings, and existing conventions before changing anything, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves inspect the live DataModel, scripts, assets, settings, and existing conventions before changing anything, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Studio Project Reconnaissance must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Treat the live DataModel and the existing project as the source of truth; inspect before creating or moving instances.
- Keep authoritative gameplay rules on the server and presentation/input on clients; explicitly document every boundary.
- Use existing services, modules, tags, assets, and conventions where they already solve the problem; do not create parallel systems.
- Handle join, respawn, leave, Studio stop, and rejoin paths as first-class lifecycle states.

## Required execution workflow
- Read the current place structure and relevant scripts; record exact owners, callers, and existing contracts.
- Trace the complete player or asset lifecycle and identify the authority for each mutable value.
- Define the smallest change that satisfies the feature without replacing unrelated systems.
- Implement incrementally, preserve naming and hierarchy conventions, and avoid duplicate connections or workers.
- Verify in Studio and across relevant device/input modes; report which runtime paths were not available to test.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Studio Project Reconnaissance**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- duplicate runtime services
- client-trusted outcomes
- respawn and leave leaks
- unbounded background loops
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- the intended place and service paths exist
- player lifecycle does not duplicate listeners
- replicated state has a named authority
- Studio output contains no new unexplained errors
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
