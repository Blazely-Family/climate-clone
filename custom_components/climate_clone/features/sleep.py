"""Feature: Sleep, from the fan's sleep / night preset.

Lives on: the climate entity (preset_modes none/sleep, preset_mode).
Without a fan the climate's own presets pass straight through.
Command (preset_mode):
  sleep -> the fan's sleep preset (e.g. sleep_wind)
  none  -> setting a speed doesn't clear sleep on some fans (Matter), so pick
           the fan's preset for the current step and put the exact speed back;
           if it has none, fall back to auto.
"""

from __future__ import annotations

from typing import Any

from ..const import PRESET_NONE, PRESET_SLEEP
from ..models import Call, Command, Facts, Settings
from ..shared.calls import call
from ..shared.fan_presets import auto_preset, find_preset, is_sleep, sleep_preset
from ..shared.speed_steps import nearest_step
from .base import Feature


def _offers(facts: Facts) -> bool:
    if not facts.fan.linked:
        return bool(facts.climate.preset_modes)
    return sleep_preset(facts.fan.preset_modes) is not None


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Sleep on or off."""
    fan = facts.fan
    if not fan.linked:
        return {"preset_modes": list(facts.climate.preset_modes), "preset_mode": facts.climate.preset_mode}
    return {
        "preset_modes": [PRESET_NONE, PRESET_SLEEP],
        "preset_mode": PRESET_SLEEP if is_sleep(fan.preset_mode) else PRESET_NONE,
    }


def write_preset_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the calls for Sleep on/off."""
    preset = command.value
    fan = facts.fan
    if not fan.linked:
        return [call("climate", "set_preset_mode", settings.climate, preset_mode=preset)]
    if preset == PRESET_SLEEP:
        name = sleep_preset(fan.preset_modes)
        return [call("fan", "set_preset_mode", settings.fan, preset_mode=name)] if name else []
    step = nearest_step(fan.percentage, settings)
    if named := (find_preset(fan.preset_modes, (step,)) if step else None):
        calls = [call("fan", "set_preset_mode", settings.fan, preset_mode=named)]
        if fan.percentage:
            calls.append(call("fan", "set_percentage", settings.fan, percentage=fan.percentage))
        return calls
    if auto := auto_preset(fan.preset_modes):
        return [call("fan", "set_preset_mode", settings.fan, preset_mode=auto)]
    return []


FEATURE = Feature(
    key="sleep",
    title="Sleep",
    detect=_offers,
    show=show,
    writers={"preset_mode": write_preset_mode},
)
