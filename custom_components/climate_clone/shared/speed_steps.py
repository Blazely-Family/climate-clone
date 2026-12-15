"""Converts between the clone's named speeds (low/medium/high) and fan percentages.

Inputs: a percentage or step name, the user's step settings and the fan's step size.
Outputs: the nearest step name, or the percentage to send to the fan.
"""

from __future__ import annotations

from ..models import Settings


def nearest_step(percentage: int | None, settings: Settings) -> str | None:
    """The named step closest to a fan percentage. 0 or None (fan off) gives None."""
    if not percentage:
        return None
    steps = settings.step_percentages()
    return min(steps, key=lambda name: abs(steps[name] - percentage))


def step_percentage(step: str, settings: Settings, fan_step: float) -> int:
    """The percentage for a named step, snapped to a real speed of the fan (never 0)."""
    wanted = settings.step_percentages()[step]
    if fan_step <= 0:
        return wanted
    speeds = max(1, round(100 / fan_step))
    speed = min(speeds, max(1, round(wanted / fan_step)))
    return min(100, round(speed * fan_step))
