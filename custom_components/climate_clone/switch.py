"""The Diffused airflow switch on the clone device (fan direction reverse).

Inputs: the hub's CloneState (diffused_offered, diffused).
Outputs: a switch; turning it on/off sends a "diffused" command to the hub.
Only created when a fan is linked and "Offer Diffused airflow" is on.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import CloneConfigEntry
from .entity import CloneEntity
from .models import Command


async def async_setup_entry(
    hass: HomeAssistant, entry: CloneConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the switch when the settings ask for it."""
    hub = entry.runtime_data
    if hub.settings.fan and hub.settings.offer_direction:
        async_add_entities([DiffusedSwitch(hub)])


class DiffusedSwitch(CloneEntity, SwitchEntity):
    """On = air out the back (diffused), off = out the front."""

    _attr_translation_key = "diffused"

    def __init__(self, hub) -> None:
        super().__init__(hub, "diffused")

    def _apply(self) -> None:
        s = self.hub.state
        self._attr_available = s.available and s.diffused_offered
        self._attr_is_on = s.diffused

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.hub.run(Command("diffused", True))

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.hub.run(Command("diffused", False))
