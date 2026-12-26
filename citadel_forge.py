# SPDX-License-Identifier: GPL-3.0-or-later
"""Citadel Forge — original seeded procedural-content generators (v2.1.0).

Everything here is new, dependency-free code written for Citadel Engine.
Same seed + same parameters always produce the same output, which makes
generated palettes, quests, loot tables and balance curves reproducible
in bug reports and playtests.

Generator kinds
---------------
palette        harmonious 5-swatch colour palette (roles + hex + HSL)
quest          quest brief: title, giver, objective, twist, rewards
loot           weighted loot table with normalised odds + sample rolls
wave_curve     enemy wave scaling table for N levels
economy_curve  shop price growth table for N levels
zone_names     fantasy zone / map names
archetype      budget-built enemy archetype stat block
gametitle      short game-title ideas from seeded word banks
"""
from __future__ import annotations

import colorsys
import hashlib
import math
import random
from typing import Any

SCHEMA = 1

_PALETTE_ROLES = ["primary", "accent", "surface", "glow", "shade"]

_QUEST_GIVERS = [
    "Mara the Cartographer", "Old Fenwick", "Captain Ilya", "Sister Voss",
    "Tinker Brel", "Ambassador Rue", "The Hollow Knight", "Pippa Longshanks",
]
_QUEST_VERBS = ["Recover", "Escort", "Defend", "Uncover", "Deliver", "Clear", "Calm", "Rebuild"]
_QUEST_NOUNS = [
    "the sunken bell", "a stolen star chart", "the last ember seed",
    "the courier's lantern", "the flooded archive", "a sleeping leviathan",
    "the harbourmaster's ledger", "the thorn gate", "a jar of bottled storms",
]
_QUEST_TWISTS = [
    "The client is not who they claim to be.",
    "A rival party is racing you to the same prize.",
    "The obvious route is a trap; the sewer is safe.",
    "Half the reward is paid in favours, not coin.",
    "Something in the area already knows your name.",
    "The job gets harder if you rush — patience pays double.",
]
_ZONE_PRE = ["Ash", "Brine", "Cinder", "Dusk", "Ember", "Frost", "Gloom", "Harbour",
             "Iron", "Jade", "Lantern", "Mist", "Ochre", "Raven", "Salt", "Thorn"]
_ZONE_CORE = ["fall", "haven", "reach", "shroud", "watch", "wilds", "mere", "crest",
              "hollow", "spire", "marsh", "forge", "tide", "warden", "glen"]
_ZONE_SUFFIX = ["", "", " of the Ninth Hour", " Beyond the Pale", " Under Hill", " of Embers"]
_TITLE_A = ["Star", "Moon", "Iron", "Glass", "Paper", "Thorn", "Ember", "Silent",
            "Golden", "Broken", "Hidden", "Endless"]
_TITLE_B = ["Kingdom", "Voyage", "Archive", "Harvest", "Signal", "Garden", "Empire",
            "Hollow", "Circuit", "Lantern", "Monsoon", "Ledger"]
_LOOT_POOL = [
    ("Common", "Worn Charm", 100), ("Common", "Tin Token", 100),
    ("Uncommon", "Oakbark Tonic", 45), ("Uncommon", "Brass Keyspark", 45),
    ("Rare", "Gale Feather", 18), ("Rare", "Stormglass Shard", 18),
    ("Epic", "Crown of the Tidelord", 5), ("Epic", "Phoenix Emberheart", 5),
    ("Legendary", "The First Lighthouse Lens", 1),
]


def _rng(seed: Any, salt: str = "") -> random.Random:
    """Stable RNG: identical across Python runs/platforms for int/str seeds."""
    if isinstance(seed, int):
        value = seed
    else:
        digest = hashlib.sha256(f"citadel-forge:{salt}:{seed}".encode("utf-8")).digest()
        value = int.from_bytes(digest[:8], "big")
    return random.Random(value)


def _clamp_int(value: Any, low: int, high: int, default: int) -> int:
    try:
        value = int(value)
    except (TypeError, ValueError):
        return default
    return max(low, min(high, value))


def _clamp_float(value: Any, low: float, high: float, default: float) -> float:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return default
    if math.isnan(value) or math.isinf(value):
        return default
    return max(low, min(high, value))


def _hsl_hex(h: float, s: float, l: float) -> dict[str, Any]:
    r, g, b = colorsys.hls_to_rgb((h % 1.0), max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return {
        "hex": "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255)),
        "hsl": [round(h % 360), round(s * 100), round(l * 100)],
    }


def gen_palette(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    rng = _rng(seed, "palette")
    params = params or {}
    base_hue = rng.uniform(0, 360)
    if params.get("hue") is not None:
        base_hue = _clamp_float(params["hue"], 0, 359, base_hue)
    sat = _clamp_float(params.get("saturation", 65), 5, 100, 65) / 100.0
    # Complementary accent, analogous glow, near-neutral surface, dark shade.
    plan = [
        (base_hue, sat, 0.52),
        ((base_hue + 180) % 360, min(1.0, sat + 0.1), 0.58),
        (base_hue, max(0.08, sat * 0.25), 0.16),
        ((base_hue + 38) % 360, sat, 0.68),
        ((base_hue + 210) % 360, max(0.1, sat * 0.4), 0.30),
    ]
    swatches = []
    for role, (h, s, l) in zip(_PALETTE_ROLES, plan):
        swatches.append({"role": role, **_hsl_hex(h / 360.0, s, l)})
    return {"kind": "palette", "seed": str(seed), "swatches": swatches,
            "usage": "primary=buttons/hero, accent=highlights, surface=panels, glow=rewards, shade=depth"}


def gen_quest(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    rng = _rng(seed, "quest")
    difficulty = _clamp_int((params or {}).get("difficulty", 1), 1, 10, 1)
    reward = {
        "coins": rng.randint(40, 120) * difficulty,
        "xp": rng.randint(80, 160) * difficulty,
        "item": rng.choice(_LOOT_POOL)[1] if rng.random() < 0.4 else None,
    }
    return {
        "kind": "quest", "seed": str(seed),
        "title": f"The {rng.choice(_QUEST_NOUNS).split(' ', 1)[-1].title()} Job",
        "giver": rng.choice(_QUEST_GIVERS),
        "objective": f"{rng.choice(_QUEST_VERBS)} {rng.choice(_QUEST_NOUNS)} before nightfall.",
        "twist": rng.choice(_QUEST_TWISTS),
        "difficulty": difficulty,
        "suggested_minutes": 4 + difficulty * 2 + rng.randint(0, 3),
        "rewards": reward,
    }


def gen_loot(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    params = params or {}
    luck = _clamp_float(params.get("luck", 1.0), 0.1, 10.0, 1.0)  # >1 boosts rare+ weights
    rolls = _clamp_int(params.get("rolls", 12), 1, 200, 12)
    weighted = []
    for rarity, name, weight in _LOOT_POOL:
        boost = luck if rarity in ("Rare", "Epic", "Legendary") else 1.0
        weighted.append({"rarity": rarity, "name": name, "weight": round(weight * boost, 2)})
    total = sum(w["weight"] for w in weighted)
    for w in weighted:
        w["chance_pct"] = round(w["weight"] / total * 100, 2)
    rng = _rng(seed, "loot")
    bag = [w for w in weighted for _ in range(max(1, round(w["weight"])))]
    sample = [rng.choice(bag)["name"] for _ in range(rolls)]
    counts: dict[str, int] = {}
    for name in sample:
        counts[name] = counts.get(name, 0) + 1
    return {"kind": "loot", "seed": str(seed), "luck": luck, "table": weighted,
            "sample_rolls": sample, "sample_counts": counts}


def gen_wave_curve(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    params = params or {}
    levels = _clamp_int(params.get("levels", 10), 1, 60, 10)
    base = _clamp_float(params.get("base_count", 4), 1, 50, 4)
    growth = _clamp_float(params.get("growth", 1.18), 1.0, 2.0, 1.18)
    hp_growth = _clamp_float(params.get("hp_growth", 1.22), 1.0, 3.0, 1.22)
    rows = []
    for lvl in range(1, levels + 1):
        rows.append({
            "level": lvl,
            "enemies": round(base * (growth ** (lvl - 1))),
            "hp_multiplier": round(hp_growth ** (lvl - 1), 2),
            "boss_every": 5 if lvl % 5 == 0 else None,
        })
    return {"kind": "wave_curve", "seed": str(seed), "rows": rows,
            "note": "Boss flag every 5th level; tune growth for match length."}


def gen_economy_curve(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    params = params or {}
    levels = _clamp_int(params.get("levels", 12), 1, 60, 12)
    base_price = _clamp_float(params.get("base_price", 50), 1, 1_000_000, 50)
    growth = _clamp_float(params.get("growth", 1.15), 1.0, 2.0, 1.15)
    rows = [{"level": lvl, "price": round(base_price * (growth ** (lvl - 1)))}
            for lvl in range(1, levels + 1)]
    return {"kind": "economy_curve", "seed": str(seed), "rows": rows,
            "note": "Compare against wave_curve rewards so prices stay earnable."}


def gen_zone_names(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    count = _clamp_int((params or {}).get("count", 8), 1, 40, 8)
    rng = _rng(seed, "zones")
    names: list[str] = []
    seen: set[str] = set()
    attempts = 0
    while len(names) < count and attempts < count * 40:
        attempts += 1
        name = f"{rng.choice(_ZONE_PRE)}{rng.choice(_ZONE_CORE)}{rng.choice(_ZONE_SUFFIX)}"
        if name not in seen:
            seen.add(name)
            names.append(name)
    return {"kind": "zone_names", "seed": str(seed), "names": names}


def gen_archetype(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    params = params or {}
    budget = _clamp_int(params.get("budget", 100), 10, 1000, 100)
    rng = _rng(seed, "archetype")
    role = rng.choice(["brawler", "skirmisher", "support", "bruiser", "trickster"])
    weights = {"brawler": (5, 2, 3), "skirmisher": (3, 5, 2), "support": (2, 3, 5),
               "bruiser": (6, 1, 3), "trickster": (2, 6, 2)}[role]  # power, speed, utility
    total_w = sum(weights)
    stats = {}
    remaining = budget
    keys = ["power", "speed", "utility"]
    for i, key in enumerate(keys):
        if i == len(keys) - 1:
            stats[key] = remaining
        else:
            stats[key] = max(1, round(budget * weights[i] / total_w * rng.uniform(0.85, 1.15)))
            remaining -= stats[key]
    return {"kind": "archetype", "seed": str(seed), "role": role,
            "name": f"{rng.choice(_ZONE_PRE)}{rng.choice(_ZONE_CORE)} {role.title()}",
            "budget": budget, "stats": stats, "total": sum(stats.values())}


def gen_gametitle(seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    count = _clamp_int((params or {}).get("count", 8), 1, 40, 8)
    rng = _rng(seed, "title")
    titles: list[str] = []
    seen: set[str] = set()
    attempts = 0
    while len(titles) < count and attempts < count * 40:
        attempts += 1
        mode = rng.random()
        if mode < 0.5:
            title = f"{rng.choice(_TITLE_A)} {rng.choice(_TITLE_B)}"
        elif mode < 0.8:
            title = f"{rng.choice(_TITLE_B)} of {rng.choice(_TITLE_A)}"
        else:
            title = f"The {rng.choice(_TITLE_A)} {rng.choice(_TITLE_B)}"
        if title not in seen:
            seen.add(title)
            titles.append(title)
    return {"kind": "gametitle", "seed": str(seed), "titles": titles}


GENERATORS = {
    "palette": gen_palette, "quest": gen_quest, "loot": gen_loot,
    "wave_curve": gen_wave_curve, "economy_curve": gen_economy_curve,
    "zone_names": gen_zone_names, "archetype": gen_archetype,
    "gametitle": gen_gametitle,
}

CATALOG = [
    {"kind": "palette", "name": "Harmonious Palette", "desc": "5 role swatches from one seed hue.", "params": ["hue?", "saturation?"]},
    {"kind": "quest", "name": "Quest Brief", "desc": "Title, giver, objective, twist and rewards.", "params": ["difficulty 1-10"]},
    {"kind": "loot", "name": "Loot Table", "desc": "Weighted odds + sample rolls (luck multiplier).", "params": ["luck", "rolls"]},
    {"kind": "wave_curve", "name": "Wave Difficulty Curve", "desc": "Enemy counts + HP multipliers per level.", "params": ["levels", "base_count", "growth", "hp_growth"]},
    {"kind": "economy_curve", "name": "Economy Price Curve", "desc": "Shop prices per level at a growth rate.", "params": ["levels", "base_price", "growth"]},
    {"kind": "zone_names", "name": "Zone Names", "desc": "Fantasy place names.", "params": ["count"]},
    {"kind": "archetype", "name": "Enemy Archetype", "desc": "Budget-built power/speed/utility stat block.", "params": ["budget"]},
    {"kind": "gametitle", "name": "Game Title Ideas", "desc": "Short title concepts.", "params": ["count"]},
]


def catalog() -> dict[str, Any]:
    return {"ok": True, "schema": SCHEMA, "generators": CATALOG}


def generate(kind: str, seed: Any = 1, params: dict | None = None) -> dict[str, Any]:
    fn = GENERATORS.get(str(kind or "").strip())
    if fn is None:
        raise ValueError(f"unknown forge kind {kind!r}; choices: {sorted(GENERATORS)}")
    if params is not None and not isinstance(params, dict):
        raise ValueError("params must be an object")
    result = fn(seed, params or {})
    result["ok"] = True
    return result


def daily_challenge(day: str | None = None) -> dict[str, Any]:
    """Deterministic combo-of-the-day (2.3.0): same date = same challenge.

    Combines a quest (difficulty follows the weekday), palette, zones,
    a title idea and a loot luck roll so one click gives a full build brief.
    """
    import datetime as _dt

    if day:
        try:
            date_obj = _dt.date.fromisoformat(str(day)[:10])
        except ValueError as exc:
            raise ValueError(f"date must be YYYY-MM-DD, got {day!r}") from exc
    else:
        date_obj = _dt.date.today()
    seed = date_obj.year * 10000 + date_obj.month * 100 + date_obj.day
    difficulty = min(10, date_obj.weekday() + 1)  # Mon=1 ... weekend ramps up
    return {
        "ok": True, "kind": "daily_challenge", "date": date_obj.isoformat(),
        "weekday": date_obj.strftime("%A"), "seed": seed,
        "quest": gen_quest(seed, {"difficulty": difficulty}),
        "palette": gen_palette(seed),
        "zones": gen_zone_names(seed, {"count": 3})["names"],
        "title_idea": gen_gametitle(seed, {"count": 1})["titles"][0],
        "loot_luck": round(_rng(seed, "daily-luck").uniform(0.8, 1.6), 2),
        "tip": _DAILY_TIPS[seed % len(_DAILY_TIPS)],
    }


_DAILY_TIPS = [
    "Greybox the core loop before adding any art — if it is fun in boxes, it is fun dressed up.",
    "Playtest your hardest moment first; tune from there, not from the spawn point.",
    "One new mechanic per update. Ship it, watch one player, then add the next.",
    "Name your RemoteEvents after what they mean in the fiction, not the data they carry.",
    "Cap your rarest drop under 1% — scarcity is a feeling, not a number.",
    "Write the loss condition down. A game you cannot lose has no tension to tune.",
    "Screenshot your UI at phone aspect ratio before you call it responsive.",
    "Automate the boring check (run the playtest, read the console) before adding features.",
]
