"""Mapper: room humidity. The linked sensor wins; else the climate's own reading.

Owns: current_humidity.
"""

from __future__ import annotations

from typing import Any

from ..models import Facts, Settings


def map_humidity(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Pick the best humidity reading available."""
    value = facts.humidity.value
    return {"current_humidity": value if value is not None else facts.climate.current_humidity}
