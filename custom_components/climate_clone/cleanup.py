"""Removes entities left behind when an item is taken off the feature list.

The feature list's entities belong to the clone itself (not to the item), so
the clone device stays one device. That means HA doesn't remove an item's
entity when the item is deleted; this does, on every setup.

Inputs: hass and the config entry. Output: stale entity registry entries removed.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er


@callback
def remove_stale_entities(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Keep the climate entity and one entity per current feature-list item; drop the rest."""
    keep = {entry.entry_id, *entry.subentries}
    registry = er.async_get(hass)
    for ent in er.async_entries_for_config_entry(registry, entry.entry_id):
        if ent.unique_id not in keep:
            registry.async_remove(ent.entity_id)
