"""Feature-list items shown as numbers (e.g. a fan's speed %, a louvre's tilt).

Inputs: the clone's feature-list items of kind "number". Outputs: one number each,
with the source's own value, range and step.
"""

from __future__ import annotations

from homeassistant.components.number import NumberEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .listed import ListedFeatureEntity, listed_items
from .plumbing.base import NUMBER


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    for sub in listed_items(entry, NUMBER):
        async_add_entities([ListedNumber(hass, entry, sub)], config_subentry_id=sub.subentry_id)


class ListedNumber(ListedFeatureEntity, NumberEntity):
    """A number, with the source's range and step."""

    def _show(self, state) -> None:
        super()._show(state)
        if self.state_obj and self.plumbing.limits:
            low, high, step = self.plumbing.limits(self.state_obj)
            self._attr_native_min_value, self._attr_native_max_value, self._attr_native_step = low, high, step
        try:
            self._attr_native_value = None if self.source_value is None else float(self.source_value)
        except (TypeError, ValueError):
            self._attr_native_value = None

    async def async_set_native_value(self, value: float) -> None:
        await self.send(value)
