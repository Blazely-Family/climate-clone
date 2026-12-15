"""Setup and Configure screens.

Setup asks for a name and the source climate, plus an optional fan, power
switch and humidity sensor. The clone then inherits every feature those
entities offer. Configure lets you change the entities, leave out any
feature, and set the fallback percentages behind Low / Medium / High.
Everything is stored in the entry's options.

Inputs: what the user types. Output: a config entry (one per clone).
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CLIMATE,
    CONF_FAN,
    CONF_HIGH,
    CONF_HUMIDITY,
    CONF_LEAVE_OUT,
    CONF_LOW,
    CONF_MEDIUM,
    CONF_NAME,
    CONF_POWER,
    DEFAULT_HIGH,
    DEFAULT_LOW,
    DEFAULT_MEDIUM,
    DOMAIN,
)
from .pipeline import FEATURES


def _suggest(current: dict[str, Any], key: str) -> dict[str, Any]:
    """Pre-fill a field with what is stored, leaving it clearable."""
    val = current.get(key)
    return {"suggested_value": val} if val not in (None, "") else {}


def _entities_schema(current: dict[str, Any], with_name: bool) -> dict[Any, Any]:
    """The entity pickers, shared by setup and Configure."""
    fields: dict[Any, Any] = {}
    if with_name:
        fields[vol.Required(CONF_NAME, description=_suggest(current, CONF_NAME))] = selector.TextSelector()
    fields[vol.Required(CONF_CLIMATE, description=_suggest(current, CONF_CLIMATE))] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="climate")
    )
    fields[vol.Optional(CONF_FAN, description=_suggest(current, CONF_FAN))] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="fan")
    )
    fields[vol.Optional(CONF_POWER, description=_suggest(current, CONF_POWER))] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="switch")
    )
    fields[vol.Optional(CONF_HUMIDITY, description=_suggest(current, CONF_HUMIDITY))] = selector.EntitySelector(
        selector.EntitySelectorConfig(domain="sensor", device_class="humidity")
    )
    return fields


def _tuning_schema(current: dict[str, Any]) -> dict[Any, Any]:
    """Features to leave out, and the fallback Low / Medium / High percentages."""
    pct = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=1, max=100, step=1, unit_of_measurement="%", mode=selector.NumberSelectorMode.BOX
        )
    )
    choices = [selector.SelectOptionDict(value=f.key, label=f.title) for f in FEATURES if not f.always]
    return {
        vol.Optional(CONF_LEAVE_OUT, default=list(current.get(CONF_LEAVE_OUT) or [])): selector.SelectSelector(
            selector.SelectSelectorConfig(options=choices, multiple=True, mode=selector.SelectSelectorMode.LIST)
        ),
        vol.Required(CONF_LOW, default=current.get(CONF_LOW, DEFAULT_LOW)): pct,
        vol.Required(CONF_MEDIUM, default=current.get(CONF_MEDIUM, DEFAULT_MEDIUM)): pct,
        vol.Required(CONF_HIGH, default=current.get(CONF_HIGH, DEFAULT_HIGH)): pct,
    }


def _check_steps(user_input: dict[str, Any]) -> dict[str, str]:
    """Low must be below Medium, and Medium below High."""
    low, med, high = (
        int(user_input.get(k, d))
        for k, d in ((CONF_LOW, DEFAULT_LOW), (CONF_MEDIUM, DEFAULT_MEDIUM), (CONF_HIGH, DEFAULT_HIGH))
    )
    return {} if low < med < high else {"base": "steps_out_of_order"}


def _ints(user_input: dict[str, Any]) -> dict[str, Any]:
    """Store the percentages as whole numbers."""
    out = dict(user_input)
    for key in (CONF_LOW, CONF_MEDIUM, CONF_HIGH):
        if key in out:
            out[key] = int(out[key])
    return out


class ClimateCloneConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a clone."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Pick the name and the entities to merge."""
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_CLIMATE])
            self._abort_if_unique_id_configured()
            options = {CONF_LOW: DEFAULT_LOW, CONF_MEDIUM: DEFAULT_MEDIUM, CONF_HIGH: DEFAULT_HIGH, **user_input}
            return self.async_create_entry(title=user_input[CONF_NAME], data={}, options=options)
        return self.async_show_form(step_id="user", data_schema=vol.Schema(_entities_schema({}, with_name=True)))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return ClimateCloneOptionsFlow()


class ClimateCloneOptionsFlow(OptionsFlow):
    """Configure an existing clone."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the linked entities and the tuning."""
        current = dict(self.config_entry.options)
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _check_steps(user_input)
            if not errors:
                keep = {CONF_NAME: current.get(CONF_NAME, self.config_entry.title)}
                return self.async_create_entry(data={**keep, **_ints(user_input)})
            current.update(user_input)
        schema = {**_entities_schema(current, with_name=False), **_tuning_schema(current)}
        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema), errors=errors)
