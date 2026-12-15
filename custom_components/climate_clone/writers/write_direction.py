"""Writer: Diffused airflow on or off.

Command value: True (diffused) or False. Output: fan.set_direction on the linked fan.
"""

from __future__ import annotations

from ..const import DIRECTION_FORWARD, DIRECTION_REVERSE
from ..models import Call, Command, Facts, Settings
from ._calls import call


def write_direction(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a direction change."""
    if not (facts.fan.linked and facts.fan.can_set_direction):
        return []
    direction = DIRECTION_REVERSE if command.value else DIRECTION_FORWARD
    return [call("fan", "set_direction", settings.fan, direction=direction)]
