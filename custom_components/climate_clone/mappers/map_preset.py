"""Mapper: the clone's presets (none / sleep).

Owns: preset_modes, preset_mode.

With a fan linked, Sleep is offered when the fan has a sleep preset and
"Offer Sleep" is on in Configure. Without a fan the climate's presets pass through.
"""

from __future__ import annotations

from typing import Any

from ..const import PRESET_NONE, PRESET_SLEEP
from ..models import Facts, Settings
from ..shared.fan_presets import is_sleep, sleep_preset


def map_preset(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Sleep on or off, from the fan's own preset."""
    fan = facts.fan
    if not fan.linked:
        return {"preset_modes": list(facts.climate.preset_modes), "preset_mode": facts.climate.preset_mode}
    if not (settings.offer_sleep and sleep_preset(fan.preset_modes)):
        return {"preset_modes": [], "preset_mode": None}
    return {
        "preset_modes": [PRESET_NONE, PRESET_SLEEP],
        "preset_mode": PRESET_SLEEP if is_sleep(fan.preset_mode) else PRESET_NONE,
    }
