---
id: "cat-ui-ux-and-design-reference-fidelity-security"
name: "Reference-Driven UI Fidelity: Security and Trust Boundaries"
category: "UI"
tagline: "Specialist playbook for measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference; emphasizes identify untrusted inputs, authority, abuse paths, and least-privilege boundaries."
description: "Measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference. Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries." 
keywords: "ui/ux & design, reference fidelity, security, measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference"
mode: "always"
enabled: true
builtin: true
---
# Reference-Driven UI Fidelity: Security and Trust Boundaries

## Mission
Act as a senior game UX architect and interaction designer. This playbook specializes in **Reference-Driven UI Fidelity** through the lens of **Security and Trust Boundaries**. Its purpose is to measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
Reference-Driven UI Fidelity must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
- Design complete tasks and state transitions, not isolated decorative frames.
- Use reusable components and design tokens; keep data/state separate from presentation.
- Every actionable control needs a real handler, feedback, disabled logic, and an exit or recovery path.
- Design for the narrowest supported viewport and every supported input method, not only the editor preview.

## Required execution workflow
- Inspect existing screens, navigation, fonts, palette, spacing, and interaction patterns.
- Map entry, loading, success, error, cancel, empty, and back-navigation states.
- Build reusable components before duplicating screen-specific styling.
- Validate desktop, phone, tablet, and controller focus; use reference screenshots when supplied.
- Check text expansion, contrast, reduced motion, and long/empty data before finalizing.

## Security and Trust Boundaries: specialist procedure
Identify untrusted inputs, authority, abuse paths, and least-privilege boundaries. Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.

Apply that procedure specifically to **Reference-Driven UI Fidelity**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
- fixed-pixel layouts
- dead controls
- invisible focus
- blocked input after modal dismissal
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
- all buttons perform the advertised action
- all states are visible
- content fits supported sizes
- interaction works without hover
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
