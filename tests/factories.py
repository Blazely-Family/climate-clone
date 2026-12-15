"""Builders for made-up facts and settings, so tests read like sentences."""

from custom_components.climate_clone.models import ClimateFacts, Facts, FanFacts, PowerFacts, Settings

CLIMATE = "climate.test_heater"
FAN = "fan.test_heater"
POWER = "switch.test_heater_power"


def settings(**kw) -> Settings:
    base = {"name": "Test heater", "climate": CLIMATE, "fan": FAN, "power": POWER}
    base.update(kw)
    return Settings(**base)


def heater(mode: str = "off", action: str | None = None, **kw) -> ClimateFacts:
    base = {
        "available": True,
        "hvac_mode": mode,
        "hvac_modes": ("off", "heat"),
        "hvac_action": action,
        "current_temperature": 19.5,
        "target_temperature": 22.0,
        "min_temp": 1.0,
        "max_temp": 37.0,
    }
    base.update(kw)
    return ClimateFacts(**base)


def ten_speed_fan(
    presets: tuple[str, ...] = ("low", "medium", "high", "auto", "sleep_wind"),
    *,
    on: bool = False,
    pct: int | None = None,
    preset: str | None = None,
    osc: bool = False,
    direction: str = "forward",
) -> FanFacts:
    return FanFacts(
        linked=True,
        available=True,
        is_on=on,
        percentage=pct,
        percentage_step=10.0,
        preset_mode=preset,
        preset_modes=presets,
        can_set_speed=True,
        can_oscillate=True,
        oscillating=osc,
        can_set_direction=True,
        direction=direction,
    )


def facts(climate=None, fan=None, power_on: bool | None = True) -> Facts:
    return Facts(
        climate=climate or heater(),
        fan=fan or ten_speed_fan(),
        power=PowerFacts(linked=True, is_on=power_on),
    )
