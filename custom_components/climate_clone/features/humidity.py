"""Feature: room humidity. The linked sensor wins; else the climate's own reading.

Lives on: the climate entity (current_humidity). No commands.
"""

from __future__ import annotations

from typing import Any

from ..models import Facts, Settings
from .base import Feature


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Pick the best humidity reading available."""
    value = facts.humidity.value
    return {"current_humidity": value if value is not None else facts.climate.current_humidity}


FEATURE = Feature(
    key="humidity",
    title="Room humidity",
    detect=lambda facts: facts.humidity.value is not None or facts.climate.current_humidity is not None,
    show=show,
)
