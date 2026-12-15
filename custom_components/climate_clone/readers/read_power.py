"""Reader: the linked power switch -> PowerFacts.

Input: the switch's State (or None) and whether one was picked.
Output: PowerFacts (is_on None when unknown).
"""

from __future__ import annotations

from homeassistant.const import STATE_ON
from homeassistant.core import State

from ..models import PowerFacts
from ._util import usable


def read_power(state: State | None, linked: bool) -> PowerFacts:
    """Read whether the device's main power switch is on."""
    if not linked:
        return PowerFacts()
    if not usable(state):
        return PowerFacts(linked=True)
    return PowerFacts(linked=True, is_on=state.state == STATE_ON)
