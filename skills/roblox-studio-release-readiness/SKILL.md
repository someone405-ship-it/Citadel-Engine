---
id: "roblox-studio-release-readiness"
name: "Roblox Studio Release Readiness"
category: "Polish"
tagline: "Prepare a Roblox experience for a safe, testable release."
description: "Release gates for Roblox projects covering code integrity, server/client tests, data migrations, permissions, asset compliance, observability and rollback."
keywords: "Roblox release checklist production deploy publish version rollback data migration test security QA"
enabled: true
mode: always
builtin: false
---
# Roblox Studio Release Readiness

## Release gates
- Scope and acceptance criteria are written and agreed.
- Relevant playbooks have been routed and read.
- Changed scripts and instances are listed.
- Static Luau diagnostics show no unexplained new errors.
- Critical server/client and multiplayer flows are tested.
- DataStore migrations are backward-compatible or have a rollback plan.
- RemoteEvents/RemoteFunctions validate all client-controlled values on the server.
- Assets and plugins have documented provenance and security review.
- Performance has been checked on representative devices and player counts.
- Error logging and operational metrics are available for the feature.
- Monetization and Open Cloud changes have explicit authorization and correct scopes.
- A rollback plan and known limitations are documented.

## Publish boundary
Publishing, changing public visibility, releasing a paid item, changing live economy values, or deploying a production data migration requires explicit user approval. A user asking to "finish the feature" does not automatically authorize publishing.

## Release report
Summarize readiness by gate, evidence, failed/blocked items, rollback option and the exact action requiring approval.
