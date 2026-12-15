"""Each feature on its own: facts in, clone fields out; a command in, planned calls out."""

from custom_components.climate_clone.features import diffused, exact_speed, fan_speed, humidity, modes, sleep, swing
from custom_components.climate_clone.models import ClimateFacts, Command, Facts, FanFacts, HumidityFacts

from .factories import CLIMATE, FAN, POWER, facts, heater, settings, ten_speed_fan

S = settings()


def calls(feature, command, f, s=S):
    writer = feature.FEATURE.writers[command.kind]
    return [
        (c.domain, c.service, {k: v for k, v in c.data.items() if k != "entity_id"}, c.data["entity_id"])
        for c in writer(command, f, s)
    ]


# --- modes -------------------------------------------------------------------


def test_modes_with_fan_add_fan_only():
    assert modes.show(facts(), S, {})["hvac_modes"] == ["off", "fan_only", "heat"]


def test_mode_heat_wins_over_fan():
    out = modes.show(facts(heater("heat", "heating"), ten_speed_fan(on=True, pct=50)), S, {})
    assert (out["hvac_mode"], out["hvac_action"]) == ("heat", "heating")


def test_mode_fan_only_when_climate_off_and_fan_running():
    out = modes.show(facts(heater("off"), ten_speed_fan(on=True, pct=50)), S, {})
    assert (out["hvac_mode"], out["hvac_action"]) == ("fan_only", "fan")


def test_mode_off_when_both_off_or_power_off():
    assert modes.show(facts(), S, {})["hvac_mode"] == "off"
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50), power_on=False)
    assert modes.show(f, S, {})["hvac_mode"] == "off"


def test_modes_pass_through_without_fan():
    f = Facts(climate=heater("cool", hvac_modes=("off", "cool", "dry", "fan_only")))
    out = modes.show(f, settings(fan=None, power=None), {})
    assert (out["hvac_modes"], out["hvac_mode"]) == (["off", "cool", "dry", "fan_only"], "cool")


def test_off_stops_heat_and_fan_but_not_power():
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50))
    assert calls(modes, Command("hvac_mode", "off"), f) == [
        ("climate", "set_hvac_mode", {"hvac_mode": "off"}, CLIMATE),
        ("fan", "turn_off", {}, FAN),
    ]


def test_heat_from_off_with_power_off_powers_up_first():
    f = facts(heater("off"), ten_speed_fan(on=False), power_on=False)
    assert calls(modes, Command("hvac_mode", "heat"), f) == [
        ("switch", "turn_on", {}, POWER),
        ("climate", "set_hvac_mode", {"hvac_mode": "heat"}, CLIMATE),
        ("fan", "turn_on", {}, FAN),
    ]


def test_fan_only_from_heat_turns_heat_off_and_keeps_fan():
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50))
    assert calls(modes, Command("hvac_mode", "fan_only"), f) == [
        ("climate", "set_hvac_mode", {"hvac_mode": "off"}, CLIMATE)
    ]


# --- fan speeds --------------------------------------------------------------


def test_fan_speeds_use_standard_names():
    assert fan_speed.show(facts(), S, {})["fan_modes"] == ["auto", "low", "medium", "high"]


def test_fan_speed_reads_fans_own_preset_first():
    assert fan_speed.show(facts(fan=ten_speed_fan(on=True, pct=20, preset="low")), S, {})["fan_mode"] == "low"
    assert fan_speed.show(facts(fan=ten_speed_fan(on=True, pct=40, preset="auto")), S, {})["fan_mode"] == "auto"


def test_fan_speed_falls_back_to_nearest_step():
    assert fan_speed.show(facts(fan=ten_speed_fan(on=True, pct=60)), S, {})["fan_mode"] == "medium"
    assert fan_speed.show(facts(fan=ten_speed_fan(on=False, pct=0)), S, {})["fan_mode"] is None


def test_fan_speed_uses_fans_own_presets():
    assert calls(fan_speed, Command("fan_mode", "high"), facts()) == [
        ("fan", "set_preset_mode", {"preset_mode": "high"}, FAN)
    ]
    assert calls(fan_speed, Command("fan_mode", "auto"), facts()) == [
        ("fan", "set_preset_mode", {"preset_mode": "auto"}, FAN)
    ]


def test_fan_speed_falls_back_to_percentage_without_presets():
    f = facts(fan=ten_speed_fan(presets=()))
    assert fan_speed.show(f, S, {})["fan_modes"] == ["low", "medium", "high"]
    assert calls(fan_speed, Command("fan_mode", "low"), f) == [("fan", "set_percentage", {"percentage": 20}, FAN)]


def test_fan_speeds_pass_through_without_fan():
    f = Facts(climate=heater(fan_modes=("Low", "Mid", "High"), fan_mode="Mid"))
    assert fan_speed.show(f, settings(fan=None), {}) == {"fan_modes": ["Low", "Mid", "High"], "fan_mode": "Mid"}


# --- sleep, swing, diffused, exact speed, humidity --------------------------


def test_sleep_follows_fan_and_turns_off_cleanly():
    f = facts(fan=ten_speed_fan(on=True, pct=50, preset="sleep_wind"))
    assert sleep.show(f, S, {}) == {"preset_modes": ["none", "sleep"], "preset_mode": "sleep"}
    assert calls(sleep, Command("preset_mode", "sleep"), facts()) == [
        ("fan", "set_preset_mode", {"preset_mode": "sleep_wind"}, FAN)
    ]
    assert calls(sleep, Command("preset_mode", "none"), f) == [
        ("fan", "set_preset_mode", {"preset_mode": "medium"}, FAN),
        ("fan", "set_percentage", {"percentage": 50}, FAN),
    ]


def test_sleep_only_offered_when_fan_has_it():
    assert not sleep.FEATURE.detect(facts(fan=ten_speed_fan(presets=("auto",))))


def test_swing_from_oscillation():
    assert swing.show(facts(fan=ten_speed_fan(osc=True)), S, {}) == {"swing_modes": ["off", "on"], "swing_mode": "on"}
    assert calls(swing, Command("swing_mode", "on"), facts()) == [("fan", "oscillate", {"oscillating": True}, FAN)]


def test_diffused_from_reverse_direction():
    assert diffused.show(facts(fan=ten_speed_fan(direction="reverse")), S, {}) == {"diffused": True}
    assert calls(diffused, Command("diffused", False), facts()) == [
        ("fan", "set_direction", {"direction": "forward"}, FAN)
    ]
    assert not diffused.FEATURE.detect(facts(fan=FanFacts(linked=True, available=True)))


def test_exact_speed_as_number():
    f = facts(fan=ten_speed_fan(on=True, pct=70))
    assert exact_speed.show(f, S, {}) == {"fan_speed_number": {"value": 7, "max": 10}}
    assert calls(exact_speed, Command("fan_speed_number", 3), f) == [("fan", "set_percentage", {"percentage": 30}, FAN)]


def test_humidity_sensor_beats_climate():
    f = Facts(climate=ClimateFacts(current_humidity=40.0), humidity=HumidityFacts(value=55.0))
    assert humidity.show(f, S, {})["current_humidity"] == 55.0
