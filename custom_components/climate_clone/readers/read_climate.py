"""Reader: the source climate entity -> ClimateFacts.

Input: the climate entity's State (or None). Output: ClimateFacts.
"""

from __future__ import annotations

from homeassistant.components.climate import (
    ATTR_CURRENT_HUMIDITY,
    ATTR_CURRENT_TEMPERATURE,
    ATTR_FAN_MODE,
    ATTR_FAN_MODES,
    ATTR_HVAC_ACTION,
    ATTR_HVAC_MODES,
    ATTR_MAX_TEMP,
    ATTR_MIN_TEMP,
    ATTR_PRESET_MODE,
    ATTR_PRESET_MODES,
    ATTR_SWING_MODE,
    ATTR_SWING_MODES,
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
    ATTR_TARGET_TEMP_STEP,
    ClimateEntityFeature,
)
from homeassistant.const import ATTR_SUPPORTED_FEATURES, ATTR_TEMPERATURE
from homeassistant.core import State

from ..models import ClimateFacts
from ._util import as_float, as_tuple, usable


def read_climate(state: State | None) -> ClimateFacts:
    """Read the source climate's mode, temperatures and its own fan/swing/preset lists."""
    if not usable(state):
        return ClimateFacts()
    a = state.attributes
    features = int(a.get(ATTR_SUPPORTED_FEATURES, 0) or 0)
    return ClimateFacts(
        available=True,
        hvac_mode=state.state,
        hvac_modes=as_tuple(a.get(ATTR_HVAC_MODES)),
        hvac_action=a.get(ATTR_HVAC_ACTION),
        current_temperature=as_float(a.get(ATTR_CURRENT_TEMPERATURE)),
        target_temperature=as_float(a.get(ATTR_TEMPERATURE)),
        target_temp_low=as_float(a.get(ATTR_TARGET_TEMP_LOW)),
        target_temp_high=as_float(a.get(ATTR_TARGET_TEMP_HIGH)),
        min_temp=as_float(a.get(ATTR_MIN_TEMP)),
        max_temp=as_float(a.get(ATTR_MAX_TEMP)),
        target_temp_step=as_float(a.get(ATTR_TARGET_TEMP_STEP)),
        current_humidity=as_float(a.get(ATTR_CURRENT_HUMIDITY)),
        fan_mode=a.get(ATTR_FAN_MODE),
        fan_modes=as_tuple(a.get(ATTR_FAN_MODES)),
        swing_mode=a.get(ATTR_SWING_MODE),
        swing_modes=as_tuple(a.get(ATTR_SWING_MODES)),
        preset_mode=a.get(ATTR_PRESET_MODE),
        preset_modes=as_tuple(a.get(ATTR_PRESET_MODES)),
        supports_range=bool(features & ClimateEntityFeature.TARGET_TEMPERATURE_RANGE),
    )
