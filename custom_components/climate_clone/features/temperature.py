"""Feature: room and target temperature, limits and step, from the source climate.

Lives on: the climate entity. Command (temperature): climate.set_temperature
with temperature / target_temp_low / target_temp_high from command.extra.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import ATTR_TARGET_TEMP_HIGH, ATTR_TARGET_TEMP_LOW
from homeassistant.const import ATTR_TEMPERATURE

from ..models import Call, Command, Facts, Settings
from ..shared.calls import call
from .base import Feature

_KEYS = (ATTR_TEMPERATURE, ATTR_TARGET_TEMP_LOW, ATTR_TARGET_TEMP_HIGH)


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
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


def write_temperature(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a temperature change (a mode in the same request is handled by modes)."""
    data = {k: command.extra[k] for k in _KEYS if command.extra.get(k) is not None}
    return [call("climate", "set_temperature", settings.climate, **data)] if data else []


FEATURE = Feature(
    key="temperature",
    title="Temperature",
    detect=lambda facts: facts.climate.available,
    show=show,
    writers={"temperature": write_temperature},
    always=True,
)
