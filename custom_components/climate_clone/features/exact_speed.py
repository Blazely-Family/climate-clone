"""Feature: the fan's exact speed, as a number from 1 to its top speed (e.g. 1-10).

Lives on: its own number on the clone device, for when Low / Medium / High is too coarse.
Shows: extras["fan_speed_number"] = {"value": current speed or None, "max": top speed}.
Command (fan_speed_number, value 1..max): fan.set_percentage.
"""

from __future__ import annotations

from typing import Any

from ..models import Call, Command, Facts, Settings
from ..shared.calls import call, power_on_if_off
from .base import Feature

KEY = "fan_speed_number"


def _top_speed(facts: Facts) -> int:
    step = facts.fan.percentage_step or 1.0
    return max(1, round(100 / step))


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Current speed as a whole number, None when the fan is off."""
    fan = facts.fan
    top = _top_speed(facts)
    value = round(fan.percentage * top / 100) if fan.is_on and fan.percentage else None
    return {KEY: {"value": value, "max": top}}


def write_speed(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call to set an exact speed."""
    top = _top_speed(facts)
    speed = min(top, max(1, int(command.value)))
    pct = min(100, round(speed * 100 / top))
    return [
        *power_on_if_off(facts.power.is_on, settings.power),
        call("fan", "set_percentage", settings.fan, percentage=pct),
    ]


FEATURE = Feature(
    key=KEY,
    title="Exact fan speed (number)",
    detect=lambda facts: facts.fan.linked and facts.fan.can_set_speed and _top_speed(facts) > 3,
    show=show,
    writers={KEY: write_speed},
    lives_on="number",
)
