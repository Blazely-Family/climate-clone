"""Feature-list items shown as selects (e.g. a fan's direction or presets, a climate's swing).

Inputs: the clone's feature-list items of kind "select". Outputs: one select each,
with the source's own options and value.
"""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .listed import ListedFeatureEntity, listed_items
from .plumbing.base import SELECT


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    for sub in listed_items(entry, SELECT):
        async_add_entities([ListedSelect(hass, entry, sub)], config_subentry_id=sub.subentry_id)


class ListedSelect(ListedFeatureEntity, SelectEntity):
    """A choice, with the source's options."""

    def _show(self, state) -> None:
        super()._show(state)
        options = self.plumbing.options(self.state_obj) if self.state_obj and self.plumbing.options else []
        self._attr_options = options or ([str(self.source_value)] if self.source_value is not None else [])
        self._attr_current_option = None if self.source_value is None else str(self.source_value)

    async def async_select_option(self, option: str) -> None:
        await self.send(option)
