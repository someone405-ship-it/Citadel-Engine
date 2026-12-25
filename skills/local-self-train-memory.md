# Local Self-Train Memory

Local models in Citadel **do not fine-tune weights** on your machine by default (that needs large GPU time and datasets).

Instead, Citadel uses **skill synthesis + episode memory**:

1. After a successful Continuous/Max run, the agent can **Train from this run**
2. The model writes a short Markdown skill (triggers + steps)
3. Skills land in `data/local_memory/skills/`
4. Future chats **recall** matching skills into the system prompt

This is the same idea as Voyager-style skill libraries: the agent gets better by accumulating procedures, not by rewriting its neural weights every session.

## User actions
- **Train from last run** in Local Chat
- Browse learned skills under Local Chat → Memory
- Episodes are stored under `data/local_memory/episodes/`
