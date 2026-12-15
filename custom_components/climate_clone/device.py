"""Builds the clone's own device, linked under the source climate's device.

Inputs: hass, config entry id, the clone's name and the source climate entity id.
Output: DeviceInfo for the clone entity.
"""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, NAME


def source_device_identifier(hass: HomeAssistant, entity_id: str) -> tuple[str, str] | None:
    """One identifier of the device the source climate belongs to, for via_device."""
    entry = er.async_get(hass).async_get(entity_id)
    if not entry or not entry.device_id:
        return None
    device = dr.async_get(hass).async_get(entry.device_id)
    if not device or not device.identifiers:
        return None
    return sorted(device.identifiers)[0]


def build_device_info(hass: HomeAssistant, entry_id: str, name: str, climate_entity: str) -> DeviceInfo:
    """The clone's device: its own, sitting under the source device."""
    info = DeviceInfo(
        identifiers={(DOMAIN, entry_id)},
        name=name,
        manufacturer=NAME,
        model="Combined climate",
    )
    if via := source_device_identifier(hass, climate_entity):
        info["via_device"] = via
    return info
