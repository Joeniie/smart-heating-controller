from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_AC_CLIMATE,
    CONF_END_TIME,
    CONF_PELLET_CLIMATE,
    CONF_PELLET_STATUS_SENSOR,
    CONF_SOURCE_SENSOR,
    CONF_START_TIME,
    CONF_TARGET_TEMPERATURE,
    DEFAULT_END_TIME,
    DEFAULT_START_TIME,
    DEFAULT_TARGET_TEMPERATURE,
    DOMAIN,
)


def _time_selector() -> selector.TimeSelector:
    return selector.TimeSelector()


class SmartHeatingControllerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            await self.async_set_unique_id(user_input[CONF_SOURCE_SENSOR])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="Smart Heating Controller", data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_SENSOR, default="sensor.meterkast_smart_house_heating_pellet_recommended_source"): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Required(CONF_PELLET_CLIMATE, default="climate.pelletkachel"): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="climate")
                ),
                vol.Required(CONF_AC_CLIMATE, default="climate.air_conditioning_huiskamer"): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="climate")
                ),
                vol.Optional(CONF_PELLET_STATUS_SENSOR): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="sensor")
                ),
                vol.Required(CONF_START_TIME, default=DEFAULT_START_TIME): _time_selector(),
                vol.Required(CONF_END_TIME, default=DEFAULT_END_TIME): _time_selector(),
                vol.Required(CONF_TARGET_TEMPERATURE, default=DEFAULT_TARGET_TEMPERATURE): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=5, max=30, step=0.5, unit_of_measurement="°C", mode=selector.NumberSelectorMode.BOX)
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return SmartHeatingControllerOptionsFlow(config_entry)


class SmartHeatingControllerOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        current = {**self.config_entry.data, **self.config_entry.options}
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema(
            {
                vol.Required(CONF_START_TIME, default=current.get(CONF_START_TIME, DEFAULT_START_TIME)): _time_selector(),
                vol.Required(CONF_END_TIME, default=current.get(CONF_END_TIME, DEFAULT_END_TIME)): _time_selector(),
                vol.Required(CONF_TARGET_TEMPERATURE, default=current.get(CONF_TARGET_TEMPERATURE, DEFAULT_TARGET_TEMPERATURE)): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=5, max=30, step=0.5, unit_of_measurement="°C", mode=selector.NumberSelectorMode.BOX)
                ),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
