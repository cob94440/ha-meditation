"""Boutons démarrer / arrêter."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity

from .entity import MeditationEntity


async def async_setup_entry(hass, entry, async_add_entities):
    m = entry.runtime_data
    async_add_entities([StartButton(m), StopButton(m)])


class StartButton(MeditationEntity, ButtonEntity):
    _attr_icon = "mdi:play-circle-outline"

    def __init__(self, manager):
        super().__init__(manager, "start", "Démarrer la séance")

    async def async_press(self) -> None:
        await self.manager.async_start()


class StopButton(MeditationEntity, ButtonEntity):
    _attr_icon = "mdi:stop-circle-outline"

    def __init__(self, manager):
        super().__init__(manager, "stop", "Arrêter la séance")

    async def async_press(self) -> None:
        await self.manager.async_stop()
