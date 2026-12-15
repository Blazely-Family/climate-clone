"""Writer: turn Sleep on or off.

Command value: "sleep" or "none". Output: preset calls on the linked fan.

Sleep on  -> the fan's sleep preset (e.g. sleep_wind).
Sleep off -> setting a speed doesn't clear sleep on some fans (Matter), so
             pick the fan's named preset for the current step and then put the
             exact speed back; if it has none, fall back to auto.
Without a fan it is a plain climate.set_preset_mode.
"""

from __future__ import annotations

from ..const import PRESET_SLEEP
from ..models import Call, Command, Facts, Settings
from ..shared.fan_presets import auto_preset, find_preset, sleep_preset
from ..shared.speed_steps import nearest_step
from ._calls import call


def write_preset_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the calls for Sleep on/off."""
    preset = command.value
    if not facts.fan.linked:
        return [call("climate", "set_preset_mode", settings.climate, preset_mode=preset)]
    fan = facts.fan
    if preset == PRESET_SLEEP:
        name = sleep_preset(fan.preset_modes)
        return [call("fan", "set_preset_mode", settings.fan, preset_mode=name)] if name else []

    step = nearest_step(fan.percentage, settings)
    named = find_preset(fan.preset_modes, (step,)) if step else None
    if named:
        calls = [call("fan", "set_preset_mode", settings.fan, preset_mode=named)]
        if fan.percentage:
            calls.append(call("fan", "set_percentage", settings.fan, percentage=fan.percentage))
        return calls
    if auto := auto_preset(fan.preset_modes):
        return [call("fan", "set_preset_mode", settings.fan, preset_mode=auto)]
    return []
