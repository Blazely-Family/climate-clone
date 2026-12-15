"""Feature: Diffused airflow, from the fan's direction (reverse = diffused, air out the back).

Lives on: its own switch on the clone device (a climate entity has no direction).
Shows: extras["diffused"] = True / False / None.
Command (diffused, value True/False): fan.set_direction reverse / forward.
"""

from __future__ import annotations

from typing import Any

from ..const import DIRECTION_FORWARD, DIRECTION_REVERSE
from ..models import Call, Command, Facts, Settings
from ..shared.calls import call
from .base import Feature

KEY = "diffused"


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Diffused = the fan blowing in reverse."""
    direction = facts.fan.direction
    return {KEY: None if direction is None else direction == DIRECTION_REVERSE}


def write_diffused(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a direction change."""
    direction = DIRECTION_REVERSE if command.value else DIRECTION_FORWARD
    return [call("fan", "set_direction", settings.fan, direction=direction)]


FEATURE = Feature(
    key=KEY,
    title="Diffused airflow (switch)",
    detect=lambda facts: facts.fan.linked and facts.fan.can_set_direction,
    show=show,
    writers={KEY: write_diffused},
    lives_on="switch",
)
