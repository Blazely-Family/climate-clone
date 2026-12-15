"""Writer: set the target temperature (or low/high range).

Command value: unused. Command extra: temperature / target_temp_low / target_temp_high.
Output: climate.set_temperature on the source climate. A mode change sent in
the same request is handled first by write_hvac_mode, so it is not repeated here.
"""

from __future__ import annotations

from homeassistant.components.climate import ATTR_TARGET_TEMP_HIGH, ATTR_TARGET_TEMP_LOW
from homeassistant.const import ATTR_TEMPERATURE

from ..models import Call, Command, Facts, Settings
from ._calls import call

_KEYS = (ATTR_TEMPERATURE, ATTR_TARGET_TEMP_LOW, ATTR_TARGET_TEMP_HIGH)


def write_temperature(command: Command, facts: Facts, settings: Settings) -> list[Call]:
    """Plan the call for a temperature change."""
    data = {k: command.extra[k] for k in _KEYS if command.extra.get(k) is not None}
    if not data:
        return []
    return [call("climate", "set_temperature", settings.climate, **data)]
