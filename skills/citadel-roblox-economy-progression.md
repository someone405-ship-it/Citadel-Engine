---
id: citadel-roblox-economy-progression
name: "Roblox Economy, Progression and Balancing"
category: "Economy Design"
tagline: "Balance progression loops, rewards and sinks with auditable server-owned state."
enabled: true
mode: always
builtin: true
---
# Roblox Economy, Progression and Balancing

## Economy model
Map every currency and item to its sources (faucets), sinks, caps, conversion rates and ownership rules. Identify the primary loop, secondary loops, time-to-first-reward, session goals and long-term milestones. Keep progression useful without relying on opaque odds or manipulative pressure.

## Data contracts
Represent balances as bounded integers where possible. Validate all purchases and grants on the server. Use unique transaction IDs, idempotent handlers, `UpdateAsync` for contested updates and versioned schemas. Do not perform datastore writes inside render or per-frame loops. Separate cosmetic ownership from gameplay permissions.

## Balancing workflow
Build a spreadsheet or reproducible script for reward curves, upgrade costs, earning rates and expected completion times. Test new-player, average and high-engagement paths. Simulate inflation, hoarding, alt-account farming, repeat grants and partial purchase failures. Expose tuning values as documented configuration, not scattered literals.

## Verification
Test concurrent purchases, duplicate receipts, disconnects, rollback, migration from old schema, caps, negative values and manipulated client UI. Present formulas, assumptions, test cases and telemetry needed for future tuning.
