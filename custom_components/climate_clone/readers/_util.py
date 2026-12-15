"""Small helpers the readers share: safe number and list parsing.

Inputs: raw attribute values. Outputs: float / tuple, or None when unusable.
"""

from __future__ import annotations

from typing import Any

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import State


def usable(state: State | None) -> bool:
    """True when the entity exists and is neither unavailable nor unknown."""
    return state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)


def as_float(value: Any) -> float | None:
    """A float, or None if the value isn't a number."""
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def as_tuple(value: Any) -> tuple[str, ...]:
    """A tuple of strings from a list attribute; anything else gives ()."""
    if isinstance(value, (list, tuple)):
        return tuple(str(v) for v in value)
    return ()
