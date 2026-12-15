"""Setup and Configure screens.

Setup asks for a name and the source climate, plus an optional fan, power
switch and humidity sensor. The clone then inherits every feature those
entities offer. Configure lets you change the entities, leave out any
feature, and set the fallback percentages behind Low / Medium / High.

"Add feature" adds an item to the clone's feature list: any entity, from any
device, or one attribute of it. It is shown on the clone device as-is.
Everything is stored in the entry's options.

Inputs: what the user types. Output: a config entry (one per clone).
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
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
    FEATURE_ATTRIBUTE,
    FEATURE_ENTITY,
    SUBENTRY_FEATURE,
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

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        """The feature list: each item is a subentry."""
        return {SUBENTRY_FEATURE: FeatureFlow}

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


WHOLE_ENTITY = "(whole entity)"


class FeatureFlow(ConfigSubentryFlow):
    """Add or edit one item of the feature list: a name, an entity, optionally one of its attributes."""

    _name: str = ""
    _entity: str = ""

    def _first_schema(self, current: dict[str, Any]) -> vol.Schema:
        return vol.Schema(
            {
                vol.Required("name", description=_suggest(current, "name")): selector.TextSelector(),
                vol.Required(FEATURE_ENTITY, description=_suggest(current, FEATURE_ENTITY)): selector.EntitySelector(),
            }
        )

    def _attribute_schema(self, current: str | None) -> vol.Schema:
        state = self.hass.states.get(self._entity)
        names = sorted(a for a in (state.attributes if state else {}) if a not in ("friendly_name", "icon"))
        return vol.Schema(
            {
                vol.Required(FEATURE_ATTRIBUTE, default=current or WHOLE_ENTITY): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=[WHOLE_ENTITY, *names], custom_value=True)
                )
            }
        )

    def _data(self, attribute: str) -> dict[str, Any]:
        return {FEATURE_ENTITY: self._entity, FEATURE_ATTRIBUTE: None if attribute == WHOLE_ENTITY else attribute}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Name the feature and pick the entity."""
        if user_input is not None:
            self._name, self._entity = user_input["name"], user_input[FEATURE_ENTITY]
            return await self.async_step_attribute()
        return self.async_show_form(step_id="user", data_schema=self._first_schema({}))

    async def async_step_attribute(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Pick the whole entity or one of its attributes."""
        if user_input is not None:
            return self.async_create_entry(title=self._name, data=self._data(user_input[FEATURE_ATTRIBUTE]))
        return self.async_show_form(step_id="attribute", data_schema=self._attribute_schema(None))

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Change an item: name and entity first."""
        sub = self._get_reconfigure_subentry()
        if user_input is not None:
            self._name, self._entity = user_input["name"], user_input[FEATURE_ENTITY]
            return await self.async_step_reconfigure_attribute()
        current = {"name": sub.title, FEATURE_ENTITY: sub.data.get(FEATURE_ENTITY)}
        return self.async_show_form(step_id="reconfigure", data_schema=self._first_schema(current))

    async def async_step_reconfigure_attribute(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        """Change an item: the attribute."""
        sub = self._get_reconfigure_subentry()
        if user_input is not None:
            data = self._data(user_input[FEATURE_ATTRIBUTE])
            return self.async_update_and_abort(self._get_entry(), sub, title=self._name, data=data)
        return self.async_show_form(
            step_id="reconfigure_attribute", data_schema=self._attribute_schema(sub.data.get(FEATURE_ATTRIBUTE))
        )
