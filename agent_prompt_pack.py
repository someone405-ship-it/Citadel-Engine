# SPDX-License-Identifier: GPL-3.0-or-later
"""Shared system prompt packs for Local + future cloud agent injection."""
from __future__ import annotations

from typing import Any

import agent_modes
import polyglot_langs
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build_system_prompt(
    *,
    user_text: str = "",
    effort: str = "medium",
    run_mode: str = "once",
    include_tools: bool = True,
) -> str:
    effort = agent_modes.normalize_effort(effort)
    run_mode = agent_modes.normalize_run_mode(run_mode)
    cfg = agent_modes.effort_config(effort)
    langs = polyglot_langs.detect_languages(user_text)
    lang_block = polyglot_langs.pack_prompt(langs)
    memories = agent_modes.recall_memories(user_text, ROOT, limit=5)
    mem = ""
    if memories:
        mem = "\n## Recalled skills/episodes\n" + "\n---\n".join(
            (m.get("excerpt") or "")[:600] for m in memories
        )

    tools = ""
    if include_tools:
        tools = (
            "\n## Tools\n"
            "When you need live app state, emit:\n"
            "```tool\n{\"tool\": \"<id>\", \"args\": {}}\n```\n"
            "Tools: skills.list, studio.status, sculta.projects, sculta.build, "
            "opensidian.status, opensidian.search, opensidian.read, memory.recall, memory.train\n"
        )

    mode_block = ""
    if run_mode != "once":
        mode_block = agent_modes.continuous_prompt_addon(run_mode, effort, 1, cfg["max_outer_loops"])

    return (
        "You are Citadel Engine Agent — a senior Roblox + general software engineer.\n"
        "Prefer complete, runnable solutions. Never invent Studio hierarchy — use tools.\n"
        f"Effort={effort}: {cfg['instruction']}\n"
        f"{tools}\n{lang_block}\n{mem}\n{mode_block}\n"
        "Security: never trust the client for economy/admin; use server authority.\n"
    )


def pack_payload() -> dict[str, Any]:
    return {
        "ok": True,
        "sample": build_system_prompt(user_text="luau datastore", effort="high", run_mode="continuous")[:1200],
        "effort_ids": list(agent_modes.EFFORT_PRESETS.keys()),
        "run_modes": list(agent_modes.RUN_MODES.keys()),
    }
