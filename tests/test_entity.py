"""The clone running inside Home Assistant, with made-up source entities."""

from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.components.fan import FanEntityFeature
from homeassistant.const import ATTR_SUPPORTED_FEATURES
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.climate_clone.const import DOMAIN

from .factories import CLIMATE, FAN, POWER

FAN_FEATURES = (
    FanEntityFeature.SET_SPEED | FanEntityFeature.OSCILLATE | FanEntityFeature.PRESET_MODE | FanEntityFeature.DIRECTION
)
CLIMATE_FEATURES = (
    ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
)


def set_sources(
    hass: HomeAssistant, climate="off", fan="off", pct=0, preset=None, osc=False, power="on", direction="forward"
):
    hass.states.async_set(
        CLIMATE,
        climate,
        {
            "hvac_modes": ["off", "heat"],
            "current_temperature": 19.5,
            "temperature": 22,
            "min_temp": 1,
            "max_temp": 37,
            ATTR_SUPPORTED_FEATURES: CLIMATE_FEATURES,
        },
    )
    hass.states.async_set(
        FAN,
        fan,
        {
            "percentage": pct,
            "percentage_step": 10,
            "preset_mode": preset,
            "preset_modes": ["low", "medium", "high", "auto", "sleep_wind"],
            "oscillating": osc,
            "direction": direction,
            ATTR_SUPPORTED_FEATURES: FAN_FEATURES,
        },
    )
    hass.states.async_set(POWER, power)


async def setup_clone(hass: HomeAssistant) -> str:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Test heater",
        data={},
        options={"name": "Test heater", "climate_entity": CLIMATE, "fan_entity": FAN, "power_entity": POWER},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return "climate.test_heater_2"


async def test_shows_one_combined_entity(hass: HomeAssistant):
    set_sources(hass, climate="heat", fan="on", pct=50, osc=True)
    entity_id = await setup_clone(hass)
    state = hass.states.get(entity_id)
    assert state is not None, hass.states.async_entity_ids("climate")
    assert state.state == "heat"
    assert state.attributes["hvac_modes"] == ["off", "fan_only", "heat"]
    assert state.attributes["fan_modes"] == ["auto", "low", "medium", "high"]
    assert state.attributes["fan_mode"] == "medium"
    assert state.attributes["swing_modes"] == ["off", "on"]
    assert state.attributes["swing_mode"] == "on"
    assert state.attributes["preset_modes"] == ["none", "sleep"]
    assert state.attributes["temperature"] == 22


async def test_follows_source_changes(hass: HomeAssistant):
    set_sources(hass)
    entity_id = await setup_clone(hass)
    assert hass.states.get(entity_id).state == "off"
    set_sources(hass, fan="on", pct=90)
    await hass.async_block_till_done()
    state = hass.states.get(entity_id)
    assert state.state == "fan_only"
    assert state.attributes["fan_mode"] == "high"  # nearest step to 90%


async def test_commands_reach_the_sources(hass: HomeAssistant):
    """Fan services are mocked; climate ones can't be, as the clone itself is a climate (writer tests cover those)."""
    set_sources(hass, climate="heat", fan="on", pct=50)
    entity_id = await setup_clone(hass)
    preset_calls = async_mock_service(hass, "fan", "set_preset_mode")
    osc_calls = async_mock_service(hass, "fan", "oscillate")
    await hass.services.async_call(
        "climate", "set_fan_mode", {"entity_id": entity_id, "fan_mode": "low"}, blocking=True
    )
    await hass.services.async_call(
        "climate", "set_swing_mode", {"entity_id": entity_id, "swing_mode": "on"}, blocking=True
    )
    assert preset_calls[0].data == {"entity_id": FAN, "preset_mode": "low"}
    assert osc_calls[0].data == {"entity_id": FAN, "oscillating": True}


async def test_diffused_switch_follows_and_drives_direction(hass: HomeAssistant):
    set_sources(hass, fan="on", pct=50, direction="reverse")
    await setup_clone(hass)
    switch_id = next(e for e in hass.states.async_entity_ids("switch") if e.endswith("diffused_airflow"))
    assert hass.states.get(switch_id).state == "on"
    set_sources(hass, fan="on", pct=50, direction="forward")
    await hass.async_block_till_done()
    assert hass.states.get(switch_id).state == "off"
    direction_calls = async_mock_service(hass, "fan", "set_direction")
    await hass.services.async_call("switch", "turn_on", {"entity_id": switch_id}, blocking=True)
    assert direction_calls[0].data == {"entity_id": FAN, "direction": "reverse"}


async def test_clone_device_sits_under_source_device(hass: HomeAssistant):
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    source_entry = MockConfigEntry(domain="test")
    source_entry.add_to_hass(hass)
    parent = dr.async_get(hass).async_get_or_create(
        config_entry_id=source_entry.entry_id, identifiers={("test", "heater")}
    )
    er.async_get(hass).async_get_or_create(
        "climate", "test", "heater", device_id=parent.id, suggested_object_id="test_heater"
    )
    set_sources(hass)
    await setup_clone(hass)
    clone = dr.async_get(hass).async_get_device(
        identifiers={(DOMAIN, hass.config_entries.async_entries(DOMAIN)[0].entry_id)}
    )
    assert clone is not None and clone.via_device_id == parent.id


async def test_exact_speed_number(hass: HomeAssistant):
    set_sources(hass, fan="on", pct=70)
    await setup_clone(hass)
    number_id = next(e for e in hass.states.async_entity_ids("number") if e.endswith("fan_speed"))
    state = hass.states.get(number_id)
    assert (state.state, state.attributes["max"]) == ("7", 10)
    pct_calls = async_mock_service(hass, "fan", "set_percentage")
    await hass.services.async_call("number", "set_value", {"entity_id": number_id, "value": 3}, blocking=True)
    assert pct_calls[0].data == {"entity_id": FAN, "percentage": 30}
