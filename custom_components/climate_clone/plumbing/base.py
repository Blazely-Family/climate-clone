"""The Plumbing shape every plumbing file fills in.

Inputs: none. Output: the Plumbing dataclass.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.core import State

from ..models import Call

SWITCH = "switch"
SELECT = "select"
NUMBER = "number"
SENSOR = "sensor"


@dataclass(frozen=True)
class Plumbing:
    """How one kind of source feature is shown and changed."""

    kind: str
    read: Callable[[State], Any]
    write: Callable[[str, Any], Call] | None = None
    options: Callable[[State], list[str]] | None = None
    limits: Callable[[State], tuple[float, float, float]] | None = None
