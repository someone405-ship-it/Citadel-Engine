---
id: "roblox-studio-live-debugging"
name: "Roblox Studio Live Debugging"
category: "Polish"
tagline: "Debug real server/client behavior using runtime context, logs and playtests."
description: "A structured workflow for live Luau debugging, server/client runtime inspection, playtest lifecycle, logs, breakpoints, screenshots and profiling."
keywords: "Roblox Studio runtime debug server client eval logs breakpoint playtest multiplayer screenshot memory profiler microprofiler"
enabled: true
mode: always
builtin: false
---
# Roblox Studio Live Debugging

## Choose the right context
- Edit context: inspect or change the saved DataModel and scripts.
- Server context: inspect authoritative game state, server scripts, DataStores (use test-safe environments), remotes and player lifecycle.
- Client context: inspect local UI, input, camera, character presentation, local scripts and replication results.
- Multiplayer context: test ownership, replication, races, matchmaking and client-specific behavior.

## Debugging sequence
1. Reproduce the issue with the smallest deterministic test.
2. Capture Studio state and the current output before making changes.
3. Determine whether the failure is compile-time, startup, server, client, replication, asset, persistence, network or performance related.
4. Read the relevant source and callers. Check lifecycle and initialization order.
5. Add temporary, scoped instrumentation or breakpoints only when needed.
6. Use runtime evaluation in the correct peer/context; do not mutate production data during diagnosis.
7. Collect logs for the edit session, server and affected client independently.
8. Capture a screenshot for visible/UI problems. Use video only when motion/timing cannot be represented by a still.
9. For intermittent multiplayer problems, use controlled multiplayer playtests and inspect each peer.
10. Remove temporary instrumentation and stop test sessions/windows after validation.

## Tool capability awareness
Use only tools actually advertised by the connected MCP server. Examples supported by some advanced servers include per-peer runtime evaluation, non-pausing breakpoints, `get_runtime_logs`, solo/multiplayer playtests, screenshot series, memory breakdown, scene analysis, script profiler and MicroProfiler capture. These are not assumed to exist on every Studio MCP implementation.

## Common Roblox failure classes
- Server/client boundary errors: verify which side owns the instance and whether the client is allowed to see it.
- Remote abuse: validate type, range, rate, permissions, ownership and state server-side.
- Lifecycle races: check PlayerAdded/CharacterAdded timing, WaitForChild timeouts, teardown and cancellation.
- Persistence: use isolated test keys/environments and robust retries; never casually reset live player data.
- UI/input: test actual device/input modes and check LocalScript placement.
- Performance: measure first, identify hot paths, then optimize and measure again.

## Report format
Provide: symptom, reproduction, evidence, root cause, minimal change, tests run, and unverified assumptions. Distinguish "not reproduced" from "fixed."
