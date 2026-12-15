"""Reader: the linked fan entity -> FanFacts.

Input: the fan's State (or None) and whether a fan was picked at all.
Output: FanFacts.
"""

from __future__ import annotations

from homeassistant.components.fan import (
    ATTR_DIRECTION,
    ATTR_OSCILLATING,
    ATTR_PERCENTAGE,
    ATTR_PERCENTAGE_STEP,
    ATTR_PRESET_MODE,
    ATTR_PRESET_MODES,
    FanEntityFeature,
)
from homeassistant.const import ATTR_SUPPORTED_FEATURES, STATE_ON
from homeassistant.core import State

from ..models import FanFacts
from ._util import as_float, as_tuple, usable


def read_fan(state: State | None, linked: bool) -> FanFacts:
    """Read on/off, speed, presets, oscillation and direction from the linked fan."""
    if not linked:
        return FanFacts()
    if not usable(state):
        return FanFacts(linked=True)
    a = state.attributes
    features = int(a.get(ATTR_SUPPORTED_FEATURES, 0) or 0)
    pct = as_float(a.get(ATTR_PERCENTAGE))
    can_oscillate = bool(features & FanEntityFeature.OSCILLATE)
    can_set_direction = bool(features & FanEntityFeature.DIRECTION)
    return FanFacts(
        linked=True,
        available=True,
        is_on=state.state == STATE_ON,
        percentage=None if pct is None else round(pct),
        percentage_step=as_float(a.get(ATTR_PERCENTAGE_STEP)) or 1.0,
        preset_mode=a.get(ATTR_PRESET_MODE),
        preset_modes=as_tuple(a.get(ATTR_PRESET_MODES)),
        can_set_speed=bool(features & FanEntityFeature.SET_SPEED),
        can_oscillate=can_oscillate,
        oscillating=a.get(ATTR_OSCILLATING) if can_oscillate else None,
        can_set_direction=can_set_direction,
        direction=a.get(ATTR_DIRECTION) if can_set_direction else None,
    )
