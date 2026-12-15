"""Mapper: is the clone available? Yes when the source climate is.

Owns: available.
"""

from __future__ import annotations

from typing import Any

from ..models import Facts, Settings


def map_available(facts: Facts, settings: Settings, so_far: dict[str, Any]) -> dict[str, Any]:
    """Available follows the source climate; a missing fan only hides fan controls."""
    return {"available": facts.climate.available}
