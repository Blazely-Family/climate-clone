"""Mapper: what the device is doing right now (heating, fan, idle, off).

Owns: hvac_action. Reads hvac_mode from so_far, so it must run after map_modes.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import HVACAction, HVACMode

from ..models import Facts, Settings

_QUIET = (None, HVACAction.OFF, HVACAction.IDLE)


def map_action(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """The climate's own action when it is busy; otherwise fan if air is moving, else idle."""
    hvac_mode = so_far.get("hvac_mode")
    if hvac_mode in (None, HVACMode.OFF):
        return {"hvac_action": HVACAction.OFF if hvac_mode else None}
    if facts.climate.hvac_action not in _QUIET:
        return {"hvac_action": str(facts.climate.hvac_action)}
    if facts.fan.is_on or hvac_mode == HVACMode.FAN_ONLY:
        return {"hvac_action": HVACAction.FAN}
    return {"hvac_action": HVACAction.IDLE}
