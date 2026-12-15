"""Builds the clone's own device, linked under the source climate's device.

Inputs: hass, config entry id, the clone's name and the source climate entity id.
Output: DeviceInfo for the clone's entities.

Home Assistant 2026.12 links a child device by the parent's device id
(via_device_id); older versions take one of its identifiers (via_device,
removed in 2027.8). This uses whichever the running version has.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, NAME


def _has_via_device_id() -> bool:
    """True when this Home Assistant links devices by device id."""
    fields = getattr(DeviceInfo, "__dataclass_fields__", None) or getattr(DeviceInfo, "__annotations__", {})
    return "via_device_id" in fields


def source_device(hass: HomeAssistant, entity_id: str) -> dr.DeviceEntry | None:
    """The device the source climate belongs to, if any."""
    entry = er.async_get(hass).async_get(entity_id)
    if not entry or not entry.device_id:
        return None
    return dr.async_get(hass).async_get(entry.device_id)


def build_device_info(hass: HomeAssistant, entry_id: str, name: str, climate_entity: str) -> DeviceInfo:
    """The clone's device: its own, sitting under the source device."""
    info: dict[str, Any] = {
        "identifiers": {(DOMAIN, entry_id)},
        "name": name,
        "manufacturer": NAME,
        "model": "Combined climate",
    }
    if parent := source_device(hass, climate_entity):
        if _has_via_device_id():
            info["via_device_id"] = parent.id
        elif parent.identifiers:
            info["via_device"] = sorted(parent.identifiers)[0]
    return DeviceInfo(**info)
