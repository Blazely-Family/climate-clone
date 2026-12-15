"""Mapper: room and target temperatures, limits and step, from the source climate.

Owns: current_temperature, target_temperature, target_temp_low,
target_temp_high, min_temp, max_temp, target_temp_step.
"""

from __future__ import annotations

from typing import Any

from ..models import Facts, Settings


def map_temperatures(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Pass the climate's temperatures through unchanged."""
    c = facts.climate
    return {
        "current_temperature": c.current_temperature,
        "target_temperature": c.target_temperature,
        "target_temp_low": c.target_temp_low,
        "target_temp_high": c.target_temp_high,
        "min_temp": c.min_temp,
        "max_temp": c.max_temp,
        "target_temp_step": c.target_temp_step,
    }
