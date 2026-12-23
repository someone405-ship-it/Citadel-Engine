---
id: "roblox-pro-configuration-flags"
name: "Configuration and feature flags — professional Roblox workflow"
category: "Scripting"
tagline: "Deliver production-ready configuration and feature flags in Roblox from an underspecified or detailed request, using engine-native architect"
description: "Deliver production-ready configuration and feature flags in Roblox from an underspecified or detailed request, using engine-native architecture, measurable acceptance criteria, implementation evidence, and safe iteration."
keywords: "roblox, studio, multiplayer-networking, implementation"
enabled: true
mode: always
builtin: false
---
# Configuration and feature flags — professional Roblox workflow

Deliver production-ready configuration and feature flags in Roblox from an underspecified or detailed request, using engine-native architecture, measurable acceptance criteria, implementation evidence, and safe iteration.

## Execution steps
- Rewrite the request as a concrete configuration and feature flags outcome with observable acceptance criteria, target platforms, scope limits, and explicit non-goals.
- Inspect the real project before editing: map services, ModuleScripts, CollectionService tags, attributes, and replicated/server-only containers; identify ownership, dependencies, conventions, and the smallest safe change surface.
- Design the solution around server-authoritative RemoteEvents/RemoteFunctions with validation and rate limits; document lifecycle, data flow, failure modes, compatibility, and rollback before consequential changes.
- Implement with Luau and engine-native primitives. Reuse project patterns, keep modules cohesive, validate external input, and avoid unrelated rewrites.
- Integrate Roblox instances, packages, meshes, animations, UI, streaming and content permissions; cover loading, empty, invalid, interrupted, reconnect, duplicate, low-memory, and platform-input states where relevant.
- Verify with Studio Edit/Server/Client playtests, TestService checks, clean output, and MicroProfiler/network evidence. Capture concrete command output, object/resource read-back, screenshots or runtime behavior—not “looks good” claims.
- Profile the changed path against explicit CPU, memory, GPU, network, asset-size, and responsiveness budgets appropriate to the target hardware.
- Run ms_quality_checklist for the domain and ms_critic_review. Fix regressions, preserve a rollback path, and report only evidenced completion.

## Specialist operating contract
Improve the active provider model’s decisions and use of verified native engine tools; never impersonate an engine command.

## Required contribution
- inspect current project state and conventions
- state this skill’s concrete contribution to the shared deliverable
- implement through genuine live native tools
- integrate with connected disciplines instead of producing an isolated result
- cover complete states, edge cases and lifecycle
- verify final project state with focused evidence and fix defects

## Quality dimensions
craft, correctness, cohesion, usability, performance, accessibility, reliability, evidence

## Completion policy
Inspect, execute the real change through live native tools, validate, optimize, read back state, and report evidence.

## Performance policy
Set a target-tier budget, measure before/after, fix the dominant bottleneck, and preserve requested behavior.

## Failure and recovery policy
Adapt from exact errors, never repeat an unchanged failed call, and disclose blockers instead of claiming success.

## Weak-prompt handling
Convert short requests into a coherent, project-aware professional contribution using reversible defaults; never replace or contradict explicit requirements.

## Lifecycle
understand → target → implement → integrate → stress-test → profile → critic-fix → prove

## Anti-shallow rules
- real deliverable over advice
- complete loop over disconnected parts
- project-specific decisions over generic boilerplate
- measured evidence over confidence claims

## Release gate
- real artifact complete
- adjacent systems integrated
- edge/failure/recovery states covered
- weakest-target budgets measured
- native tests and logs clean
- final project state read back
- remaining limitations disclosed

## Related specialist skills
roblox-pro-party-lobby, roblox-pro-network-budget, roblox-advanced-party-system, roblox-pro-matchmaking

## Tool contract
Discover exact live MCP tools and JSON schemas at runtime. Validate required fields, use the declared server, read back state after mutations, and report evidence. If the target Studio is unavailable, stop and disclose the blocker rather than fabricating completion.
