---
id: citadel-task-graph-acceptance
name: "Citadel Task Graph and Evidence Discipline"
category: "Project Management"
tagline: "Maintain clear task ownership, dependencies, status and evidence."
enabled: true
mode: always
builtin: true
---
# Citadel Task Graph and Evidence Discipline

## Task design
Write atomic tasks with title, objective, owner, priority, prerequisites and observable acceptance criteria. Separate planning, implementation, review and release work. Avoid vague task descriptions and hidden dependencies.

## Updates
Create/update tasks through Citadel MCP. A task update makes that task the current focus and refreshes the Obsidian `01-Current-Task.md` note. Set agent task IDs explicitly so their progress maps to the correct task. Use blocked/review states when appropriate.

## Completion
A task cannot be done without evidence. Acceptable evidence includes exact automated test output, reviewed diffs, successful Studio tool results, exported artifact inspection or recorded reproduction steps. A model's assertion is not evidence.

## Reporting
Keep progress current after each substantial action. Record blockers and handoffs as plain language. Ensure the current task note, dashboard, per-task note and activity history agree.
