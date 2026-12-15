"""The clone climate entity: shows the hub's CloneState, sends commands to the hub.

Inputs: the hub (which listens to the linked entities and runs the pipeline).
Outputs: one climate entity on the clone device; commands from cards, HomeKit
and voice become Commands for the hub's writers.

It holds no device logic itself.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import PRECISION_TENTHS
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import CloneConfigEntry
from .entity import CloneEntity
from .hub import CloneHub
from .models import Command

# Home Assistant 2026.12 renamed the temperature attributes to _attr_native_*
# (the old names stop working in 2027.11). Use whichever this version has.
_TEMP_PREFIX = "_attr_native_" if hasattr(ClimateEntity, "native_current_temperature") else "_attr_"


async def async_setup_entry(
    hass: HomeAssistant, entry: CloneConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the one clone climate entity for this entry."""
    async_add_entities([CloneClimate(entry.runtime_data)])


class CloneClimate(CloneEntity, ClimateEntity):
    """One climate entity standing in for a climate + fan + power switch."""

    # Note: every climate field comes from the hub's CloneState, which only the
    # features in pipeline.FEATURES fill in. A feature the source doesn't
    # offer leaves its fields empty, and its feature flag off below.

    _attr_name = None
    _attr_precision = PRECISION_TENTHS

    def __init__(self, hub: CloneHub) -> None:
        setattr(self, f"{_TEMP_PREFIX}temperature_unit", hub.hass.config.units.temperature_unit)
        self._last_on_mode: str | None = None
        self._last_fan_mode: str | None = None
        super().__init__(hub, "climate")

    def _apply(self) -> None:
        """Copy the hub's CloneState onto the entity's attributes and work out its features."""
        s = self.hub.state
        if s.hvac_mode not in (None, HVACMode.OFF):
            self._last_on_mode = s.hvac_mode
        if s.fan_mode is not None:
            self._last_fan_mode = s.fan_mode

        self._attr_available = s.available
        self._attr_hvac_modes = [HVACMode(m) for m in s.hvac_modes if m in HVACMode._value2member_map_]
        self._attr_hvac_mode = HVACMode(s.hvac_mode) if s.hvac_mode in HVACMode._value2member_map_ else None
        self._attr_hvac_action = s.hvac_action
        setattr(self, f"{_TEMP_PREFIX}current_temperature", s.current_temperature)
        setattr(self, f"{_TEMP_PREFIX}target_temperature", s.target_temperature)
        setattr(self, f"{_TEMP_PREFIX}target_temperature_low", s.target_temp_low)
        setattr(self, f"{_TEMP_PREFIX}target_temperature_high", s.target_temp_high)
        if s.min_temp is not None:
            self._attr_min_temp = s.min_temp
        if s.max_temp is not None:
            self._attr_max_temp = s.max_temp
        self._attr_target_temperature_step = s.target_temp_step
        self._attr_current_humidity = s.current_humidity
        self._attr_fan_modes = s.fan_modes or None
        self._attr_fan_mode = s.fan_mode or (self._last_fan_mode if s.fan_modes else None)
        self._attr_swing_modes = s.swing_modes or None
        self._attr_swing_mode = s.swing_mode
        self._attr_preset_modes = s.preset_modes or None
        self._attr_preset_mode = s.preset_mode

        features = ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON
        if s.target_temp_low is not None and s.target_temp_high is not None:
            features |= ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
        if s.target_temperature is not None or s.max_temp is not None:
            features |= ClimateEntityFeature.TARGET_TEMPERATURE
        if s.fan_modes:
            features |= ClimateEntityFeature.FAN_MODE
        if s.swing_modes:
            features |= ClimateEntityFeature.SWING_MODE
        if s.preset_modes:
            features |= ClimateEntityFeature.PRESET_MODE
        self._attr_supported_features = features

    # --- Commands from cards, HomeKit and voice -------------------------------

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        await self.hub.run(Command("hvac_mode", str(hvac_mode)))

    async def async_turn_on(self) -> None:
        await self.hub.run(Command("hvac_mode", self._last_on_mode or self._default_on_mode()))

    async def async_turn_off(self) -> None:
        await self.hub.run(Command("hvac_mode", HVACMode.OFF))

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self.hub.run(Command("fan_mode", fan_mode))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self.hub.run(Command("preset_mode", preset_mode))

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        await self.hub.run(Command("swing_mode", swing_mode))

    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self.hub.run(Command("hvac_mode", str(mode)))
        await self.hub.run(Command("temperature", None, dict(kwargs)))

    def _default_on_mode(self) -> str:
        """First non-off mode, for turn on when it has never been on."""
        return next((str(m) for m in self.hvac_modes if m != HVACMode.OFF), str(HVACMode.OFF))
