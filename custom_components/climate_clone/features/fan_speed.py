"""Feature: named fan speeds (auto / low / medium / high).

Lives on: the climate entity (fan_modes, fan_mode).

Uses HA's standard names so cards, HomeKit and voice understand them. Each
name comes from the fan's own preset of that name when it has one; low,
medium and high fall back to a percentage (Configure) when it doesn't.
Without a fan the climate's own fan modes pass straight through.
Command (fan_mode): the fan's preset, or fan.set_percentage.
"""

from __future__ import annotations

from typing import Any

from ..const import FAN_AUTO, SPEED_STEPS
from ..models import Call, Command, Facts, Settings
from ..shared.calls import call, power_on_if_off
from ..shared.fan_presets import auto_preset, find_preset, is_auto
from ..shared.speed_steps import nearest_step, step_percentage
from .base import Feature


def _offers(facts: Facts) -> bool:
    fan = facts.fan
    if not fan.linked:
        return bool(facts.climate.fan_modes)
    return fan.can_set_speed or auto_preset(fan.preset_modes) is not None


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """The named speeds on offer and the one in use."""
    fan = facts.fan
    if not fan.linked:
        return {"fan_modes": list(facts.climate.fan_modes), "fan_mode": facts.climate.fan_mode}
    modes = [FAN_AUTO] if auto_preset(fan.preset_modes) else []
    modes += [s for s in SPEED_STEPS if fan.can_set_speed or find_preset(fan.preset_modes, (s,))]
    current = (fan.preset_mode or "").lower()
    if is_auto(fan.preset_mode):
        mode = FAN_AUTO
    elif current in SPEED_STEPS:
        mode = current
    else:
        mode = nearest_step(fan.percentage, settings)
    return {"fan_modes": modes, "fan_mode": mode}


def write_fan_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a fan speed change."""
    mode = command.value
    fan = facts.fan
    if not fan.linked:
        return [call("climate", "set_fan_mode", settings.climate, fan_mode=mode)]
    calls = power_on_if_off(facts.power.is_on, settings.power)
    wanted = (FAN_AUTO,) if mode == FAN_AUTO else (mode,)
    if preset := find_preset(fan.preset_modes, wanted):
        return [*calls, call("fan", "set_preset_mode", settings.fan, preset_mode=preset)]
    if mode in SPEED_STEPS and fan.can_set_speed:
        pct = step_percentage(mode, settings, fan.percentage_step)
        return [*calls, call("fan", "set_percentage", settings.fan, percentage=pct)]
    return []


FEATURE = Feature(
    key="fan_speed",
    title="Fan speeds (auto, low, medium, high)",
    detect=_offers,
    show=show,
    writers={"fan_mode": write_fan_mode},
)
