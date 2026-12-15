"""Mapper: the clone's fan modes and current fan mode.

Owns: fan_modes, fan_mode.

With a fan linked the modes are auto (if the fan has an auto preset) plus
low / medium / high (if it has speeds). The current mode is auto when the
fan's auto preset is on, else the named step nearest its speed.
Without a fan the climate's own fan modes pass straight through.
"""

from __future__ import annotations

from typing import Any

from ..const import FAN_AUTO, SPEED_STEPS
from ..models import Facts, Settings
from ..shared.fan_presets import auto_preset, is_auto
from ..shared.speed_steps import nearest_step


def map_fan(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Standard fan mode names, so cards, HomeKit and voice understand them."""
    fan = facts.fan
    if not fan.linked:
        return {"fan_modes": list(facts.climate.fan_modes), "fan_mode": facts.climate.fan_mode}
    modes: list[str] = []
    if auto_preset(fan.preset_modes):
        modes.append(FAN_AUTO)
    if fan.can_set_speed:
        modes.extend(SPEED_STEPS)
    if is_auto(fan.preset_mode):
        mode = FAN_AUTO
    else:
        mode = nearest_step(fan.percentage, settings) if fan.can_set_speed else None
    return {"fan_modes": modes, "fan_mode": mode}
