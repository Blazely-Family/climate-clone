"""Mapper: is the airflow diffused (fan direction reverse)?

Owns: diffused_offered, diffused.

Offered when a fan is linked, it can change direction and "Offer Diffused
airflow" is on in Configure. Shown on the clone device as the Diffused
airflow switch, since a climate entity has no direction of its own.
"""

from __future__ import annotations

from typing import Any

from ..const import DIRECTION_REVERSE
from ..models import Facts, Settings


def map_direction(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Diffused = the fan blowing in reverse."""
    fan = facts.fan
    offered = fan.linked and fan.can_set_direction and settings.offer_direction
    if not offered:
        return {"diffused_offered": False, "diffused": None}
    diffused = None if fan.direction is None else fan.direction == DIRECTION_REVERSE
    return {"diffused_offered": True, "diffused": diffused}
