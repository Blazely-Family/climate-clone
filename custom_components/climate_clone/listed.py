"""Entities for the clone's feature list: each item is shown on the clone device as-is.

Inputs: one feature-list item (a config subentry: name, entity, optional attribute).
Outputs: an entity on the clone device that mirrors the item and sends changes
back to the source. The entities are added to the clone itself, not to their
item: HA lets a device belong to only one item, so adding them per item would
pull the device away from the climate entity and the other items. listed_items() tells each platform which items are its kind.
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.event import async_track_state_change_event

from .const import FEATURE_ATTRIBUTE, FEATURE_ENTITY, SUBENTRY_FEATURE
from .device import build_device_info
from .models import Settings
from .plumbing.base import Plumbing
from .plumbing.registry import find


def plumbing_for(subentry: ConfigSubentry) -> Plumbing:
    """The Plumbing for one feature-list item."""
    entity_id = subentry.data[FEATURE_ENTITY]
    return find(entity_id.split(".", 1)[0], subentry.data.get(FEATURE_ATTRIBUTE) or None)


def listed_items(entry: ConfigEntry, kind: str) -> Iterator[ConfigSubentry]:
    """The feature-list items that show as this kind of entity."""
    for sub in entry.subentries.values():
        if sub.subentry_type == SUBENTRY_FEATURE and plumbing_for(sub).kind == kind:
            yield sub


class ListedFeatureEntity(Entity):
    """Mirrors one feature-list item. Platforms add how the value is shown."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, subentry: ConfigSubentry) -> None:
        settings = Settings.from_dict({**entry.data, **entry.options})
        self.source = subentry.data[FEATURE_ENTITY]
        self.plumbing = plumbing_for(subentry)
        self._attr_name = subentry.title
        self._attr_unique_id = subentry.subentry_id
        self._attr_device_info = build_device_info(hass, entry.entry_id, settings.name, settings.climate)
        self._attr_extra_state_attributes = {
            "source_entity": self.source,
            "source_attribute": subentry.data.get(FEATURE_ATTRIBUTE) or None,
        }
        self._show(hass.states.get(self.source))

    async def async_added_to_hass(self) -> None:
        """Follow the source entity."""
        self.async_on_remove(async_track_state_change_event(self.hass, [self.source], self._on_change))

    @callback
    def _on_change(self, event: Event[EventStateChangedData]) -> None:
        self._show(event.data["new_state"])
        self.async_write_ha_state()

    def _show(self, state: State | None) -> None:
        """Copy the source's value; platforms extend this for options / limits."""
        usable = state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)
        self._attr_available = usable
        self.source_value: Any = self.plumbing.read(state) if usable else None
        self.state_obj = state if usable else None

    async def send(self, value: Any) -> None:
        """Send a change back to the source, as-is."""
        if self.plumbing.write is None:
            return
        c = self.plumbing.write(self.source, value)
        await self.hass.services.async_call(c.domain, c.service, c.data, blocking=True)
