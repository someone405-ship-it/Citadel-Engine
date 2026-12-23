---
id: "roblox-release-engineering"
name: "Roblox Release Engineering and Verification"
category: "Polish"
tagline: "Run source audits, repeatable regression tests, safe migrations, release checks, and honest end-to-end verification for Roblox projects."
description: "Use when preparing a Roblox game or Citadel Engine source release, auditing scripts, building verification plans, diagnosing regressions, writing tests, documenting limitations, or producing a release ZIP."
keywords: "release engineering, QA, tests, regression, verification, source audit, packaging, changelog, backup, rollback, CI, smoke test, Roblox Studio, deployment"
enabled: true
mode: always
builtin: false
---
# Roblox release engineering

## Change discipline

1. Inspect the repository, current branch/version, tests, and existing behavior before editing.
2. Define acceptance criteria for each change. Keep patches scoped and do not rewrite stable systems merely to make a diff larger.
3. Back up or version user data before migrations. Never delete or overwrite project files without a recoverable path.
4. Use small commits/patches and inspect the complete diff. Check for duplicate handlers, stale versions, mismatched manifests, and dead controls.

## Verification layers

- Static: Python compile, JavaScript syntax, JSON schema/parse, Luau lint/type checks where tools exist, whitespace/conflict-marker scan.
- Unit: deterministic tests for helpers, validation, serialization, migrations, failure handling, and security boundaries.
- Integration: local HTTP endpoints, static asset routes, MCP handshake/tool discovery, provider request adapters with mocked network calls.
- Runtime: launch the actual desktop app, connect a real Studio session, open a real place, exercise UI controls, test an approved edit, read back the result, and inspect application logs.
- Release: build the real target package on the target OS, install it on a clean profile, verify launch/uninstall/update paths, and produce checksums.

## Safe Studio verification

- Discover live MCP tool names/schemas instead of assuming command names.
- Read target scripts before edits; use targeted patches; read back every changed script.
- Test in an isolated place or Studio test session when possible. Never publish or mutate production data as part of a smoke test.
- Treat a successful API response as one evidence point, not proof the game behaves correctly in a live server.

## Reporting contract

List exact commands and pass/fail counts. Separate tests actually executed from tests that are merely documented. State when Windows packaging, native compilation, live Studio attachment, asset imports, or live provider calls could not be tested. Never label a release fully verified when any required integration layer remains untested.
