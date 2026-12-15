"""Switches on the clone device: one for each feature that lives on a switch (e.g. Diffused airflow).

Inputs: the hub's CloneState (extras[feature.key] = True / False / None).
Outputs: a switch per feature; on/off sends Command(feature.key, True/False) to the hub.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import CloneConfigEntry
from .entity import CloneFeatureEntity
from .models import Command
from .pipeline import own_entity_features


async def async_setup_entry(
    hass: HomeAssistant, entry: CloneConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """One switch per switch feature; it's unavailable while the source doesn't offer it."""
    hub = entry.runtime_data
    async_add_entities(CloneSwitch(hub, f) for f in own_entity_features("switch", hub.settings))


class CloneSwitch(CloneFeatureEntity, SwitchEntity):
    """A feature shown as on/off."""

    def _apply(self) -> None:
        super()._apply()
        self._attr_is_on = self.hub.state.extras.get(self.feature.key)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.hub.run(Command(self.feature.key, True))

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.hub.run(Command(self.feature.key, False))
