# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply toolkit_extra into citadel_kit at import time."""
from __future__ import annotations


def apply() -> None:
    try:
        import citadel_kit as kit
        import toolkit_extra as extra
    except Exception:
        return
    for g in getattr(extra, "EXTRA_GATES", []) or []:
        if not any(x.get("id") == g.get("id") for x in kit.GATES):
            kit.GATES.append(g)
    for mid, mod in (getattr(extra, "EXTRA_MODULES", {}) or {}).items():
        kit._MODULES.setdefault(mid, mod)
    for genre, rules in (getattr(extra, "EXTRA_GENRES", {}) or {}).items():
        kit._GENRE_RULES.setdefault(genre, list(rules))


try:
    apply()
except Exception:
    pass
