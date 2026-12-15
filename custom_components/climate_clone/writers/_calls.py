"""Builders for the handful of service calls the writers use.

Inputs: entity id and values. Output: one Call. No logic, just names in one place.
"""

from __future__ import annotations

from typing import Any

from homeassistant.const import ATTR_ENTITY_ID

from ..models import Call


def call(domain: str, service: str, entity_id: str, **data: Any) -> Call:
    """A service call aimed at one entity."""
    return Call(domain, service, {ATTR_ENTITY_ID: entity_id, **data})


def power_on_if_off(facts_power_is_on: bool | None, power_entity: str | None) -> list[Call]:
    """Switch the device's main power on first, if a power switch is linked and it's off."""
    if power_entity and facts_power_is_on is False:
        return [call("switch", "turn_on", power_entity)]
    return []
