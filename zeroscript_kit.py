# SPDX-License-Identifier: GPL-3.0-or-later
"""Compatibility shim — Citadel Kit (legacy import name: zeroscript_kit).

All APIs live in citadel_kit. This module re-exports them so older imports
keep working. Dual/single agent orchestration is handled by the desktop UI
(agent-mode-bar) and direct_browser launch_agents — not this shim.
"""
from citadel_kit import *  # noqa: F401,F403
from citadel_kit import (  # noqa: F401
    DEMO_BUGGY_LUAU,
    GATES,
    audit_code,
    audit_directory,
    diagnose_bug,
    get_module,
    get_style_guide,
    list_gates,
    list_modules,
    memory_clear,
    memory_delete,
    memory_list,
    memory_put,
    memory_search,
    route_skills,
    toolkit_data,
)

# Explicit aliases for UI / dual-agent callers that still import zeroscript_kit
CITADEL_AGENT_MODES = ("single", "dual")
