"""Reader: the linked humidity sensor -> HumidityFacts.

Input: the sensor's State (or None). Output: HumidityFacts.
"""

from __future__ import annotations

from homeassistant.core import State

from ..models import HumidityFacts
from ._util import as_float, usable


def read_humidity(state: State | None) -> HumidityFacts:
    """Read the room humidity as a number."""
    if not usable(state):
        return HumidityFacts()
    return HumidityFacts(value=as_float(state.state))
