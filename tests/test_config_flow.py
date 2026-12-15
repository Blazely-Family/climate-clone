"""Setup and Configure screens."""

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.climate_clone.const import DOMAIN

from .factories import CLIMATE, FAN


async def test_setup_creates_entry_with_defaults(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "Test heater", "climate_entity": CLIMATE, "fan_entity": FAN}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Test heater"
    assert result["options"]["low_percentage"] == 20
    assert result["options"]["fan_entity"] == FAN


async def test_configure_rejects_steps_out_of_order(hass: HomeAssistant):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "Test heater", "climate_entity": CLIMATE}
    )
    entry = result["result"]
    result = await hass.config_entries.options.async_init(entry.entry_id)
    bad = {
        "climate_entity": CLIMATE,
        "low_percentage": 60,
        "medium_percentage": 50,
        "high_percentage": 90,
        "offer_sleep": True,
        "offer_swing": True,
    }
    result = await hass.config_entries.options.async_configure(result["flow_id"], bad)
    assert result["errors"] == {"base": "steps_out_of_order"}
    good = {**bad, "low_percentage": 30}
    result = await hass.config_entries.options.async_configure(result["flow_id"], good)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["low_percentage"] == 30
    assert entry.options["name"] == "Test heater"
