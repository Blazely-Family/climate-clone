"""Writer: set the clone's fan mode (auto, low, medium, high).

Command value: the fan mode. Output: a preset or speed call on the linked fan.
Without a fan it is a plain climate.set_fan_mode.
"""

from __future__ import annotations

from ..const import FAN_AUTO, SPEED_STEPS
from ..models import Call, Command, Facts, Settings
from ..shared.fan_presets import auto_preset
from ..shared.speed_steps import step_percentage
from ._calls import call, power_on_if_off


def write_fan_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a fan mode change."""
    mode = command.value
    if not facts.fan.linked:
        return [call("climate", "set_fan_mode", settings.climate, fan_mode=mode)]
    calls = power_on_if_off(facts.power.is_on, settings.power)
    fan = facts.fan
    if mode == FAN_AUTO and (preset := auto_preset(fan.preset_modes)):
        return [*calls, call("fan", "set_preset_mode", settings.fan, preset_mode=preset)]
    if mode in SPEED_STEPS:
        pct = step_percentage(mode, settings, fan.percentage_step)
        return [*calls, call("fan", "set_percentage", settings.fan, percentage=pct)]
    return []
