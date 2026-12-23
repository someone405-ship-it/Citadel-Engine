# SPDX-License-Identifier: GPL-3.0-or-later
"""Compatibility shim — Citadel Kit (legacy import name: zeroscript_kit)."""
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

try:
    import citadel_kit_patch

    citadel_kit_patch.apply()
except Exception:
    pass

CITADEL_AGENT_MODES = ("single", "dual")
