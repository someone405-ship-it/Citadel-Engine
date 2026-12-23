# SPDX-License-Identifier: GPL-3.0-or-later
"""Compatibility shim — use citadel_kit.

All former zeroscript_kit APIs live in citadel_kit. This module re-exports them
so older imports keep working during the 1.0 transition.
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
