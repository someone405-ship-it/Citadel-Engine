---
id: "roblox-luau-engineering"
name: "Roblox Luau Architecture and Code Quality"
category: "Scripting"
tagline: "Design maintainable typed Luau systems with clear module boundaries, lifecycle ownership, and verified edits."
description: "Use for non-trivial Roblox Luau implementation, refactors, module design, type safety, service boundaries, code review, and reliable Studio scripting."
keywords: "Roblox, Luau, typed Luau, architecture, modules, services, dependency injection, lifecycle, refactor, code review, script_read, multi_edit"
enabled: true
mode: always
builtin: false
---
# Roblox Luau architecture and code quality

## Required workflow

1. Discover the connected Studio commands and relevant skills first. Inspect the live DataModel and read each target script before editing; do not infer hierarchy from names alone.
2. Define ownership before writing code: server authority, client presentation, shared pure logic, persistent state, and external boundaries. Keep `ServerScriptService`, `ReplicatedStorage`, and `StarterPlayer` responsibilities distinct.
3. Prefer small ModuleScripts with one responsibility, explicit inputs/outputs, and predictable initialization. Avoid circular `require` chains and hidden global state. Inject dependencies where that makes tests and lifecycle easier.
4. Use Luau types for public module contracts, configuration records, message payloads, and state transitions. Validate untrusted runtime values even when static types exist.
5. Use `WaitForChild(name, 5)` for expected replicated instances, handle the timeout, and provide actionable errors. Do not silently wait forever or index a possibly missing child.

## Implementation standards

- Use `--!strict` where practical; fix type errors rather than suppressing them with broad `any` casts.
- Keep functions bounded and deterministic where possible. Separate calculations from side effects so rules can be tested without running a full place.
- Give connections, tasks, instances, and temporary resources an owner and cleanup path. Disconnect events and cancel obsolete work on teardown.
- Avoid deprecated APIs and unbounded loops. Use task scheduling deliberately; never create a new Heartbeat connection per entity for work that can be batched.
- Preserve existing APIs and unrelated code during refactors. Make the smallest coherent change and document deliberate behavior changes.

## Verification and delivery

After edits, read back every changed script. Run Luau syntax/type or static checks available through the connected environment, then exercise the affected path in Studio test mode. Report exactly which checks ran, which did not, and any remaining assumptions. Do not claim code is tested just because it was written or saved.
