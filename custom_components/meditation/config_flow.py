"""Configuration via l'interface."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_AMBIENT_PLAYER,
    CONF_AMBIENT_VOLUME,
    CONF_LANGUAGE,
    CONF_TTS_ENTITY,
    CONF_VOICE_PLAYER,
    DEFAULT_AMBIENT_VOLUME,
    DEFAULT_LANGUAGE,
    DOMAIN,
)


def _schema(d: dict[str, Any]) -> vol.Schema:
    player = selector.EntitySelector(selector.EntitySelectorConfig(domain="media_player"))
    return vol.Schema(
        {
            vol.Required(CONF_VOICE_PLAYER, description={"suggested_value": d.get(CONF_VOICE_PLAYER)}): player,
            vol.Optional(CONF_AMBIENT_PLAYER, description={"suggested_value": d.get(CONF_AMBIENT_PLAYER)}): player,
            vol.Required(CONF_TTS_ENTITY, description={"suggested_value": d.get(CONF_TTS_ENTITY)}): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="tts")
            ),
            vol.Required(CONF_LANGUAGE, default=d.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)): str,
            vol.Required(
                CONF_AMBIENT_VOLUME, default=d.get(CONF_AMBIENT_VOLUME, DEFAULT_AMBIENT_VOLUME)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0.05, max=1, step=0.05, mode=selector.NumberSelectorMode.SLIDER)
            ),
        }
    )


class MeditationConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Méditation guidée", data=user_input)
        return self.async_show_form(step_id="user", data_schema=_schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return MeditationOptionsFlow()


class MeditationOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(step_id="init", data_schema=_schema(current))
