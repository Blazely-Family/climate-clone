"""Writer: swing on or off.

Command value: "on" or "off". Output: fan.oscillate on the linked fan.
Without a fan it is a plain climate.set_swing_mode.
"""

from __future__ import annotations

from ..const import SWING_OFF
from ..models import Call, Command, Facts, Settings
from ._calls import call


def write_swing_mode(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a swing change."""
    swing = command.value
    if not facts.fan.linked:
        return [call("climate", "set_swing_mode", settings.climate, swing_mode=swing)]
    return [call("fan", "oscillate", settings.fan, oscillating=swing != SWING_OFF)]
