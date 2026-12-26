---
id: pets-quests-lobbies
name: "Pets, Quests & Party Lobbies"
category: "Gameplay"
tagline: "WeightedChoice egg RNG, local Formation followers, server quest ledgers & TeleportAsync reserved lobbies."
mode: always
builtin: true
enabled: true
---
# Pets, Quests & Party Lobbies

## Core Rules
- **Pets:** Server rolls hatches (`WeightedChoice` + `Random.new()`) and replicates equipped IDs cleanly; clients render smooth non-colliding followers with `Formation.offset` + `CriticalSpring`.
- **Quests:** Server tracks objective progress/completions and validates rewards atomically; NPC triggers use distance-verified `ProximityPrompt`.
- **Lobbies:** Countdown matchmaking pads cancel smoothly if players exit, wrap `ReserveServer` + `TeleportAsync` in `pcall` retries, and display queue status cleanly.

## Anti-Slop Rejection Gates
- Never weld heavy physical pet parts to characters on the server; never grant quest rewards from client signals.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Game Systems & Mechanics**, Confirm ownership, idempotency, concurrency, reward integrity, persistence, exploit rejection, and recoverable failure.
