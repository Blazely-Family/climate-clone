"""Numbers on the clone device: one for each feature that lives on a number (e.g. exact fan speed).

Inputs: the hub's CloneState (extras[feature.key] = {"value": n or None, "max": top}).
Outputs: a number (1..max) per feature; setting it sends Command(feature.key, n) to the hub.
"""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import CloneConfigEntry
from .entity import CloneFeatureEntity
from .models import Command
from .pipeline import own_entity_features


async def async_setup_entry(
    hass: HomeAssistant, entry: CloneConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """One number per number feature; it's unavailable while the source doesn't offer it."""
    hub = entry.runtime_data
    async_add_entities(CloneNumber(hub, f) for f in own_entity_features("number", hub.settings))


class CloneNumber(CloneFeatureEntity, NumberEntity):
    """A feature shown as a whole number from 1 to its top value."""

    _attr_native_min_value = 1
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def _apply(self) -> None:
        super()._apply()
        extra = self.hub.state.extras.get(self.feature.key) or {}
        self._attr_native_max_value = extra.get("max", 10)
        self._attr_native_value = extra.get("value")

    async def async_set_native_value(self, value: float) -> None:
        await self.hub.run(Command(self.feature.key, round(value)))
