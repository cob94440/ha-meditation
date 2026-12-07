"""Durée de la séance."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import UnitOfTime
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import MeditationEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DurationNumber(entry.runtime_data)])


class DurationNumber(MeditationEntity, NumberEntity, RestoreEntity):
    _attr_native_min_value = 1
    _attr_native_max_value = 60
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_icon = "mdi:timer-outline"

    def __init__(self, manager):
        super().__init__(manager, "duration", "Durée")

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last:
            try:
                self.manager.duration = int(float(last.state))
            except ValueError:
                pass

    @property
    def native_value(self):
        return self.manager.duration

    async def async_set_native_value(self, value: float) -> None:
        self.manager.duration = int(value)
        self.async_write_ha_state()
