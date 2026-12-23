---
id: citadel-dual-agent-coordination
name: "Citadel Dual-Agent Coordination"
category: "AI Engineering"
tagline: "Architect/Builder collaboration using a shared task graph and vault."
enabled: true
mode: always
builtin: true
---
# Citadel Dual-Agent Coordination

## Operating model
Use the Citadel Architect and Builder as independently prompted workers sharing one task system. Start with `citadel_get_workspace_state`, read `01-Current-Task.md`, then list dependencies and relevant notes. Architect owns decomposition, risk analysis, acceptance criteria and interface decisions. Builder owns implementation and test evidence.

## Handoff contract
Architect must create discrete tasks with owners, dependencies, completion criteria, and expected files. It writes the API/data contracts and risks in a `Research/` or `Design/` note, then writes a concise handoff into the task's handoff field. Builder must acknowledge the handoff through `citadel_update_agent`, read the task, and work only on assigned tasks.

## Conflict control
Do not let both agents modify the same source file concurrently. Split by module, mark file ownership in task notes, sequence dependent edits, and request Architect review before merging overlapping changes. Use the shared vault for facts and handoffs; never assume direct model-to-model chat or synchronized in-memory state.

## Progress
After each meaningful milestone, update the task status/progress and the assigned agent status/message. Record tests and blockers. A percent complete is a self-reported estimate; completion requires evidence. The current task note must be refreshed through the task API, never edited directly.


## 4.1 required operating sequence
- At every tab start/resume, refresh `citadel_vault_index`, read dashboard/current task/index and the role note, then search and read the complete relevant notes.
- Use task IDs and explicit module/file ownership. Architect must not leave Builder ambiguous overlapping writes.
- Solo mode means one tab only. Dual Agent is an explicit separate action that opens Architect and Builder in two tabs.
- Report only measured progress. Keep work `review` until acceptance evidence is attached.
