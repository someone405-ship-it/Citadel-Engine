# SPDX-License-Identifier: GPL-3.0-or-later
"""Polyglot language packs injected into local agent system prompts.

Small local models do not magically know every language at pro level.
These packs boost accuracy for Python, C++, Luau/Lua, JS/TS, HTML/CSS, SQL,
GLSL, and shell by giving concise rules + Roblox-relevant notes.
"""
from __future__ import annotations

from typing import Any

LANGUAGE_PACKS: dict[str, dict[str, str]] = {
    "luau": {
        "name": "Luau (Roblox)",
        "rules": (
            "Prefer typed Luau where helpful. Use task.wait not wait. "
            "Prefer CollectionService tags, attributes, and ModuleScripts. "
            "Respect client/server boundaries; never trust the client for security."
        ),
    },
    "lua": {
        "name": "Lua 5.x",
        "rules": "1-based arrays. Use local aggressively. Prefer ipairs/pairs correctly.",
    },
    "python": {
        "name": "Python",
        "rules": (
            "Python 3.11+ idioms. Type hints for public APIs. pathlib over os.path when practical. "
            "No bare except. Prefer dataclasses/pydantic for structured data."
        ),
    },
    "cpp": {
        "name": "C++",
        "rules": (
            "Modern C++17/20. RAII, smart pointers, const-correctness. "
            "Avoid raw new/delete unless required."
        ),
    },
    "javascript": {
        "name": "JavaScript",
        "rules": "Prefer modern ES modules. Async/await over callbacks. Strict equality.",
    },
    "typescript": {
        "name": "TypeScript",
        "rules": "Prefer explicit types on public APIs. Avoid any. Narrow unions carefully.",
    },
    "htmlcss": {
        "name": "HTML/CSS",
        "rules": "Semantic HTML. Accessible labels. Prefer CSS variables and flex/grid.",
    },
    "sql": {
        "name": "SQL",
        "rules": "Parameterized queries only. Prefer explicit column lists. Index-aware filters.",
    },
    "glsl": {
        "name": "GLSL / shaders",
        "rules": "Mind precision qualifiers. Avoid dependent texture reads in hot paths when possible.",
    },
    "shell": {
        "name": "Shell / Bash",
        "rules": "Quote variables. set -euo pipefail for scripts. Prefer long flags in docs.",
    },
}


def detect_languages(text: str) -> list[str]:
    t = (text or "").lower()
    hits: list[str] = []
    mapping = [
        ("luau", ["luau", "roblox", "modulescript", "localscript", "serverscript"]),
        ("lua", ["lua ", "function(", "end)"]),
        ("python", ["python", "django", "fastapi", "pytorch", ".py"]),
        ("cpp", ["c++", "cpp", "#include", "std::"]),
        ("typescript", ["typescript", ".ts", "interface "]),
        ("javascript", ["javascript", "node.js", ".js", "react"]),
        ("htmlcss", ["html", "css", "stylesheet"]),
        ("sql", ["sql", "select ", "join "]),
        ("glsl", ["glsl", "shader", "fragment"]),
        ("shell", ["bash", "shell", "powershell", ".sh"]),
    ]
    for key, keys in mapping:
        if any(k in t for k in keys):
            hits.append(key)
    if not hits:
        hits = ["luau", "python"]  # Citadel defaults
    return hits


def pack_prompt(lang_ids: list[str] | None = None) -> str:
    ids = lang_ids or list(LANGUAGE_PACKS.keys())
    lines = ["Language expertise packs (follow when relevant):"]
    for i in ids:
        pack = LANGUAGE_PACKS.get(i)
        if not pack:
            continue
        lines.append(f"- {pack['name']}: {pack['rules']}")
    return "\n".join(lines)


def languages_payload() -> dict[str, Any]:
    return {
        "ok": True,
        "languages": [
            {"id": k, "name": v["name"], "rules": v["rules"]} for k, v in LANGUAGE_PACKS.items()
        ],
    }
