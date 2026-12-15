"""Mapper: the clone's swing (on / off), from the fan's oscillation.

Owns: swing_modes, swing_mode.

With a fan linked, swing is offered when the fan can oscillate and
"Offer swing" is on in Configure. Without a fan the climate's swing passes through.
"""

from __future__ import annotations

from typing import Any

from ..const import SWING_OFF, SWING_ON
from ..models import Facts, Settings


def map_swing(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """On/off swing, which HomeKit shows as Oscillate."""
    fan = facts.fan
    if not fan.linked:
        return {"swing_modes": list(facts.climate.swing_modes), "swing_mode": facts.climate.swing_mode}
    if not (settings.offer_swing and fan.can_oscillate):
        return {"swing_modes": [], "swing_mode": None}
    return {"swing_modes": [SWING_OFF, SWING_ON], "swing_mode": SWING_ON if fan.oscillating else SWING_OFF}
