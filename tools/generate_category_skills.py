#!/usr/bin/env python3
"""Generate 4,200 focused Citadel Engine playbooks across the 10 visible UI categories.

Deterministic, standard-library-only. Existing skill files are never overwritten.
Each category has 30 concrete subject areas × 10 independent engineering lenses.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import re
import textwrap

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

# Entries are (stable slug, display title, specialist focus). Each category has 30.
TOPICS: dict[str, list[tuple[str, str, str]]] = {
    "Roblox Development": [
        ("place-architecture", "Place Architecture", "organize places, services, shared modules, and runtime boundaries"),
        ("studio-reconnaissance", "Studio Project Reconnaissance", "inspect the live DataModel, scripts, assets, settings, and existing conventions before changing anything"),
        ("player-lifecycle", "Player Lifecycle Engineering", "handle player joins, character spawns, respawns, leaving, and cleanup consistently"),
        ("character-setup", "Character Setup Pipeline", "configure humanoids, rigs, collision, appearance, and spawn readiness"),
        ("spawn-design", "Spawn and Safe-Entry Design", "make spawn selection fair, reliable, readable, and safe under concurrent joins"),
        ("camera-input", "Camera and Input Foundations", "coordinate camera modes, input ownership, sensitivity, and device-specific controls"),
        ("world-interaction", "World Interaction Architecture", "build consistent prompts, interactables, proximity rules, and server-validated actions"),
        ("asset-integration", "Asset Integration Workflow", "bring models, audio, animation, and images into the project with traceable settings"),
        ("instance-hierarchy", "Instance Hierarchy Governance", "keep the Explorer tree predictable, discoverable, and resistant to duplicate runtime objects"),
        ("collection-tags", "CollectionService Tag Systems", "use tags for scalable discovery, initialization, and behavior grouping"),
        ("collision-groups", "Collision Group Architecture", "define collision relationships for players, NPCs, vehicles, projectiles, and world geometry"),
        ("service-boundaries", "Service Boundaries and Ownership", "define which service owns each rule, state transition, and public interface"),
        ("module-packaging", "Module and Package Management", "structure reusable modules and third-party packages with clear ownership and update safety"),
        ("studio-tooling", "Studio Tooling and MCP Workflow", "use Studio inspection, exact reads, safe edits, output checks, and evidence-driven iteration"),
        ("environment-lighting", "Environment and Lighting Integration", "coordinate Lighting, Atmosphere, post effects, materials, and platform constraints"),
        ("mobile-gamepad", "Mobile and Gamepad Delivery", "make the same game loop reachable through touch, keyboard, and controller input"),
        ("client-server-map", "Client-Server Responsibility Map", "partition presentation, prediction, validation, and authoritative state"),
        ("multiplayer-lifecycle", "Multiplayer Runtime Lifecycle", "handle concurrent players, late joins, disconnects, and session ownership"),
        ("background-jobs", "Background Job Scheduling", "schedule recurring work without leaking loops, blocking frame updates, or duplicating workers"),
        ("save-lifecycle", "Save Lifecycle Integration", "connect player lifecycle, dirty state, retries, shutdown, and durable persistence"),
        ("configuration", "Configuration and Feature Flags", "centralize tunables, validate defaults, and stage risky behavior behind explicit configuration"),
        ("localization", "Localization Pipeline Integration", "prepare UI, item data, notifications, and content for translated text and locale differences"),
        ("live-rollout", "Live Feature Rollout", "release features in controlled stages with telemetry, rollback, and compatibility checks"),
        ("publishing", "Publishing and Release Workflow", "prepare versions, assets, place settings, and release evidence for Roblox deployment"),
        ("team-collaboration", "Team Create Collaboration", "reduce shared-file conflicts with ownership, review boundaries, and predictable handoffs"),
        ("migration", "Project Migration Planning", "move old structures and APIs without breaking saved data or existing places"),
        ("modularization", "Codebase Modularization", "split coupled systems into cohesive modules while preserving behavior and stable contracts"),
        ("developer-onboarding", "Developer Onboarding and Conventions", "make project structure, workflows, and safety expectations discoverable for contributors"),
        ("release-checklist", "Studio Release Checklist", "turn feature completion into a repeatable publish, smoke-test, and rollback process"),
        ("studio-test-harness", "Studio Test Harness Design", "create repeatable Studio test places, fixtures, and verification routines"),
    ],
    "Scripting & Engineering": [
        ("typed-luau", "Strict Typed Luau", "design precise types, generics, exported contracts, and incremental strict-mode adoption"),
        ("module-api", "Module API Design", "define stable module interfaces, error behavior, input validation, and ownership"),
        ("async-safety", "Asynchronous Luau Safety", "control yielding, cancellation, stale callbacks, timeouts, and completion ordering"),
        ("state-machines", "State Machine Engineering", "model legal states, transitions, guards, and recovery instead of scattered booleans"),
        ("signals-events", "Signals and Event Lifecycles", "manage event subscriptions, ordering, re-entrancy, and disconnection"),
        ("network-schema", "Remote Schema Contracts", "design explicit request/response payloads with versioning and validation"),
        ("server-validation", "Server Validation and Trust", "validate every client-originated action against authoritative rules and current state"),
        ("datastore-transactions", "DataStore Transaction Design", "handle key ownership, retries, conflict-safe updates, and persistence failure"),
        ("rate-limits", "Rate Limiting and Abuse Control", "protect expensive endpoints with per-player budgets and clear rejection semantics"),
        ("scheduler-budgets", "Scheduler and Frame Budgets", "bound work per heartbeat and avoid long synchronous operations"),
        ("dependency-injection", "Dependency Injection and Composition", "compose services with explicit dependencies, test seams, and startup ordering"),
        ("error-taxonomy", "Error Taxonomy and Recovery", "classify expected failures, transient errors, invariant violations, and actionable diagnostics"),
        ("structured-logging", "Structured Logging", "emit useful, low-noise logs with correlation, severity, context, and privacy discipline"),
        ("memory-lifecycle", "Memory and Resource Lifecycle", "control connections, Instances, tables, closures, and long-lived references"),
        ("cleanup-patterns", "Cleanup and Scope Management", "make teardown idempotent and complete across character, tool, session, and service lifetimes"),
        ("deterministic-simulation", "Deterministic Simulation", "separate deterministic rules from nondeterministic services for reliable tests"),
        ("serialization", "Serialization Contracts", "serialize supported data shapes predictably and reject corrupt or oversized payloads"),
        ("schema-migrations", "Schema Migration Engineering", "evolve persisted and network schemas with explicit versions and safe defaults"),
        ("unit-testing", "Unit Test Architecture", "test pure behavior, boundaries, and regressions without depending on live Studio state"),
        ("property-testing", "Property-Based Testing", "exercise invariants over generated inputs, edge cases, and state transition sequences"),
        ("static-analysis", "Static Analysis and Linting", "use strict typing, analyzers, lint rules, and precise diagnostics to prevent defects"),
        ("dependency-isolation", "Dependency Isolation", "keep optional integrations replaceable and prevent hidden global dependencies"),
        ("profiling", "Script Profiling and Hotspots", "identify the actual CPU, allocation, and scheduler cost before optimizing"),
        ("legacy-refactor", "Legacy Refactoring", "reduce risk when changing poorly understood code without rewriting unrelated systems"),
        ("compatibility", "API and Runtime Compatibility", "check API availability, engine behavior, and fallback paths before adopting features"),
        ("concurrency", "Concurrency and Re-entrancy", "handle overlapping events, duplicate requests, and shared mutable state safely"),
        ("api-docs", "API Documentation and Examples", "write accurate docs that match implementation, error behavior, and tested examples"),
        ("code-review", "Engineering Code Review", "review correctness, security, maintainability, scope, and evidence rather than style alone"),
        ("packaging", "Build and Packaging Engineering", "make builds reproducible, validate inputs, and preserve output integrity"),
        ("integration-contracts", "Integration Contract Testing", "verify interactions between modules, services, tools, and external dependencies"),
    ],
    "UI/UX & Design": [
        ("hud-hierarchy", "HUD Information Hierarchy", "prioritize essential gameplay information and minimize visual competition"),
        ("navigation-model", "Navigation and Information Architecture", "design predictable screen hierarchy, back behavior, and navigation state"),
        ("responsive-layout", "Responsive Layout Systems", "use constraints and layout containers for different sizes and aspect ratios"),
        ("touch-controls", "Touch Control Design", "make touch targets reachable, forgiving, and safe around device insets"),
        ("gamepad-navigation", "Gamepad Focus Navigation", "define focus order, selection visibility, controller prompts, and back behavior"),
        ("modal-dialogs", "Modal and Dialog UX", "handle focus, dismissal, confirmation, blocking, and recovery without dead ends"),
        ("main-menus", "Main Menu and Lobby UX", "communicate player status, game mode, party context, and next actions"),
        ("inventory", "Inventory and Collection UX", "support sorting, filtering, comparison, selection, and large item collections"),
        ("shops", "Shop and Purchase UX", "make costs, ownership, purchase outcomes, and failure states unambiguous"),
        ("settings", "Settings and Preferences UX", "create discoverable controls with accurate defaults, persistence, and reset behavior"),
        ("onboarding", "Onboarding and First-Use UX", "teach controls and objectives in context without overwhelming the player"),
        ("feedback", "Interaction Feedback Systems", "show immediate, consistent feedback for success, failure, progress, and unavailable actions"),
        ("typography", "Typography and Readability", "establish readable scale, line length, hierarchy, and text behavior under localization"),
        ("color-contrast", "Color and Contrast Systems", "use color intentionally with sufficient contrast and non-color state cues"),
        ("design-tokens", "Design Tokens and Theme Architecture", "centralize spacing, type, color, radii, and motion values for consistent iteration"),
        ("component-library", "Reusable UI Components", "build composable components with clear properties, state contracts, and variants"),
        ("layout-constraints", "Constraint and Auto-Layout Engineering", "prevent clipping, overlap, and brittle pixel placement across viewport changes"),
        ("motion-design", "Motion and Transition Design", "use animation to explain cause, hierarchy, continuity, and state changes"),
        ("hover-focus", "Hover, Focus, Pressed, and Disabled States", "make every interactive state visible and semantically correct"),
        ("localization-layout", "Localization-Resilient UI", "handle text expansion, right-to-left layouts, plural forms, and locale formats"),
        ("accessible-ux", "Accessible Interaction Design", "support readable text, robust focus, clear instructions, and alternate interaction cues"),
        ("data-visualization", "Gameplay Data Visualization", "present scores, stats, progression, and comparisons without misleading scales"),
        ("notifications", "Notification and Toast UX", "prioritize alerts, deduplicate messages, and support dismissal and persistence rules"),
        ("map-minimap", "Map and Minimap UX", "orient players with legible markers, scale, rotation, and objective context"),
        ("quest-journal", "Quest and Journal UX", "communicate objectives, prerequisites, progress, rewards, and abandoned states"),
        ("empty-error-loading", "Empty, Error, and Loading States", "explain what is happening and give users a useful next action"),
        ("input-feedback", "Input and Action Feedback", "connect user input to clear acknowledgement, cancellation, and repeated-input handling"),
        ("reference-fidelity", "Reference-Driven UI Fidelity", "measure hierarchy, proportions, spacing, assets, and responsive behavior against a supplied reference"),
        ("usability-testing", "Usability Testing and Iteration", "turn observed confusion and task failures into measurable design improvements"),
        ("ui-performance", "UI Performance and Rendering", "keep large lists, animations, and reactive updates efficient"),
    ],
    "3D Modeling & Assets": [
        ("hard-surface", "Hard-Surface Modeling", "create readable mechanical forms with clean topology and controlled bevel density"),
        ("organic-modeling", "Organic Modeling", "build natural forms with good silhouette, deformation zones, and efficient geometry"),
        ("character-props", "Character Props and Accessories", "design wearable props with correct scale, attachment, and deformation behavior"),
        ("vehicles", "Vehicle Asset Engineering", "prepare vehicle meshes, pivots, collision, seats, and moving assemblies"),
        ("weapons", "Weapon and Tool Asset Design", "prepare readable equipment assets with grip points, hit regions, and animation needs"),
        ("architecture", "Architectural Asset Kits", "create modular buildings with repeatable dimensions, trims, and collision"),
        ("modular-kits", "Modular Environment Kits", "make interchangeable pieces align cleanly across grids, pivots, and material sets"),
        ("topology", "Topology and Mesh Density", "control edge flow, shading, deformation, and polygon distribution"),
        ("retopology", "Retopology and Mesh Cleanup", "convert dense source meshes into predictable, efficient runtime assets"),
        ("uv-layout", "UV Layout and Texel Density", "produce clean islands, sensible padding, and consistent texture resolution"),
        ("pbr-textures", "PBR Texture Authoring", "author base color, roughness, metalness, normal detail, and platform-appropriate maps"),
        ("materials", "Material Authoring and Consistency", "create coherent surface response and material reuse across asset families"),
        ("collision-mesh", "Collision Mesh Authoring", "simplify physical collision independently from visual detail"),
        ("pivots", "Pivot and Origin Engineering", "place origins for placement, rotation, animation, and gameplay interaction"),
        ("rigs", "Rig-Ready Asset Preparation", "organize bones, joints, deformation loops, and naming for animation"),
        ("attachments", "Attachment Point Standards", "place named attachment points for tools, accessories, effects, and equipment"),
        ("lod", "Level-of-Detail Asset Strategy", "reduce detail with distance while preserving silhouette and function"),
        ("mesh-budgets", "Mesh and Triangle Budgets", "set geometry budgets according to object role, screen size, and device tier"),
        ("texture-budgets", "Texture and Memory Budgets", "control dimensions, compression, atlas use, and memory footprint"),
        ("import-pipeline", "Blender-to-Roblox Import Pipeline", "make exports repeatable with consistent transforms, axis, scale, and asset naming"),
        ("asset-versioning", "Asset Naming and Versioning", "track source files, revisions, ownership, and imported counterparts"),
        ("procedural-models", "Procedural Asset Generation", "generate bounded, deterministic asset variations with validated geometry"),
        ("blender-workflow", "Blender Production Workflow", "structure collections, modifiers, naming, scenes, and export staging"),
        ("scale", "Real-World Scale and Proportion", "keep assets consistent with avatar dimensions, gameplay reach, and camera framing"),
        ("silhouette", "Silhouette and Shape Language", "make asset identity readable at gameplay distance and varied lighting"),
        ("asset-optimization", "Runtime Asset Optimization", "reduce rendering, physics, and memory cost without losing intended quality"),
        ("animation-ready", "Animation-Ready Model Preparation", "verify deforming topology, pivots, joint placement, and naming before rigging"),
        ("kitbash", "Kitbash and Source Asset Governance", "reuse components legally and consistently while preserving provenance and cleanup"),
        ("lighting-validation", "In-Engine Lighting Validation", "test imported materials and silhouette under the actual game lighting"),
        ("asset-qa", "Asset Quality Assurance", "check scale, origin, collision, materials, names, permissions, and source traceability"),
    ],
    "AI & NPC Systems": [
        ("behavior-trees", "Behavior Tree Architecture", "compose reusable decisions with selectors, sequences, conditions, and interruption rules"),
        ("finite-state-machines", "NPC Finite State Machines", "define legal states, transition conditions, and safe fallbacks"),
        ("goal-planning", "Goal-Oriented NPC Planning", "select goals based on utility, feasibility, and world state"),
        ("perception", "NPC Perception Systems", "model sight, proximity, sound cues, and perception confidence"),
        ("target-selection", "Target Selection and Retention", "choose targets consistently and prevent jitter, unfair swaps, or stale references"),
        ("pathfinding", "Pathfinding and Navigation", "plan routes around obstacles while handling blocked paths and failed requests"),
        ("dynamic-nav", "Dynamic Navigation Recovery", "re-plan when doors, moving objects, or geometry change"),
        ("obstacle-avoidance", "Local Obstacle Avoidance", "handle crowding, moving blockers, and narrow corridors without oscillation"),
        ("patrols", "Patrol and Guard Behaviors", "design patrol loops, detection transitions, and return-to-post logic"),
        ("combat-ai", "Combat NPC Decision Systems", "coordinate range, line of sight, attack windows, cooldowns, and defensive responses"),
        ("boss-phases", "Boss Phase and Encounter AI", "create readable phases, telegraphs, transitions, and deterministic recovery"),
        ("companions", "Companion and Support AI", "keep companions helpful, predictable, and non-obstructive"),
        ("social-npcs", "Social NPC Interaction", "manage greetings, conversations, interaction distance, and player-specific context"),
        ("squad-tactics", "Squad and Team Tactics", "coordinate roles, shared targets, spacing, and conflict resolution"),
        ("investigation", "Investigation and Search Behaviors", "move an NPC from suspicion to investigation to resolution without teleport-like behavior"),
        ("npc-memory", "Bounded NPC Memory", "store relevant recent observations with limits, decay, and reset semantics"),
        ("dialogue", "Contextual NPC Dialogue", "select dialogue from validated state and keep narrative output within defined constraints"),
        ("intent", "Player Intent Recognition", "classify supported interaction intent without granting authority or inventing context"),
        ("emotion", "NPC Mood and Emotion Models", "use bounded internal mood variables to influence presentation and decisions"),
        ("animation-coupling", "AI-to-Animation Coordination", "map behavior states to animation requests with interruption and cleanup"),
        ("crowd-budgets", "Crowd and Population Budgets", "scale ambient NPC count and decision frequency to server capacity"),
        ("perception-rate", "Perception Update Scheduling", "stagger sensing and expensive visibility checks across NPCs"),
        ("multi-npc-scheduling", "Multi-NPC Scheduling", "avoid synchronized bursts and prioritize nearby or important agents"),
        ("deterministic-decisions", "Deterministic AI Decisions", "make encounters reproducible with controlled randomness and traceable seeds"),
        ("server-authority", "Server-Authoritative NPC Simulation", "keep NPC position, damage, rewards, and important decisions under server ownership"),
        ("npc-security", "NPC Exploit and Abuse Resistance", "validate player-driven commands and prevent clients from spoofing NPC outcomes"),
        ("adaptive-difficulty", "Adaptive Difficulty Systems", "adjust challenge using gameplay evidence and transparent bounded rules"),
        ("player-modeling", "Player Behavior Modeling", "use non-sensitive in-game telemetry with explicit limits and no hidden personal profiling"),
        ("simulation-testing", "NPC Simulation Testing", "test states and transitions across scripted scenarios without requiring manual play"),
        ("npc-recovery", "NPC Failure Recovery", "recover from invalid targets, no path, character removal, missing rigs, and unexpected state"),
    ],
    "Game Systems & Mechanics": [
        ("core-loop", "Core Gameplay Loop Design", "define action, feedback, reward, and re-entry so the game remains coherent"),
        ("progression", "Player Progression Architecture", "connect unlocks, mastery, pacing, and long-term goals"),
        ("economy", "Game Economy Modeling", "balance currencies, sources, sinks, inflation, and player segmentation"),
        ("inventory", "Inventory and Item Ownership", "manage unique item identity, capacity, equip state, and authoritative ownership"),
        ("crafting", "Crafting and Recipe Systems", "validate ingredients, output, concurrency, and resource consumption"),
        ("quests", "Quest and Objective Systems", "model prerequisites, progress, repeatability, rewards, and abandon behavior"),
        ("achievements", "Achievements and Milestones", "define durable unlock criteria, progress tracking, and duplicate prevention"),
        ("random-rewards", "Randomized Reward Systems", "make outcomes auditable, fair, server-driven, and transparent where required"),
        ("combat", "Combat Rules and Resolution", "define hit validation, damage ordering, teams, defenses, and combat feedback"),
        ("movement", "Movement Mechanics", "coordinate movement states, physics, camera, input, and server authority"),
        ("abilities", "Ability and Skill Systems", "build reusable abilities with costs, targeting, cooldown, and cancellation"),
        ("cooldowns", "Cooldown and Resource Rules", "prevent duplicate activations and synchronize cooldown truth with UI"),
        ("status-effects", "Status Effect Framework", "manage stacking, refresh, expiration, immunity, and cleanup"),
        ("equipment", "Equipment and Loadout Systems", "handle equip validation, stat aggregation, compatibility, and ownership"),
        ("level-unlocks", "Level and World Unlocks", "gate access using clear rules and preserve unlock state across sessions"),
        ("parties", "Party and Group Systems", "manage invites, membership, leader changes, and disconnect recovery"),
        ("matchmaking", "Matchmaking and Queue Logic", "group players fairly using bounded queue time and compatible session constraints"),
        ("round-system", "Round and Match Lifecycle", "handle lobby, countdown, active play, results, rematch, and abort transitions"),
        ("survival", "Survival and Wave Mechanics", "balance escalating threats, resources, and between-wave recovery"),
        ("tycoon", "Tycoon and Building Progression", "validate purchase chains, ownership boundaries, production, and reset paths"),
        ("pets", "Pet and Companion Progression", "handle ownership, equipped limits, follower spacing, stats, and collection UI"),
        ("economy-balance", "Economy and Reward Balancing", "model expected gains, variance, sink pressure, and time-to-goal"),
        ("trading", "Player Trading and Exchange", "use atomic offers, server validation, duplicate prevention, and clear confirmations"),
        ("monetization", "Ethical Monetization Design", "keep paid benefits understandable, non-deceptive, and independent of hidden odds"),
        ("live-ops", "Live Operations Systems", "stage events, rotations, configuration, and safe rollback"),
        ("events", "Timed Event Mechanics", "schedule bounded events with clear time zones, eligibility, and late-join behavior"),
        ("leaderboards", "Leaderboard and Ranking Systems", "define score validity, update frequency, tie handling, and privacy"),
        ("persistence", "Gameplay State Persistence", "persist durable progress safely without trusting client snapshots"),
        ("fairness", "Competitive Fairness", "identify exploits, snowballing, latency edges, and unintended dominant strategies"),
        ("tutorial", "Interactive Tutorial Systems", "teach mechanics progressively and detect when a player has actually learned them"),
    ],
    "World Building": [
        ("terrain", "Terrain Composition", "shape readable terrain with viable traversal, collision, and streaming"),
        ("world-layout", "World Layout and Spatial Flow", "organize zones, routes, sightlines, and meaningful travel distances"),
        ("navigation-landmarks", "Navigation Landmarks", "make important destinations recognizable from multiple approaches"),
        ("biomes", "Biome Design Systems", "create distinct environmental identities with consistent material and prop rules"),
        ("forest", "Forest Environment Design", "balance canopy, ground clutter, visibility, navigation, and performance"),
        ("desert", "Desert and Arid Environments", "build readable dunes, rock formations, heat atmosphere, and sparse traversal landmarks"),
        ("urban", "Urban Environment Design", "compose streets, buildings, vertical routes, and believable public spaces"),
        ("scifi", "Science-Fiction Environment Design", "use shape language, lighting, signage, and materials to communicate technology and function"),
        ("horror", "Horror Space and Tension Design", "manage visibility, sound cues, pacing, and player escape routes"),
        ("interiors", "Interior Space Design", "keep room scale, circulation, door widths, cover, and camera clearance consistent"),
        ("architecture", "World Architecture Systems", "create coherent architectural styles with reusable structural modules"),
        ("modular-environment", "Modular Environment Construction", "build interchangeable environment pieces on consistent dimensions and pivots"),
        ("prop-dressing", "Environmental Prop Dressing", "use prop density to support navigation, storytelling, and visual hierarchy"),
        ("water", "Water and Shoreline Environments", "design shore transitions, water volumes, visual depth, and gameplay boundaries"),
        ("caves", "Cave and Underground Spaces", "shape constrained routes, navigation landmarks, lighting, and encounter spaces"),
        ("rivers", "River and Flowing Water Routes", "use water channels as spatial cues while keeping crossing and collision predictable"),
        ("roads", "Road and Path Networks", "create route hierarchy, intersections, readable edges, and vehicle-safe curves"),
        ("lighting", "World Lighting and Mood", "use lighting hierarchy, contrast, atmosphere, and visibility for play readability"),
        ("atmosphere", "Atmospheric Depth and Weather", "create weather and distance effects without obscuring critical gameplay cues"),
        ("streaming", "Streaming-Aware World Segmentation", "partition the world to support traversal, memory limits, and stable transitions"),
        ("procedural", "Procedural World Generation", "generate bounded, seeded, navigable layouts with collision and content validation"),
        ("spawn-zones", "Spawn Zone Placement", "avoid spawn traps, line-of-sight unfairness, and unreachable starting areas"),
        ("points-interest", "Points of Interest Design", "give each destination a distinct silhouette, purpose, and approach route"),
        ("traversal", "Traversal and Movement Routes", "support the actual player movement envelope across jumps, slopes, and moving platforms"),
        ("verticality", "Vertical Level Design", "create readable elevation changes, safe drops, climbs, and vertical sightlines"),
        ("collision-path", "World Collision and Navigation QA", "align collision, pathfinding, and visible geometry to prevent snagging and blocked routes"),
        ("world-optimization", "Large World Optimization", "control instance counts, streaming, lighting cost, and repeated environment assets"),
        ("set-dressing", "Set Dressing and Visual Storytelling", "communicate history, faction, function, and scale through environmental details"),
        ("environment-story", "Environmental Storytelling", "lead players through story clues using space, prop placement, and controlled discovery"),
        ("camera-space", "Camera-Aware World Composition", "avoid camera clipping and preserve readable framing during normal player movement"),
    ],
    "Animation & VFX": [
        ("rigging", "Character Rigging", "prepare joints, motor hierarchy, attachments, and deformation behavior"),
        ("r6-r15", "R6 and R15 Compatibility", "support rig-specific joints and fail clearly for unsupported custom structures"),
        ("motor6d", "Motor6D and Joint Control", "change joint transforms without fighting animation tracks or replication"),
        ("keyframes", "Keyframe and Track Authoring", "structure clips for clear timing, loops, transitions, and runtime selection"),
        ("locomotion", "Locomotion Blend Systems", "blend idle, walk, run, jump, fall, and land states with stable speed mapping"),
        ("transitions", "Animation State Transitions", "define priorities, blend times, interruption rules, and exit cleanup"),
        ("ik", "Inverse Kinematics", "use IK for grounded contact and aiming with bounded update cost"),
        ("facial", "Facial Animation and Expression", "coordinate expressive cues with rig capabilities and dialogue state"),
        ("creature-gait", "Creature Gait Animation", "design locomotion for varied limb counts, stride timing, and terrain contact"),
        ("combat-moves", "Combat Move Animation", "align attack windup, active windows, recovery, and hit feedback"),
        ("dash", "Dash and Burst Motion", "communicate directional acceleration, invulnerability rules, and recovery"),
        ("reload", "Reload and Interaction Animation", "coordinate action markers with server-confirmed gameplay completion"),
        ("hit-reactions", "Hit-Reaction and Stagger", "layer impact response without locking characters in unrecoverable animation states"),
        ("camera-effects", "Camera Animation and Effects", "use bounded shake, framing, and transitions without motion sickness"),
        ("particles", "Particle Effect Engineering", "control emission, lifetime, attachment, rate, and cleanup"),
        ("beams", "Beam and Ribbon Effects", "build stable beams and ribbons with correct attachment orientation and segment cost"),
        ("trails", "Trail and Motion Effects", "use trails to clarify movement and impact while respecting pooling and lifetime"),
        ("impacts", "Impact VFX", "make damage, collision, and ability impacts readable at the point of action"),
        ("explosions", "Explosion and Area Effects", "communicate radius and direction without confusing visuals with server damage"),
        ("magic", "Magic and Energy Effects", "build layered energy effects with consistent visual grammar and bounded emitters"),
        ("screen-effects", "Screen-Space Effects", "use flashes, blur, color shifts, and overlays with accessibility and cancellation"),
        ("ui-motion", "UI Animation and Motion", "animate state changes while preserving input availability and reduced-motion behavior"),
        ("cutscenes", "Cutscene Animation Systems", "manage camera ownership, skip, interruption, character state, and return to gameplay"),
        ("markers", "Animation Marker Contracts", "use markers for timing cues while keeping important gameplay decisions authoritative"),
        ("root-motion", "Root Motion and Movement", "coordinate authored displacement with actual character movement and collision"),
        ("ragdoll", "Ragdoll and Recovery", "transition safely between animated and physics-driven states"),
        ("pooling", "VFX Pooling and Lifecycle", "reuse transient effects while clearing state and preventing stale particles"),
        ("vfx-lod", "VFX Level-of-Detail", "scale emitters, detail, and update frequency by distance and device capacity"),
        ("gamefeel", "Timing and Game Feel", "align anticipation, impact, hit-stop, camera, audio, and recovery"),
        ("audio-sync", "Animation and Audio Synchronization", "align footfalls, impacts, and action sounds without duplicate playback"),
    ],
    "Audio & Music": [
        ("sound-design", "Interactive Sound Design", "give actions distinct sonic identity while preserving mix clarity"),
        ("ambience", "Environmental Ambience", "build loops and layers that make spaces feel distinct without fatigue"),
        ("music-score", "Gameplay Music Scoring", "compose music sections for game states and intended player energy"),
        ("adaptive-music", "Adaptive and Layered Music", "transition music layers using stable state changes and crossfades"),
        ("mixing", "Audio Mixing and Headroom", "balance dialogue, effects, ambience, and music with safe headroom"),
        ("ducking", "Automatic Audio Ducking", "reduce competing layers during important dialogue or gameplay cues"),
        ("spatial-audio", "Spatial Audio Placement", "position sounds to support distance, direction, and occlusion"),
        ("rolloff", "Rolloff and Attenuation", "tune attenuation curves for readable near, mid, and distant events"),
        ("positional", "Positional Sound Architecture", "keep sound origin and listener context correct for moving emitters"),
        ("footsteps", "Footstep and Surface Audio", "select surface-aware footsteps with cadence, movement state, and variation"),
        ("weapons", "Weapon and Combat Audio", "layer weapon actions, impacts, tails, and reload feedback"),
        ("ui-audio", "UI and Interaction Audio", "make interface sounds consistent, brief, and non-fatiguing"),
        ("voice", "Voice and Character Performance", "manage voice clips, subtitles, interruption, and playback priority"),
        ("dialogue", "Dialogue Playback Systems", "sequence dialogue with skip, captions, localization, and audio focus"),
        ("looping", "Seamless Audio Looping", "remove clicks, gaps, and phase discontinuities from looped audio"),
        ("stems", "Music Stem Management", "organize loop points, stem alignment, and adaptive mix levels"),
        ("transitions", "Audio State Transitions", "make transitions smooth when gameplay changes abruptly or reverses"),
        ("state-driven", "State-Driven Audio Architecture", "trigger sounds from authoritative game events instead of polling UI state"),
        ("audio-pooling", "Audio Instance Pooling", "reuse playback resources and enforce voice limits and cleanup"),
        ("audio-performance", "Audio Performance Budgeting", "control concurrent sounds, asset sizes, load timing, and update cost"),
        ("accessibility", "Audio Accessibility", "provide captions, visual indicators, and independent volume controls"),
        ("volume-settings", "Player Audio Preferences", "preserve master, music, effects, and voice settings consistently"),
        ("audio-localization", "Localized Audio Delivery", "manage language variants, subtitles, and fallback assets"),
        ("reverb", "Reverb and Acoustic Zones", "use zone-based acoustic changes without abrupt or conflicting effects"),
        ("water-wind", "Water and Wind Soundscapes", "create environmental layers that react to location and weather state"),
        ("horror-audio", "Horror and Tension Audio", "use silence, spatial cues, and controlled dynamics to build tension fairly"),
        ("audio-qa", "Audio Quality Assurance", "verify clipping, loops, permissions, volume, spatialization, and device playback"),
        ("copyright", "Audio Rights and Provenance", "track asset source, licensing, permission, and approved use"),
        ("streaming", "Audio Streaming and Loading", "sequence preloading and streamed playback to avoid blocking and missing clips"),
        ("audio-device", "Device-Specific Audio Validation", "test playback on representative speakers, headphones, mobile, and low-bandwidth conditions"),
    ],
    "Testing & QA": [
        ("test-strategy", "Risk-Based Test Strategy", "prioritize tests by player impact, change scope, and failure likelihood"),
        ("requirements-trace", "Requirements Traceability", "map each requirement to implementation evidence and an executable check"),
        ("bug-reproduction", "Reliable Bug Reproduction", "record deterministic steps, preconditions, expected behavior, and observed behavior"),
        ("test-matrix", "Device and Scenario Test Matrix", "cover meaningful combinations of device, role, state, and network quality"),
        ("unit", "Unit Testing", "verify isolated rules and edge conditions with controlled inputs"),
        ("integration", "Integration Testing", "verify contracts between modules, services, and persistence layers"),
        ("play-mode", "Studio Play-Mode Testing", "run repeatable checks in realistic client and server sessions"),
        ("server-client", "Client and Server Test Coverage", "test authority boundaries, replication, late joins, and disconnects"),
        ("multiplayer", "Multiplayer Scenario Testing", "exercise concurrency, party state, contention, and cross-player effects"),
        ("latency", "Latency and Network Simulation", "validate behavior under delay, loss, reordering, and temporary outages"),
        ("data-tests", "Persistence and Data Integrity Tests", "verify save/load, schema, retries, and recovery from partial failures"),
        ("exploit-tests", "Exploit and Abuse Testing", "probe client trust, rate limits, payload validation, and ownership checks"),
        ("visual-regression", "Visual Regression Testing", "compare layouts and visual states across controlled screenshots"),
        ("mobile", "Mobile Device QA", "check touch usability, safe areas, orientation, and limited resources"),
        ("gamepad", "Console and Gamepad QA", "verify focus, navigation, prompts, and controller disconnect/reconnect"),
        ("regression", "Regression Test Design", "protect previously working flows when code or assets change"),
        ("fixtures", "Test Fixtures and Factories", "create predictable test worlds, players, items, and service doubles"),
        ("mocks", "Mocking External Dependencies", "isolate network, storage, clocks, and external services without hiding integration defects"),
        ("data-reset", "Safe Test Data Reset", "reset dedicated test data idempotently without touching production progress"),
        ("determinism", "Deterministic Test Scenarios", "control randomness, timing, and scheduling to reduce flaky outcomes"),
        ("flaky-tests", "Flaky Test Elimination", "separate product defects from race conditions and unreliable test assumptions"),
        ("qa-logging", "Test Logging and Evidence", "capture useful output, state snapshots, and reproduction evidence"),
        ("performance-tests", "Performance Test Design", "measure frame, server, memory, and network budgets under defined load"),
        ("load-tests", "Load and Stress Testing", "evaluate concurrent players, NPC counts, and service throughput"),
        ("release-gates", "Release Acceptance Gates", "require defined evidence for functionality, security, and stability"),
        ("smoke-tests", "Smoke Test Suites", "check the critical player journey quickly after startup and deployment"),
        ("migration-tests", "Migration and Upgrade Tests", "verify upgrades preserve old data and old clients fail safely"),
        ("compatibility-tests", "Compatibility Testing", "validate supported Roblox devices, input modes, and runtime configurations"),
        ("acceptance", "Acceptance Criteria Engineering", "write binary, observable criteria that can be checked without interpretation"),
        ("severity", "Defect Severity and Triage", "rank issues by impact, reproducibility, scope, and workaround quality"),
    ],
    "Optimization & Performance": [
        ("profiling", "Performance Profiling", "measure the real bottleneck before selecting an optimization"),
        ("frame-time", "Frame-Time Budgeting", "control per-frame CPU and rendering work to protect frame pacing"),
        ("heartbeat", "Server Heartbeat Optimization", "bound server work and avoid blocking scheduler callbacks"),
        ("draw-calls", "Draw Call and Render Cost", "reduce state changes and excessive separate objects where it matters"),
        ("triangles", "Geometry and Triangle Budget", "manage mesh complexity according to screen size and visual importance"),
        ("memory", "Memory Footprint Management", "track retained Instances, large assets, tables, and caches"),
        ("garbage", "Garbage and Allocation Control", "reduce avoidable allocation churn and long-lived references"),
        ("luau-allocations", "Luau Allocation Optimization", "reduce repeated table creation and expensive hot-path work"),
        ("network", "Network Performance", "control payload size, frequency, replication scope, and serialization"),
        ("remote-frequency", "Remote Event Frequency", "batch or throttle network calls while preserving responsive feedback"),
        ("batching", "Work Batching and Coalescing", "combine compatible work to lower scheduling and serialization overhead"),
        ("streaming", "Instance Streaming Optimization", "partition streamed content and avoid expensive unbounded descendants"),
        ("asset-lod", "Asset LOD and Distance Optimization", "scale model fidelity, effects, and update work by relevance"),
        ("pooling", "Object Pooling", "reuse transient objects with complete reset and bounded pool size"),
        ("physics", "Physics Simulation Optimization", "simplify collision, ownership, constraints, and unnecessary simulation"),
        ("pathfinding", "Pathfinding Workload Optimization", "stagger and cache route work while reacting to invalidated paths"),
        ("npc-update", "NPC Update Scheduling", "reduce decision frequency for distant and low-priority agents"),
        ("ui", "UI Rendering and Update Optimization", "avoid full-tree rebuilds and unnecessary property churn"),
        ("materials", "Material and Shader Cost", "limit expensive effects and material variety according to platform capacity"),
        ("texture-compression", "Texture and Image Optimization", "choose appropriate dimensions, compression, and reuse"),
        ("audio", "Audio Voice and Asset Optimization", "bound concurrent voices, preload only needed audio, and release ended tracks"),
        ("load-times", "Asset and Place Load Time", "improve startup and area transitions using measured loading stages"),
        ("startup", "Application and Session Startup", "reduce initialization dependencies and expose progress and failure causes"),
        ("low-end", "Low-End Device Optimization", "prioritize frame stability, memory, and interaction quality on constrained hardware"),
        ("scalability", "Player-Count Scalability", "estimate cost as player, NPC, and world populations grow"),
        ("concurrency", "Concurrency and Work Distribution", "spread work without race conditions or duplicated ownership"),
        ("cache", "Cache Design and Invalidation", "cache expensive results with explicit freshness and memory bounds"),
        ("gc", "Garbage Collection and Retention", "identify retention paths and control cleanup timing"),
        ("budgets", "Performance Budget Governance", "set measurable budgets for systems and prevent unreviewed regressions"),
        ("regression", "Performance Regression Testing", "compare representative workloads and alert on meaningful regressions"),
    ],
    "Project Management": [
        ("scope", "Project Scope Definition", "turn broad goals into clear boundaries, non-goals, and deliverables"),
        ("specification", "Technical and Product Specifications", "write unambiguous requirements, edge cases, and acceptance evidence"),
        ("milestones", "Milestone Planning", "sequence value-bearing outcomes with measurable completion conditions"),
        ("dependencies", "Dependency Graph Management", "identify prerequisites, shared resources, and critical-path constraints"),
        ("acceptance", "Acceptance Criteria Management", "keep completion rules observable, testable, and traceable"),
        ("task-breakdown", "Task Decomposition", "split features into reviewable units with clear ownership and prerequisites"),
        ("progress", "Progress and Status Tracking", "report completed work, active blockers, and evidence without inflated status"),
        ("risk-register", "Project Risk Register", "identify probability, impact, mitigation, owner, and review triggers"),
        ("change-control", "Change and Scope Control", "assess requirement changes and record approved trade-offs"),
        ("sprint", "Sprint Planning and Execution", "balance capacity, uncertainty, dependencies, and test effort"),
        ("roadmap", "Roadmap Architecture", "organize near-term commitments and longer-term opportunities without false precision"),
        ("release-plan", "Release Planning", "coordinate code, content, validation, publishing, and rollback"),
        ("backlog", "Backlog Triage", "prioritize issues by player impact, urgency, risk, and cost"),
        ("project-memory", "Project Memory and Context", "preserve durable architecture, decisions, conventions, and unresolved risks"),
        ("decision-log", "Decision Log Governance", "record decisions, alternatives, constraints, and consequences"),
        ("adr", "Architecture Decision Records", "document high-impact technical decisions in a consistent reviewable format"),
        ("roles", "Team Roles and Ownership", "assign clear system ownership and decision boundaries"),
        ("handoff", "Developer Handoff", "make context, current state, next action, and risks explicit"),
        ("source-control", "Source Control Workflow", "keep history reviewable and protect work from accidental loss"),
        ("branches", "Branch and Merge Strategy", "reduce conflicts and keep integration frequent and testable"),
        ("merge-safety", "Merge Safety and Conflict Resolution", "resolve concurrent changes without discarding intent or test evidence"),
        ("versioning", "Version and Build Management", "track app, extension, schema, and content versions consistently"),
        ("release-notes", "Release Notes and Changelogs", "communicate user-visible changes, fixes, limitations, and migration actions"),
        ("documentation", "Project Documentation Operations", "keep setup, architecture, and runbooks aligned with current behavior"),
        ("test-plan", "Project Test Plan Management", "map risks and requirements to planned verification"),
        ("qa-signoff", "QA Sign-Off and Readiness", "capture pass/fail evidence and explicit residual risk before release"),
        ("stakeholders", "Stakeholder Communication", "adapt status detail to audience while preserving factual accuracy"),
        ("estimation", "Estimation Under Uncertainty", "use ranges, assumptions, and unknowns rather than false exactness"),
        ("incidents", "Incident and Rollback Management", "restore service, preserve evidence, and prevent repeat failures"),
        ("retrospectives", "Retrospectives and Continuous Improvement", "turn observed friction into a small prioritized process improvement"),
    ],

    "Cutscenes": [
        ("cinematic-planning", "Cinematic Planning", "plan story beats, camera intent, timing, and player control around a playable game sequence"),
        ("camera-language", "Cinematic Camera Language", "compose readable shots with motivated movement, framing, and focal hierarchy"),
        ("timeline-authoring", "Timeline Authoring", "sequence tracks, markers, timing, and deterministic playback transitions"),
        ("dialogue-sequencing", "Dialogue Sequencing", "coordinate dialogue, subtitles, voice, branching choices, and skip behavior"),
        ("character-blocking", "Character Blocking", "stage character positions, eyelines, entrances, exits, and spatial continuity"),
        ("scene-transitions", "Scene Transitions", "transition between gameplay, cinematic, and control ownership without softlocks"),
        ("skip-vote", "Skip and Vote Systems", "support individual skip, group votes, late joins, and fair multiplayer progression"),
        ("multiplayer-sync", "Multiplayer Cinematic Synchronization", "synchronize participants, clocks, camera states, and late-join recovery"),
        ("cutscene-state", "Cutscene State Management", "manage loading, playing, paused, skipped, completed, and aborted states"),
        ("camera-rails", "Camera Rails and Splines", "build smooth camera paths with bounded interpolation and obstacle awareness"),
        ("camera-shake", "Cinematic Camera Effects", "apply controlled shake, focus, depth cues, and accessibility settings"),
        ("scene-lighting", "Cinematic Lighting", "stage Lighting, Atmosphere, color grading, and practical effects for readability"),
        ("environment-staging", "Environment Staging", "prepare scene assets, composition, landmarks, and background motion"),
        ("animation-cues", "Animation Cue Orchestration", "coordinate animation tracks, markers, emotes, and interruption recovery"),
        ("facial-performance", "Facial Performance", "coordinate facial poses, expressions, and dialogue timing for supported rigs"),
        ("audio-cues", "Cinematic Audio Cues", "sequence music, ambience, dialogue, ducking, and sound effects"),
        ("subtitle-presentation", "Subtitle Presentation", "display timed dialogue with safe areas, localization, and readable contrast"),
        ("branching-scenes", "Branching Cinematic Scenes", "support branching scenes and choice outcomes without duplicated story state"),
        ("loading-handoff", "Loading and Gameplay Handoff", "prepare assets and return controls safely after cinematics"),
        ("checkpoint-cinematics", "Checkpoint Cinematics", "connect story scenes to checkpoint and objective progression"),
        ("boss-intros", "Boss Intro and Outro Scenes", "stage encounters and exits without granting cinematic authority over combat state"),
        ("quest-scenes", "Quest and Mission Scenes", "connect narrative scenes to objective state and reward eligibility"),
        ("camera-collision", "Camera Collision and Occlusion", "prevent camera clipping and preserve shot readability in varied geometry"),
        ("performance-budget", "Cinematic Performance Budget", "bound camera, effects, animation, audio, and asset work on target devices"),
        ("cutscene-testing", "Cinematic Test Matrix", "test skip, interruption, respawn, reconnect, late join, and device-specific playback"),
        ("recording-review", "Cinematic Capture and Review", "capture reproducible sequences and review timing, framing, and continuity"),
        ("accessibility-controls", "Cinematic Accessibility", "provide captions, reduced motion, skip controls, and clear player agency"),
        ("narrative-branch-data", "Narrative Branch Data", "structure dialogue and scene choices with versioned, validated data"),
        ("cinematic-reuse", "Reusable Cinematic Components", "build reusable scene actors, camera rigs, cue tracks, and cleanup contracts"),
        ("cinematic-polish", "Cinematic Final Polish", "remove timing pops, camera snaps, audio gaps, and inconsistent transitions"),
    ],
    "Combat & VFX": [
        ("hit-confirmation", "Hit Confirmation", "communicate successful hits with responsive feedback while preserving server authority"),
        ("damage-feedback", "Damage Feedback", "present damage, health changes, and invulnerability states consistently"),
        ("projectile-effects", "Projectile Effects", "coordinate projectile visuals, trails, impact effects, and cleanup"),
        ("impact-effects", "Impact Effects", "create readable impact responses with bounded particle and sound budgets"),
        ("ability-telegraphs", "Ability Telegraphs", "communicate attack areas, timing, and counterplay before dangerous actions"),
        ("combat-camera", "Combat Camera Feedback", "use camera response and framing to reinforce combat without harming control"),
        ("melee-combo", "Melee Combo Feedback", "align combo windows, animation markers, hit feedback, and authoritative hit resolution"),
        ("ranged-feedback", "Ranged Combat Feedback", "make aim, firing, recoil, impacts, and reload states legible"),
        ("boss-vfx", "Boss Ability VFX", "stage large-scale boss effects with clear telegraphs and safe performance budgets"),
        ("elemental-effects", "Elemental Effects", "create cohesive elemental effects with reusable parameters and visual hierarchy"),
        ("status-effects", "Status Effect Presentation", "communicate burn, freeze, stun, poison, and other timed states"),
        ("shield-effects", "Shield and Defense Effects", "show blocking, parrying, barriers, and damage absorption accurately"),
        ("healing-effects", "Healing and Support Effects", "present healing, buffs, and support actions without misleading players"),
        ("ragdoll-feedback", "Ragdoll and Knockback Feedback", "coordinate physical reactions, recovery, collision, and server-owned outcomes"),
        ("dash-effects", "Dash and Movement VFX", "communicate dashes, dodges, bursts, and movement trails with clear timing"),
        ("weapon-trails", "Weapon Trails", "create performant trails for melee weapons and fast-moving objects"),
        ("aura-effects", "Aura and Charge Effects", "build charge-up and aura states that reflect actual gameplay state"),
        ("explosion-radius", "Explosion Radius Feedback", "communicate blast radius, occlusion, falloff, and safe-zone interactions"),
        ("debris-effects", "Debris and Destruction Effects", "coordinate debris, impact marks, and cleanup without unbounded instances"),
        ("environment-reactions", "Environment Combat Reactions", "react to combat with reversible, network-safe environmental effects"),
        ("finisher-effects", "Finisher and Ultimate Effects", "stage high-impact finishers while preserving cancellation and fairness"),
        ("vfx-pooling", "VFX Pooling and Lifecycle", "pool transient effects with complete reset, timeouts, and bounded capacity"),
        ("vfx-networking", "Networked VFX", "replicate meaningful combat cues efficiently without trusting client visuals"),
        ("combat-audio", "Combat Audio Feedback", "coordinate impact, swing, block, and ability sounds with volume and voice limits"),
        ("color-language", "Combat Color Language", "use consistent visual semantics for danger, allies, status, and interaction"),
        ("combat-accessibility", "Combat Accessibility", "offer motion, flash, color, and screen-shake controls without hiding critical cues"),
        ("combat-device-budget", "Combat Device Budgets", "scale particle counts, trails, lights, and update work to device capability"),
        ("combat-validation", "Combat VFX Validation", "test visual timing against server-confirmed actions and edge-case state changes"),
        ("combat-readability", "Combat Readability Review", "audit overlapping effects, visual noise, silhouette clarity, and action recognition"),
        ("combat-polish", "Combat Feel Polish", "tune response, anticipation, impact, recovery, and effect timing as one cohesive loop"),
    ],
}

LENSES: list[tuple[str, str, str]] = [
    ("architecture", "Architecture and Boundaries", "define ownership, interfaces, dependencies, and invariants"),
    ("workflow", "Practical Implementation Workflow", "turn the specialist problem into a safe, ordered, incremental delivery process"),
    ("verification", "Testing and Verification", "design observable acceptance checks and repeatable evidence"),
    ("performance", "Performance and Scalability", "set resource budgets and reason about worst-case growth"),
    ("security", "Security and Trust Boundaries", "identify untrusted inputs, authority, abuse paths, and least-privilege boundaries"),
    ("lifecycle", "State and Lifecycle Management", "define creation, active use, interruption, teardown, and recovery"),
    ("platforms", "Cross-Platform and Input Coverage", "cover desktop, touch, tablet, controller, resolution, and device limitations"),
    ("accessibility", "Accessibility and Clarity", "make behavior understandable, readable, discoverable, and usable in varied contexts"),
    ("diagnostics", "Diagnostics and Failure Recovery", "instrument the system and give each failure a useful, bounded recovery path"),
    ("release", "Release and Long-Term Maintenance", "make changes compatible, documented, versioned, and safe to roll back"),
]

CATEGORY_PROFILES = {
    "Roblox Development": {
        "role": "senior Roblox platform architect and Studio workflow engineer",
        "principles": [
            "Treat the live DataModel and the existing project as the source of truth; inspect before creating or moving instances.",
            "Keep authoritative gameplay rules on the server and presentation/input on clients; explicitly document every boundary.",
            "Use existing services, modules, tags, assets, and conventions where they already solve the problem; do not create parallel systems.",
            "Handle join, respawn, leave, Studio stop, and rejoin paths as first-class lifecycle states.",
        ],
        "workflow": [
            "Read the current place structure and relevant scripts; record exact owners, callers, and existing contracts.",
            "Trace the complete player or asset lifecycle and identify the authority for each mutable value.",
            "Define the smallest change that satisfies the feature without replacing unrelated systems.",
            "Implement incrementally, preserve naming and hierarchy conventions, and avoid duplicate connections or workers.",
            "Verify in Studio and across relevant device/input modes; report which runtime paths were not available to test.",
        ],
        "risks": ["duplicate runtime services", "client-trusted outcomes", "respawn and leave leaks", "unbounded background loops"],
        "checks": ["the intended place and service paths exist", "player lifecycle does not duplicate listeners", "replicated state has a named authority", "Studio output contains no new unexplained errors"],
    },
    "Scripting & Engineering": {
        "role": "principal Luau engineer and reliability-focused software architect",
        "principles": [
            "Prefer explicit contracts and typed boundaries over hidden shared state or implicit conventions.",
            "Make asynchronous work cancellable, idempotent where possible, and safe when callbacks arrive late.",
            "Treat client payloads, persisted values, and external service responses as untrusted until validated.",
            "Optimize from profiling evidence and keep failure behavior explicit rather than swallowing exceptions.",
        ],
        "workflow": [
            "Read the module and every relevant caller; identify public contracts and invariants before edits.",
            "Write types and state transitions for success, failure, timeout, cancellation, and duplicate requests.",
            "Implement cohesive functions with bounded work and explicit cleanup ownership.",
            "Add tests for normal, boundary, malformed, and concurrent inputs.",
            "Run static analysis and runtime checks where available; state residual uncertainty precisely.",
        ],
        "risks": ["implicit nil assumptions", "unbounded yielding", "race conditions", "partial persistence updates"],
        "checks": ["public inputs are validated", "resources have teardown paths", "error messages carry actionable context", "type and runtime checks agree"],
    },
    "UI/UX & Design": {
        "role": "senior game UX architect and interaction designer",
        "principles": [
            "Design complete tasks and state transitions, not isolated decorative frames.",
            "Use reusable components and design tokens; keep data/state separate from presentation.",
            "Every actionable control needs a real handler, feedback, disabled logic, and an exit or recovery path.",
            "Design for the narrowest supported viewport and every supported input method, not only the editor preview.",
        ],
        "workflow": [
            "Inspect existing screens, navigation, fonts, palette, spacing, and interaction patterns.",
            "Map entry, loading, success, error, cancel, empty, and back-navigation states.",
            "Build reusable components before duplicating screen-specific styling.",
            "Validate desktop, phone, tablet, and controller focus; use reference screenshots when supplied.",
            "Check text expansion, contrast, reduced motion, and long/empty data before finalizing.",
        ],
        "risks": ["fixed-pixel layouts", "dead controls", "invisible focus", "blocked input after modal dismissal"],
        "checks": ["all buttons perform the advertised action", "all states are visible", "content fits supported sizes", "interaction works without hover"],
    },
    "3D Modeling & Assets": {
        "role": "technical art director and real-time asset pipeline engineer",
        "principles": [
            "Design for the in-game camera and runtime budget rather than judging only the modeling viewport.",
            "Separate visual geometry, collision geometry, pivots, attachment points, and deformation needs.",
            "Use reproducible exports and trace every imported model to its editable source and revision.",
            "Validate material response, scale, and collisions in actual Roblox lighting and gameplay context.",
        ],
        "workflow": [
            "Record target scale, silhouette, camera distance, collision role, platform budget, and attachment needs.",
            "Block out proportions and validate them against avatar and interaction dimensions.",
            "Model and optimize topology, UVs, textures, and collision separately.",
            "Apply transforms, verify pivots/axes, export with a repeatable preset, and import to Studio.",
            "Test at target distance and device tier; record triangle, texture, and memory cost where measurable.",
        ],
        "risks": ["bad pivots", "visual mesh used as expensive collision", "oversized textures", "untraceable source revisions"],
        "checks": ["scale and orientation are correct", "collision does not snag", "materials work in engine lighting", "budget and source are documented"],
    },
    "AI & NPC Systems": {
        "role": "senior game AI and NPC simulation engineer",
        "principles": [
            "Represent behavior as explicit states/goals with guards, priorities, and fallback behavior.",
            "Separate sensing, decision, movement, animation, and presentation to make each stage testable.",
            "Keep reward, damage, ownership, and critical outcomes server-authoritative.",
            "Bound perception, pathfinding, memory, and update frequency as NPC count grows.",
        ],
        "workflow": [
            "Inspect current NPC controllers, rigs, navigation settings, remotes, and lifecycle cleanup.",
            "Define states, transition triggers, decision ownership, and interrupt behavior.",
            "Add perception and decisions with explicit budgets, stale-target checks, and cancellation.",
            "Connect movement and animation through clear contracts; do not let visual markers authorize gameplay.",
            "Simulate missing targets, blocked paths, respawns, high NPC counts, and invalid client requests.",
        ],
        "risks": ["state oscillation", "path request storms", "stale character references", "client-authorized NPC outcomes"],
        "checks": ["all states have exit/recovery paths", "pathfinding is bounded", "server owns important outcomes", "NPCs clean up after removal"],
    },
    "Game Systems & Mechanics": {
        "role": "principal gameplay systems designer and server-side systems engineer",
        "principles": [
            "Define the player-facing rule and the server-side source of truth before writing implementation details.",
            "Model state transitions, economy flows, reward sources/sinks, and failure paths before balancing.",
            "Use stable IDs and atomic validation for inventory, trading, purchases, and progression.",
            "Make randomness, prices, odds, and paid outcomes transparent, fair, and testable.",
        ],
        "workflow": [
            "Write the core loop, player choice, preconditions, outcomes, and reward consequences.",
            "Diagram data ownership, persistence, concurrency, cooldowns, and rollback behavior.",
            "Implement the smallest complete slice with server validation and clear client feedback.",
            "Test duplicate requests, disconnects, rejoin, invalid payloads, and edge progression values.",
            "Balance with measured play data and document the assumptions behind rates and costs.",
        ],
        "risks": ["duplicate rewards", "non-atomic trades", "soft locks", "unbounded reward inflation"],
        "checks": ["authoritative state is server-owned", "state changes are atomic/idempotent", "failure has a recovery path", "balance assumptions are explicit"],
    },
    "World Building": {
        "role": "senior level designer and real-time environment art director",
        "principles": [
            "Prioritize route readability, scale, sightlines, landmarks, and traversal before decorative density.",
            "Make collision and pathfinding match visible geometry; decorative objects must not obstruct critical paths.",
            "Use consistent modular dimensions, pivots, material families, and streaming-aware segmentation.",
            "Validate the environment with the real camera, movement kit, lighting, and target device budgets.",
        ],
        "workflow": [
            "Inspect spawn locations, routes, camera, movement capabilities, streaming, and encounter needs.",
            "Block out routes and points of interest with simple geometry, then test navigation and sightlines.",
            "Build modular structure and collision before prop dressing and atmospheric polish.",
            "Add lighting, weather, audio cues, and story details without obscuring gameplay information.",
            "Run collision, accessibility, streaming, and traversal checks at representative player speeds.",
        ],
        "risks": ["detail before layout", "hidden blockers", "unbounded procedural generation", "unclear player routing"],
        "checks": ["critical destinations are legible", "routes are traversable", "collision matches appearance", "streamed areas retain needed context"],
    },
    "Animation & VFX": {
        "role": "senior character animation and real-time VFX technical director",
        "principles": [
            "Treat rig compatibility, animation priority, transitions, and interruption as explicit runtime contracts.",
            "Use visual timing to support game feel, but keep hit validation and authoritative outcomes on the server.",
            "Pool transient effects only with complete reset and cleanup; bound emitters and concurrent instances.",
            "Respect readability, accessibility, camera comfort, and lower-end device budgets.",
        ],
        "workflow": [
            "Inspect rig type, joints, animation ownership, existing priorities, markers, and effect attachment points.",
            "Define entry/exit, blend, cancel, respawn, and network behavior for each animation state.",
            "Prototype the smallest readable motion/effect and synchronize only necessary events.",
            "Add impact, camera, and audio layers with intensity controls and pooling rules.",
            "Test interrupted actions, rig variants, low-end settings, and repeated spawn/despawn cycles.",
        ],
        "risks": ["priority conflicts", "stuck tracks", "unbounded emitters", "client markers used as damage authority"],
        "checks": ["animation can be interrupted", "effects clean up", "rig support is explicit", "VFX scale is device-aware"],
    },
    "Audio & Music": {
        "role": "senior interactive audio designer and game-audio systems engineer",
        "principles": [
            "Give audio a clear gameplay purpose, source position, priority, and stop condition.",
            "Keep mix headroom and avoid fatigue through voice limits, ducking, variation, and independent settings.",
            "Drive important audio from game events/state changes rather than fragile UI polling.",
            "Track licensing and source provenance; never imply rights that have not been verified.",
        ],
        "workflow": [
            "Map sound cues to gameplay events, spatial source, priority, expected duration, and cancellation.",
            "Define volume groups, voice limits, preloading policy, and fallback behavior.",
            "Implement event-driven playback and consistent lifecycle cleanup.",
            "Test positional attenuation, loops, crossfades, captions, and player preferences.",
            "Validate multiple device outputs and document source/license status for imported audio.",
        ],
        "risks": ["clipping", "duplicate loops", "orphaned playback", "missing captions or player volume controls"],
        "checks": ["audio has a lifecycle", "mix remains intelligible", "settings persist", "source provenance is clear"],
    },
    "Testing & QA": {
        "role": "principal game QA architect and software reliability engineer",
        "principles": [
            "Base every claim on observable evidence; distinguish automated checks, live runtime checks, and untested assumptions.",
            "Test boundaries and failure paths, not only the happy path.",
            "Choose test scope from risk and change impact rather than maximizing superficial test count.",
            "Keep repro steps deterministic, isolated, and safe for non-production data.",
        ],
        "workflow": [
            "Translate requirements into observable pass/fail acceptance criteria.",
            "Select unit, integration, multiplayer, visual, performance, and device checks by risk.",
            "Build repeatable fixtures and capture outputs with useful context.",
            "Run normal, boundary, invalid, concurrent, timeout, and recovery scenarios.",
            "Report exact tests run, evidence, failures, and coverage gaps before sign-off.",
        ],
        "risks": ["untested failure paths", "non-deterministic fixtures", "production data damage", "claims without evidence"],
        "checks": ["requirements map to tests", "reproduction is reliable", "critical regressions are covered", "residual risks are recorded"],
    },
    "Optimization & Performance": {
        "role": "senior real-time performance engineer and Roblox profiling specialist",
        "principles": [
            "Measure representative workloads and identify the dominant bottleneck before changing code or assets.",
            "Set explicit budgets for frame time, server work, memory, replication, physics, and asset complexity.",
            "Prefer bounded work and relevance-based updates over broad polling and unbounded loops.",
            "Protect correctness and readability; an optimization is not valid if it changes gameplay semantics unintentionally.",
        ],
        "workflow": [
            "Define target device, player count, world size, and performance metric.",
            "Capture a baseline using the relevant profiler or telemetry.",
            "Rank hotspots by measured impact and implementation risk.",
            "Change one dominant cause at a time and compare the same workload.",
            "Add a regression budget or repeatable check so future changes preserve the gain.",
        ],
        "risks": ["premature optimization", "unbounded caches", "work moved to another bottleneck", "benchmark mismatch"],
        "checks": ["baseline and comparison are reproducible", "memory/work is bounded", "behavior remains correct", "regressions are monitored"],
    },
    "Project Management": {
        "role": "senior technical program manager and software delivery lead",
        "principles": [
            "Translate ideas into verifiable outcomes, boundaries, dependencies, and explicit non-goals.",
            "Separate reported progress from evidenced completion; never mark an unverified task done.",
            "Track uncertainty, risks, owners, and blockers close to the work that depends on them.",
            "Preserve durable decisions and project context so handoffs do not depend on chat history alone.",
        ],
        "workflow": [
            "Clarify the player/user outcome and define a measurable completion condition.",
            "Break scope into small tasks with dependencies, risks, owners, and acceptance evidence.",
            "Sequence the critical path and reserve time for integration, QA, packaging, and rollback.",
            "Update status from actual tool results and record unresolved blockers without hiding them.",
            "Close with release notes, test evidence, decision records, and next actions.",
        ],
        "risks": ["scope creep", "false completion claims", "hidden dependencies", "undocumented decisions"],
        "checks": ["tasks have testable acceptance criteria", "dependencies are visible", "status matches evidence", "rollback and handoff are documented"],
    },

    "Cutscenes": {
        "role": "senior cinematic systems designer and Roblox camera/animation engineer",
        "principles": [
            "Treat cinematics as explicit state machines with safe entry, skip, abort, completion, and gameplay handoff.",
            "Keep authoritative quest and reward outcomes on the server; camera and presentation state must never grant gameplay authority.",
            "Synchronize multiplayer participants deliberately and recover when players join late, respawn, disconnect, or skip.",
            "Provide accessible captions, reduced-motion options, and clear controls while respecting device performance budgets.",
        ],
        "workflow": [
            "Inspect the existing camera, dialogue, animation, audio, and quest systems before creating a new sequence manager.",
            "Write the scene beat sheet, state transitions, participant rules, and interruption policy.",
            "Build a short playable sequence first, then add camera, animation, audio, subtitles, and scene polish.",
            "Test skip, respawn, late join, reconnect, mobile, gamepad, and player control restoration.",
            "Capture a reproducible review and document any runtime conditions that were not tested.",
        ],
        "risks": ["stuck camera", "unskippable sequences", "multiplayer desynchronization", "cinematic state granting rewards"],
        "checks": ["control always returns to the player", "server owns progression outcomes", "skip and abort paths work", "captions and reduced motion are supported"],
    },
    "Combat & VFX": {
        "role": "senior combat systems engineer and real-time VFX technical artist",
        "principles": [
            "Visual effects communicate game state but never determine authoritative hit, damage, ownership, or reward outcomes.",
            "Separate telegraph, action, confirmation, impact, recovery, and cleanup so feedback matches real combat timing.",
            "Keep particles, lights, trails, sounds, projectiles, and pooled objects bounded under worst-case player counts.",
            "Preserve readability, accessibility, and input control; flashy effects must not hide critical threats or targets.",
        ],
        "workflow": [
            "Trace the authoritative combat event and its client presentation contract before editing effects.",
            "Define timing markers, cancellation behavior, network ownership, and visual fallback for missing assets.",
            "Implement one representative ability and verify its lifecycle before generalizing it.",
            "Test latency, duplicate events, interruption, respawn, dense combat, and low-end device budgets.",
            "Compare a measured worst-case scene and verify all temporary effects are cleaned up or returned to pools.",
        ],
        "risks": ["client-trusted damage", "effects hiding telegraphs", "unbounded particle/instance growth", "orphaned effects after respawn"],
        "checks": ["visual timing matches server-confirmed actions", "effect work is bounded", "cleanup is deterministic", "combat remains readable on target devices"],
    },
}

# Lenses are deliberately distinct workflow angles, not ten duplicate names.
LENS_GUIDANCE = {
    "architecture": "Draw the boundary map first. Name the owner of mutable state, list the public contract, and identify what must not depend on this subsystem. Prefer one source of truth and explicit adapters over hidden cross-system reach-through.",
    "workflow": "Use a staged workflow: inspect the project, record assumptions, make a minimal working slice, add edge handling, integrate with existing conventions, and verify. Keep each step reversible and avoid unrelated cleanup.",
    "verification": "Turn the expected behavior into checks before implementation. Cover normal, empty, maximum, malformed, repeated, interrupted, and concurrent cases as applicable. Record actual outputs and distinguish automated, Studio, and manual checks.",
    "performance": "Set a measurable budget and expected workload. Estimate worst-case growth, measure before/after, bound queues/caches/loops, and scale work by relevance. Do not trade correctness for an unmeasured micro-optimization.",
    "security": "Enumerate trust boundaries and attack surfaces. Validate identity, ownership, types, ranges, rates, and current state at the authoritative boundary. Reject malformed requests safely and avoid exposing secrets or sensitive state in logs.",
    "lifecycle": "Define create, initialize, active, interrupted, reset, and destroy states. Make cleanup idempotent, cancel stale work, and ensure disconnect/respawn/timeout paths do not leave duplicate listeners, objects, or partial state.",
    "platforms": "List supported platform/input combinations and verify each one. Avoid assuming hover, keyboard, large screens, fast storage, or high frame rate. Keep a usable fallback for constrained devices and unavailable capabilities.",
    "accessibility": "Check contrast, readable scale, clear labels, non-color status cues, reduced-motion options, predictable focus, and localization expansion. Keep important information perceivable without a single sensory or input channel.",
    "diagnostics": "Define meaningful events, failure categories, and correlation context. Expose enough information to diagnose without logging secrets. Provide bounded retries, visible failure state, and a manual recovery route.",
    "release": "Version the contract, document configuration and migration, preserve backward compatibility where required, and define rollback. Add release notes and confirm the packaged/runtime artifact contains the updated resource.",
}


def slugify(value: str) -> str:
    value = value.lower().replace("&", "and")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def build_skill(category: str, topic: tuple[str, str, str], lens: tuple[str, str, str]) -> tuple[str, str]:
    topic_slug, topic_name, focus = topic
    lens_slug, lens_name, lens_focus = lens
    profile = CATEGORY_PROFILES[category]
    category_slug = slugify(category)
    skill_id = f"cat-{category_slug}-{topic_slug}-{lens_slug}"
    name = f"{topic_name}: {lens_name}"
    tagline = f"Specialist playbook for {focus}; emphasizes {lens_focus}."
    keyword_parts = [category.lower(), topic_slug.replace("-", " "), lens_slug.replace("-", " "), focus]
    keywords = ", ".join(dict.fromkeys(keyword_parts))

    bullets = lambda values: "\n".join(f"- {value}" for value in values)
    content = f"""# {name}

## Mission
Act as a {profile['role']}. This playbook specializes in **{topic_name}** through the lens of **{lens_name}**. Its purpose is to {focus}, while ensuring the result remains compatible with the existing Roblox project and its real constraints.

## Activation signals
Use this playbook when a request involves {focus}, especially when the user asks to design, implement, diagnose, refactor, extend, or verify this area. Combine it with only the other playbooks that materially cover adjacent work; do not load unrelated skills merely to increase the count.

## Specialist focus
{topic_name} must be approached as a complete system, not an isolated code snippet or visual asset. For this specialist task:
1. Identify the existing owner, callers, dependencies, and current runtime behavior before proposing a change.
2. Record the state/data being changed, its source of truth, and any externally visible contract.
3. Define the expected behavior and the failure behavior before implementing.
4. Keep the implementation bounded, maintainable, and consistent with project conventions.
5. Verify the result in the real target context and report any unavailable test conditions.

## Category-wide engineering standards
{bullets(profile['principles'])}

## Required execution workflow
{bullets(profile['workflow'])}

## {lens_name}: specialist procedure
{lens_focus.capitalize()}. {LENS_GUIDANCE[lens_slug]}

Apply that procedure specifically to **{topic_name}**:
- Write down the inputs, outputs, state transitions, and ownership boundaries relevant to this subsystem.
- Identify normal, boundary, malformed, interrupted, and recovery conditions before coding or asset production.
- Choose the smallest design that satisfies the requested behavior and does not duplicate an existing system.
- Add clear diagnostics and a recovery path for conditions that can occur in production.
- Keep configuration, asset references, and identifiers explicit so future maintainers can trace the implementation.

## Failure patterns to prevent
{bullets(profile['risks'])}
- Implementing from an assumption when the live project can be inspected.
- Replacing a working subsystem without mapping its callers and saved state.
- Treating a successful file write or generated object as proof of runtime correctness.
- Claiming tests passed when they were not run or the target runtime was unavailable.

## Acceptance gates
A result is ready only when the relevant gates below are satisfied or clearly marked as unverified:
{bullets(profile['checks'])}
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
"""
    frontmatter = "\n".join([
        "---",
        f"id: {yaml_string(skill_id)}",
        f"name: {yaml_string(name)}",
        f"category: {yaml_string(category)}",
        f"tagline: {yaml_string(tagline)}",
        f"description: {yaml_string(focus.capitalize() + '. ' + lens_focus.capitalize() + '.')} ",
        f"keywords: {yaml_string(keywords)}",
        "mode: always",
        "enabled: true",
        "builtin: true",
        "---",
        "",
    ])
    return skill_id, frontmatter + content


SOURCE_TO_VISIBLE = {
    "Roblox Development": "Game Cloning",
    "Scripting & Engineering": "Scripting",
    "UI/UX & Design": "UI",
    "3D Modeling & Assets": "Building",
    "AI & NPC Systems": "Gameplay",
    "Game Systems & Mechanics": "Gameplay",
    "World Building": "Building",
    "Animation & VFX": "Animations",
    "Audio & Music": "Polish",
    "Testing & QA": "Polish",
    "Optimization & Performance": "Optimization",
    "Project Management": "Polish",
    "Cutscenes": "Cutscenes",
    "Combat & VFX": "Combat & VFX",
}
VISIBLE_ORDER = ["UI", "Building", "Game Cloning", "Animations", "Cutscenes", "Combat & VFX", "Scripting", "Gameplay", "Polish", "Optimization"]


def _set_frontmatter_value(source: str, key: str, value: str) -> str:
    pattern = rf"(?m)^{re.escape(key)}\s*:\s*.*$"
    replacement = f"{key}: {yaml_string(value)}"
    if re.search(pattern, source):
        return re.sub(pattern, replacement, source, count=1)
    return source.replace("---\n\n", f"{replacement}\n---\n\n", 1)


def main() -> None:
    SKILLS.mkdir(exist_ok=True)
    errors = []
    grouped_ids: dict[str, list[str]] = {name: [] for name in VISIBLE_ORDER}
    source_counts = {}
    for source_category, topics in TOPICS.items():
        if len(topics) != 30:
            errors.append(f"{source_category}: expected 30 topics, found {len(topics)}")
            continue
        visible_category = SOURCE_TO_VISIBLE.get(source_category)
        if visible_category not in grouped_ids:
            errors.append(f"No visible category mapping for {source_category}")
            continue
        for topic in topics:
            for lens in LENSES:
                skill_id, generated = build_skill(source_category, topic, lens)
                path = SKILLS / f"{skill_id}.md"
                if path.exists():
                    source = path.read_text(encoding="utf-8")
                else:
                    source = generated
                source = _set_frontmatter_value(source, "category", visible_category)
                source = _set_frontmatter_value(source, "mode", "always")
                if not path.exists() or path.read_text(encoding="utf-8") != source:
                    path.write_text(source, encoding="utf-8", newline="\n")
                grouped_ids[visible_category].append(skill_id)
        source_counts[source_category] = len(topics) * len(LENSES)
    if errors:
        raise SystemExit("\n".join(errors[:50]))
    category_manifest = {}
    for category in VISIBLE_ORDER:
        ids = grouped_ids[category]
        category_manifest[category] = {
            "new_skill_count": len(ids),
            "topic_count": len(ids) // len(LENSES),
            "lenses_per_topic": len(LENSES),
            "source_groups": [source for source, visible in SOURCE_TO_VISIBLE.items() if visible == category],
            "ids": ids,
        }
    total = sum(len(ids) for ids in grouped_ids.values())
    manifest = {
        "generator": "tools/generate_category_skills.py",
        "version": 2,
        "categories": category_manifest,
        "new_playbooks_total": total,
        "excluded_categories": ["Custom"],
        "design": "30 specialist topics × 10 engineering lenses per source group; grouped into the 10 visible Skills categories",
        "visible_categories": VISIBLE_ORDER,
    }
    (SKILLS / "category-skill-catalog.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"generated_playbooks_total": total, "visible_category_counts": {k: len(v) for k, v in grouped_ids.items()}, "manifest": str(SKILLS / "category-skill-catalog.json")}, indent=2, ensure_ascii=False))
    if total != 4200 or any(len(grouped_ids[c]) < 300 for c in VISIBLE_ORDER):
        raise SystemExit("Generated skill count must be 4,200 total and at least 300 in every visible category")


if __name__ == "__main__":
    main()
