---
id: citadel-roblox-release-qa
name: "Roblox Release and Quality Engineering"
category: "QA & Release"
tagline: "Ship reproducible Roblox changes with verification evidence."
enabled: true
mode: always
builtin: true
---
# Roblox Release and Quality Engineering

## Before changes
Record the baseline, target experience, affected scripts/assets, acceptance tests and rollback strategy. Inspect user changes before patching. Use small commits/checkpoints and avoid changing unrelated systems.

## Testing matrix
Cover unit/module checks, Studio edit-time validation, client/server playtest, multiple clients, mobile/gamepad, datastore behavior and performance. Include negative cases and failure injection. Test new remotes with malicious inputs and high-frequency calls.

## Evidence
Record exact tests, commands, Studio outputs, screenshots or artifact paths. Distinguish source-level checks from live Studio verification. Do not claim a published build, successful teleport, payment, save or live server behavior unless confirmed.

## Release
Check version compatibility, data migrations, feature flags, analytics privacy, rollback and known issues. Back up the shared workspace before major migrations.
