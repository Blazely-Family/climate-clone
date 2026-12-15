"""Mapper: the clone's HVAC modes and current mode.

Owns: hvac_modes, hvac_mode.

With a fan linked the modes are Off, Fan and the climate's own non-off modes:
  - power switch off             -> off
  - climate in heat (or similar) -> that mode
  - climate off but fan running  -> fan_only
  - otherwise                    -> off
Without a fan the climate's own modes pass straight through.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import HVACMode

from ..models import Facts, Settings


def map_modes(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Merge the climate's and fan's on/off state into one HVAC mode."""
    climate, fan, power = facts.climate, facts.fan, facts.power
    if not fan.linked:
        modes = list(climate.hvac_modes)
        mode = climate.hvac_mode
    else:
        extra = [m for m in climate.hvac_modes if m not in (HVACMode.OFF, HVACMode.FAN_ONLY)]
        modes = [HVACMode.OFF, HVACMode.FAN_ONLY, *extra]
        if climate.hvac_mode not in (None, HVACMode.OFF):
            mode = climate.hvac_mode
        elif fan.is_on:
            mode = HVACMode.FAN_ONLY
        else:
            mode = HVACMode.OFF
    if power.is_on is False:
        mode = HVACMode.OFF
    return {"hvac_modes": [str(m) for m in modes], "hvac_mode": None if mode is None else str(mode)}
