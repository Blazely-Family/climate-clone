"""Writer: set the clone's HVAC mode (off, fan_only, heat, ...).

Command value: the HVAC mode. Output: calls on the climate, fan and power switch.

With a fan linked:
  off      -> climate off, fan off (the power switch is left alone)
  fan_only -> power on, climate off, fan on
  heat etc -> power on, climate to that mode, fan on
Without a fan it is a plain climate.set_hvac_mode (plus power on if needed).
"""

from __future__ import annotations

from homeassistant.components.climate import HVACMode

from ..models import Call, Command, Facts, Settings
from ._calls import call, power_on_if_off


def write_hvac_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the calls for a mode change."""
    mode = command.value
    climate, fan = facts.climate, facts.fan
    turning_on = mode != HVACMode.OFF
    calls = power_on_if_off(facts.power.is_on, settings.power) if turning_on else []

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
