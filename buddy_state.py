"""
State management for Code Buddy.

State persists in ~/.copilot/buddy.json.
Stats decay over time based on elapsed hours since last interaction.
"""

import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

STATE_PATH = Path.home() / ".copilot" / "buddy.json"

LEVEL_XP_THRESHOLDS = [0, 15, 35, 70, 130, 220, 400]

# Stat decay per hour
HUNGER_DECAY_PER_HOUR    = 5.0
ENERGY_DECAY_PER_HOUR    = 3.0
HAPPINESS_DECAY_PER_HOUR = 2.0

# Passive energy restore per hour when hunger >= 40 (well-fed = resting)
ENERGY_RESTORE_PER_HOUR  = 1.5

# Extra happiness decay when hunger or energy is low
LOW_STAT_HAPPINESS_PENALTY = 1.5  # multiplier applied on top when avg(hunger,energy) < 30

VALID_SPECIES = {"cat", "owl", "dog", "crab"}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hours_since(iso_timestamp: str) -> float:
    then = datetime.fromisoformat(iso_timestamp)
    now  = datetime.now(timezone.utc)
    delta = now - then
    return max(0.0, delta.total_seconds() / 3600)


def _level_for_xp(xp: int) -> int:
    level = 1
    for i, threshold in enumerate(LEVEL_XP_THRESHOLDS):
        if xp >= threshold:
            level = i + 1
    return min(level, len(LEVEL_XP_THRESHOLDS))


def _apply_decay(state: dict) -> dict:
    """Mutates state in-place to apply time-based stat decay. Returns state."""
    hours = _hours_since(state["last_interaction"])
    if hours < 0.01:
        return state

    hunger    = state["hunger"]
    energy    = state["energy"]
    happiness = state["happiness"]

    new_hunger = max(0, hunger - HUNGER_DECAY_PER_HOUR * hours)

    # Energy decays, but partially restores passively when well-fed (hunger >= 40)
    net_energy_decay = ENERGY_DECAY_PER_HOUR - (ENERGY_RESTORE_PER_HOUR if hunger >= 40 else 0)
    new_energy = max(0, min(100, energy - net_energy_decay * hours))

    avg_survival = (new_hunger + new_energy) / 2
    penalty = LOW_STAT_HAPPINESS_PENALTY if avg_survival < 30 else 1.0
    new_happiness = max(0, happiness - HAPPINESS_DECAY_PER_HOUR * hours * penalty)

    state["hunger"]    = math.floor(new_hunger)
    state["energy"]    = math.floor(new_energy)
    state["happiness"] = math.floor(new_happiness)

    return state


def load_state() -> Optional[dict]:
    """Load buddy state from disk, applying time-based decay. Returns None if no buddy exists."""
    if not STATE_PATH.exists():
        return None
    with open(STATE_PATH) as f:
        state = json.load(f)
    _apply_decay(state)
    state["level"] = _level_for_xp(state["xp"])
    return state


def save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    state["last_interaction"] = _now_iso()
    state["level"] = _level_for_xp(state["xp"])
    with open(STATE_PATH, "w") as f:
        json.dump(state, f, indent=2)


def create_buddy(name: str, species: str) -> dict:
    state = {
        "name":             name,
        "species":          species,
        "born_at":          _now_iso(),
        "last_interaction": _now_iso(),
        "hunger":           80,
        "energy":           80,
        "happiness":        80,
        "xp":               0,
        "level":            1,
        "auto_react":       True,
    }
    save_state(state)
    return state


def award_xp(state: dict, amount: int) -> tuple[dict, bool]:
    """Add XP and return (updated_state, leveled_up)."""
    old_level = state["level"]
    state["xp"] += amount
    state["level"] = _level_for_xp(state["xp"])
    leveled_up = state["level"] > old_level
    return state, leveled_up


def clamp_stat(value: int) -> int:
    return max(0, min(100, value))


def xp_to_next_level(state: dict) -> Optional[int]:
    level = state["level"]
    if level >= len(LEVEL_XP_THRESHOLDS):
        return None
    return LEVEL_XP_THRESHOLDS[level] - state["xp"]
