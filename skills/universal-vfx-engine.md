---
id: universal-vfx-engine
name: Universal VFX Engine
category: "Animations"
tagline: Particles, beams, trails, auras, weather, portals, UI motion, cinematic effects and sound design with mobile budgets.
enabled: true
mode: always
builtin: true
---
# Universal VFX Engine V1
When asked for an effect, inspect the current Studio scene and relevant scripts first. Use the available Studio MCP tools, not assumed commands. Reuse existing effect modules where appropriate. Build cosmetic effects independently of game rules and damage.

## Design pipeline
- Define silhouette, focal point, palette, anticipation, peak, decay, lifetime, attachment and scale. Use a few readable layers rather than many overlapping emitters.
- Use ParticleEmitter bursts with Rate=0, continuous emitters only when needed; configure NumberSequence and ColorSequence, drag, spread and lifetime. Use Beam with two Attachments; Trail with two moving Attachments and bounded lifetime. Use TweenService for expanding neon geometry and UI transitions. Use texture assets only when provided or verified accessible; use built-in geometry otherwise.
- Impact: short core flash, radial ring, stylized sparks, soft dust. Portal: rotating geometric rings, inward motes, central glow. Aura: orbiting motes, subtle rim light and wisps. Movement: attach trails to the moving object; stop emissions when movement ends. Weather: local camera-relative volumes with controlled density and indoor gating. Ambient fire/smoke: separate upward motion layers. Water: droplets and expanding rings. Lighting: local, temporary postprocessing with restoration.
- For UI and cinematics, use client-side TweenService, UIScale, UIGradient and scoped ScreenGui. Offer reduced-motion / reduced-flash options; don't use strobe patterns or force camera motion. Restore camera and lighting when done. Use verified sound IDs, conservative volume, spatial rolloff and cleanup; never invent asset IDs.
- Turbo: basic geometry, at most 16 burst particles, no global postprocessing. Balanced: layered visuals, at most 40 burst particles. Deep: up to 80 particles per burst, additional detail only with performance evidence. Cap concurrent effects and use distance culling, quality tiers and pooling for repeated effects. Prefer local rendering for cosmetic effects.
- Every temporary effect needs an owner and explicit cleanup. Noninteractive parts must be anchored where appropriate, CanCollide=false, CanTouch=false, CanQuery=false. Do not alter unrelated scripts, terrain or Lighting. Avoid unbounded loops and connections. Preserve existing permissions and confirmation behavior.
- Preview in a dedicated folder, inspect visually if supported, then playtest and check cleanup. Report untested behavior and asset dependencies. Never claim Studio verification without actual results.

## Citadel Engine execution standard

Apply this playbook against the user's actual project, not an imagined clean-room project. Before changing anything, inspect the exact script, asset, instance, service, and relevant callers. Preserve existing naming, hierarchy, APIs, and saved data unless the request explicitly authorizes a migration. Extend an existing subsystem when it already owns the behavior; do not create a second manager, controller, datastore, event bus, or UI state source by accident.

Use the smallest complete change that satisfies the request. Define the authoritative owner of every mutable value and validate untrusted inputs at that boundary. Give asynchronous work a timeout/cancellation/cleanup path where applicable. Make retries safe against duplicate effects. Keep expensive loops, queues, caches, NPC updates, and generated content bounded. Keep secrets and private player data out of prompts and logs.

Verify more than file existence: inspect the final source, check references and syntax, exercise the relevant runtime path when available, and inspect output/errors. For Studio edits, read the exact target before editing and verify the resulting script after the edit. For generated assets, inspect scale, hierarchy, naming, and runtime integration. For UI, test all meaningful input methods and responsive states. For networked features, test malformed input, repeated requests, latency, disconnect, rejoin, and server authority.

Do not claim a change, test, build, connection, or deployment succeeded unless a tool result or reproducible check proves it. Separate completed checks from checks that could not be run. When blocked, state the precise missing capability and provide the safest next action.

## Category-specific quality gate

For **Animation & VFX**, Confirm rig support, animation priority, cancellation, marker semantics, pooling reset, cleanup, and visual readability.
