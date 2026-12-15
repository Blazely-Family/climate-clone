"""The feature list: inherit what the source offers, leave out what Configure says."""

from custom_components.climate_clone.models import Command, Facts, FanFacts
from custom_components.climate_clone.pipeline import build_state, plan

from .factories import facts, heater, settings, ten_speed_fan


def test_inherits_every_feature_the_source_offers():
    state = build_state(facts(heater("heat", "heating"), ten_speed_fan(on=True, pct=50, osc=True)), settings())
    assert state.offered == ["modes", "temperature", "fan_speed", "sleep", "swing", "diffused", "fan_speed_number"]
    assert (state.hvac_mode, state.fan_mode, state.swing_mode) == ("heat", "medium", "on")
    assert state.extras == {"diffused": False, "fan_speed_number": {"value": 5, "max": 10}}


def test_a_plain_fan_brings_only_what_it_has():
    plain = FanFacts(linked=True, available=True, is_on=True, percentage=50, percentage_step=50.0, can_set_speed=True)
    state = build_state(Facts(climate=heater(), fan=plain), settings())
    assert state.offered == ["modes", "temperature", "fan_speed"]
    assert state.swing_modes == [] and state.preset_modes == []


def test_leave_out_drops_a_feature_and_its_commands():
    s = settings(leave_out=("swing", "diffused"))
    state = build_state(facts(fan=ten_speed_fan(osc=True)), s)
    assert "swing" not in state.offered and state.swing_modes == []
    assert "diffused" not in state.extras
    assert plan(Command("swing_mode", "on"), facts(), s) == []


def test_modes_cannot_be_left_out():
    assert "modes" in build_state(facts(), settings(leave_out=("modes",))).offered
