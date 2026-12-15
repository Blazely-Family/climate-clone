"""The wiring: which readers, mappers and writers run, and in what order.

    read_facts(hass, settings) -> Facts         (runs every reader)
    build_state(facts, settings) -> CloneState  (runs every mapper, in order)
    plan(command, facts, settings) -> list[Call] (picks the writer for the command)

To add a feature, write a new node and register it in the list below.
Nothing else in this file should change.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.core import HomeAssistant

from .mappers.map_action import map_action
from .mappers.map_available import map_available
from .mappers.map_direction import map_direction
from .mappers.map_fan import map_fan
from .mappers.map_humidity import map_humidity
from .mappers.map_modes import map_modes
from .mappers.map_preset import map_preset
from .mappers.map_swing import map_swing
from .mappers.map_temperatures import map_temperatures
from .models import Call, CloneState, Command, Facts, Settings
from .readers.read_climate import read_climate
from .readers.read_fan import read_fan
from .readers.read_humidity import read_humidity
from .readers.read_power import read_power
from .writers.write_direction import write_direction
from .writers.write_fan_mode import write_fan_mode
from .writers.write_hvac_mode import write_hvac_mode
from .writers.write_preset_mode import write_preset_mode
from .writers.write_swing_mode import write_swing_mode
from .writers.write_temperature import write_temperature

Mapper = Callable[[Facts, Settings, dict[str, Any]], dict[str, Any]]
Writer = Callable[[Command, Facts, Settings], list[Call]]

# Order matters only where a mapper reads so_far: map_action needs map_modes first.
MAPPERS: list[Mapper] = [
    map_available,
    map_modes,
    map_action,
    map_temperatures,
    map_humidity,
    map_fan,
    map_preset,
    map_swing,
    map_direction,
]

WRITERS: dict[str, Writer] = {
    "hvac_mode": write_hvac_mode,
    "fan_mode": write_fan_mode,
    "preset_mode": write_preset_mode,
    "swing_mode": write_swing_mode,
    "temperature": write_temperature,
    "diffused": write_direction,
}


def read_facts(hass: HomeAssistant, settings: Settings) -> Facts:
    """Run every reader against the linked entities' current states."""

    def state(entity_id: str | None):
        return hass.states.get(entity_id) if entity_id else None

    return Facts(
        climate=read_climate(state(settings.climate)),
        fan=read_fan(state(settings.fan), linked=settings.fan is not None),
        power=read_power(state(settings.power), linked=settings.power is not None),
        humidity=read_humidity(state(settings.humidity)),
    )


def build_state(facts: Facts, settings: Settings) -> CloneState:
    """Run every mapper in order and collect what they own into one CloneState."""
    so_far: dict[str, Any] = {}
    for mapper in MAPPERS:
        so_far.update(mapper(facts, settings, so_far))
    return CloneState(**so_far)


def plan(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Hand the command to its writer and return the calls it planned."""
    writer = WRITERS.get(command.kind)
    return writer(command, facts, settings) if writer else []
