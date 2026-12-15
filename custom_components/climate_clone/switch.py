"""Feature-list items shown as switches (e.g. a fan's oscillating, a power switch).

Inputs: the clone's feature-list items of kind "switch". Outputs: one switch each.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .listed import ListedFeatureEntity, listed_items
from .plumbing.base import SWITCH


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    for sub in listed_items(entry, SWITCH):
        async_add_entities([ListedSwitch(hass, entry, sub)], config_subentry_id=sub.subentry_id)


class ListedSwitch(ListedFeatureEntity, SwitchEntity):
    """On/off, as the source has it."""

    def _show(self, state) -> None:
        super()._show(state)
        self._attr_is_on = None if self.source_value is None else bool(self.source_value)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.send(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.send(False)
