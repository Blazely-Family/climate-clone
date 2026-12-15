"""Feature: HVAC modes and what the device is doing. Always on.

Lives on: the climate entity (hvac_modes, hvac_mode, hvac_action).

With a fan linked the modes are Off, Fan and the climate's own non-off modes:
  power switch off -> off;  climate on -> its mode;  climate off, fan on -> fan_only;  else off.
Commands (hvac_mode):
  off      -> climate off, fan off (power switch left alone)
  fan_only -> power on, climate off, fan on
  heat etc -> power on, climate to that mode, fan on
Without a fan the climate's own modes pass straight through.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import HVACAction, HVACMode

from ..models import Call, Command, Facts, Settings
from ..shared.calls import call, power_on_if_off
from .base import Feature

_QUIET = (None, HVACAction.OFF, HVACAction.IDLE)


def _mode(facts: Facts) -> str | None:
    climate, fan = facts.climate, facts.fan
    if facts.power.is_on is False:
        return HVACMode.OFF
    if not fan.linked:
        return climate.hvac_mode
    if climate.hvac_mode not in (None, HVACMode.OFF):
        return climate.hvac_mode
    return HVACMode.FAN_ONLY if fan.is_on else HVACMode.OFF


def _action(facts: Facts, mode: str | None) -> str | None:
    if mode is None:
        return None
    if mode == HVACMode.OFF:
        return HVACAction.OFF
    if facts.climate.hvac_action not in _QUIET:
        return str(facts.climate.hvac_action)
    if facts.fan.is_on or mode == HVACMode.FAN_ONLY:
        return HVACAction.FAN
    return HVACAction.IDLE


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Merge the climate's and fan's on/off state into one mode and action."""
    climate = facts.climate
    if facts.fan.linked:
        extra = [m for m in climate.hvac_modes if m not in (HVACMode.OFF, HVACMode.FAN_ONLY)]
        modes = [HVACMode.OFF, HVACMode.FAN_ONLY, *extra]
    else:
        modes = list(climate.hvac_modes)
    mode = _mode(facts)
    return {
        "available": climate.available,
        "hvac_modes": [str(m) for m in modes],
        "hvac_mode": None if mode is None else str(mode),
        "hvac_action": None if (a := _action(facts, mode)) is None else str(a),
    }


def write_hvac_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the calls for a mode change."""
    mode = command.value
    climate, fan = facts.climate, facts.fan
    calls = power_on_if_off(facts.power.is_on, settings.power) if mode != HVACMode.OFF else []
    if not fan.linked:
        return [*calls, call("climate", "set_hvac_mode", settings.climate, hvac_mode=mode)]
    if mode == HVACMode.OFF:
        if climate.hvac_mode != HVACMode.OFF:
            calls.append(call("climate", "set_hvac_mode", settings.climate, hvac_mode=HVACMode.OFF))
        if fan.is_on:
            calls.append(call("fan", "turn_off", settings.fan))
        return calls
    if mode == HVACMode.FAN_ONLY:
        if climate.hvac_mode != HVACMode.OFF:
            calls.append(call("climate", "set_hvac_mode", settings.climate, hvac_mode=HVACMode.OFF))
    else:
        calls.append(call("climate", "set_hvac_mode", settings.climate, hvac_mode=mode))
    if not fan.is_on:
        calls.append(call("fan", "turn_on", settings.fan))
    return calls


FEATURE = Feature(
    key="modes",
    title="Modes",
    detect=lambda facts: True,
    show=show,
    writers={"hvac_mode": write_hvac_mode},
    always=True,
)
