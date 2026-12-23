---
id: citadel-roblox-combat-physics
name: "Roblox Combat, Hit Detection and Physics"
category: "Gameplay Engineering"
tagline: "Build deterministic-feeling combat with server-validated hits and bounded physics."
enabled: true
mode: always
builtin: true
---
# Roblox Combat, Hit Detection and Physics

## Architecture
Separate input intent, server-side ability state, hit evaluation, damage application and audiovisual feedback. Define combat states and transitions explicitly (idle, windup, active, recovery, stunned, invulnerable). Drive authoritative cooldowns and damage on the server; clients may predict animation and responsive effects but cannot award damage or resources.

## Hit validation
Choose a hitbox strategy per mechanic: swept raycasts for fast weapons, bounded overlap queries for areas, and server-side spatial checks for melee. Validate attacker alive/state, target identity, range, line of sight, team rules, cooldown, sequence freshness and per-player request budget. Prevent multi-hit duplication with short-lived attack IDs and per-target hit sets. Do not trust client timestamps or client-selected damage values.

## Physics discipline
Use constraints and impulses with explicit mass, force, velocity and lifetime bounds. Avoid unbounded BodyMovers, per-frame server loops and network ownership assumptions. Keep authoritative knockback policy server-side, with client effects layered separately.

## Verification
Exercise latency, high ping, simultaneous hits, respawn during windup, exploit-spammed remotes, invalid targets, team switching and high-density fights. Measure server heartbeat, query counts and replication cost. Record the exact Studio/runtime tests and evidence.
