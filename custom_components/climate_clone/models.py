"""The data shapes passed between the stages of the pipeline.

    readers  ->  Facts          (what the linked entities say right now)
    mappers  ->  CloneState     (what the clone shows)
    writers  ->  list[Call]     (service calls that carry out a command)

CloneState also carries the extras that live on the clone device beside the
climate entity (the Diffused airflow switch).

Settings is the user's choices from setup and Configure. Every stage takes
these shapes and nothing else, so each node can be tested on its own.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .const import (
    CONF_CLIMATE,
    CONF_FAN,
    CONF_HIGH,
    CONF_HUMIDITY,
    CONF_LOW,
    CONF_MEDIUM,
    CONF_NAME,
    CONF_OFFER_DIRECTION,
    CONF_OFFER_SLEEP,
    CONF_OFFER_SWING,
    CONF_POWER,
    DEFAULT_HIGH,
    DEFAULT_LOW,
    DEFAULT_MEDIUM,
)


@dataclass(frozen=True)
class Settings:
    """What the user picked. Built from the config entry."""

    name: str
    climate: str
    fan: str | None = None
    power: str | None = None
    humidity: str | None = None
    low: int = DEFAULT_LOW
    medium: int = DEFAULT_MEDIUM
    high: int = DEFAULT_HIGH
    offer_sleep: bool = True
    offer_swing: bool = True
    offer_direction: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Settings:
        """Build from stored options; blanks become None."""
        return cls(
            name=data.get(CONF_NAME) or "Climate",
            climate=data[CONF_CLIMATE],
            fan=data.get(CONF_FAN) or None,
            power=data.get(CONF_POWER) or None,
            humidity=data.get(CONF_HUMIDITY) or None,
            low=int(data.get(CONF_LOW, DEFAULT_LOW)),
            medium=int(data.get(CONF_MEDIUM, DEFAULT_MEDIUM)),
            high=int(data.get(CONF_HIGH, DEFAULT_HIGH)),
            offer_sleep=bool(data.get(CONF_OFFER_SLEEP, True)),
            offer_swing=bool(data.get(CONF_OFFER_SWING, True)),
            offer_direction=bool(data.get(CONF_OFFER_DIRECTION, True)),
        )

    def linked_entities(self) -> list[str]:
        """Every entity the clone listens to."""
        return [e for e in (self.climate, self.fan, self.power, self.humidity) if e]

    def step_percentages(self) -> dict[str, int]:
        """The named fan steps and their percentage."""
        return {"low": self.low, "medium": self.medium, "high": self.high}


@dataclass(frozen=True)
class ClimateFacts:
    """What the source climate entity reports."""

    available: bool = False
    hvac_mode: str | None = None
    hvac_modes: tuple[str, ...] = ()
    hvac_action: str | None = None
    current_temperature: float | None = None
    target_temperature: float | None = None
    target_temp_low: float | None = None
    target_temp_high: float | None = None
    min_temp: float | None = None
    max_temp: float | None = None
    target_temp_step: float | None = None
    current_humidity: float | None = None
    fan_mode: str | None = None
    fan_modes: tuple[str, ...] = ()
    swing_mode: str | None = None
    swing_modes: tuple[str, ...] = ()
    preset_mode: str | None = None
    preset_modes: tuple[str, ...] = ()
    supports_range: bool = False


@dataclass(frozen=True)
class FanFacts:
    """What the linked fan reports. linked is False when no fan was picked."""

    linked: bool = False
    available: bool = False
    is_on: bool = False
    percentage: int | None = None
    percentage_step: float = 1.0
    preset_mode: str | None = None
    preset_modes: tuple[str, ...] = ()
    can_set_speed: bool = False
    can_oscillate: bool = False
    oscillating: bool | None = None
    can_set_direction: bool = False
    direction: str | None = None


@dataclass(frozen=True)
class PowerFacts:
    """What the linked power switch reports. is_on is None when none was picked."""

    linked: bool = False
    is_on: bool | None = None


@dataclass(frozen=True)
class HumidityFacts:
    """Room humidity from the linked sensor, if any."""

    value: float | None = None


@dataclass(frozen=True)
class Facts:
    """Everything the readers found, in one snapshot."""

    climate: ClimateFacts = field(default_factory=ClimateFacts)
    fan: FanFacts = field(default_factory=FanFacts)
    power: PowerFacts = field(default_factory=PowerFacts)
    humidity: HumidityFacts = field(default_factory=HumidityFacts)


@dataclass
class CloneState:
    """What the clone entity shows. Filled in by the mappers, one field each."""

    available: bool = False
    hvac_mode: str | None = None
    hvac_modes: list[str] = field(default_factory=list)
    hvac_action: str | None = None
    current_temperature: float | None = None
    target_temperature: float | None = None
    target_temp_low: float | None = None
    target_temp_high: float | None = None
    min_temp: float | None = None
    max_temp: float | None = None
    target_temp_step: float | None = None
    current_humidity: float | None = None
    fan_mode: str | None = None
    fan_modes: list[str] = field(default_factory=list)
    swing_mode: str | None = None
    swing_modes: list[str] = field(default_factory=list)
    preset_mode: str | None = None
    preset_modes: list[str] = field(default_factory=list)
    diffused_offered: bool = False
    diffused: bool | None = None


@dataclass(frozen=True)
class Call:
    """One service call a writer wants made, e.g. fan.set_percentage."""

    domain: str
    service: str
    data: dict[str, Any]


@dataclass(frozen=True)
class Command:
    """One request from a card, HomeKit or voice, e.g. set fan mode to high."""

    kind: str  # "hvac_mode", "fan_mode", "preset_mode", "swing_mode", "temperature", "diffused"
    value: Any
    extra: dict[str, Any] = field(default_factory=dict)
