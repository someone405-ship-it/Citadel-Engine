#!/usr/bin/env python3
"""Generate 320 additional advanced Citadel Engine specialist playbooks.

The generator is deterministic and standard-library-only. New playbooks use
pro-* IDs so they never overwrite the existing core/mega/x skill catalog.
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

CATEGORIES = {
    "UX & Interface": {
        "role": "senior Roblox interface architect",
        "principles": [
            "Treat information hierarchy, interaction state, layout constraints, and motion as one system; do not style isolated frames without mapping the full flow.",
            "Use responsive Scale-first layouts with explicit constraints, safe-area handling, and deliberate desktop, phone, tablet, and gamepad behavior.",
            "Separate presentation from state and data; derive visible controls from one authoritative UI state model rather than scattered booleans.",
            "Use reusable components, design tokens, stable item IDs, and explicit empty, loading, error, disabled, hover, pressed, and selected states.",
        ],
        "workflow": [
            "Inventory existing ScreenGuis, component patterns, fonts, palette, spacing, and navigation before creating replacements.",
            "Map the user journey and state transitions; specify the primary action, secondary actions, cancellation path, and recovery path.",
            "Build a small reusable component system and implement the critical flow before decorative polish.",
            "Check layout at representative resolutions and input modes; capture evidence for clipped, overlapping, or unreachable controls.",
        ],
        "gates": [
            "Every actionable control has a visible state and a real event handler; no decorative button masquerades as working functionality.",
            "Text remains readable without relying on fixed pixel positions; long names, localization, empty data, and narrow screens are tested.",
            "Focus order and selected-item identity remain stable after sorting, filtering, opening, closing, and refreshing data.",
            "Animation cancellation, modal dismissal, and controller back behavior cannot leave invisible input-blocking overlays.",
        ],
        "avoid": ["hard-coded positions that only work at one aspect ratio", "state duplicated across unrelated LocalScripts", "decorative gradients that reduce contrast or obscure hierarchy"],
    },
    "Game Design": {
        "role": "principal systems and experience designer",
        "principles": [
            "Start with a player promise and a repeatable core loop; every feature must reinforce the loop or have a measurable reason to exist.",
            "Model player motivation, choice, feedback, mastery, social context, and session length before tuning rewards or adding content.",
            "Distinguish onboarding, first-session success, mid-game mastery, long-term goals, and endgame rather than treating progression as one linear bar.",
            "Make randomness legible and fair; communicate risk, reward odds where required, and the player's meaningful control over outcomes.",
        ],
        "workflow": [
            "Write the player fantasy, target session, primary loop, secondary loops, and intended emotional rhythm in plain language.",
            "Draw the progression and economy dependency graph; identify bottlenecks, dead ends, dominant strategies, and runaway rewards.",
            "Prototype the smallest playable slice with measurable events before expanding content breadth.",
            "Run a short playtest, record where players hesitate or abandon, and change one high-impact cause at a time.",
        ],
        "gates": [
            "A new player can explain the immediate objective and make a meaningful first choice without external instructions.",
            "Each progression step has a clear source, sink, feedback signal, and reason to continue.",
            "Failure teaches or offers a recovery route; it does not create an unexplained soft lock or unrecoverable loss.",
            "Difficulty, reward rates, and session pacing are tested with low-skill, typical, and highly-skilled play styles.",
        ],
        "avoid": ["engagement loops built on confusing timers or coercive pressure", "rewards disconnected from effort and risk", "adding features before validating the core loop"],
    },
    "Worldbuilding": {
        "role": "senior level and environment designer",
        "principles": [
            "Design spaces around player navigation, sightlines, landmark hierarchy, traversal time, encounter intent, and memory—not decoration alone.",
            "Build modular kits with consistent grid, pivots, collision, material, and naming rules so authored and procedural content compose cleanly.",
            "Control visual density and silhouettes; protect navigable routes and critical gameplay landmarks from decorative noise.",
            "Use streaming-aware segmentation, bounded generation, and deterministic seeds for large or procedural environments.",
        ],
        "workflow": [
            "Inspect the current map, spawn routes, camera behavior, streaming settings, and player movement capabilities.",
            "Block out the critical route with simple geometry and validate scale, flow, cover, visibility, and encounter spacing.",
            "Build repeated structures from a measured modular kit; define pivots, collision groups, and variation points.",
            "Add lighting, materials, landmarks, ambient detail, and procedural variation only after the blockout passes navigation tests.",
        ],
        "gates": [
            "Players can identify the next route and important destination using composition, signage, or landmarks.",
            "Collision matches visible geometry and does not create invisible blockers, snag points, or accidental shortcuts.",
            "Procedural placement is seeded, bounded, and checked for overlap, inaccessible objectives, and spawn safety.",
            "Streaming and mobile memory behavior are tested in the largest representative area, not only in a small Studio scene.",
        ],
        "avoid": ["detail-first construction before route validation", "unbounded procedural loops or uncontrolled instance counts", "landmarks hidden by fog, clutter, or camera occlusion"],
    },
    "3D Assets": {
        "role": "technical art director and Roblox asset pipeline engineer",
        "principles": [
            "Define silhouette, scale, intended camera distance, material response, collision, and performance budget before modeling.",
            "Keep render geometry, collision geometry, pivots, attachments, and gameplay hit regions as intentionally separate concerns.",
            "Use clean topology, efficient UVs, consistent texel density, named material slots, and repeatable export settings.",
            "Validate assets in Roblox lighting and at target camera distance; a pretty Blender viewport is not a Roblox acceptance test.",
        ],
        "workflow": [
            "Record target dimensions, triangle budget, texture sizes, collision needs, attachment points, and required LODs.",
            "Create a blockout and inspect silhouette, proportions, and readable features at actual in-game scale.",
            "Model, retopologize, unwrap, texture, and prepare low-cost collision; apply transforms and verify pivots.",
            "Export through a named pipeline, import to Studio, test materials and scale, then profile the asset in context.",
        ],
        "gates": [
            "The imported asset has the expected orientation, scale, pivot, material slots, and attachment coordinates.",
            "Collision is simple and stable, with no needless triangle-heavy collision hulls or invisible snag surfaces.",
            "Textures and meshes fit the target memory and rendering budget for the intended device tier.",
            "Asset naming, source file, export preset, and revision can be traced without guessing.",
        ],
        "avoid": ["unapplied transforms and inconsistent pivots", "using render meshes as complex collision without testing", "oversized textures or excessive tiny decorative meshes"],
    },
    "Animation": {
        "role": "character animation and procedural motion engineer",
        "principles": [
            "Plan animation around rig topology, movement intent, timing, contact, anticipation, follow-through, and interruption rules.",
            "Use explicit animation priorities and state transitions; locomotion, action, additive layers, and emotes must not fight each other.",
            "Keep gameplay authority separate from animation playback; a client marker may drive visuals but must not authorize damage or rewards.",
            "Make tracks, connections, and procedural update loops cancellable and clean them up on respawn, unequip, and state exit.",
        ],
        "workflow": [
            "Inspect R6/R15/custom rig joints, animation ownership, existing controllers, priorities, and asset permissions.",
            "Define state entry/exit conditions, blend durations, interruption priority, and marker semantics.",
            "Implement a small transition graph, then layer procedural motion only where authored animation needs it.",
            "Test speed changes, jumps, landing, tool swaps, respawn, network ownership, and animation asset failure.",
        ],
        "gates": [
            "No two high-priority tracks unintentionally override each other or leave the rig in a stuck pose.",
            "Markers are treated as timing signals only; server-side attack windows and hit validation remain authoritative.",
            "R6, R15, and custom rigs either work explicitly or fail with a clear supported-rig message.",
            "Track and connection cleanup is verified after repeated state changes and character respawns.",
        ],
        "avoid": ["assuming every character has the same joint names", "client animation markers deciding server damage", "uncancelled tracks and per-frame allocations"],
    },
    "Combat & Movement": {
        "role": "combat systems and character-controller engineer",
        "principles": [
            "The server owns damage, cooldowns, resource costs, hit confirmation, and match outcome; the client predicts presentation only.",
            "Define attack phases, range, line of sight, target filters, recovery, interruption, invulnerability, and cooldown semantics explicitly.",
            "Use bounded physics and swept queries for fast motion; validate finite values and clamp all client-provided parameters.",
            "Make combat readable through anticipation, telegraphs, hit feedback, recovery windows, and consistent audiovisual timing.",
        ],
        "workflow": [
            "Map the action state machine and write a timing table for startup, active, recovery, cancel, and cooldown frames.",
            "Choose server-authoritative hit queries and validate origin, ownership, range, target state, and rate limits.",
            "Implement client prediction and presentation with rollback/correction paths for rejected actions.",
            "Test latency, simultaneous hits, edge collisions, respawn, exploit attempts, and interrupted actions.",
        ],
        "gates": [
            "A modified client cannot grant itself damage, speed, invulnerability, resources, or cooldown resets.",
            "Fast movement cannot tunnel through hitboxes or generate repeated hits from one attack window.",
            "Combat states always terminate or recover after character death, target removal, disconnect, or tool unequip.",
            "Low-latency and high-latency tests produce fair outcomes and understandable correction feedback.",
        ],
        "avoid": ["trusting client hit claims", "unbounded velocity or force impulses", "inconsistent cooldown reset and interruption paths"],
    },
    "Luau Engineering": {
        "role": "staff-level Luau software engineer",
        "principles": [
            "Prefer strict, typed, small modules with explicit ownership, clear public contracts, and predictable initialization order.",
            "Make asynchronous work cancellable and stale-result-safe; every yield is a race boundary that must be considered.",
            "Use explicit state machines and structured errors instead of loosely coupled boolean flags and silent pcall swallowing.",
            "Treat cleanup, idempotency, observability, and migration compatibility as first-class design requirements.",
        ],
        "workflow": [
            "Read the current implementation and its callers before changing a public method, event, or module boundary.",
            "Define typed inputs, outputs, error states, ownership, initialization, and teardown contracts.",
            "Implement the smallest cohesive module, then integrate through existing interfaces rather than duplicating systems.",
            "Run static analysis, inspect call sites, test edge cases, and document migration impact.",
        ],
        "gates": [
            "Public APIs have stable names, typed contracts, validated input, and documented lifecycle behavior.",
            "No unbounded waits, runaway loops, stale asynchronous writes, or leaked event connections remain.",
            "Errors preserve context and are observable; retries are bounded and distinguish transient from permanent failures.",
            "A change does not create a second source of truth or break existing callers without an explicit migration.",
        ],
        "avoid": ["giant scripts with hidden global state", "yielding inside mutation-critical callbacks without guards", "broad pcall blocks that hide failures"],
    },
    "NPC & AI": {
        "role": "game AI and NPC behavior engineer",
        "principles": [
            "Separate sensing, decision selection, navigation, animation, and action execution into observable subsystems.",
            "Use bounded perception, explicit aggression/leash rules, deterministic tie-breaking, and cooldown-aware decision logic.",
            "Pathfinding is asynchronous and fallible; handle blocked paths, stale paths, unreachable goals, and moving targets.",
            "Keep authoritative combat and rewards on the server while distributing non-critical visual behavior efficiently.",
        ],
        "workflow": [
            "Define NPC role, states, sensors, target priorities, movement capabilities, and failure/recovery states.",
            "Build the smallest state machine and instrument transitions, path requests, and decision reasons.",
            "Add perception and tactical choices with bounded update rates and cancellation tokens for stale work.",
            "Test crowds, blocked routes, target loss, respawns, server load, and exploit-facing interactions.",
        ],
        "gates": [
            "NPCs do not get stuck indefinitely; every path failure has a retry, fallback, or idle recovery policy.",
            "Target selection is explainable and stable; unreachable or invalid targets are rejected.",
            "Decision updates and path requests are budgeted by distance, state, and active-player relevance.",
            "Combat actions are validated on the server and cannot be triggered by an untrusted client signal.",
        ],
        "avoid": ["recomputing paths every frame", "AI state spread across unrelated scripts", "NPCs attacking through walls or beyond configured leash range"],
    },
    "Multiplayer & Networking": {
        "role": "multiplayer replication and network systems engineer",
        "principles": [
            "Define who owns each state field, which changes replicate, and whether updates are reliable, ordered, or safely droppable.",
            "Keep remote payloads compact, versioned, validated, and rate-limited; never broadcast data every frame without a budget.",
            "Design for latency, packet loss, reconnects, duplicate messages, out-of-order updates, and players leaving mid-operation.",
            "Separate durable progression from ephemeral match state and choose cross-server mechanisms accordingly.",
        ],
        "workflow": [
            "Draw the client/server state ownership map and enumerate each RemoteEvent/RemoteFunction contract.",
            "Set payload schemas, request IDs, rate limits, timeouts, sequence/revision guards, and rejection reasons.",
            "Implement replication around meaningful state deltas and client interpolation/prediction where appropriate.",
            "Test simulated latency, duplicate requests, reconnects, player churn, and high-concurrency conditions.",
        ],
        "gates": [
            "A client cannot mutate server-owned state by sending an untrusted snapshot or claimed result.",
            "Duplicate and stale messages are idempotently rejected or safely deduplicated.",
            "Network payload frequency and size are measured and remain within an explicit budget.",
            "Disconnect and reconnect do not strand locks, party members, queues, trades, or match state.",
        ],
        "avoid": ["replicating full state tables on every change", "trusting client timestamps or target identities", "unbounded retry loops and orphaned sessions"],
    },
    "Security & Data": {
        "role": "Roblox security and persistence engineer",
        "principles": [
            "Assume every client argument can be forged, replayed, duplicated, delayed, oversized, or maliciously typed.",
            "Validate identity, ownership, proximity, state, cooldown, quantity, and finite numeric bounds on the server.",
            "Use idempotent UpdateAsync-style mutations for durable data and design explicit lock, retry, and shutdown behavior.",
            "Never log credentials or trust a client-side receipt, price, balance, inventory, or trade confirmation.",
        ],
        "workflow": [
            "List assets, remotes, persistent records, privileged actions, and threat surfaces before editing.",
            "Write server-side schemas and invariants; reject malformed input before any mutation or yield.",
            "Design transaction keys, session locking, migration versions, recovery, and duplicate receipt handling.",
            "Run abuse tests for replay, race conditions, spoofed IDs, invalid numbers, and disconnect during commit.",
        ],
        "gates": [
            "All value-changing actions are server-authoritative and independently validated at the trust boundary.",
            "Retries cannot duplicate purchases, rewards, trades, receipts, or currency movement.",
            "Data migrations are versioned, reversible where practical, and tested against old and partial records.",
            "Secrets never enter source control, project memory, logs, screenshots, or player-visible output.",
        ],
        "avoid": ["client-authoritative money or inventory", "non-idempotent retry logic", "storing raw secrets in configuration committed to the project"],
    },
    "Economy & LiveOps": {
        "role": "economy designer and live-operations engineer",
        "principles": [
            "Model currency sources, sinks, velocity, stockpiles, price elasticity, and progression gates as one connected system.",
            "Keep paid and earned paths legible and fair; never imply odds, prices, or entitlements that the system does not guarantee.",
            "Make events configurable, time-zone-safe, observable, and resilient to missed schedules or server restarts.",
            "Every purchase/reward has a server authority path, idempotency key, receipt trail, and clear player feedback.",
        ],
        "workflow": [
            "Build an economy spreadsheet/model for sources, sinks, expected session earnings, and progression costs.",
            "Identify inflation loops, dominant farming routes, exploit multipliers, and pay-to-win pressure points.",
            "Implement catalog and event configuration separately from transaction logic; validate every purchase server-side.",
            "Monitor conversion, participation, economy velocity, event completion, and abnormal outliers after release.",
        ],
        "gates": [
            "Currency cannot be created through client arguments, duplicated retries, or race conditions.",
            "A player understands cost, reward, eligibility, event duration, and what happens after a failed transaction.",
            "Event schedules handle UTC boundaries, server restarts, late joins, and expired configuration safely.",
            "Reward rates and progression pacing are validated against realistic player behavior, not a single ideal path.",
        ],
        "avoid": ["unbounded currency faucets", "unclear purchase state after network failure", "timers that silently reset or punish legitimate reconnects"],
    },
    "Audio & VFX": {
        "role": "real-time audiovisual and effects engineer",
        "principles": [
            "Tie effects to gameplay events and animation timing; every burst needs a trigger, lifetime, owner, and cleanup policy.",
            "Use spatial audio intentionally with rolloff, emitter placement, priority, and occlusion appropriate to the scene.",
            "Design VFX hierarchy by distance and importance; reduce particle count, light count, and update frequency on constrained devices.",
            "Audio and visual feedback must communicate state without masking critical cues or overwhelming the player.",
        ],
        "workflow": [
            "Define the gameplay event, audience, duration, distance, visual priority, audio priority, and fallback behavior.",
            "Prototype with low-cost primitives and tune timing, silhouette, color, volume, and camera framing.",
            "Pool recurring emitters and schedule cleanup; avoid new expensive instances during burst-heavy events.",
            "Profile multiple simultaneous effects on mobile and desktop, then add scalable quality tiers.",
        ],
        "gates": [
            "Every effect is bounded by lifetime and has a cleanup path when the source or player disappears.",
            "Critical gameplay audio remains distinguishable from ambience, UI sounds, and overlapping effects.",
            "Effect count, light count, texture memory, and audio concurrency stay within documented budgets.",
            "Effects remain readable at different distances, lighting conditions, and accessibility settings.",
        ],
        "avoid": ["infinite particle emitters without ownership", "screen-filling effects that hide hazards or UI", "unbounded point lights and per-frame allocations"],
    },
    "QA & Testing": {
        "role": "quality engineering and release verification lead",
        "principles": [
            "Convert requirements into observable acceptance criteria and reproducible test cases before declaring a feature complete.",
            "Test normal paths, boundary inputs, failure paths, concurrency, respawn, reconnect, and device/input variations.",
            "Separate static analysis, integration checks, Studio playtests, performance profiling, and human usability review.",
            "A passing automated check is evidence for only what it actually covers; do not claim unrun tests passed.",
        ],
        "workflow": [
            "Write a test matrix for feature, role, device, game mode, persistence state, and expected behavior.",
            "Capture the baseline and define test data, setup steps, expected results, and cleanup steps.",
            "Run the smallest fast checks first, then integration and live Studio tests; preserve logs and reproduction steps.",
            "Verify fixes with the original failing case plus adjacent regression tests before marking work complete.",
        ],
        "gates": [
            "Each acceptance criterion maps to a concrete verification step and a recorded result.",
            "Failures have reproducible steps, environment details, expected/actual behavior, and relevant logs.",
            "Test cleanup leaves no temporary instances, modified player data, or stuck server processes.",
            "Release notes distinguish implemented, tested, partially tested, and unverified behavior.",
        ],
        "avoid": ["declaring success from code inspection alone", "tests that depend on hidden manual setup", "fixing symptoms without preserving the reproduction"],
    },
    "Performance": {
        "role": "real-time performance and optimization engineer",
        "principles": [
            "Profile before optimizing and record a reproducible baseline for frame time, memory, network traffic, and server activity.",
            "Optimize the dominant measured bottleneck; avoid speculative micro-optimizations that add complexity without impact.",
            "Bound instance count, task frequency, pathfinding, effects, replication, cache growth, and retained connections.",
            "Maintain quality tiers and graceful degradation for low-end phones rather than assuming a desktop-class device.",
        ],
        "workflow": [
            "Reproduce the slow scene or workload and record device, player count, graphics settings, and relevant counters.",
            "Use MicroProfiler, memory categories, script activity, and network statistics to isolate the main cost.",
            "Apply one targeted change behind a measurable hypothesis; retain a rollback point.",
            "Repeat the same workload and compare median and worst-case behavior, including stress and long-session runs.",
        ],
        "gates": [
            "The bottleneck and before/after measurements are recorded with equivalent test conditions.",
            "Optimizations do not alter gameplay correctness, hit detection, persistence, or accessibility behavior.",
            "Memory, connection, and instance counts remain stable over a long session and repeated respawns.",
            "The lowest supported device tier retains usable frame pacing and responsive controls.",
        ],
        "avoid": ["optimizing unmeasured code", "raising update frequency to hide synchronization problems", "trading correctness for a benchmark-only improvement"],
    },
    "Automation & Tooling": {
        "role": "developer productivity and agent-tooling engineer",
        "principles": [
            "Make tools discoverable, typed, versioned, observable, and safe to retry; every action must have a clear contract.",
            "Distinguish read-only operations from mutations and destructive operations; approval must precede high-impact actions.",
            "Keep setup reproducible with preflight checks, pinned or bounded dependencies, useful logs, and explicit recovery steps.",
            "Treat AI outputs as proposals until a tool confirms the actual result; never infer that code executed successfully.",
        ],
        "workflow": [
            "Map the current command surface, startup sequence, config formats, dependencies, and trust boundaries.",
            "Define schemas, timeouts, retry semantics, idempotency, approval gates, and structured result/error payloads.",
            "Add observability and fault-injection tests before wiring new automation into the user workflow.",
            "Verify clean install, upgrade, interrupted startup, missing dependency, offline mode, and rollback paths.",
        ],
        "gates": [
            "Every command has a discoverable schema, bounded timeout, predictable response, and useful error path.",
            "Non-idempotent actions are never automatically replayed after an ambiguous disconnect.",
            "The launcher identifies missing prerequisites and does not silently continue after failed dependency installation.",
            "A fresh extraction can be started using documented steps without relying on hidden files or machine-specific paths.",
        ],
        "avoid": ["silent failures and success-shaped error responses", "blindly retrying create/delete/purchase actions", "machine-specific absolute paths baked into shipped config"],
    },
    "Accessibility": {
        "role": "inclusive interaction and accessibility specialist",
        "principles": [
            "Do not communicate critical state through color alone; pair color with text, shape, iconography, or motion that can be disabled.",
            "Respect readable text sizes, safe touch areas, clear focus indicators, input remapping, and predictable navigation order.",
            "Provide equivalent ways to receive important information through visual, audio, and text channels where feasible.",
            "Avoid rapid flashing, forced camera motion, excessive screen shake, and time pressure without a reasonable alternative.",
        ],
        "workflow": [
            "Inventory critical actions, information, timing constraints, sensory cues, and supported input devices.",
            "Define accessible alternatives for color, sound, text size, reduced motion, and controller/keyboard input.",
            "Implement settings as persistent preferences and apply them consistently across UI, effects, audio, and gameplay cues.",
            "Test with keyboard, controller, touch, high contrast, muted audio, reduced motion, and narrow viewports.",
        ],
        "gates": [
            "Critical states remain understandable with sound muted and without color discrimination.",
            "All major actions can be reached and activated through each advertised input method.",
            "Text and interactive targets remain readable and usable at the smallest supported screen size.",
            "Reduced-motion settings suppress nonessential camera/UI motion without breaking state feedback.",
        ],
        "avoid": ["color-only warnings", "tiny controls and hover-only interactions", "essential information delivered only by sound or fast animation"],
    },
}

# Entry records are: slug|name|activation cue|specific focus|search keywords
TOPICS = {
"UX & Interface": """
ui-hud-information-architecture|HUD Information Architecture|HUD, status, objective, combat and screen hierarchy|Design a persistent HUD hierarchy where objective, health, currency, ability readiness, and contextual status have distinct priority. Define safe zones, occlusion rules, and compact/expanded modes.|hud status objective health currency abilities hierarchy
ui-typography-system|Roblox UI Typography System|fonts, text hierarchy, readability and localization|Create a type scale for display, section, label, body, and microcopy. Specify line height, wrapping, truncation policy, localization expansion, and text bounds for every component.|typography font textscale readability localization textbounds
ui-responsive-layout-engine|Responsive Layout Engine|desktop tablet phone and aspect ratios|Build a constraint-driven layout strategy with breakpoints, UIScale behavior, aspect-ratio handling, safe areas, and minimum/maximum panel dimensions. Document representative viewport tests.|responsive layout breakpoint phone tablet aspect ratio uiscale
ui-inventory-interaction|Inventory Interaction Design|inventory grids, selection, equip, drag and drop|Model inventory selection by stable item ID, not visible array index. Define sorting, filtering, stack counts, equip state, drag cancellation, and empty/locked states.|inventory grid selection item equip drag drop
ui-shop-conversion-flow|Shop UX and Purchase Flow|shops, product details, checkout and receipts|Design product discovery, item preview, explicit price confirmation, pending purchase, success, failure, and restore/owned states. Make server-verified outcomes authoritative.|shop purchase checkout gamepass devproduct price receipt
ui-minimap-navigation|Minimap and Navigation UI|minimap, waypoints, route and objective markers|Implement map-space to screen-space conversion, viewport clipping, marker priorities, heading rotation, distance fade, and objective filtering. Test edge-of-map and moving targets.|minimap map waypoint route navigation marker
ui-settings-preferences|Settings and Preferences UX|settings, graphics, audio, controls and saved preferences|Group settings by player intent, provide immediate preview where safe, debounce persistence, expose reset defaults, and validate settings on load.|settings preferences graphics audio controls save
ui-notification-center|Notification and Toast Center|notifications, toast, queue and inbox|Create a bounded notification queue with priority, deduplication, expiry, stacking, action affordances, and focus-safe presentation. Critical alerts must not be silently displaced.|notifications toast queue inbox alert priority
ui-onboarding-guidance|Interactive Onboarding UX|tutorial, first-run flow and guided objectives|Build a skippable onboarding state machine with progress persistence, context-aware hints, retry support, and a clear exit. Do not block core controls longer than necessary.|onboarding tutorial first run hints guidance
ui-modal-navigation|Modal and Dialog Navigation|modals, confirmation, nested dialogs and focus|Define one modal stack owner, focus capture/restore, keyboard/gamepad back handling, cancellation, and transition cleanup. Prevent hidden overlays from capturing input.|modal dialog confirm focus stack
ui-gamepad-focus|Gamepad Focus Navigation|controller navigation, selection and focus restoration|Define a stable focus graph and fallback when a focused item disappears. Support d-pad navigation, accept/cancel, scroll containers, and dynamic lists.|gamepad controller focus dpad selection
ui-touch-gesture-controls|Touch Gesture Interaction|mobile touch, gestures and multi-touch|Specify gesture thresholds, touch ownership, camera/UI conflict resolution, multi-touch cancellation, and minimum target geometry. Avoid relying on hover or precision tapping.|touch mobile gesture multitouch swipe
ui-world-map-interface|World Map Interface|world map, region selection and fast travel|Design map zoom, pan, region states, discovered/locked destinations, player position, fast-travel eligibility, and server validation. Keep labels readable as zoom changes.|world map region fast travel discover
ui-dialogue-interface|Dialogue and Choice UI|dialogue trees, choices, portraits and subtitles|Model dialogue as content data plus a UI state machine. Handle choice validation, skipped lines, interrupted NPCs, localization, and controller/touch navigation.|dialogue conversation choices subtitles npc
ui-iconography-system|Icon and Symbol System|icons, badges, symbols and affordances|Create a consistent icon grammar with a source asset inventory, semantic mapping, selected/disabled variants, scaling, and text alternatives. Reject ambiguous decorative icons.|icon badge symbols visual language
ui-motion-language|UI Motion and Transition Language|transitions, tween, animation and feedback|Define motion tokens for enter, exit, focus, success, error, and loading. Cancel conflicting tweens, support reduced motion, and avoid delaying input behind decoration.|ui motion tween animation transitions
ui-localization-layout|Localization-Resilient UI|localization, text expansion and RTL layout|Prepare UI for text expansion, variable word lengths, pluralization, number formatting, and bidirectional layout. Keep visual order separate from string construction.|localization translation rtl pluralization
ui-loading-experience|Loading and Progress Experience|loading screens, loading progress and retry|Distinguish real progress from indeterminate waiting. Show actionable retry/exit behavior on failure and never claim assets are loaded before completion signals.|loading progress assets retry
ui-component-contracts|Reusable UI Component Contracts|component library, props and state|Define component inputs, outputs, event ownership, visual variants, and lifecycle cleanup. Use one canonical component per repeated interaction pattern.|component library ui architecture props
ui-data-empty-error-states|UI Empty Error and Offline States|empty state, error, offline and retry|Design empty, loading, stale, offline, permission-denied, and retryable failure states for each data-driven screen. Preserve user input when requests fail.|empty state error offline retry stale
""",
"Game Design": """
core-loop-architecture|Core Gameplay Loop Architecture|core loop, session loop and player promise|Specify action, feedback, reward, choice, and next-goal transitions. Define a 30-second loop and a longer session loop, then prototype the smallest fun slice.|core loop gameplay session loop feedback
player-progression-curve|Player Progression Curve Design|XP, levels, unlocks and mastery|Create a progression curve with expected playtime, milestone rewards, alternate paths, and catch-up behavior. Check for dead zones and runaway multipliers.|progression xp level mastery unlock curve
difficulty-adaptation|Adaptive Difficulty Director|difficulty scaling, challenge and player skill|Use observable performance signals with bounded adjustment, hysteresis, and player agency. Avoid changing difficulty after a single lucky/unlucky event.|difficulty adaptive scaling challenge skill
first-session-success|First Session Success Design|new players, first ten minutes and activation|Build a first-session path that reaches a meaningful action quickly, teaches one mechanic at a time, and ends with a visible personal accomplishment.|first session new player activation tutorial
level-pacing-blueprint|Level and Encounter Pacing|level flow, rest beats and encounter rhythm|Map pressure, traversal, combat, discovery, reward, and rest beats across the level. Vary intensity while preserving navigational clarity.|level pacing encounter rhythm rest
quest-structure-design|Quest Structure and Objectives|quests, objectives, branching and completion|Define objective prerequisites, optional branches, progress persistence, abandonment, and reward claims. Ensure repeated triggers cannot duplicate completion.|quest objectives branch progress
boss-encounter-design|Boss Encounter Design|boss phases, telegraphs and counterplay|Create phase objectives, attack tells, safe windows, arena hazards, and recovery rules. Every dangerous move needs readable preparation and a fair response.|boss encounter phases telegraph counterplay
roguelite-run-structure|Roguelite Run Structure|runs, random upgrades and meta progression|Define run seed, choice cadence, upgrade synergies, reset boundaries, and persistent meta rewards. Measure build diversity rather than raw item count.|roguelite roguelike run seed upgrade
horror-tension-pacing|Horror Tension and Release|horror, suspense, scares and safe beats|Use anticipation, uncertainty, sensory restraint, false safety, and release. Keep threat rules learnable so fear comes from tension rather than arbitrary punishment.|horror suspense tension scare pacing
social-cooperative-design|Cooperative Social Loop Design|co-op, teamwork and shared objectives|Design interdependent roles, readable teammate state, contribution visibility, regrouping, and failure recovery. Avoid one player becoming a permanent passenger.|cooperative co-op teamwork social
round-based-match-flow|Round-Based Match Flow|rounds, intermission, spawn and victory|Specify lobby, countdown, team assignment, spawn protection, active round, overtime, results, and cleanup as explicit states.|round match intermission spawn victory
challenge-and-achievement-design|Challenge and Achievement Design|achievements, badges and skill challenges|Write behavior-based criteria with clear progress feedback and anti-exploit validation. Include mastery tiers without requiring impossible or purely time-gated tasks.|achievement badge challenge mastery
sandbox-emergent-systems|Sandbox Emergent Gameplay|sandbox, building, physics and player creativity|Identify a small set of consistent rules that combine into emergent outcomes. Bound destructive or physics-heavy interactions and preserve player agency.|sandbox emergent physics creativity
survival-pressure-design|Survival Pressure and Resource Loops|survival, hunger, weather and resource scarcity|Model pressure sources, safe recovery, resource replenishment, and player preparation. Make risk predictable enough to support planning.|survival hunger thirst resources scarcity
extraction-risk-reward|Extraction Risk and Reward|extraction, loot, escape and loss|Define entry cost, loot value, carry limits, extraction windows, death outcomes, and anti-stall rules. Ensure a player can understand risk before committing.|extraction loot escape risk reward
player-choice-consequences|Meaningful Player Choice Design|choices, branching consequences and replay|Create choices with legible trade-offs and persistent consequences. Avoid fake choices that converge immediately without communicating why.|choice branching consequence replay
session-length-architecture|Session Length and Return Points|short sessions, long sessions and save points|Support natural entry/exit points, asynchronous goals, safe save boundaries, and meaningful partial-session progress.|session length save point return
anti-grind-progression|Anti-Grind Progression Audit|grind, repetition and progression fatigue|Audit repeated actions for diminishing engagement, bottlenecks, and forced chores. Offer skill, social, exploration, or alternate-route progression.|anti grind repetition fatigue retention
content-cadence-planning|Live Content Cadence Planner|updates, seasons and content roadmap|Plan content slices around production capacity, seasonal themes, replay value, and maintenance cost. Include rollback and communication plans.|content cadence update season roadmap
telemetry-driven-design|Telemetry-Informed Design Decisions|analytics, funnel, retention and behavior|Define event names and hypotheses before collecting data. Distinguish correlation from causation and pair analytics with direct playtest observation.|analytics telemetry funnel retention
""",
"Worldbuilding": """
open-world-route-planning|Open World Route Planning|open world, traversal and landmarks|Create region-to-region paths, landmark sightlines, traversal times, safe hubs, and route alternatives. Test how players recover when they miss a route.|open world route landmark navigation
urban-street-network|Urban Street and Road Network|cities, roads, intersections and sidewalks|Define road hierarchy, intersection spacing, curb logic, pedestrian routes, traffic lanes, and service access before decorating buildings.|city road street urban intersection
modular-interior-kit|Modular Interior Construction Kit|interiors, rooms, walls and trim|Set grid dimensions, wall thickness, door/window openings, pivot conventions, and repeatable trim modules. Ensure kit pieces meet without visible seams.|interior modular rooms wall door
natural-biome-composition|Natural Biome Composition|biomes, vegetation and terrain transition|Define biome boundaries, elevation, vegetation density, color temperature, traversal affordances, and transition zones. Avoid abrupt asset palette swaps.|biome nature vegetation terrain
procedural-dungeon-layout|Procedural Dungeon Layout|dungeon generation, rooms and corridors|Generate a connected graph first, then realize rooms and corridors with bounded dimensions, guaranteed progression, and validated spawn/exit reachability.|procedural dungeon rooms corridors graph
cave-navigation-design|Cave Navigation and Readability|caves, tunnels, lighting and exploration|Use silhouette, lighting gradients, sound cues, and landmarks to help players understand branching tunnels without making every route identical.|cave tunnel exploration lighting
world-landmark-hierarchy|World Landmark Hierarchy|landmarks, skyline and navigation|Assign each landmark a distance tier, unique silhouette, orientation cue, and gameplay purpose. Test visibility from major approach vectors.|landmark skyline silhouette navigation
terrain-sculpting-workflow|Terrain Sculpting Workflow|Terrain Editor, elevation and sculpting|Use macro-to-micro terrain passes, erosion-aware shapes, traversal slope limits, and material transitions. Keep terrain collision and visibility aligned.|terrain sculpt elevation roblox terrain
forest-density-engine|Forest Density and Canopy System|forest, trees, undergrowth and sightlines|Layer canopy, trunks, understory, and ground detail with density masks and sightline corridors. Control shadow and overdraw cost.|forest canopy vegetation density
island-and-coastline-design|Island and Coastline Design|islands, shorelines and coast|Shape shoreline rhythm, shallow-water transitions, beach access, cliff breaks, and boat/player approach paths. Avoid repetitive noise-based coastlines.|island coastline shore beach ocean
large-world-streaming-layout|Large World Streaming Layout|streaming, regions and memory boundaries|Partition the world into streaming-aware regions with clear content ownership, spawn safety, and cross-boundary transition behavior.|streaming large world regions memory
level-sightline-composition|Level Sightline Composition|sightlines, combat arenas and focal points|Control first reveal, focal depth, cover spacing, and visual obstruction. Ensure critical interaction targets remain visible from intended player positions.|sightline composition arena focal point
spawn-and-safe-zone-layout|Spawn and Safe Zone Planning|spawn points, hubs and safe zones|Map spawn clearance, camera collision, crowd capacity, route choice, protection bounds, and safe-zone transitions. Prevent spawn camping and spawn-blocked objectives.|spawn safe zone hub protection
modular-facade-architecture|Modular Building Facades|facades, windows, doors and rooflines|Create facade modules with explicit floor heights, opening proportions, corner pieces, and roof transitions. Maintain architectural rhythm across variations.|facade architecture windows doors roof
environmental-storytelling-layout|Environmental Storytelling Layout|environmental storytelling and clues|Place narrative evidence along player sightlines and route progression. Use readable object clusters and avoid clues hidden behind untested occlusion.|environmental storytelling props clues
waterfall-and-river-systems|River and Waterfall Environment Systems|rivers, waterfalls and water flow|Plan source-to-outlet flow, banks, crossings, waterfall scale, audio falloff, and safe interaction. Use simplified collision and avoid excessive particle spray.|river waterfall water flow
verticality-and-climbing-routes|Verticality and Climbing Routes|vertical maps, climbing and traversal|Define ascent/descent loops, ledges, fall recovery, camera clearance, and route readability. Test both directions and accessibility for varied movement abilities.|verticality climbing ledge traversal
occlusion-and-visibility-planning|Occlusion and Visibility Planning|occlusion, indoor outdoor transitions|Control what must be visible from each gameplay region. Use geometry and streaming boundaries to reduce unseen complexity without hiding essential cues.|occlusion visibility indoor outdoor
procedural-prop-placement|Procedural Prop Placement Rules|procedural dressing, props and clutter|Place props using semantic zones, exclusion volumes, surface normals, spacing constraints, and seeded variation. Reject blocked paths and floating intersections.|procedural props dressing clutter placement
world-art-direction-bible|World Art Direction Bible|art direction, color zones and visual consistency|Define reference language for materials, silhouette, scale, lighting, signage, and environmental density. Use it to review new areas for consistency.|world art direction style bible consistency
""",
"3D Assets": """
blender-to-roblox-pipeline|Blender to Roblox Asset Pipeline|Blender, export, import and scale|Define Blender units, applied transforms, naming, triangulation rules, collision meshes, FBX settings, and Roblox import checks. Keep source files versioned.|blender roblox fbx export import pipeline
low-poly-asset-engineering|Low-Poly Asset Engineering|low poly, stylized props and budgets|Create readable silhouettes with deliberate planar breaks. Set triangle budgets by screen size and avoid adding hidden geometry that contributes no visible value.|low poly stylized mesh triangle budget
hard-surface-modeling|Hard-Surface Modeling Standards|hard surface, bevels and mechanical props|Plan primary/secondary/tertiary forms, bevel widths, weighted normals, panel gaps, and collision. Validate highlights under Roblox lighting.|hard surface bevel mechanical modeling
organic-creature-modeling|Organic Creature Modeling|creatures, anatomy and deformation|Build anatomy around deformation zones, joint placement, silhouette, and rig constraints. Keep topology density where bending occurs and test the rig early.|organic creature anatomy topology deformation
uv-layout-and-texel-density|UV Layout and Texel Density|UVs, seams and texture mapping|Set target texel density, seam placement, island padding, mirroring policy, and atlas strategy. Inspect mip behavior and texture bleed at game distance.|uv mapping texel density seams atlas
pbr-material-authoring|PBR Material Authoring|SurfaceAppearance, maps and materials|Prepare color, normal, roughness, and metalness maps with consistent color space and naming. Verify import behavior and lighting response in Studio.|pbr surfaceappearance normal roughness metalness
collision-mesh-authoring|Collision Mesh Authoring|collision, hit volumes and physics|Create simple collision meshes that match gameplay needs rather than render detail. Test standing, sliding, raycasts, and fast projectile interactions.|collision mesh physics hitbox
asset-pivot-and-attachment-design|Asset Pivot and Attachment Design|pivots, attachments and rig anchors|Set pivots at logical interaction or rotation origins. Name attachments by contract and test alignment with characters, tools, vehicles, and effects.|pivot attachment anchor tool
modular-asset-kit-design|Modular Asset Kit Design|modular kits and reusable pieces|Establish grid, snap increments, pivot points, connector geometry, and variation rules. Build corners, caps, transitions, and damaged variants as a coherent kit.|modular kit snap grid reusable asset
vehicle-mesh-production|Vehicle Mesh Production|cars, aircraft and vehicle parts|Separate body, wheel, suspension, glass, interior, and collision pieces. Define wheel pivots and attachment frames before detailed modeling.|vehicle car aircraft wheel suspension
weapon-prop-asset-pipeline|Weapon and Tool Prop Pipeline|weapons, tools and equip assets|Treat assets as stylized game props; define grip attachment, viewmodel offsets, animation clearance, safe collision, and first/third-person silhouette.|weapon tool prop grip viewmodel
character-accessory-optimization|Character Accessory Optimization|accessories, layered clothing and avatars|Budget accessory geometry and textures, test clipping across body proportions, and document attachment offsets. Avoid excessive overlapping transparent layers.|accessory avatar layered clothing optimization
mesh-lod-strategy|Mesh Level of Detail Strategy|LOD, distance and detail reduction|Define screen-size thresholds and preserve silhouette-critical geometry at lower detail. Verify transitions at camera motion and avoid visible popping.|lod level of detail mesh distance
texture-atlas-planning|Texture Atlas Planning|atlases, materials and texture budgets|Group assets by shared material and usage, plan padding and UV space, and measure atlas memory. Do not atlas unrelated assets if it harms reuse.|texture atlas memory texture budget
asset-naming-and-library|Asset Naming and Library Governance|asset naming, folders and reuse|Define canonical names, source ownership, version notes, tags, and approved reuse rules. Find duplicates before importing a new asset.|asset library naming folders governance
mechanical-rig-ready-assets|Mechanical Rig-Ready Asset Design|hinges, joints and mechanical assemblies|Model moving parts around joint axes and pivot alignment. Create clear attachment frames, limit ranges, and validate visual clearance through the full motion arc.|mechanical rig hinge motor joint
creature-rigging-prep|Creature Rigging Preparation|creature rigs, joints and deformations|Place joints to preserve volume and define naming/axis conventions. Test extreme poses before finalizing topology and skin weights.|creature rigging joints skinning
terrain-prop-integration|Terrain and Prop Integration|terrain props, rocks and foliage|Design contact surfaces and scale variation for placement on slopes. Validate grounding, collision, and visual overlap in procedural environments.|terrain prop foliage rock placement
asset-lighting-validation|Asset Lighting Validation|asset review, lighting and materials|Create a repeatable Studio test stage with neutral, warm, cool, and low-light setups. Check roughness, normal strength, silhouette, and readability.|asset lighting materials validation
import-failure-recovery|Asset Import Failure Recovery|asset upload errors and import validation|Diagnose unsupported formats, oversized maps, invalid mesh complexity, bad transforms, and name collisions. Preserve source files and isolate the smallest failing asset.|asset import upload failure recovery
""",
"Animation": """
motor6d-animation-architecture|Motor6D Animation Architecture|Motor6D, rigs and animation controllers|Map Motor6D ownership and rig variants before writing procedural transforms. Keep authored animation and procedural offsets layered and reversible.|motor6d rig animation
animation-state-machine|Animation State Machine Design|locomotion, action and state transitions|Build explicit states and transition guards for idle, move, jump, fall, land, action, stun, and emote. Specify interruption and priority rules.|animation state machine locomotion
procedural-locomotion|Procedural Locomotion System|procedural gait, foot placement and stride|Derive stride timing from movement speed and ground contact. Add foot planting, slope adaptation, and bounded smoothing without creating per-frame garbage.|procedural locomotion gait foot
inverse-kinematics-integration|Inverse Kinematics Integration|IKControl, reach and target constraints|Define rig requirements, target spaces, chain limits, weights, and fallback poses. Prevent IK targets from pulling joints through impossible geometry.|inverse kinematics ikcontrol reach
creature-gait-library|Creature Gait Library|quadruped, wings, tails and gait cycles|Author gait profiles by limb count, speed, body mass, and terrain. Blend gait phases and maintain stable foot contact under acceleration.|creature gait quadruped wings tail
facial-expression-state-system|Facial Expression State System|FaceControls, expressions and emotion states|Map gameplay and dialogue states to compatible expression channels. Blend transitions and reset expression ownership when dialogue or emotes end.|facial facecontrols expression emotion
animation-retargeting-workflow|Animation Retargeting Workflow|retarget, rig mapping and pose transfer|Create a rig mapping table and verify joint orientation, scale, root motion, and foot contacts. Compare source/target poses across representative clips.|retarget rig mapping pose
animation-marker-contracts|Animation Marker Contracts|KeyframeMarkers, effects and timing|Use named markers for visual/audio timing while the server independently validates gameplay windows. Document marker names and what consumes them.|animation markers keyframemarker timing
locomotion-blend-space|Locomotion Blend-Space Design|walk, run, strafe and directional blend|Normalize velocity into local character space and define blend weights for all directions. Test rapid direction changes and low-speed drift.|blend space locomotion strafe
ragdoll-and-recovery|Ragdoll and Recovery System|ragdoll, constraints and get-up|Define collision groups, constraint limits, network ownership, death behavior, and deterministic recovery. Ensure cleanup restores motors and humanoid state safely.|ragdoll constraints recovery getup
weapon-animation-library|Weapon Animation Library|equip, reload, inspect and melee clips|Standardize grip offsets, animation priorities, marker names, interruption windows, and first/third-person differences across weapon families.|weapon animation equip reload inspect
emote-and-social-animation|Emote and Social Animation System|emotes, synchronized actions and cancellation|Model emote permission, movement interruption, loop state, replication, and stop behavior. Do not allow emotes to lock essential gameplay input.|emote social animation sync
hit-reaction-animation|Hit Reaction Animation System|flinch, stagger and reaction layering|Define additive vs override reactions by body region, damage type, direction, and severity. Blend with locomotion and prevent long reaction lockouts.|hit reaction stagger flinch
animation-network-ownership|Networked Animation Ownership|replication, Animator and ownership|Choose which tracks run on server/client and how non-owner observers see them. Avoid double-playing replicated tracks and document network assumptions.|animation replication animator network
camera-motion-layering|Camera Motion Layering|camera recoil, sway and procedural motion|Compose camera springs from independent sources with explicit weights, caps, priorities, and decay. Support reset on respawn and reduced-motion preferences.|camera recoil sway spring
cutscene-animation-blocking|Cutscene Animation Blocking|cinematic beats and animation|Block camera, actor animation, sound, subtitles, and input lock as synchronized timeline events. Every cutscene needs skip and teardown paths.|cutscene cinematic timeline
animation-performance-budget|Animation Performance Budget|animation tracks and many characters|Measure active tracks, evaluation cost, rig complexity, and distant actor visibility. Reduce distant update frequency without breaking critical state cues.|animation performance tracks budget
r6-r15-rig-compatibility|R6 and R15 Rig Compatibility|R6, R15 and custom rigs|Build a capability-based rig adapter instead of assuming joint paths. Test required animations and degrade gracefully when joints or attachments are missing.|r6 r15 rig compatibility
procedural-tail-and-wing-motion|Procedural Tail and Wing Motion|tails, wings and secondary motion|Use spring-damped follow-through with finite bounds and owner cleanup. Tune response by mass and action state rather than a single global wave.|tail wing secondary motion spring
lip-sync-and-dialogue-motion|Dialogue Lip-Sync and Face Motion|lip sync, voice and dialogue|Map phoneme or amplitude cues to bounded mouth/jaw movement, align with dialogue timing, and fall back to idle expression when audio is unavailable.|lip sync voice dialogue mouth
""",
"Combat & Movement": """
server-authoritative-melee|Server-Authoritative Melee Combat|melee, hit windows and damage|Design server-owned attack windows, target filtering, range checks, line-of-sight queries, and per-target hit deduplication. Use client markers for animation only.|melee hitbox damage server authority
ranged-projectile-simulation|Ranged Projectile Simulation|projectiles, raycast and travel time|Choose raycast, swept segment, or simulated projectile according to speed and interaction needs. Validate origin, aim cone, ammo, fire rate, and target eligibility.|ranged projectile raycast bullet
parry-and-block-windows|Parry and Block Timing|parry, block, guard break and timing|Define startup, active parry, block hold, recovery, guard meter, and punish windows. Validate timing on the server using server-owned timestamps.|parry block guard timing
movement-controller-architecture|Character Movement Controller|movement, acceleration and state ownership|Separate input intent, movement state, physics actuation, camera response, and server validation. Specify how jumps, falls, stuns, and vehicles take control.|movement controller acceleration state
advanced-dash-and-dodge|Dash and Dodge Mechanics|dash, i-frames and directional movement|Use bounded impulse or velocity control with server-side cooldown and eligibility. Define collision handling, invulnerability timing, and cancellation on death or stun.|dash dodge iframe movement
parkour-traversal-system|Parkour Traversal System|vault, climb, slide and wall run|Define traversal detection, surface constraints, entry/exit conditions, animation alignment, and interruption. Prevent client-reported movement from bypassing server checks.|parkour vault climb slide wallrun
vehicle-handling-tuning|Vehicle Handling and Physics Tuning|cars, boats, aircraft and suspension|Tune acceleration, steering, grip, suspension, and braking using a repeatable test route. Separate arcade feel from physically unstable exploit-prone forces.|vehicle handling physics suspension steering
hitbox-query-architecture|Hitbox Query Architecture|overlap, shapecasts and collision filters|Select bounded overlap or swept queries based on attack speed and size. Maintain collision filters and deduplicate targets within one attack instance.|hitbox overlap shapecast collision
knockback-and-launch-control|Knockback and Launch Control|knockback, launch and ragdoll forces|Apply finite, mass-aware impulses with caps, ownership rules, and wall/ground checks. Ensure repeated hits do not stack to unbounded velocity.|knockback launch impulse physics
status-effect-framework|Combat Status Effect Framework|stun, slow, burn and debuffs|Model effects with source IDs, stack rules, duration policy, refresh behavior, immunity tags, and cleanup on death. Keep final effect authority server-side.|status effect stun slow burn debuff
weapon-recoil-and-spread|Weapon Recoil and Spread|recoil, spread and aim feel|Separate visual recoil from authoritative shot validation. Define recoil recovery, spread bloom, movement penalties, and accessibility options.|recoil spread weapon aim
ability-cooldown-resource-system|Ability Cooldown and Resource System|abilities, cooldown and energy costs|Validate cooldown, resource cost, state requirements, and target constraints before committing an ability. Make failed requests non-consuming and explain rejection.|ability cooldown resource energy
combat-target-lock|Combat Target Lock System|target lock, camera focus and targeting|Select targets with range, visibility, angle, priority, and hysteresis. Handle target removal, occlusion, camera override, and manual cancel cleanly.|target lock camera targeting focus
combat-hit-feedback|Combat Hit Feedback Design|hitstop, damage numbers and impact cues|Coordinate hitstop, camera impulse, sound, VFX, and UI feedback around confirmed hits. Keep feedback duration short and scalable.|hitstop damage numbers impact feedback
weapon-balance-framework|Weapon and Ability Balance Framework|weapon stats, TTK and tradeoffs|Compare damage, reach, startup, recovery, mobility, reliability, and counterplay. Balance through role identity and test distributions, not isolated maximum DPS.|weapon balance ttr time to kill
boss-attack-director|Boss Attack Director|boss telegraphs, arena attacks and phases|Build an attack selection system with distance, cooldown, phase, arena, and player-count constraints. Never select an attack with no valid counterplay route.|boss attack director telegraph phase
combat-destructible-objects|Combat Destructible Objects|destruction, breakables and impact|Separate visual break states from authoritative rewards and collision changes. Bound fragment count and restore/persist objects through explicit lifecycle rules.|destructible breakable destruction impact
combat-anti-exploit-validation|Combat Anti-Exploit Validation|speed hacks, reach and attack replay|Define server-observable movement and attack invariants with tolerance for latency. Log suspicious patterns and avoid punitive action from a single noisy signal.|anti exploit speed reach replay combat
combat-training-and-tutorial|Combat Training and Practice Mode|training dummy, practice and timing|Build reproducible training encounters with hit-window visualization, input feedback, damage breakdown, and reset controls. Keep training rewards isolated from live progression.|combat training practice dummy
combat-regression-matrix|Combat Regression Matrix|combat tests, simultaneous hits and respawn|Test edge ranges, stacked targets, latency, stun, death, respawn, weapon switch, and duplicate remote calls. Record state transition and server outcome for each case.|combat qa regression test
""",
"Luau Engineering": """
luau-service-boundaries|Luau Service Boundary Design|service modules and ownership|Define one owner per domain, narrow public methods, initialization order, and teardown. Keep server-only services out of replicated containers.|luau service architecture module
strict-typing-rollout|Strict Luau Typing Rollout|--!strict, type definitions and migration|Add precise exported types incrementally, isolate dynamic data behind validated adapters, and avoid papering over issues with any. Verify callers as each boundary changes.|strict typing types migration
signal-and-event-architecture|Signal and Event Architecture|BindableEvents, signals and lifecycle|Define event ownership, connection lifetime, payload contract, and ordering. Provide explicit disconnect/Destroy behavior and avoid hidden global event buses.|signal event architecture bindable
finite-state-machine-library|Reusable Finite State Machine Library|FSM, state guards and transitions|Create typed states, transition guards, enter/step/exit hooks, and cleanup. Reject invalid transitions and make the current state inspectable.|fsm finite state machine transition
async-task-orchestration|Async Task Orchestration|task.spawn, cancellation and concurrency|Represent task ownership, cancellation tokens, deadlines, stale-result checks, and error propagation. Avoid uncancelled background work after an owner disappears.|async task cancellation concurrency
structured-error-handling|Structured Error Handling|pcall, error context and recovery|Classify expected rejection, transient failure, and programming error. Add contextual error records and bounded retries only where replay is safe.|error handling pcall retry
configuration-schema-engine|Configuration Schema Engine|config tables, defaults and validation|Define schema versions, defaults, bounds, migration functions, and immutable runtime snapshots. Reject malformed config before systems start.|configuration schema validation defaults
luau-dependency-graph|Luau Dependency Graph Management|require graph and circular dependencies|Map module dependencies and initialization edges. Remove cycles, make side effects explicit, and test cold-start order in a clean place.|dependency graph require circular
resource-lifecycle-manager|Resource Lifecycle and Cleanup|connections, instances and Janitor patterns|Give each subsystem a cleanup scope and explicit owner. Clean tracks, tasks, instances, tweens, and event connections on every exit path.|cleanup resource lifecycle connection
api-compatibility-adapter|Roblox API Compatibility Adapter|API changes, feature detection and compatibility|Centralize compatibility checks for optional APIs and behavior differences. Avoid scattered version guesses; use capability probes and safe fallbacks.|api compatibility feature detection
luau-code-review-rubric|Luau Code Review Rubric|code review, maintainability and correctness|Review state ownership, trust boundary, typing, async behavior, cleanup, performance, observability, and API compatibility. Require a concrete risk assessment for each finding.|code review luau maintainability
module-public-contracts|ModuleScript Public Contracts|module APIs, exports and documentation|Specify method signatures, return semantics, mutation behavior, event ordering, and errors. Keep internal state private and preserve backward-compatible callers.|modulescript contract api
script-migration-engine|Script Migration and Refactor Engine|migration, rename and refactor|Build a reference inventory before changing paths or exports. Use staged adapters and verify every call site before removing the old contract.|script migration refactor rename
concurrency-race-audit|Concurrency and Race Audit|race conditions, yields and async writes|List every yield and event callback, then model interleavings. Use revision tokens, locks, or serialized queues where state consistency requires them.|concurrency race yield revision
idempotent-command-design|Idempotent Command Design|retries, duplicate requests and commands|Assign operation IDs and explicit commit states so duplicate requests return the prior result without repeating mutations.|idempotent retry duplicate request
luau-test-harness-design|Luau Test Harness Design|TestEZ, test data and mocks|Separate pure logic from Roblox service adapters and create deterministic tests for state transitions, math, and failure behavior.|testez luau unit test mock
observability-and-logging|Structured Observability for Luau|logs, metrics and correlation IDs|Create consistent event names and correlation IDs for important transactions. Keep logs bounded, useful, and free from secret/player-private payloads.|logging telemetry observability correlation
safe-serialization-patterns|Safe Serialization Patterns|JSON, attributes and data records|Validate schema, size, version, finite numeric values, and optional fields at serialization boundaries. Handle malformed or future-version records safely.|serialization json attributes schema
feature-flag-architecture|Feature Flag Architecture|feature flags, rollout and kill switches|Define flag ownership, defaults, evaluation context, gradual rollout, and emergency disable behavior. Do not let a flag bypass security checks.|feature flag rollout kill switch
codebase-architecture-documentation|Codebase Architecture Documentation|architecture map, ownership and ADRs|Document system owners, dependencies, data flow, entry points, invariants, and decision records. Keep docs close to code and update them during structural changes.|architecture documentation adr system map
""",
"NPC & AI": """
npc-pathfinding-reliability|NPC Pathfinding Reliability|PathfindingService, blocked paths and recovery|Use asynchronous path computation with request epochs, waypoint validation, blocked-path handling, and retry cooldowns. Recompute only when the goal or route changes materially.|npc pathfinding waypoint blocked path
npc-behavior-tree-engine|NPC Behavior Tree Engine|behavior trees, selectors and decorators|Model Sequence, Selector, Condition, Action, and Decorator nodes with bounded execution. Make abort and reset semantics explicit when higher-priority conditions change.|behavior tree selector sequence decorator
npc-perception-system|NPC Perception and Target Awareness|vision, hearing and sensing|Separate perception sampling from decisions. Use bounded range, field of view, occlusion, memory decay, and alert-state transitions.|npc perception vision hearing sensing
npc-tactical-cover-ai|Tactical Cover and Positioning AI|cover, flank and combat positioning|Represent cover points with approach, exposure, distance, and escape scores. Re-evaluate positions at a controlled cadence and abandon invalid cover safely.|npc tactical cover flank
npc-squad-coordination|NPC Squad Coordination|squads, roles and shared target|Assign explicit squad roles, leader ownership, shared target state, and coordination cooldowns. Avoid every NPC independently selecting the same path or attack.|npc squad roles coordination
npc-dialogue-director|NPC Dialogue Director|dialogue trees, conditions and state|Separate dialogue content from runtime conditions and UI presentation. Validate choices and preserve the active conversation when the NPC moves or despawns.|npc dialogue director conversation
npc-memory-and-relationship|NPC Memory and Relationship System|NPC memory, reputation and player relation|Store bounded, privacy-safe facts with decay and event provenance. Make memory changes auditable and avoid unbounded per-player history.|npc memory relationship reputation
npc-spawn-director|NPC Spawn Director|spawning, density and encounter budget|Manage spawn caps by region, player proximity, encounter state, and performance budget. Prevent spawn loops and clean up entities outside active relevance.|npc spawn director density cap
npc-companion-following|Companion Follow and Formation AI|pets, companions and follow movement|Use formation slots, obstacle-aware positioning, stuck detection, teleport recovery thresholds, and distance-based update rates.|companion pet follow formation
npc-adaptive-difficulty|NPC Adaptive Difficulty|adaptive AI, learning and fairness|Use bounded, explainable parameters derived from observed performance. Provide hysteresis and cooldowns so NPCs do not rapidly change behavior mid-encounter.|npc adaptive difficulty fairness
npc-civilian-schedule|Civilian NPC Schedule System|civilian routines, day cycle and schedules|Model routines as schedule states with safe interruption, destination selection, and fallback when routes fail. Keep ambient crowds budgeted and non-blocking.|civilian npc schedule routine
npc-boss-phase-controller|NPC Boss Phase Controller|boss phase, thresholds and attack pools|Use server-owned phase transitions with one-way guards and explicit phase-entry cleanup. Ensure phase changes cannot retrigger under rapid health updates.|npc boss phase health
npc-flocking-and-crowds|NPC Flocking and Crowd Movement|flocking, crowds and local avoidance|Use bounded neighborhood queries, spatial buckets, speed caps, and deterministic tie-breaks. Reduce update frequency for distant agents.|flocking crowd avoidance npc
npc-scheduler-and-budget|NPC Think Scheduler and Budget|AI update scheduling and budget|Stagger decision ticks and allocate work by distance, combat relevance, and active state. Measure worst-case cost with peak NPC populations.|npc scheduler ai budget
npc-navigation-telemetry|NPC Navigation Telemetry|path diagnostics and debug overlays|Record path requests, failures, waypoint progress, stuck intervals, and target changes. Add optional debug visualization with a hard cap and cleanup.|npc navigation telemetry debug
npc-goal-planning|NPC Goal Planning System|goals, utility scoring and priority|Represent candidate goals with utility, prerequisites, cooldown, cost, and interrupt rules. Normalize scores and provide deterministic fallback behavior.|npc goal utility planning
npc-threat-evaluation|NPC Threat Evaluation|threat, aggro and target priority|Score threats from distance, recent damage, objective role, line of sight, and configured taunts. Clamp influence so one noisy signal cannot dominate permanently.|npc threat aggro evaluation
npc-ai-network-authority|NPC AI Network Authority|server ownership and replication|Keep decisions and damage authoritative on server; distribute only relevant state and animation cues. Define network ownership for physics-driven agents.|npc ai network authority replication
npc-stuck-recovery|NPC Stuck Detection and Recovery|NPC stuck, wedged and unreachable|Detect stalled movement using progress over time and position, not only MoveToFinished. Try bounded recovery actions before resetting or despawning.|npc stuck recovery wedged
npc-ai-playtest-suite|NPC AI Playtest Suite|NPC testing, crowd tests and edge cases|Test blocked routes, target churn, player disconnect, respawn, crowded paths, simultaneous attacks, and server load. Capture state transitions and recovery results.|npc ai playtest testing
""",
"Multiplayer & Networking": """
remote-protocol-design|Remote Protocol Design|RemoteEvent schemas and versioning|Define action names, schema versions, maximum payloads, validation errors, and compatibility behavior. Reject unknown or oversized payloads before expensive work.|remote protocol schema versioning
replication-state-ownership|Replication State Ownership|replication, server state and client state|Create a field-by-field ownership matrix and decide which state is server-only, replicated, predicted, or cosmetic. Avoid client writes to durable state.|replication state ownership server client
client-prediction-reconciliation|Client Prediction and Reconciliation|prediction, latency and correction|Predict only reversible presentation or movement intent. Reconcile against server snapshots with bounded correction and no hidden authority transfer.|client prediction reconciliation latency
network-interpolation-smoothing|Network Interpolation and Smoothing|interpolation, jitter and snapshots|Use timestamped snapshots, interpolation buffers, bounded extrapolation, and discontinuity handling. Tune separately for players, NPCs, and cosmetic objects.|network interpolation jitter snapshots
lag-compensation-policy|Lag Compensation Policy|lag compensation, fairness and hit history|Define a bounded rewind window, server timestamp policy, and validation rules. Prevent clients from selecting arbitrary historical states.|lag compensation rewind latency
matchmaking-queue-engine|Matchmaking Queue Engine|queues, skill bands and parties|Model queue entries with unique IDs, expirations, party constraints, and cancellation. Handle race conditions between match assignment and player departure.|matchmaking queue parties skill
lobby-and-party-state|Lobby and Party State Management|lobbies, parties and invitations|Define party leader, member limits, invite expiry, join/leave semantics, ownership transfer, and teleport handoff. Make membership mutations atomic.|lobby party invitation state
reserved-server-handoff|Reserved Server Handoff|TeleportService, match allocation and teleport|Create a server-owned match ticket, validate membership before teleport, and handle failed/partial teleports. Never trust a client-supplied destination or roster.|reserved server teleport handoff
cross-server-messaging|Cross-Server Messaging Design|MessagingService and pub/sub|Define channel ownership, message schema, deduplication, expiry, payload limits, and fallback polling. Treat delivery as best-effort, not a durable queue.|cross server messagingservice pubsub
network-reconnect-recovery|Multiplayer Reconnect Recovery|disconnect, reconnect and session resume|Define resume tokens, session grace periods, state checkpoint boundaries, and duplicate action protection. Rejoin only when the match still has a valid recovery state.|reconnect disconnect session resume
network-ownership-physics|Network Ownership and Physics|SetNetworkOwner and physics authority|Choose ownership per object and interaction risk. Validate server-critical outcomes and test ownership changes during player departure and vehicle handoff.|network ownership physics setnetworkowner
remote-rate-limiting|Remote Rate Limiting|remote spam, buckets and burst protection|Use per-player and per-action budgets with burst allowance, cooldown, and cleanup. Distinguish abusive traffic from legitimate high-frequency input.|remote rate limiting spam token bucket
replication-bandwidth-budget|Replication Bandwidth Budget|network bandwidth, payloads and frequency|Measure serialized payload sizes and event frequency. Prefer compact deltas, relevance filtering, and event-driven updates over full snapshots.|replication bandwidth payload budget
server-region-allocation|Server Region Allocation|region selection and latency|Define region preference, fallback, capacity, and player party policy. Do not promise a latency outcome that has not been measured.|server region latency allocation
cross-server-leaderboards|Cross-Server Leaderboard Pipeline|leaderboards, ordered data and cache|Design write throttling, cache freshness, tie-breaking, and abuse validation. Avoid loading global ranking data on every player join.|leaderboard ordered datastore cache
server-capacity-planning|Server Capacity and Player Scaling|player caps, memory and server scale|Set tested player caps from CPU, memory, physics, NPC, and network profiles. Define admission and graceful-full behavior.|server capacity player scaling
multiplayer-state-sync|Multiplayer State Synchronization|state sync, sequence and revision|Use sequence numbers or revision tokens to discard stale messages. Specify initial snapshot and incremental update ordering.|state sync sequence revision
network-observability|Network Observability and Debugging|ping, packet stats and remote traces|Instrument request IDs, payload size, round-trip time, rejection count, and connection state without collecting sensitive data.|network observability ping trace
session-locking-and-leases|Session Locking and Leases|session locks and ownership|Use expiring lease records with owner identity, renewal rules, and safe release. Recover from crashes without allowing two servers to write the same profile concurrently.|session lock lease datastore
multiplayer-load-testing|Multiplayer Load Testing|load test, concurrency and churn|Simulate joins, leaves, bursts, high latency, and long sessions. Track server frame time, memory growth, remote rate, and match completion.|multiplayer load test concurrency
""",
"Security & Data": """
remote-input-validation|Remote Input Validation|RemoteEvent exploit and argument validation|Validate type, size, finite numeric bounds, identity, ownership, proximity, and state before any yield or mutation. Reject unknown enum values and extra fields.|remote validation exploit input
profile-data-architecture|Player Profile Data Architecture|DataStore, profile and schema|Define profile schema, defaults, version, load state, lock ownership, save semantics, and failure policy. Do not expose internal profile tables to clients.|profile datastore schema
session-lock-recovery|Session Lock and Recovery|session lock, crashes and duplicate servers|Specify lock acquisition, lease renewal, stale lock recovery, server shutdown, and conflict handling. Never force-release an active foreign session without evidence.|session lock recovery stale lease
idempotent-purchase-receipts|Idempotent Purchase Receipt Handling|ProcessReceipt and duplicate receipts|Use purchase IDs as durable idempotency keys and commit entitlement before acknowledging completion. Handle retries and partial failures deterministically.|processreceipt purchase idempotent
secure-trading-transactions|Secure Player Trading Transactions|trading, offer and confirmation|Lock both participants, version each offer, reset confirmations on edits, and atomically commit validated ownership transfers. Release locks on every abort path.|trading transaction escrow confirmation
anti-dupe-invariants|Anti-Dupe Data Invariants|dupe, inventory and currency consistency|Define unique item ownership, transaction states, and conservation invariants. Test concurrent equip, trade, purchase, and disconnect interleavings.|anti dupe inventory currency
schema-migration-engine|Player Data Schema Migration|profile migration, versioning and rollback|Use sequential version migrations with defaults, validation, and migration telemetry. Keep a safe fallback for malformed records and test old fixtures.|schema migration data version
secure-serialization-boundary|Secure Serialization Boundary|JSON encode, decode and payload limits|Validate record size, nested shape, numeric bounds, string lengths, and version before consuming decoded data. Reject unsupported future schemas safely.|serialization json payload validation
server-permission-model|Server Permission and Role Model|admin, staff and privilege checks|Centralize role resolution and action permissions. Validate permissions server-side for every privileged action and record sensitive mutations.|permission role admin authorization
anti-cheat-signal-design|Anti-Cheat Signal Design|speed hack, teleport and suspicious patterns|Use multiple server-observable signals with tolerance, confidence, and review paths. Avoid punishing players from one latency-sensitive measurement.|anticheat speed teleport detection
secure-admin-command-framework|Secure Admin Command Framework|admin commands, audit and role restrictions|Create an allowlisted command registry with typed arguments, role gates, confirmation for destructive actions, and an audit record.|admin command framework permissions
privacy-safe-telemetry|Privacy-Safe Player Telemetry|analytics, player data and privacy|Collect only fields needed for product decisions, use retention limits, and keep identifiers out of debug logs where possible.|privacy telemetry analytics retention
data-backup-and-recovery|Data Backup and Recovery Plan|backup, restore and recovery|Define backup cadence, export integrity, restore authority, retention, and recovery drills. Test restores to an isolated environment before production use.|backup restore data recovery
secure-inventory-ownership|Inventory Ownership Integrity|inventory, equipment and item ownership|Represent ownership on the server and validate every equip, drop, transfer, consume, and sell operation against the authoritative record.|inventory ownership security
currency-conservation-audit|Currency Conservation Audit|currency, balance and transaction ledger|Record balance deltas with operation IDs and reason codes. Check sources and sinks for duplication, negative balances, and race conditions.|currency conservation audit ledger
ugc-input-safety|User-Generated Content Safety|user text, names and player submissions|Validate lengths and formats, filter user text with platform-supported mechanisms, and avoid executing or interpreting submitted content as code.|ugc user generated content moderation text
secret-and-config-hygiene|Secret and Configuration Hygiene|API keys, environment and source control|Keep secrets out of committed config, logs, exported files, and project memory. Use environment or local user settings and redact diagnostics.|secret api key config hygiene
secure-developer-product-flow|Secure Developer Product Flow|developer products, entitlements and receipt flow|Separate catalog display from grant logic. Grant entitlements only from server receipt confirmation and make every grant replay-safe.|developer product entitlement receipt
secure-teleport-authorization|Teleport Authorization and Validation|teleports, destination and party roster|Create server-owned teleport tickets and validate destination, party membership, and expiry. Reject clients that attempt to select arbitrary restricted places.|teleport authorization destination
security-incident-response|Security Incident Response Playbook|abuse reports, exploit incidents and rollback|Preserve relevant logs, identify affected data paths, disable the smallest risky feature, and document remediation. Avoid exposing sensitive exploit details to players.|security incident response rollback
""",
"Economy & LiveOps": """
currency-source-sink-model|Currency Source and Sink Model|currency economy and inflation|Map recurring faucets and sinks by player segment and time. Simulate typical and extreme earning rates before shipping new rewards.|currency source sink inflation economy
shop-pricing-architecture|Shop Pricing Architecture|shop prices and value tiers|Define price tiers, bundles, ownership checks, regional display rules where applicable, and server-side purchase validation.|shop pricing tiers bundles
reward-distribution-engine|Fair Reward Distribution Engine|rewards, odds and pity systems|Define deterministic reward tables, eligibility, duplicate handling, and transparent probability communication. Test distribution over large simulated samples.|reward distribution loot odds
seasonal-event-framework|Seasonal Event Framework|season, event schedule and milestones|Build config-driven event phases, start/end timestamps, eligibility, catch-up, and cleanup. Handle server restarts and players joining mid-event.|seasonal event framework schedule
battle-pass-progression|Battle Pass Progression Design|battle pass, tiers and challenges|Define free and premium track semantics, XP sources, tier pacing, expiry, and claim persistence. Make the value of each track understandable.|battle pass progression tier
 daily-reward-streaks|Daily Reward and Streak System|daily rewards, streak and timezone|Use server time and a documented reset boundary. Handle grace windows, late joins, streak caps, and idempotent claims.|daily reward streak reset
quest-reward-economy|Quest Reward Economy|quest payouts and progression costs|Balance quest difficulty, completion time, repeat limits, and reward value against other earning routes.|quest reward economy
crafting-cost-balance|Crafting Cost and Material Balance|crafting, materials and recipes|Model recipe demand, material sources, output value, and inventory pressure. Prevent circular recipes that create net-positive currency or items.|crafting material recipe economy
trading-market-economy|Player Trading Market Economy|marketplace, trading and price stability|Design listing limits, listing expiry, fee sinks, price history, and abuse monitoring. Keep ownership transfer atomic and fees explicit.|trading market economy marketplace
monetization-fairness-review|Fair Monetization Review|gamepass, convenience and fairness|Review purchase benefits for competitive power, clarity, permanence, refund/error states, and free alternatives. Avoid misleading scarcity or false claims.|monetization gamepass fairness
retention-cohort-analysis|Retention Cohort Analysis|retention, cohort and funnel|Define cohort boundaries and event names, compare return windows, and segment by first-session path. Pair telemetry with qualitative observations.|retention cohort analytics funnel
liveops-config-rollouts|LiveOps Configuration Rollouts|feature rollout and live config|Use versioned, validated configuration with staged deployment, defaults, and kill switches. Never hot-load unvalidated values into transactions.|liveops config rollout feature flag
limited-time-event-design|Limited-Time Event Design|limited time, participation and catch-up|Communicate duration, eligibility, progress, and reward claim deadline clearly. Provide catch-up design that does not punish legitimate outages.|limited time event catchup
progression-reward-schedule|Progression Reward Schedule|level rewards and milestone cadence|Plot reward value and frequency across the progression curve. Avoid long empty stretches and reward inflation at high levels.|progression reward milestone schedule
economy-abuse-monitoring|Economy Abuse Monitoring|farm bots, abnormal earning and fraud|Track outliers by action path, session length, and transaction type. Use server-side evidence and reversible controls before applying sanctions.|economy abuse bot fraud monitor
economy-sink-design|Currency Sink Design|currency sinks and long-term balance|Create optional, desirable sinks with clear value and bounded utility. Avoid mandatory sinks that invalidate earlier player effort.|currency sink balance economy
economy-simulation-workbench|Economy Simulation Workbench|simulate rewards and inflation|Create deterministic simulations for player archetypes, sessions, and reward variance. Compare currency stockpiles, progression speed, and sink uptake.|economy simulation inflation model
live-event-operations|Live Event Operations Runbook|live event, staffing and rollback|Specify event owner, start checklist, status indicators, incident response, communication, and rollback steps. Test schedule transitions in a staging environment.|live event operations runbook rollback
player-segmentation-design|Player Segment Design|new, casual, engaged and returning players|Build behavior-based segments using transparent thresholds and time windows. Avoid sensitive personal attributes and ensure each segment has a product purpose.|player segmentation casual returning
reward-claim-state-machine|Reward Claim State Machine|claim, pending and duplicate rewards|Model eligible, pending, granted, expired, and rejected states with operation IDs. A reconnect must retrieve the previous result, not grant again.|reward claim state machine idempotency
""",
"Audio & VFX": """
particle-effect-architecture|Particle Effect Architecture|ParticleEmitter and effect ownership|Define emitter presets, burst sizes, lifetime, rate, parent, and cleanup. Pool repeat effects and scale rate by camera distance and device tier.|particle emitter vfx architecture
impact-vfx-language|Impact VFX Language|hits, impacts and readable feedback|Create distinct effect signatures by hit type, surface, strength, and criticality. Keep important hit feedback readable over busy environments.|impact vfx hit surface feedback
beam-and-trail-effects|Beam and Trail Effects|Beams, Trails and attachments|Define attachment ownership, lifetime, texture direction, width curve, and cleanup. Test fast movement, replication, and missing attachment fallback.|beam trail attachment
explosion-effect-budget|Explosion and Burst Effect Budget|explosions, debris and burst|Separate gameplay impact from cosmetic debris. Bound fragment counts, particle lifetime, light range, and sound concurrency.|explosion burst debris effect budget
spatial-audio-mix|Spatial Audio Mix Architecture|spatial audio, rolloff and emitter placement|Set emitter positions, rolloff, sound group routing, priority, and distance behavior. Ensure gameplay-critical cues remain distinguishable.|spatial audio rolloff sound mix
adaptive-music-states|Adaptive Music State Director|music, tension and gameplay state|Define music states and transition rules for lobby, exploration, combat, danger, victory, and defeat. Crossfade without abrupt restarts or duplicate tracks.|adaptive music states crossfade
ambient-soundscape-design|Ambient Soundscape Design|ambience, biomes and looping beds|Layer environmental beds with spatial emitters and controlled random variation. Avoid synchronized loops and excessive simultaneous sources.|ambient soundscape biome loop
surface-footstep-audio|Surface-Aware Footstep Audio|footsteps, materials and movement|Map material/contact tags to sound sets, cadence, and volume. Handle airborne states, slopes, sprinting, and missing material fallbacks.|footstep material surface audio
post-processing-direction|Post-Processing Direction|Bloom, color correction and depth of field|Use restrained post-processing with a clear gameplay purpose. Check readability, low-end performance, color accessibility, and indoor/outdoor transitions.|post processing bloom colorcorrection depthoffield
atmosphere-and-fog-control|Atmosphere and Fog Control|Atmosphere, fog and visibility|Design fog density and color around navigation distance and mood. Keep objectives and hazards visible within the intended play space.|atmosphere fog visibility
vfx-object-pooling|VFX Object Pooling|pooling, cleanup and burst systems|Create bounded pools with reset contracts and safe fallback when capacity is exhausted. Ensure connections and tweens do not survive reuse.|vfx pool object cleanup
ui-audio-feedback|UI Audio Feedback Design|UI sounds, hover and confirmation|Assign audio cues to meaningful states, use short variation pools, and respect mute/volume preferences. Avoid sound on every decorative hover.|ui audio feedback sound
magic-energy-effects|Stylized Energy and Magic Effects|energy, aura and spell visuals|Build layered silhouettes with controlled color, motion, and duration. Keep the target and attack direction visible to opponents.|magic energy aura spell vfx
weather-visual-effects|Weather Visual Effects|rain, snow, wind and storms|Scale particle density by region and device, synchronize ambient sound and lighting, and preserve visibility during gameplay-critical moments.|weather rain snow wind storm
water-surface-effects|Water Surface and Splash Effects|water, splashes and wakes|Tie splash size and wake duration to contact speed and object scale. Use bounded ripples and avoid one emitter per tiny water contact.|water splash wake ripple
camera-impact-feedback|Camera Impact Feedback|camera shake, recoil and impact|Compose brief impulses with magnitude caps and smooth decay. Provide reduced-motion control and prevent stacked impulses from becoming disorienting.|camera shake recoil impact
vfx-distance-quality|Distance-Based VFX Quality|distance culling and effects tiers|Define distance and importance thresholds for full, reduced, and disabled effects. Keep authoritative hit results independent from visual culling.|vfx distance culling quality
cinematic-audio-mixing|Cinematic Audio Mixing|cutscenes, dialogue and music mix|Specify ducking, dialogue priority, subtitle synchronization, and skip cleanup. Restore pre-cutscene mix settings reliably.|cinematic audio mix dialogue
audio-asset-governance|Audio Asset Governance|audio library, naming and permissions|Track asset source, ownership, usage permission, loudness target, and intended context. Remove duplicate and unused sounds safely.|audio asset library naming permission
vfx-performance-telemetry|VFX Performance Telemetry|particle cost, lights and profiling|Measure active emitters, particles, lights, sound instances, and allocation spikes in representative combat scenes.|vfx performance telemetry particles
""",
"QA & Testing": """
acceptance-criteria-engineering|Acceptance Criteria Engineering|requirements, tests and completion|Rewrite each requirement into observable setup, action, expected result, and failure behavior. Keep verification separate from design intent.|acceptance criteria test requirement
luau-unit-test-strategy|Luau Unit Test Strategy|unit tests, pure functions and TestEZ|Extract pure calculations and state transitions from Roblox services. Use deterministic fixtures and test boundary values, invalid inputs, and failure branches.|luau unit test testez
studio-integration-testing|Studio Integration Testing|MCP, services and full-system behavior|Plan integration tests around actual Studio services, script ownership, replication, and persistence. Document required Studio state and cleanup.|studio integration test roblox
multiplayer-playtest-plan|Multiplayer Playtest Plan|multiplayer, parties and race conditions|Create roles and scripts for simultaneous actions, joins/leaves, latency, and contention. Record server and client observations separately.|multiplayer playtest race
ui-viewport-test-matrix|UI Viewport Test Matrix|resolution, aspect ratio and scaling|Test representative wide, standard, narrow, tablet, and phone viewports. Capture text clipping, overlap, touch reach, and safe-area failures.|ui viewport resolution test
controller-qa-matrix|Controller and Gamepad QA|gamepad, focus and navigation tests|Test initial focus, every menu path, dynamic list changes, nested modals, cancel/back, disconnect, and reconnect with a controller.|controller gamepad qa focus
touch-qa-matrix|Mobile Touch QA Matrix|touch, gestures and small screens|Test thumb reach, multitouch, camera conflict, safe area, text scale, and touch cancellation on representative devices.|mobile touch qa gesture
persistence-failure-testing|Persistence Failure Testing|DataStore, save failure and recovery|Simulate load failure, throttling, partial records, duplicate saves, disconnect, and shutdown. Verify the player is not shown false success.|persistence datastore failure save
remote-abuse-test-suite|Remote Abuse Test Suite|remote spoofing, replay and rate abuse|Test malformed types, huge payloads, NaN/Inf, spoofed IDs, replay, burst spam, and concurrent requests. Confirm safe rejection and bounded logs.|remote abuse security replay
performance-regression-gates|Performance Regression Gates|performance thresholds and baseline|Record equivalent scene and device baselines. Define thresholds for frame time, memory, network, and server heartbeat; investigate regressions rather than hiding them.|performance regression baseline
automated-smoke-test-plan|Automated Smoke Test Plan|smoke tests and fast checks|Choose critical startup, join, interact, save, and leave flows. Make smoke tests fast, deterministic, and useful after every structural change.|smoke test automated startup
bug-reproduction-template|Bug Reproduction and Triage|bugs, reproduction and severity|Capture environment, place/version, exact steps, expected/actual result, frequency, evidence, and regression range. Split symptoms from root cause.|bug reproduction triage report
release-readiness-checklist|Release Readiness Checklist|release, publish and go/no-go|Verify version parity, permissions, data migration, performance, moderation, telemetry, rollback, and support readiness. Mark unknowns explicitly.|release checklist publish go no go
asset-validation-tests|Asset Pipeline Validation Tests|mesh imports, textures and collision|Validate scale, pivots, names, texture dimensions, collision, and missing dependencies after every asset import batch.|asset validation mesh texture collision
long-session-soak-testing|Long-Session Soak Testing|memory leaks and long-running sessions|Run extended sessions with repeated respawn, joins/leaves, UI open/close, effects, and NPC churn. Track monotonic memory and connection growth.|soak test long session memory leak
visual-regression-review|Visual Regression Review|screenshots, UI and scene comparisons|Capture consistent camera, resolution, lighting, and data state. Compare layout and art direction while accounting for intended dynamic content.|visual regression screenshot comparison
telemetry-event-validation|Telemetry Event Validation|analytics events and schema checks|Validate event names, fields, cardinality, timing, and privacy. Test both success and failure branches and ensure event volume is bounded.|telemetry analytics events schema
cross-version-compatibility-test|Cross-Version Compatibility Testing|migration and old data compatibility|Run fixtures from older profile and configuration versions through upgrade paths. Verify unknown fields survive where required and defaults are deterministic.|compatibility migration version data
failure-injection-testing|Failure Injection and Resilience Testing|timeouts, disconnect and fault injection|Inject controlled timeouts, server exits, missing assets, stale responses, and network drops. Confirm bounded recovery and correct user-visible state.|failure injection timeout disconnect
playtest-observation-protocol|Playtest Observation Protocol|usability, observation and player feedback|Create neutral tasks and record hesitation, errors, route choice, and interpretation without coaching. Separate observed behavior from participant opinion.|playtest observation usability feedback
""",
"Performance": """
script-performance-profiling|Script Performance Profiling|MicroProfiler, scripts and CPU hotspots|Measure script activity and frame time under a repeatable workload. Identify hot functions and allocation patterns before refactoring.|microprofiler script profiling cpu
memory-growth-investigation|Memory Growth Investigation|memory categories and leaks|Take snapshots at fixed checkpoints and compare Lua heap, instances, textures, and connections. Reproduce after repeated cleanup cycles.|memory growth leak profiler
physics-broadphase-budget|Physics and Collision Budget|physics, contacts and assemblies|Reduce unnecessary unanchored assemblies, complex collisions, and high-frequency contacts. Profile busy areas and tune collision groups deliberately.|physics collision assemblies budget
replication-cost-optimization|Replication Cost Optimization|replication, properties and network|Measure replicated property churn, remote volume, and relevance. Batch meaningful changes and avoid sending cosmetic detail to every client.|replication cost network optimize
mobile-rendering-budget|Mobile Rendering Budget|mobile GPU, overdraw and materials|Define per-scene budgets for visible parts, transparency, particles, lights, and textures. Test the lowest supported hardware and quality settings.|mobile rendering gpu overdraw
streaming-memory-optimization|Streaming and Memory Optimization|StreamingEnabled, regions and assets|Partition content by relevance and test region boundaries. Avoid large replicated containers and keep critical spawn assets available.|streaming memory region assets
object-pool-capacity-design|Object Pool Capacity Design|object pooling, capacity and burst|Estimate peak concurrency, pool size, reset cost, and exhaustion behavior. Track active/free counts and cap memory use.|object pool capacity burst
connection-leak-detection|Connection Leak Detection|RBXScriptConnection and cleanup|Count connections across repeated open/close, respawn, and equip cycles. Track ownership and ensure deterministic disconnect on teardown.|connection leak rbxscriptconnection cleanup
npc-scale-performance|NPC Scale Performance|many NPCs and AI update rates|Profile NPC count, pathfinding frequency, physics, animations, and replication. Use distance-based update tiers and active encounter budgets.|npc performance scale ai
render-distance-lod|Render Distance and LOD Policy|LOD, distance and culling|Create tier thresholds based on screen contribution and interaction need. Preserve critical silhouettes and avoid visual popping at threshold transitions.|render distance lod culling
texture-and-mesh-memory-budget|Texture and Mesh Memory Budget|textures, meshes and memory|Inventory asset sizes and duplicates, define per-category caps, and reduce unnecessary resolution. Validate the final imported content, not source estimates alone.|texture mesh memory budget
ui-render-performance|UI Render Performance|UI hierarchy, transparency and redraw|Reduce redundant UI trees, expensive transparency layers, and per-frame layout changes. Avoid unnecessary polling and rebuild only changed data.|ui render performance hierarchy
network-frame-budget|Network and Heartbeat Budget|heartbeat, remotes and frame budget|Measure server heartbeat during peak remote and NPC load. Move non-urgent work off critical paths and bound per-frame processing.|network heartbeat frame budget
startup-and-join-performance|Startup and Join-Time Performance|startup, replication and loading|Profile join latency by phase: initial data, character, assets, UI, and gameplay readiness. Stream noncritical content after core interaction is available.|startup join loading performance
allocation-and-garbage-control|Allocation and Garbage Control|garbage collection and allocations|Locate hot-loop table/string/instance allocations and reuse safely where justified. Avoid premature pooling when lifecycle complexity costs more than allocation.|allocation garbage collection luau
particle-and-light-budget|Particle and Light Budget|particle count and dynamic lights|Set simultaneous emitter, particle, and dynamic light caps by device tier. Reduce distant or low-priority effects first.|particle light budget effects
server-capacity-benchmark|Server Capacity Benchmarking|server load, player count and scaling|Benchmark staged player/NPC counts and record heartbeat, memory, physics, and remote traffic. Set a tested operating ceiling and alert margin.|server capacity benchmark scaling
animation-evaluation-budget|Animation Evaluation Budget|animation tracks and rigs|Measure active tracks and rigs by distance and relevance. Simplify distant NPC animation and avoid unnecessary procedural updates.|animation evaluation budget rig
asset-streaming-audit|Asset Streaming Audit|asset streaming and content loading|Find large assets loaded before they are needed. Group dependencies by region and verify loading fallback for late or failed assets.|asset streaming audit content
battery-and-thermal-awareness|Mobile Battery and Thermal Awareness|mobile battery, heat and frame pacing|Prefer stable frame pacing and adaptive visual quality over permanently high update rates. Measure sustained sessions on real target hardware.|battery thermal mobile frame pacing
performance-release-report|Performance Release Report|optimization report and budgets|Summarize measured baseline, changes, before/after values, device tier, worst-case behavior, and remaining risk. Do not report estimates as measurements.|performance release report metrics
""",
"Automation & Tooling": """
rojo-project-architecture|Rojo Project Architecture|Rojo, project.json and sync|Define source tree, project mapping, shared/server/client boundaries, and asset handling. Validate sync in a clean checkout and avoid overlapping mappings.|rojo project json sync
roblox-git-workflow|Roblox Git Workflow|Git branches, commits and collaboration|Set branch conventions, review gates, place-file policy, generated-file exclusions, and rollback tags. Keep local secrets and player data out of commits.|git workflow branch commit roblox
continuous-integration-pipeline|Roblox CI Pipeline|CI, lint, test and build|Create reproducible checks for formatting, Luau analysis, asset validation, tests, and package version parity. Separate fast PR checks from release jobs.|ci pipeline lint build test
studio-plugin-engineering|Roblox Studio Plugin Engineering|Studio plugin, toolbar and widgets|Design plugin lifecycle, selection handling, undo/redo integration, permission prompts, and safe mutation boundaries. Provide clear errors and non-destructive defaults.|studio plugin toolbar widget
mcp-tool-contract-design|MCP Tool Contract Design|MCP tools, schemas and errors|Define tool names, argument schemas, result payloads, timeouts, and retry semantics. Keep read-only and mutating tools distinct and discoverable.|mcp tool schema model context protocol
skill-library-governance|AI Skill Library Governance|skills, catalog and routing|Define metadata, activation cues, ownership, versioning, lint rules, and duplicate detection. Keep playbooks actionable and route them using full-text evidence.|skill library catalog routing
ai-provider-adapter-design|AI Provider Adapter Design|provider APIs, adapters and normalization|Normalize model metadata, streaming, errors, authentication, and capability flags behind a stable adapter interface.|ai provider api adapter streaming
local-model-integration|Local Model Integration|Ollama, local inference and endpoints|Support configurable loopback endpoints, model capability metadata, context limits, and graceful offline detection. Never require cloud fallback without user consent.|local model ollama inference offline
prompt-context-orchestration|Prompt and Context Orchestration|system prompts, memory and context|Build a ranked context pack with explicit token budgets, source provenance, freshness, and conflict handling. Keep long skills on demand.|prompt context token budget memory
agent-tool-selection|AI Agent Tool Selection|tool routing and autonomous agents|Select tools based on task, capability, risk, and expected result. Read the exact schema first and require approval for destructive operations.|agent tool selection routing
agent-action-approval|Agent Action Approval Policy|permissions, confirmation and safe actions|Classify actions as read-only, reversible, or destructive. Require explicit confirmation for deletion, publishing, data resets, and external sharing.|agent approval permissions destructive
agent-memory-quality|Agent Memory Quality Control|project memory, facts and stale context|Store durable architecture decisions with provenance and confidence. Supersede outdated facts and never place credentials or private player data in memory.|agent memory project context
extension-provider-maintenance|Browser Extension Provider Maintenance|content scripts, provider changes and DOM|Keep provider selectors isolated, add graceful DOM readiness checks, and test on provider variants. Never assume a provider's internal page structure is stable.|browser extension provider dom
launcher-preflight-engine|Launcher Preflight and Recovery|bat, Python, dependencies and launch|Detect Python, validate versions, install dependencies with checked exit codes, test imports, preflight skills, and report exact log paths before hiding a process.|launcher bat python preflight
connection-resilience-design|Local Connection Resilience|websocket reconnect, heartbeat and timeouts|Use exponential backoff with jitter, explicit handshake validation, heartbeat stale detection, and pending-request cleanup. Do not replay ambiguous non-idempotent calls.|connection websocket reconnect heartbeat
structured-log-pipeline|Structured Log Pipeline|logs, rotation and diagnostics|Use timestamped levels, bounded in-memory buffers, file rotation, correlation IDs, and redaction. Avoid blocking network handlers while writing logs.|structured log rotation diagnostics
release-version-parity|Release Version Parity Automation|version, extension and bridge parity|Read version from a single source or validate all manifests in CI. Fail release preflight when bridge, extension, app, and package versions drift.|release version parity manifest
safe-update-and-rollback|Safe Update and Rollback Workflow|updates, backups and recovery|Back up mutable settings and user skills before update. Verify package integrity, preserve user content, and provide a clear rollback path.|update rollback backup user data
idea-generation-workbench|Game Idea Generation Workbench|ideas, concept design and prototypes|Generate ideas by combining genre, mechanic, setting, social hook, session structure, and progression. Score feasibility and originality before selecting a prototype.|idea generation concept prototype game
""",
"Accessibility": """
color-independent-state-design|Color-Independent State Design|color blindness, alerts and status|Pair hue with labels, icons, patterns, or position. Test error, success, rarity, and team indicators in grayscale and common color-vision simulations.|color blindness color independent status
contrast-and-readability-audit|Contrast and Readability Audit|contrast, text and overlays|Measure foreground/background contrast for text and key controls. Check gradients, transparency, hover, disabled states, and bright environment backgrounds.|contrast readability text color
subtitles-and-caption-system|Subtitle and Caption System|subtitles, captions and dialogue|Provide speaker labels, timing, readable background, adjustable size, and interruption behavior. Caption important non-speech cues where gameplay depends on them.|subtitles captions dialogue
visual-audio-cue-parity|Visual and Audio Cue Parity|audio cues and visual alternatives|Identify critical audio-only signals and add an optional visual equivalent. Avoid flashing or obscuring the playfield when cues occur.|audio visual cue parity
reduced-motion-preferences|Reduced Motion Preferences|camera shake, tween and motion|Add a persistent reduced-motion preference and route nonessential camera/UI effects through it. Keep gameplay-critical direction and timing information intact.|reduced motion camera shake tween
accessible-gamepad-navigation|Accessible Gamepad Navigation|controller, focus and navigation|Ensure every major action has a discoverable focus path, clear current focus, and consistent confirm/cancel semantics. Restore focus after modal closure.|accessible gamepad controller focus
keyboard-remapping-system|Keyboard and Input Remapping|keybinds, remap and conflicts|Support rebinding with conflict detection, reset defaults, localized labels, and alternate input display. Handle reserved system keys safely.|keyboard remap keybind input
large-text-interface|Large Text and Scaling Support|text size, scale and layout|Offer bounded text scale options and reflow layouts so larger text does not clip. Test dense HUD and modal content at the largest supported setting.|large text scaling readable
mobile-touch-target-audit|Mobile Touch Target Audit|touch targets and thumb reach|Measure target size, spacing, edge reach, accidental activation risk, and safe-area position. Provide alternatives to precision gestures.|touch target mobile thumb reach
high-visibility-gameplay-mode|High-Visibility Gameplay Mode|visibility, outline and cues|Offer configurable outlines, marker strength, and reduced visual clutter without revealing hidden information or changing competitive rules.|high visibility outline gameplay
input-device-parity|Input Device Parity Plan|keyboard, mouse, touch and controller|Map every essential action to each supported device and show the correct prompt for the active device. Validate hot-swap behavior while in menus and gameplay.|input parity keyboard mouse touch controller
accessible-tutorial-design|Accessible Tutorial Design|tutorial, pacing and hints|Use short, replayable instruction steps with text and optional visual/audio demonstrations. Let players retry or revisit instructions without losing progress.|accessible tutorial hints pacing
nonverbal-feedback-system|Nonverbal Feedback System|icons, symbols and feedback|Make core success, failure, warning, and progress cues understandable without relying on sound or color alone.|nonverbal feedback icons symbols
cognitive-load-reduction|Cognitive Load Reduction|onboarding, menus and information density|Limit simultaneous choices, group related information, use progressive disclosure, and keep terminology consistent across screens.|cognitive load information density progressive disclosure
accessible-timing-windows|Accessible Timing Window Design|quick time events and reaction windows|Avoid requiring narrow reaction windows for essential progression. Provide adjustable timing or alternate interaction paths where appropriate.|timing reaction quick time event
safe-flashing-and-strobe-audit|Flashing and Strobe Safety Audit|flashes, explosions and transitions|Audit repeated flashes, rapid contrast changes, and strobe-like effects. Replace nonessential flashes with fades or slower motion and keep warnings clear.|flashing strobe effects safety
voice-and-text-choice-parity|Voice and Text Choice Parity|voice chat, text and social UX|Ensure key coordination and onboarding do not require voice chat. Provide concise text equivalents and clear opt-in controls for social features.|voice text chat parity
accessible-error-recovery|Accessible Error Recovery UX|errors, retry and support|Write errors that state what happened, what remains safe, and the next available action. Preserve entered data and make retry controls easy to reach.|accessible error recovery retry
persistent-preference-management|Persistent Accessibility Preferences|settings persistence and profiles|Persist accessibility settings across sessions and devices where supported. Apply values before the first gameplay/UI scene and validate old config versions.|accessibility preference persist settings
accessibility-release-audit|Accessibility Release Audit|final accessibility verification|Run a checklist across input, text, contrast, audio, motion, device sizes, and player recovery. Record known limitations honestly.|accessibility release audit verification
""",
}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def render(category, cfg, record):
    sid, name, trigger, focus, keywords = record
    title = name
    tagline = trigger
    domain_checks = [
        f"The implementation solves the stated focus: {focus}",
        f"The behavior is observable through a reproducible test for: {trigger}",
    ]
    body = f'''# {title}

## Specialist role
Act as Citadel Engine's {cfg['role']}. This playbook activates for **{trigger}**.

## Mission and scope
{focus}

Deliver the smallest complete, maintainable Roblox implementation that satisfies this mission. Do not create a parallel system until the existing project has been inspected and shown to lack the required capability.

## Required reconnaissance
1. Inspect the active place, relevant Explorer paths, existing scripts/modules, current framework, and available MCP commands.
2. Read the scripts and callers that own this behavior before editing. Record server/client ownership, data dependencies, and lifecycle boundaries.
3. Identify the supported device/input targets, player count, performance constraints, and any user reference that must be matched.
4. State assumptions explicitly. Do not invent assets, API availability, test results, or project structure.

## Engineering principles
'''
    body += "\n".join(f"- {p}" for p in cfg["principles"])
    body += "\n\n## Implementation workflow\n"
    body += "\n".join(f"{i}. {w}" for i, w in enumerate(cfg["workflow"], 1))
    body += f'''\n\n## Topic-specific implementation checklist
- Translate the focus into concrete modules, data contracts, and player-visible states: {focus}
- Define success, cancellation, timeout, invalid-input, and cleanup behavior before writing the main path.
- Keep configuration and tunable values centralized; validate them at load time and clamp runtime values.
- Make repeated requests safe: use stable IDs, revision checks, deduplication, or idempotency where the domain requires it.
- Add bounded diagnostics that reveal state transitions and failure reasons without recording secrets or unnecessary player data.

## Acceptance gates
'''
    body += "\n".join(f"- {g}" for g in cfg["gates"])
    body += "\n" + "\n".join(f"- {g}" for g in domain_checks)
    body += "\n\n## Failure patterns to reject\n"
    body += "\n".join(f"- {a.capitalize()}." for a in cfg["avoid"])
    body += f'''\n- A successful command response is not proof that the full feature works in a live place.
- Repeatedly retrying the same failed edit without inspecting the returned error and current project state.
- Expanding scope with unrelated systems before the core acceptance gates pass.

## Required handoff
Report the files or instances changed, the system ownership model, the acceptance checks performed, and any remaining risk. Label checks as **verified**, **partially verified**, or **not run**. If an external dependency, permission, or live Studio session is unavailable, state that blocker rather than claiming success.
'''
    # Add one detailed check paragraph per topic to make each file individually useful.
    body += f'''\n## Specialist review questions
- What is the authoritative source of truth for {name.lower()}?
- What happens when its owner is destroyed, the player leaves, or a request finishes after the state has changed?
- Which part must remain correct under latency, malformed input, low-end hardware, and repeated use?
- What is the simplest test that would prove the main promise of this playbook, and what adjacent regression would it catch?
'''
    return (
        "---\n"
        f"id: {sid}\n"
        f"name: \"{name}\"\n"
        f"category: \"{category}\"\n"
        f"tagline: \"{tagline}\"\n"
        f"keywords: \"{keywords}\"\n"
        "enabled: true\nmode: always\nbuiltin: true\n---\n\n"
        + body
    )


def main():
    created = []
    for category, raw in TOPICS.items():
        cfg = CATEGORIES[category]
        entries = [line.strip() for line in raw.strip().splitlines() if line.strip()]
        for line in entries:
            parts = line.split("|", 4)
            if len(parts) != 5:
                raise SystemExit(f"Malformed entry: {line}")
            sid, name, trigger, focus, keywords = parts
            base_id = sid.removeprefix("x-")
            sid = "pro-" + base_id
            path = SKILLS / f"{sid}.md"
            advanced_name = f"Advanced {name}"
            text = render(category, cfg, (sid, advanced_name, trigger, focus, keywords))
            path.write_text(text, encoding="utf-8", newline="\n")
            created.append({"id": sid, "name": name, "category": category, "tagline": trigger, "file": path.name})
    expected = sum(len([line for line in raw.strip().splitlines() if line.strip()]) for raw in TOPICS.values())
    if len(created) != expected or len({x["id"] for x in created}) != expected:
        raise SystemExit("Skill generation count/uniqueness check failed")
    out = ROOT / "skills" / "pro-catalog.json"
    out.write_text(json.dumps({"schema": 2, "new_playbooks": len(created), "categories": list(CATEGORIES), "skills": created}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(created)} advanced playbooks across {len(TOPICS)} categories (IDs: pro-*).")


if __name__ == "__main__":
    main()
