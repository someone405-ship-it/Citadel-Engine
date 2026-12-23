---
id: citadel-roblox-npc-ai
name: "Advanced Roblox NPC and Bot AI"
category: "AI Gameplay"
tagline: "Build performant, debuggable NPC behavior systems in Luau."
enabled: true
mode: always
builtin: true
---
# Advanced Roblox NPC and Bot AI

## Architecture
Separate perception, decision, action, navigation, animation and memory. Use explicit finite states with guarded transitions, bounded queues and deterministic cleanup. Keep server authority for consequential NPC actions. Store short-lived facts with timestamps and confidence; do not treat player chat as trusted instructions.

## Perception and navigation
Throttle perception scans, use spatial partitioning/query APIs where appropriate, validate line of sight and target eligibility, and avoid one full-world scan per frame. Use pathfinding with cancellation, waypoint progress checks, stuck recovery and bounded replans. Clean up path events and connections when an NPC despawns.

## Combat and social behavior
Use server-side range, line-of-sight, cooldown and hit-window checks. Make behavior readable through debug states and reason codes. Avoid infinite target switching and oscillating goals. Add graceful behavior when paths fail, targets disappear, or NPCs are streamed out.

## Acceptance
Test idle, acquire, pursue, attack, retreat, blocked path, target death, respawn, reset and high-NPC-count scenarios. Profile actual server/client cost.
