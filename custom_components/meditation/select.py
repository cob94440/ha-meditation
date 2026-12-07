"""Choix du programme et de l'ambiance."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.helpers.restore_state import RestoreEntity

from .const import AMBIENTS
from .entity import MeditationEntity
from .programs import NAME_TO_ID, PROGRAM_NAMES


async def async_setup_entry(hass, entry, async_add_entities):
    m = entry.runtime_data
    async_add_entities([ProgramSelect(m), AmbientSelect(m)])


class ProgramSelect(MeditationEntity, SelectEntity, RestoreEntity):
    _attr_icon = "mdi:format-list-bulleted"

    def __init__(self, manager):
        super().__init__(manager, "program", "Programme")
        self._attr_options = list(PROGRAM_NAMES.values())

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in NAME_TO_ID:
            self.manager.program_id = NAME_TO_ID[last.state]

    @property
    def current_option(self):
        return PROGRAM_NAMES[self.manager.program_id]

    async def async_select_option(self, option: str) -> None:
        self.manager.program_id = NAME_TO_ID[option]
        self.async_write_ha_state()


class AmbientSelect(MeditationEntity, SelectEntity, RestoreEntity):
    _attr_icon = "mdi:waves"

    def __init__(self, manager):
        super().__init__(manager, "ambient", "Ambiance")
        self._attr_options = list(AMBIENTS)

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state in AMBIENTS:
            self.manager.ambient_id = AMBIENTS[last.state]

    @property
    def current_option(self):
        for label, ident in AMBIENTS.items():
            if ident == self.manager.ambient_id:
                return label
        return "Aucune"

    async def async_select_option(self, option: str) -> None:
        self.manager.ambient_id = AMBIENTS[option]
        self.async_write_ha_state()
