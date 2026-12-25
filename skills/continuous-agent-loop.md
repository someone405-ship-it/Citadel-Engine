# Continuous Agent Loop

Pattern used by Citadel Continuous mode (inspired by persistent/agent outer-loop designs).

## Cycle
1. **Goal** — restate the user goal in one line
2. **Plan** — next smallest useful step
3. **Act** — write code, call Studio/Sculta/OpenSidian/skills tools
4. **Observe** — read tool results / errors
5. **Reflect** — did this advance the goal?
6. **Decide** — continue, replan, ask user, or finish with `[[DONE]]`

## Stop rules
- Emit `[[DONE]]` only when the goal is satisfied or truly blocked
- Respect max outer loops from effort level
- Never infinite-loop the same failing tool call more than twice without changing approach

## Debug mode variant
Hypothesis → minimal test → fix → re-test.

## Research mode variant
Search skills + OpenSidian + prior local memory before large writes.
