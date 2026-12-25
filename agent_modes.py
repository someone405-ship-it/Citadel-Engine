# SPDX-License-Identifier: GPL-3.0-or-later
"""Agent effort + continuous mode + local self-learning memory for Citadel Engine.

Effort mirrors Claude-style Low / Medium / High / XHigh / Max.
Continuous mirrors ChatGPT Persistent-style loops that keep working until stop.

"Self-train" here is skill synthesis + memory bank (Voyager-style), NOT GPU
weight fine-tuning. That is the practical way a local 1.5B model improves.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any

# Effort → loop budget / temperature / instructions
EFFORT_PRESETS: dict[str, dict[str, Any]] = {
    "low": {
        "label": "Low",
        "desc": "Fast answers. Minimal checking. Best for small edits.",
        "max_tool_rounds": 1,
        "max_outer_loops": 1,
        "temperature": 0.3,
        "num_predict": 512,
        "instruction": "Answer briefly. Prefer one step. Skip long research.",
    },
    "medium": {
        "label": "Medium",
        "desc": "Balanced everyday coding and Studio work (default).",
        "max_tool_rounds": 2,
        "max_outer_loops": 2,
        "temperature": 0.4,
        "num_predict": 1024,
        "instruction": "Plan briefly, then deliver working code or clear steps.",
    },
    "high": {
        "label": "High",
        "desc": "Deeper checks, edge cases, debugging.",
        "max_tool_rounds": 4,
        "max_outer_loops": 4,
        "temperature": 0.35,
        "num_predict": 2048,
        "instruction": "Reason carefully. Check edge cases. Use tools when unsure.",
    },
    "xhigh": {
        "label": "Extra High",
        "desc": "Long agentic coding runs (research → implement → verify).",
        "max_tool_rounds": 6,
        "max_outer_loops": 8,
        "temperature": 0.3,
        "num_predict": 3072,
        "instruction": "Work like a senior engineer. Research, implement, debug, re-test.",
    },
    "max": {
        "label": "Max",
        "desc": "Maximum thoroughness until the goal is done or the limit is hit.",
        "max_tool_rounds": 8,
        "max_outer_loops": 16,
        "temperature": 0.25,
        "num_predict": 4096,
        "instruction": "Leave no stone unturned. Iterate until the goal is complete or blocked.",
    },
}

RUN_MODES = {
    "once": {
        "label": "Once",
        "desc": "Single response (normal chat).",
    },
    "continuous": {
        "label": "Continuous",
        "desc": "Keep working (plan → act → observe → reflect) until DONE or Stop.",
    },
    "debug": {
        "label": "Debug",
        "desc": "Hypothesis → test → fix loop focused on failures.",
    },
    "research": {
        "label": "Research",
        "desc": "Explore skills, vault, and patterns before writing code.",
    },
}


def normalize_effort(value: str | None) -> str:
    v = (value or "medium").strip().lower()
    aliases = {"extra high": "xhigh", "extra_high": "xhigh", "x-high": "xhigh", "med": "medium"}
    v = aliases.get(v, v)
    return v if v in EFFORT_PRESETS else "medium"


def normalize_run_mode(value: str | None) -> str:
    v = (value or "once").strip().lower()
    return v if v in RUN_MODES else "once"


def effort_config(effort: str | None) -> dict[str, Any]:
    return dict(EFFORT_PRESETS[normalize_effort(effort)])


def memory_dir(root: Path | None = None) -> Path:
    base = root or Path(__file__).resolve().parent
    d = base / "data" / "local_memory"
    d.mkdir(parents=True, exist_ok=True)
    (d / "skills").mkdir(exist_ok=True)
    (d / "episodes").mkdir(exist_ok=True)
    return d


def _read_json(path: Path, default: Any) -> Any:
    try:
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def list_learned_skills(root: Path | None = None) -> list[dict[str, Any]]:
    d = memory_dir(root) / "skills"
    out = []
    for p in sorted(d.glob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        title = p.stem
        for line in text.splitlines()[:5]:
            if line.startswith("# "):
                title = line[2:].strip()
                break
        out.append({"id": p.stem, "title": title, "path": str(p), "chars": len(text)})
    return out


def recall_memories(query: str, root: Path | None = None, limit: int = 5) -> list[dict[str, Any]]:
    """Simple keyword recall (no external vector DB required)."""
    q = set(re.findall(r"[a-z0-9_]{3,}", (query or "").lower()))
    if not q:
        return []
    scored: list[tuple[int, dict[str, Any]]] = []
    d = memory_dir(root)
    for folder in ("skills", "episodes"):
        for p in (d / folder).glob("*.md"):
            text = p.read_text(encoding="utf-8", errors="replace")
            words = set(re.findall(r"[a-z0-9_]{3,}", text.lower()))
            score = len(q & words)
            if score:
                scored.append((score, {"id": p.stem, "folder": folder, "path": str(p), "excerpt": text[:900], "score": score}))
    scored.sort(key=lambda x: -x[0])
    return [x[1] for x in scored[:limit]]


def save_episode(goal: str, transcript: str, outcome: str, root: Path | None = None) -> dict[str, Any]:
    d = memory_dir(root) / "episodes"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = d / f"ep-{stamp}.md"
    body = (
        f"# Episode {stamp}\n\n"
        f"## Goal\n{goal}\n\n"
        f"## Outcome\n{outcome}\n\n"
        f"## Transcript\n{transcript[:12000]}\n"
    )
    path.write_text(body, encoding="utf-8")
    return {"ok": True, "path": str(path)}


def synthesize_skill(
    model_chat_fn,
    goal: str,
    transcript: str,
    root: Path | None = None,
) -> dict[str, Any]:
    """Ask the local model to distill a reusable skill from a successful run."""
    prompt = (
        "You are synthesizing a reusable agent skill from a successful coding session.\n"
        "If the session is too trivial, reply exactly: SKIP\n"
        "Otherwise output Markdown with:\n"
        "# Skill Title\nTriggers: keyword1, keyword2\n## Steps\n1. ...\n## Notes\n...\n\n"
        f"GOAL:\n{goal}\n\nTRANSCRIPT:\n{transcript[:8000]}\n"
    )
    try:
        result = model_chat_fn(
            [
                {"role": "system", "content": "Write compact reusable skills for a Roblox/Citadel coding agent."},
                {"role": "user", "content": prompt},
            ]
        )
        text = (result or "").strip()
        if not text or text.upper().startswith("SKIP"):
            return {"ok": True, "skipped": True}
        slug = re.sub(r"[^a-z0-9]+", "-", text.splitlines()[0].lower())[:48].strip("-") or "skill"
        path = memory_dir(root) / "skills" / f"{slug}-{int(time.time())}.md"
        path.write_text(text, encoding="utf-8")
        return {"ok": True, "path": str(path), "title": text.splitlines()[0][:80]}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def continuous_stop_signal(text: str) -> bool:
    t = (text or "").upper()
    markers = ["[[DONE]]", "STATUS: DONE", "GOAL COMPLETE", "TASK COMPLETE", "NO FURTHER ACTION"]
    return any(m in t for m in markers)


def continuous_prompt_addon(run_mode: str, effort: str, step: int, max_steps: int) -> str:
    mode = normalize_run_mode(run_mode)
    cfg = effort_config(effort)
    base = (
        f"\n\n[Citadel run mode={mode} effort={normalize_effort(effort)} step={step}/{max_steps}]\n"
        f"Effort guidance: {cfg['instruction']}\n"
    )
    if mode == "continuous":
        base += (
            "You are in CONTINUOUS mode. Keep improving the solution.\n"
            "Each reply: (1) what you did (2) what's left (3) next action.\n"
            "When fully finished, end with the exact token [[DONE]].\n"
        )
    elif mode == "debug":
        base += "DEBUG mode: state hypothesis, how to test, then fix. Prefer tools over guesses.\n"
    elif mode == "research":
        base += "RESEARCH mode: list relevant skills/patterns first, then propose a plan before large code.\n"
    return base


def modes_payload() -> dict[str, Any]:
    return {
        "ok": True,
        "effort": [
            {"id": k, **{kk: vv for kk, vv in v.items() if kk != "instruction"}, "instruction": v["instruction"]}
            for k, v in EFFORT_PRESETS.items()
        ],
        "run_modes": [{"id": k, **v} for k, v in RUN_MODES.items()],
        "note": (
            "Continuous mode keeps iterating until [[DONE]] or max loops. "
            "Self-train saves skills/episodes to data/local_memory (not weight fine-tuning)."
        ),
    }
