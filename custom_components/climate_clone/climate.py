"""The clone climate entity: shows what the pipeline works out, sends commands to writers.

Inputs: the config entry's settings and state changes of the linked entities.
Outputs: one climate entity on its own device, and service calls on the
linked entities when a card, HomeKit or voice asks for a change.

It holds no device logic itself. On every change of a linked entity it runs
read_facts -> build_state; on every command it runs plan -> make the calls.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PRECISION_TENTHS
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .device import build_device_info
from .models import CloneState, Command, Settings
from .pipeline import build_state, plan, read_facts


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    """Add the one clone entity for this entry."""
    settings = Settings.from_dict({**entry.data, **entry.options})
    async_add_entities([CloneClimate(hass, entry.entry_id, settings)])


class CloneClimate(ClimateEntity):
    """One climate entity standing in for a climate + fan + power switch."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_should_poll = False
    _attr_precision = PRECISION_TENTHS

    def __init__(self, hass: HomeAssistant, entry_id: str, settings: Settings) -> None:
        self._settings = settings
        self._attr_unique_id = entry_id
        self._attr_device_info = build_device_info(hass, entry_id, settings.name, settings.climate)
        self._attr_temperature_unit = hass.config.units.temperature_unit
        self._last_on_mode: str | None = None
        self._last_fan_mode: str | None = None
        # HA reads modes and features while adding the entity, so fill them in now.
        self._apply(build_state(read_facts(hass, settings), settings))

    async def async_added_to_hass(self) -> None:
        """Start listening to every linked entity and show the first state."""
        self.async_on_remove(
            async_track_state_change_event(self.hass, self._settings.linked_entities(), self._on_source_change)
        )
        self._refresh()

    @callback
    def _on_source_change(self, event: Event[EventStateChangedData]) -> None:
        self._refresh()
        self.async_write_ha_state()

    @callback
    def _refresh(self) -> None:
        """Run the readers and mappers, then copy the result onto the entity."""
        state = build_state(read_facts(self.hass, self._settings), self._settings)
        self._apply(state)

    def _apply(self, s: CloneState) -> None:
        """Copy a CloneState onto the entity's attributes and work out its features."""
        if s.hvac_mode not in (None, HVACMode.OFF):
            self._last_on_mode = s.hvac_mode
        if s.fan_mode is not None:
            self._last_fan_mode = s.fan_mode

        self._attr_available = s.available
        self._attr_hvac_modes = [HVACMode(m) for m in s.hvac_modes if m in HVACMode._value2member_map_]
        self._attr_hvac_mode = HVACMode(s.hvac_mode) if s.hvac_mode in HVACMode._value2member_map_ else None
        self._attr_hvac_action = s.hvac_action
        self._attr_current_temperature = s.current_temperature
        self._attr_target_temperature = s.target_temperature
        self._attr_target_temperature_low = s.target_temp_low
        self._attr_target_temperature_high = s.target_temp_high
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

    async def _run(self, command: Command) -> None:
        """Plan the calls for a command and make them in order."""
        facts = read_facts(self.hass, self._settings)
        for c in plan(command, facts, self._settings):
            await self.hass.services.async_call(c.domain, c.service, c.data, blocking=True)

    # --- Commands from cards, HomeKit and voice -------------------------------

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        await self._run(Command("hvac_mode", str(hvac_mode)))

    async def async_turn_on(self) -> None:
        await self._run(Command("hvac_mode", self._last_on_mode or self._default_on_mode()))

    async def async_turn_off(self) -> None:
        await self._run(Command("hvac_mode", HVACMode.OFF))

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        await self._run(Command("fan_mode", fan_mode))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self._run(Command("preset_mode", preset_mode))

    async def async_set_swing_mode(self, swing_mode: str) -> None:
        await self._run(Command("swing_mode", swing_mode))

    async def async_set_temperature(self, **kwargs: Any) -> None:
        if (mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self._run(Command("hvac_mode", str(mode)))
        await self._run(Command("temperature", None, dict(kwargs)))

    def _default_on_mode(self) -> str:
        """First non-off mode, for turn on when it has never been on."""
        return next((str(m) for m in self.hvac_modes if m != HVACMode.OFF), str(HVACMode.OFF))
