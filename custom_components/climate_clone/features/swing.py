"""Feature: swing on / off, from the fan's oscillation.

Lives on: the climate entity (swing_modes, swing_mode). HomeKit shows it as Oscillate.
Without a fan the climate's own swing passes straight through.
Command (swing_mode): fan.oscillate.
"""

from __future__ import annotations

from typing import Any

from ..const import SWING_OFF, SWING_ON
from ..models import Call, Command, Facts, Settings
from ..shared.calls import call
from .base import Feature


def _offers(facts: Facts) -> bool:
    return facts.fan.can_oscillate if facts.fan.linked else bool(facts.climate.swing_modes)


def show(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """On/off swing."""
    fan = facts.fan
    if not fan.linked:
        return {"swing_modes": list(facts.climate.swing_modes), "swing_mode": facts.climate.swing_mode}
    return {"swing_modes": [SWING_OFF, SWING_ON], "swing_mode": SWING_ON if fan.oscillating else SWING_OFF}


def write_swing_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a swing change."""
    if not facts.fan.linked:
        return [call("climate", "set_swing_mode", settings.climate, swing_mode=command.value)]
    return [call("fan", "oscillate", settings.fan, oscillating=command.value != SWING_OFF)]


FEATURE = Feature(
    key="swing",
    title="Swing",
    detect=_offers,
    show=show,
    writers={"swing_mode": write_swing_mode},
)
