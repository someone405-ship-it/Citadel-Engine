# Citadel Auto-Train Policy

After Continuous / Debug / Research runs that end with `[[DONE]]`, Citadel may **auto-train**:

1. Distill the transcript into a Markdown skill
2. Store under `data/local_memory/skills/`
3. Recall on later matching prompts

## Do train when
- Multi-step coding task completed
- A reusable procedure emerged (setup pipeline, bugfix recipe)

## Skip when
- Trivial one-liner answers
- Pure chat with no procedure

Manual override: Local Chat → **Train from run** or Advanced Hub → Train memory.
