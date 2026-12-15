"""Bases for the entities on the clone device.

CloneEntity: device info, unique id, redraw whenever the hub refreshes.
CloneFeatureEntity: an entity that stands for one feature (switch, number);
it is available only while the source offers that feature.

Inputs: the hub (and the feature). Outputs: entities subclasses fill in via _apply().
"""

from __future__ import annotations

from homeassistant.core import callback
from homeassistant.helpers.entity import Entity

from .device import build_device_info
from .features.base import Feature
from .hub import CloneHub


class CloneEntity(Entity):
    """Shared plumbing for the clone's entities."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hub: CloneHub, key: str) -> None:
        self.hub = hub
        self._attr_unique_id = hub.entry_id if key == "climate" else f"{hub.entry_id}_{key}"
        self._attr_device_info = build_device_info(hub.hass, hub.entry_id, hub.settings.name, hub.settings.climate)
        self._apply()

    async def async_added_to_hass(self) -> None:
        """Redraw whenever the hub refreshes."""
        self.async_on_remove(self.hub.add_listener(self._on_hub_update))

    @callback
    def _on_hub_update(self) -> None:
        self._apply()
        self.async_write_ha_state()

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Opt in to renaming in place (nothing to do: the hub doesn't use our id)."""
        parent = getattr(super(), "async_entity_id_changed", None)
        if parent:
            parent(old_entity_id)

    def _apply(self) -> None:
        """Copy hub.state onto the entity. Subclasses extend this."""
        self._attr_available = self.hub.state.available


class CloneFeatureEntity(CloneEntity):
    """An entity standing for one feature; available while the source offers it."""

    def __init__(self, hub: CloneHub, feature: Feature) -> None:
        self.feature = feature
        self._attr_translation_key = feature.key
        super().__init__(hub, feature.key)

    def _apply(self) -> None:
        state = self.hub.state
        self._attr_available = state.available and self.feature.key in state.offered
