"""Each mapper on its own: facts in, clone fields out."""

from custom_components.climate_clone.mappers.map_action import map_action
from custom_components.climate_clone.mappers.map_fan import map_fan
from custom_components.climate_clone.mappers.map_humidity import map_humidity
from custom_components.climate_clone.mappers.map_modes import map_modes
from custom_components.climate_clone.mappers.map_preset import map_preset
from custom_components.climate_clone.mappers.map_swing import map_swing
from custom_components.climate_clone.models import ClimateFacts, Facts, HumidityFacts
from custom_components.climate_clone.pipeline import build_state

from .factories import facts, heater, settings, ten_speed_fan

S = settings()


def test_modes_with_fan_add_fan_only():
    out = map_modes(facts(), S, {})
    assert out["hvac_modes"] == ["off", "fan_only", "heat"]


def test_mode_heat_wins_over_fan():
    assert map_modes(facts(heater("heat"), ten_speed_fan(on=True, pct=50)), S, {})["hvac_mode"] == "heat"


def test_mode_fan_only_when_climate_off_and_fan_running():
    assert map_modes(facts(heater("off"), ten_speed_fan(on=True, pct=50)), S, {})["hvac_mode"] == "fan_only"


def test_mode_off_when_both_off():
    assert map_modes(facts(), S, {})["hvac_mode"] == "off"


def test_mode_off_when_power_switch_off():
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50), power_on=False)
    assert map_modes(f, S, {})["hvac_mode"] == "off"


def test_modes_pass_through_without_fan():
    f = Facts(climate=heater("cool", hvac_modes=("off", "cool", "dry", "fan_only")))
    out = map_modes(f, settings(fan=None, power=None), {})
    assert out == {"hvac_modes": ["off", "cool", "dry", "fan_only"], "hvac_mode": "cool"}


def test_action_uses_climate_when_heating():
    assert map_action(facts(heater("heat", "heating")), S, {"hvac_mode": "heat"})["hvac_action"] == "heating"


def test_action_fan_when_air_moving_but_not_heating():
    f = facts(heater("heat", "idle"), ten_speed_fan(on=True, pct=50))
    assert map_action(f, S, {"hvac_mode": "heat"})["hvac_action"] == "fan"


def test_action_off_when_off():
    assert map_action(facts(), S, {"hvac_mode": "off"})["hvac_action"] == "off"


def test_fan_modes_are_standard_names():
    assert map_fan(facts(), S, {})["fan_modes"] == ["auto", "low", "medium", "high"]


def test_fan_mode_auto_from_preset():
    assert map_fan(facts(fan=ten_speed_fan(on=True, pct=40, preset="auto")), S, {})["fan_mode"] == "auto"


def test_fan_mode_nearest_step():
    assert map_fan(facts(fan=ten_speed_fan(on=True, pct=60)), S, {})["fan_mode"] == "medium"
    assert map_fan(facts(fan=ten_speed_fan(on=True, pct=10)), S, {})["fan_mode"] == "low"
    assert map_fan(facts(fan=ten_speed_fan(on=True, pct=100)), S, {})["fan_mode"] == "high"


def test_fan_mode_none_when_fan_off():
    assert map_fan(facts(fan=ten_speed_fan(on=False, pct=0)), S, {})["fan_mode"] is None


def test_fan_modes_pass_through_without_fan():
    f = Facts(climate=heater(fan_modes=("Low", "Mid", "High"), fan_mode="Mid"))
    assert map_fan(f, settings(fan=None), {}) == {"fan_modes": ["Low", "Mid", "High"], "fan_mode": "Mid"}


def test_sleep_preset_follows_fan():
    on = map_preset(facts(fan=ten_speed_fan(on=True, pct=50, preset="sleep_wind")), S, {})
    assert on == {"preset_modes": ["none", "sleep"], "preset_mode": "sleep"}
    assert map_preset(facts(fan=ten_speed_fan(on=True, pct=50)), S, {})["preset_mode"] == "none"


def test_sleep_hidden_when_turned_off_in_configure():
    assert map_preset(facts(), settings(offer_sleep=False), {})["preset_modes"] == []


def test_swing_from_oscillation():
    assert map_swing(facts(fan=ten_speed_fan(osc=True)), S, {}) == {"swing_modes": ["off", "on"], "swing_mode": "on"}


def test_swing_hidden_when_turned_off_in_configure():
    assert map_swing(facts(), settings(offer_swing=False), {})["swing_modes"] == []


def test_humidity_sensor_beats_climate():
    f = Facts(climate=ClimateFacts(current_humidity=40.0), humidity=HumidityFacts(value=55.0))
    assert map_humidity(f, S, {})["current_humidity"] == 55.0
    assert map_humidity(Facts(climate=ClimateFacts(current_humidity=40.0)), S, {})["current_humidity"] == 40.0


def test_build_state_runs_every_mapper():
    state = build_state(facts(heater("heat", "heating"), ten_speed_fan(on=True, pct=50, osc=True)), S)
    assert (state.hvac_mode, state.hvac_action, state.fan_mode, state.swing_mode) == ("heat", "heating", "medium", "on")
    assert state.target_temperature == 22.0


def test_diffused_from_reverse_direction():
    from custom_components.climate_clone.mappers.map_direction import map_direction

    assert map_direction(facts(fan=ten_speed_fan(direction="reverse")), S, {}) == {
        "diffused_offered": True,
        "diffused": True,
    }
    assert map_direction(facts(), S, {})["diffused"] is False
    assert map_direction(facts(), settings(offer_direction=False), {})["diffused_offered"] is False
