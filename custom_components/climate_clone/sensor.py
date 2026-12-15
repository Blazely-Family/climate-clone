"""Feature-list items shown read-only (anything the clone can't change, e.g. a PM2.5 reading).

Inputs: the clone's feature-list items of kind "sensor". Outputs: one sensor each,
showing the source's value and unit as-is.
"""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .listed import ListedFeatureEntity, listed_items
from .plumbing.base import SENSOR


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    for sub in listed_items(entry, SENSOR):
        async_add_entities([ListedSensor(hass, entry, sub)], config_subentry_id=sub.subentry_id)


class ListedSensor(ListedFeatureEntity, SensorEntity):
    """The source's value, read-only."""

    def _show(self, state) -> None:
        super()._show(state)
        self._attr_native_value = self.source_value
        whole = not self._attr_extra_state_attributes.get("source_attribute")
        unit = self.state_obj.attributes.get("unit_of_measurement") if (self.state_obj and whole) else None
        self._attr_native_unit_of_measurement = unit
