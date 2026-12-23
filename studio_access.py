# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Engine — Roblox Studio MCP capability catalog and playbooks."""
from __future__ import annotations

from typing import Any

MCP_TOOLS = [
    "list_scripts",
    "read_script",
    "write_script",
    "execute_luau",
    "get_instance_tree",
    "create_instance",
    "set_property",
    "get_property",
    "playtest_start",
    "playtest_stop",
    "screen_capture",
    "input_click",
    "input_key",
    "find_instances",
    "delete_instance",
    "move_instance",
    "clone_instance",
    "get_selection",
    "set_selection",
    "insert_from_toolbox",
    "get_services",
    "run_command_bar",
    "get_output_log",
    "clear_output",
    "get_place_id",
    "save_place",
    "publish_place",
    "get_camera",
]

def capability_report() -> dict[str, Any]:
    return {
        "ok": True,
        "product": "Citadel Engine",
        "studio_mcp": True,
        "tool_count": len(MCP_TOOLS),
        "tools": list(MCP_TOOLS),
        "modes": ["edit", "playtest", "script", "ui", "capture"],
        "note": "Requires Roblox Studio with MCP plugin/bridge running locally.",
    }

def recommended_playbook(goal: str = "ui") -> dict[str, Any]:
    playbooks = {
        "ui": [
            "get_selection / find_instances for ScreenGui",
            "create_instance Scale-only frames",
            "set_property for Size/Position/AnchorPoint",
            "playtest_start + screen_capture",
            "execute_luau validation",
        ],
        "script": [
            "list_scripts",
            "read_script",
            "audit via citadel_kit.audit_gates",
            "write_script",
            "execute_luau smoke test",
        ],
        "playtest": [
            "playtest_start",
            "input_click / input_key",
            "screen_capture",
            "get_output_log",
            "playtest_stop",
        ],
    }
    steps = playbooks.get(goal, playbooks["ui"])
    return {"ok": True, "goal": goal, "steps": steps, "tools_used": MCP_TOOLS[:8]}

if __name__ == "__main__":
    import json
    print(json.dumps(capability_report(), indent=2))
