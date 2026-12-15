"""The feature list: any entity or attribute, from any device, shown on the clone as-is."""

from homeassistant.components.fan import FanEntityFeature
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.const import ATTR_SUPPORTED_FEATURES
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.climate_clone.const import DOMAIN
from custom_components.climate_clone.plumbing.registry import find

from .factories import CLIMATE, FAN, POWER

LOUVRE = "cover.test_shed_louvre"
PM25 = "sensor.test_pm25"


def item(title: str, entity_id: str, attribute: str | None = None) -> ConfigSubentryData:
    return ConfigSubentryData(
        subentry_type="feature", title=title, unique_id=None, data={"entity_id": entity_id, "attribute": attribute}
    )


async def setup(hass: HomeAssistant, items: list[ConfigSubentryData]) -> None:
    hass.states.async_set(CLIMATE, "off", {"hvac_modes": ["off", "heat"], "temperature": 22})
    hass.states.async_set(
        FAN,
        "on",
        {
            "oscillating": True,
            "direction": "reverse",
            "preset_mode": "sleep_wind",
            "preset_modes": ["low", "auto", "sleep_wind"],
            "percentage": 70,
            "percentage_step": 10,
            ATTR_SUPPORTED_FEATURES: FanEntityFeature.OSCILLATE | FanEntityFeature.DIRECTION,
        },
    )
    hass.states.async_set(LOUVRE, "open", {"current_tilt_position": 40})
    hass.states.async_set(PM25, "12", {"unit_of_measurement": "µg/m³"})
    hass.states.async_set(POWER, "on")
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Test heater",
        options={"name": "Test heater", "climate_entity": CLIMATE},
        subentries_data=items,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def test_registry_picks_kinds():
    assert find("fan", "oscillating").kind == "switch"
    assert find("fan", "direction").kind == "select"
    assert find("cover", "current_tilt_position").kind == "number"
    assert find("switch", None).kind == "switch"
    assert find("sensor", None).kind == "sensor"
    assert find("fan", "something_else").kind == "sensor"


async def test_each_item_shows_as_is(hass: HomeAssistant):
    await setup(
        hass,
        [
            item("Swing", FAN, "oscillating"),
            item("Direction", FAN, "direction"),
            item("Fan preset", FAN, "preset_mode"),
            item("Louvre", LOUVRE, "current_tilt_position"),
            item("PM2.5", PM25),
        ],
    )
    assert hass.states.get("switch.test_heater_swing").state == "on"
    direction = hass.states.get("select.test_heater_direction")
    assert (direction.state, direction.attributes["options"]) == ("reverse", ["forward", "reverse"])
    preset = hass.states.get("select.test_heater_fan_preset")
    assert (preset.state, preset.attributes["options"]) == ("sleep_wind", ["low", "auto", "sleep_wind"])
    assert hass.states.get("number.test_heater_louvre").state == "40.0"
    pm = hass.states.get("sensor.test_heater_pm2_5")
    assert pm.state == "12" and pm.attributes["unit_of_measurement"].endswith("g/m³")  # HA normalises the micro sign


async def test_items_follow_and_drive_their_source(hass: HomeAssistant):
    await setup(hass, [item("Swing", FAN, "oscillating"), item("Louvre", LOUVRE, "current_tilt_position")])
    hass.states.async_set(FAN, "on", {"oscillating": False})
    await hass.async_block_till_done()
    assert hass.states.get("switch.test_heater_swing").state == "off"
    osc = async_mock_service(hass, "fan", "oscillate")
    tilt = async_mock_service(hass, "cover", "set_cover_tilt_position")
    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.test_heater_swing"}, blocking=True)
    await hass.services.async_call(
        "number", "set_value", {"entity_id": "number.test_heater_louvre", "value": 75}, blocking=True
    )
    assert osc[0].data == {"entity_id": FAN, "oscillating": True}
    assert tilt[0].data == {"entity_id": LOUVRE, "tilt_position": 75}


async def test_climate_and_every_item_share_one_device(hass: HomeAssistant):
    """Several items must not pull the clone device away from each other or the climate."""
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    await setup(
        hass,
        [
            item("Swing", FAN, "oscillating"),
            item("Direction", FAN, "direction"),
            item("Fan speed", FAN, "percentage"),
            item("Power", POWER),
        ],
    )
    ids = ["switch.test_heater_swing", "select.test_heater_direction", "number.test_heater_fan_speed"]
    ids += ["switch.test_heater_power_2", "climate.test_heater_2"]  # _2: the made-up sources hold the plain ids
    ents = er.async_get(hass)
    devices = {ents.async_get(e).device_id for e in ids if ents.async_get(e)}
    assert all(hass.states.get(e) for e in ids), [e for e in ids if not hass.states.get(e)]
    assert len(devices) == 1
    device = dr.async_get(hass).async_get(devices.pop())
    assert device.name == "Test heater"


async def test_removed_item_leaves_no_entity(hass: HomeAssistant):
    from homeassistant.helpers import entity_registry as er

    await setup(hass, [item("Swing", FAN, "oscillating")])
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    sub_id = next(iter(entry.subentries))
    hass.config_entries.async_remove_subentry(entry, sub_id)
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get("switch.test_heater_swing") is None
