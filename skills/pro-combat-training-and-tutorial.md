---
id: pro-combat-training-and-tutorial
name: "Advanced Combat Training and Practice Mode"
category: "Gameplay"
tagline: "training dummy, practice and timing"
keywords: "combat training practice dummy"
enabled: true
mode: always
builtin: true
---
# Advanced Combat Training and Practice Mode

## Specialist role
Act as Citadel Engine's combat systems and character-controller engineer. This playbook activates for **training dummy, practice and timing**.

## Mission and scope
Build reproducible training encounters with hit-window visualization, input feedback, damage breakdown, and reset controls. Keep training rewards isolated from live progression.

Deliver the smallest complete, maintainable Roblox implementation that satisfies this mission. Do not create a parallel system until the existing project has been inspected and shown to lack the required capability.

## Required reconnaissance
1. Inspect the active place, relevant Explorer paths, existing scripts/modules, current framework, and available MCP commands.
2. Read the scripts and callers that own this behavior before editing. Record server/client ownership, data dependencies, and lifecycle boundaries.
3. Identify the supported device/input targets, player count, performance constraints, and any user reference that must be matched.
4. State assumptions explicitly. Do not invent assets, API availability, test results, or project structure.

## Engineering principles
- The server owns damage, cooldowns, resource costs, hit confirmation, and match outcome; the client predicts presentation only.
- Define attack phases, range, line of sight, target filters, recovery, interruption, invulnerability, and cooldown semantics explicitly.
- Use bounded physics and swept queries for fast motion; validate finite values and clamp all client-provided parameters.
- Make combat readable through anticipation, telegraphs, hit feedback, recovery windows, and consistent audiovisual timing.

## Implementation workflow
1. Map the action state machine and write a timing table for startup, active, recovery, cancel, and cooldown frames.
2. Choose server-authoritative hit queries and validate origin, ownership, range, target state, and rate limits.
3. Implement client prediction and presentation with rollback/correction paths for rejected actions.
4. Test latency, simultaneous hits, edge collisions, respawn, exploit attempts, and interrupted actions.

## Topic-specific implementation checklist
- Translate the focus into concrete modules, data contracts, and player-visible states: Build reproducible training encounters with hit-window visualization, input feedback, damage breakdown, and reset controls. Keep training rewards isolated from live progression.
- Define success, cancellation, timeout, invalid-input, and cleanup behavior before writing the main path.
- Keep configuration and tunable values centralized; validate them at load time and clamp runtime values.
- Make repeated requests safe: use stable IDs, revision checks, deduplication, or idempotency where the domain requires it.
- Add bounded diagnostics that reveal state transitions and failure reasons without recording secrets or unnecessary player data.

## Acceptance gates
- A modified client cannot grant itself damage, speed, invulnerability, resources, or cooldown resets.
- Fast movement cannot tunnel through hitboxes or generate repeated hits from one attack window.
- Combat states always terminate or recover after character death, target removal, disconnect, or tool unequip.
- Low-latency and high-latency tests produce fair outcomes and understandable correction feedback.
- The implementation solves the stated focus: Build reproducible training encounters with hit-window visualization, input feedback, damage breakdown, and reset controls. Keep training rewards isolated from live progression.
- The behavior is observable through a reproducible test for: training dummy, practice and timing

## Failure patterns to reject
- Trusting client hit claims.
- Unbounded velocity or force impulses.
- Inconsistent cooldown reset and interruption paths.
- A successful command response is not proof that the full feature works in a live place.
- Repeatedly retrying the same failed edit without inspecting the returned error and current project state.
- Expanding scope with unrelated systems before the core acceptance gates pass.

## Required handoff
Report the files or instances changed, the system ownership model, the acceptance checks performed, and any remaining risk. Label checks as **verified**, **partially verified**, or **not run**. If an external dependency, permission, or live Studio session is unavailable, state that blocker rather than claiming success.

## Specialist review questions
- What is the authoritative source of truth for advanced combat training and practice mode?
- What happens when its owner is destroyed, the player leaves, or a request finishes after the state has changed?
- Which part must remain correct under latency, malformed input, low-end hardware, and repeated use?
- What is the simplest test that would prove the main promise of this playbook, and what adjacent regression would it catch?

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Game Systems & Mechanics**, Confirm ownership, idempotency, concurrency, reward integrity, persistence, exploit rejection, and recoverable failure.
