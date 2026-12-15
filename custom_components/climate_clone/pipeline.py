"""The wiring: which readers run, and the list of features.

    read_facts(hass, settings) -> Facts          (runs every reader)
    build_state(facts, settings) -> CloneState   (every feature the source offers fills in its part)
    plan(command, facts, settings) -> list[Call] (the feature that handles the command plans the calls)

The clone inherits every feature in FEATURES that the source offers right
now, unless Configure leaves it out. To add a feature, write a file in
features/ and add it to the list. Nothing else in this file should change.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .features import diffused, exact_speed, fan_speed, humidity, modes, sleep, swing, temperature
from .features.base import ON_CLIMATE, Feature
from .models import Call, CloneState, Command, Facts, Settings
from .readers.read_climate import read_climate
from .readers.read_fan import read_fan
from .readers.read_humidity import read_humidity
from .readers.read_power import read_power

# Order matters only for readability; no feature reads another's output.
FEATURES: list[Feature] = [
    modes.FEATURE,
    temperature.FEATURE,
    humidity.FEATURE,
    fan_speed.FEATURE,
    sleep.FEATURE,
    swing.FEATURE,
    diffused.FEATURE,
    exact_speed.FEATURE,
]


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


def enabled(feature: Feature, settings: Settings) -> bool:
    """Not left out in Configure (features the climate needs can't be)."""
    return feature.always or feature.key not in settings.leave_out


def active_features(facts: Facts, settings: Settings) -> list[Feature]:
    """The features the clone carries right now: enabled and offered by the source."""
    return [f for f in FEATURES if enabled(f, settings) and f.detect(facts)]


def build_state(facts: Facts, settings: Settings) -> CloneState:
    """Let each active feature fill in its part of the CloneState."""
    fields: dict[str, Any] = {}
    extras: dict[str, Any] = {}
    offered: list[str] = []
    for feature in active_features(facts, settings):
        out = feature.show(facts, settings, fields)
        (fields if feature.lives_on == ON_CLIMATE else extras).update(out)
        offered.append(feature.key)
    return CloneState(**fields, offered=offered, extras=extras)


def plan(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Hand the command to the active feature that handles it."""
    for feature in active_features(facts, settings):
        if writer := feature.writers.get(command.kind):
            return writer(command, facts, settings)
    return []


def own_entity_features(platform: str, settings: Settings) -> list[Feature]:
    """Features that get their own entity of this platform on the clone device."""
    return [f for f in FEATURES if f.lives_on == platform and enabled(f, settings)]
