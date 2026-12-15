"""Climate Clone: one climate entity that merges a climate with its fan and power switch.

Creates the hub for each config entry, sets up the clone device's entities
(the climate, plus one entity per item in its feature list) and reloads when Configure is
saved. The work happens in hub.py and pipeline.py.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .cleanup import remove_stale_entities
from .hub import CloneHub
from .models import Settings

PLATFORMS: list[Platform] = [Platform.CLIMATE, Platform.NUMBER, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]

type CloneConfigEntry = ConfigEntry[CloneHub]


async def async_setup_entry(hass: HomeAssistant, entry: CloneConfigEntry) -> bool:
    """Start the hub and create the clone's entities."""
    hub = CloneHub(hass, entry.entry_id, Settings.from_dict({**entry.data, **entry.options}))
    hub.start()
    entry.runtime_data = hub
    entry.async_on_unload(hub.stop)
    remove_stale_entities(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: CloneConfigEntry) -> bool:
    """Remove the clone's entities."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload(hass: HomeAssistant, entry: CloneConfigEntry) -> None:
    """Configure was saved: rebuild with the new settings."""
    await hass.config_entries.async_reload(entry.entry_id)
