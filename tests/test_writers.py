"""Each writer on its own: a command in, planned service calls out."""

from custom_components.climate_clone.models import Command, Facts
from custom_components.climate_clone.pipeline import plan
from custom_components.climate_clone.shared.speed_steps import step_percentage

from .factories import CLIMATE, FAN, POWER, facts, heater, settings, ten_speed_fan

S = settings()


def calls(command, f, s=S):
    return [
        (c.domain, c.service, {k: v for k, v in c.data.items() if k != "entity_id"}, c.data["entity_id"])
        for c in plan(command, f, s)
    ]


def test_off_stops_heat_and_fan_but_not_power():
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50))
    assert calls(Command("hvac_mode", "off"), f) == [
        ("climate", "set_hvac_mode", {"hvac_mode": "off"}, CLIMATE),
        ("fan", "turn_off", {}, FAN),
    ]


def test_fan_only_from_heat_turns_heat_off_and_keeps_fan():
    f = facts(heater("heat"), ten_speed_fan(on=True, pct=50))
    assert calls(Command("hvac_mode", "fan_only"), f) == [("climate", "set_hvac_mode", {"hvac_mode": "off"}, CLIMATE)]


def test_heat_from_off_with_power_off_powers_up_first():
    f = facts(heater("off"), ten_speed_fan(on=False), power_on=False)
    assert calls(Command("hvac_mode", "heat"), f) == [
        ("switch", "turn_on", {}, POWER),
        ("climate", "set_hvac_mode", {"hvac_mode": "heat"}, CLIMATE),
        ("fan", "turn_on", {}, FAN),
    ]


def test_mode_passes_through_without_fan():
    f = Facts(climate=heater("off"))
    assert calls(Command("hvac_mode", "cool"), f, settings(fan=None, power=None)) == [
        ("climate", "set_hvac_mode", {"hvac_mode": "cool"}, CLIMATE)
    ]


def test_fan_auto_uses_fan_preset():
    assert calls(Command("fan_mode", "auto"), facts()) == [("fan", "set_preset_mode", {"preset_mode": "auto"}, FAN)]


def test_fan_steps_send_percentages():
    assert calls(Command("fan_mode", "low"), facts()) == [("fan", "set_percentage", {"percentage": 20}, FAN)]
    assert calls(Command("fan_mode", "high"), facts()) == [("fan", "set_percentage", {"percentage": 90}, FAN)]


def test_step_percentage_snaps_to_real_speed():
    assert step_percentage("medium", settings(medium=47), 10.0) == 50
    assert step_percentage("low", settings(low=1), 10.0) == 10


def test_sleep_on_uses_fans_own_name():
    assert calls(Command("preset_mode", "sleep"), facts()) == [
        ("fan", "set_preset_mode", {"preset_mode": "sleep_wind"}, FAN)
    ]


def test_sleep_off_restores_speed():
    f = facts(fan=ten_speed_fan(on=True, pct=50, preset="sleep_wind"))
    assert calls(Command("preset_mode", "none"), f) == [
        ("fan", "set_preset_mode", {"preset_mode": "medium"}, FAN),
        ("fan", "set_percentage", {"percentage": 50}, FAN),
    ]


def test_swing_maps_to_oscillate():
    assert calls(Command("swing_mode", "on"), facts()) == [("fan", "oscillate", {"oscillating": True}, FAN)]
    assert calls(Command("swing_mode", "off"), facts()) == [("fan", "oscillate", {"oscillating": False}, FAN)]


def test_temperature_goes_to_climate():
    assert calls(Command("temperature", None, {"temperature": 23}), facts()) == [
        ("climate", "set_temperature", {"temperature": 23}, CLIMATE)
    ]


def test_diffused_sets_fan_direction():
    assert calls(Command("diffused", True), facts()) == [("fan", "set_direction", {"direction": "reverse"}, FAN)]
    assert calls(Command("diffused", False), facts()) == [("fan", "set_direction", {"direction": "forward"}, FAN)]
