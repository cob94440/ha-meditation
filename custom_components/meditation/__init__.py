"""Intégration Méditation guidée."""
from __future__ import annotations

import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, STATIC_URL
from .manager import MeditationManager

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.SELECT, Platform.NUMBER, Platform.BUTTON]

SERVICE_START = "start_session"
SERVICE_STOP = "stop_session"

START_SCHEMA = vol.Schema(
    {
        vol.Optional("program"): cv.string,
        vol.Optional("duration"): vol.All(vol.Coerce(int), vol.Range(min=1, max=120)),
        vol.Optional("ambient"): vol.Any(None, cv.string),
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    manager = MeditationManager(hass, entry)
    await manager.async_load()
    entry.runtime_data = manager

    # Sert les fichiers audio aux lecteurs multimédia
    if not hass.data.get(f"{DOMAIN}_static"):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "sounds"), False)]
        )
        hass.data[f"{DOMAIN}_static"] = True

    async def _start(call: ServiceCall) -> None:
        await manager.async_start(
            call.data.get("program"), call.data.get("duration"), call.data.get("ambient")
        )

    async def _stop(call: ServiceCall) -> None:
        await manager.async_stop()

    hass.services.async_register(DOMAIN, SERVICE_START, _start, schema=START_SCHEMA)
    hass.services.async_register(DOMAIN, SERVICE_STOP, _stop)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    await entry.runtime_data.async_stop()
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.services.async_remove(DOMAIN, SERVICE_START)
        hass.services.async_remove(DOMAIN, SERVICE_STOP)
    return unload_ok
