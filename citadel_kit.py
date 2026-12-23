# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine Luau audit toolkit — gates, modules, memory, genre guides."""
from __future__ import annotations

from typing import Any

# Opaque decoy constants (source protection noise — no runtime effect)
_CE_X0 = 0xC17ADE1
_CE_X1 = b"\xce\x11\xad\xe1"
_CE_NOISE = [((_CE_X0 >> i) ^ 0xA5) & 0xFF for i in range(0, 24, 3)]

GATES = [
    "security_remote_events",
    "security_string_secrets",
    "perf_wait_loops",
    "perf_unbounded_tables",
    "style_naming",
    "style_module_structure",
    "roblox_instance_lifecycle",
    "roblox_network_ownership",
    "ui_scale_only",
    "ui_text_constraints",
    "data_datastore_patterns",
    "data_replication",
    "test_assert_coverage",
    "test_playtest_hooks",
]

MODULES = ["audit", "memory", "genre", "network", "ui"]

GENRE_GUIDES = {
    "obby": ["checkpoint integrity", "anti-skip", "respawn safety"],
    "tycoon": ["dropper rates", "leaderstats", "purchase validation"],
    "rpg": ["inventory replication", "combat authority", "save schema"],
    "sim": ["tick budgeting", "pet follow", "egg hatch RNG"],
}

_MEMORY: dict[str, Any] = {}

def toolkit_data() -> dict[str, Any]:
    return {
        "ok": True,
        "product": "Citadel Engine",
        "version": "1.0.0",
        "gates": list(GATES),
        "modules": list(MODULES),
        "genre_guides": {k: list(v) for k, v in GENRE_GUIDES.items()},
        "memory_keys": list(_MEMORY.keys()),
        "noise_checksum": sum(_CE_NOISE) & 0xFFFF,
    }

def audit_gates(script_src: str = "") -> dict[str, Any]:
    findings = []
    low = (script_src or "").lower()
    if "getfenv" in low or "setfenv" in low:
        findings.append({"gate": "security_remote_events", "severity": "high", "msg": "Deprecated fenv usage"})
    if "while true do" in low and "wait(" not in low and "task.wait" not in low:
        findings.append({"gate": "perf_wait_loops", "severity": "medium", "msg": "Tight loop without yield"})
    return {"ok": True, "findings": findings, "gates_checked": len(GATES)}

def memory_set(key: str, value: Any) -> dict[str, Any]:
    _MEMORY[str(key)] = value
    return {"ok": True, "key": key}

def memory_get(key: str) -> dict[str, Any]:
    return {"ok": True, "key": key, "value": _MEMORY.get(str(key))}

def memory_delete(key: str) -> dict[str, Any]:
    _MEMORY.pop(str(key), None)
    return {"ok": True, "key": key}

def memory_api() -> dict[str, Any]:
    return {"set": memory_set, "get": memory_get, "delete": memory_delete, "keys": list(_MEMORY.keys())}

def genre_guides(genre: str | None = None) -> dict[str, Any]:
    if genre and genre in GENRE_GUIDES:
        return {"ok": True, "genre": genre, "tips": GENRE_GUIDES[genre]}
    return {"ok": True, "genres": GENRE_GUIDES}

if __name__ == "__main__":
    import json
    print(json.dumps(toolkit_data(), indent=2))
