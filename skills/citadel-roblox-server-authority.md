---
id: citadel-roblox-server-authority
name: "Roblox Server Authority and Zero Trust"
category: "Security"
tagline: "Design Roblox gameplay and economy systems with server-authoritative validation."
enabled: true
mode: always
builtin: true
---
# Roblox Server Authority and Zero Trust

## Trust boundary
Treat every client argument, local script, remote call, UI state and replicated object as untrusted. Keep currency, inventory, damage, progression, trading, rewards and ownership decisions on the server. Validate type, bounds, ownership, distance, line of sight, cooldown, rate, state transitions and request idempotency.

## Remote contracts
Use explicit schemas and strict allowlists. Cap strings, arrays, nested structures and payload sizes. Apply per-player and per-remote throttles. Reject stale, replayed, duplicated, malformed and impossible requests. Never trust a client-provided price, damage amount, target owner, item rarity, server role or permission bit.

## Persistence
Use `UpdateAsync` for contested updates, schema versions, migrations and idempotent transaction IDs. Handle throttling, timeouts, partial failures, retries and shutdown budgets. Avoid yielding inside transform callbacks. Log redacted reason codes rather than secrets or excessive player data.

## Verification
Test malformed payloads, spam, replay, ownership spoofing, disconnect/rejoin, concurrent purchases and datastore failure. Report tests that were actually run.
