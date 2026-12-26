---
id: lighting-atmosphere-audio
name: "Future Lighting & Spatial Audio"
category: "Polish"
tagline: "Value contrast, calibrated Atmosphere haze/glare, SoundGroup sliders & pitch-jittered spatial audio without bloom blur."
mode: always
builtin: true
enabled: true
---
# Future Lighting & Spatial Audio

## Core Rules
- Use `Lighting.Technology = Enum.Technology.Future`, balanced `EnvironmentDiffuseScale` (`0.65`) / `SpecularScale` (`0.75`), and `Atmosphere` (`Density = 0.18..0.38`).
- Keep `BloomEffect` selective (`Threshold >= 1.15`, `Intensity <= 0.35`) so highlights pop cleanly without blinding mist.
- Organize audio under dedicated `SoundGroup`s (`Music`, `SFX`, `UI`) in `SoundService`, applying subtle pitch randomization (`0.94..1.06`) on repeated impacts/steps.

## Anti-Slop Rejection Gates
- Zero pitch-black rooms obscuring navigation (`Ambient >= RGB(22,25,34)`); zero unrequested Roblox Terrain/Materials.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Audio & Music**, Confirm spatial origin, attenuation, loop seams, volume groups, voice limits, captions, and asset rights/provenance.
