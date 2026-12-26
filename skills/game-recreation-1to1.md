---
id: game-recreation-1to1
name: "1:1 Game Recreation Architecture"
category: "Game Cloning"
tagline: "Decompose core loop, camera/feel, UI grammar, VFX, and map proportions faithfully without stubs or Terrain/Material slop."
mode: always
builtin: true
enabled: true
---
# 1:1 Game Recreation Architecture

## Execution Pipeline
1. **Spec First:** Map target mechanics cleanly: core win/loss loop, movement/camera tuning, UI hierarchy, ability mechanics/VFX, and spatial proportions.
2. **Environment Discipline:** Obey NO `Terrain` and NO unrequested `Enum.Material` rules�craft crisp `SmoothPlastic` geometry & custom palettes unless the user explicitly asks for Terrain/Materials.
3. **Authored Polish:** Build real ViewModels, multi-part props, `KeyframeSequence` attacks/dashes, and responsive `ScreenGui` screens (zero primitive placeholder blocks).
4. **Verification Gate:** Run `analyze_luau` on scripts + `start_stop_play` + `screen_capture` to prove end-to-end playability.

## Anti-Slop Rejection Gates
- Never ship TODO print stubs, fake loading spinners, or mismatched aspect UIs.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Roblox Development**, Confirm the real DataModel path, service owner, lifecycle, client/server boundary, Studio state, and publish compatibility.
