# Roblox Game Systems Kit

When building a game, assemble systems in this order unless the user overrides:

1. **Data** — ProfileService/DataStore wrapper, session lock, migrate schema
2. **Characters** — load, respawn, teams
3. **Economy** — server-authoritative currency; never trust RemoteEvent amounts from client
4. **Inventory / tools** — grant on server; replicate visuals only
5. **Combat / interaction** — hit validation, cooldowns, lag compensation notes
6. **UI** — client display bound to replicated attributes or reliable remotes
7. **Analytics / debug** — optional F9 logs, admin commands gated by UserId

## Deliverables
- Folder tree under ServerScriptService / ReplicatedStorage / StarterPlayer
- ModuleScripts with clear Public API comments
- One README module listing remotes and ownership

## Continuous mode
Implement one system per outer loop when possible; mark `[[DONE]]` only when the requested scope is playable.
