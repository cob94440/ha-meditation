"""Capteurs."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfTime

from .entity import MeditationEntity
from .programs import PROGRAM_NAMES

# clé, nom, unité, device_class, state_class, fonction
SENSORS = [
    ("minutes_today", "Minutes aujourd'hui", UnitOfTime.MINUTES, SensorDeviceClass.DURATION,
     SensorStateClass.MEASUREMENT, lambda s: s["minutes_today"]),
    ("minutes_week", "Minutes cette semaine", UnitOfTime.MINUTES, SensorDeviceClass.DURATION,
     SensorStateClass.MEASUREMENT, lambda s: s["minutes_week"]),
    ("streak", "Série de jours", UnitOfTime.DAYS, SensorDeviceClass.DURATION,
     SensorStateClass.MEASUREMENT, lambda s: s["streak"]),
    ("total_sessions", "Séances au total", None, None,
     SensorStateClass.TOTAL_INCREASING, lambda s: s["total_sessions"]),
    ("total_minutes", "Minutes au total", UnitOfTime.MINUTES, SensorDeviceClass.DURATION,
     SensorStateClass.TOTAL_INCREASING, lambda s: s["total_minutes"]),
    ("last_session", "Dernière séance", None, SensorDeviceClass.TIMESTAMP,
     None, lambda s: s["last_session"]),
]


async def async_setup_entry(hass, entry, async_add_entities):
    manager = entry.runtime_data
    entities = [MeditationStatSensor(manager, *spec) for spec in SENSORS]
    entities.append(MeditationStatusSensor(manager))
    async_add_entities(entities)


class MeditationStatSensor(MeditationEntity, SensorEntity):
    def __init__(self, manager, key, name, unit, device_class, state_class, fn):
        super().__init__(manager, key, name)
        self._fn = fn
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class

    @property
    def native_value(self):
        return self._fn(self.manager.stats)


class MeditationStatusSensor(MeditationEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["idle", "running"]
    _attr_icon = "mdi:meditation"

    def __init__(self, manager):
        super().__init__(manager, "status", "État")

    @property
    def native_value(self):
        return "running" if self.manager.running else "idle"

    @property
    def extra_state_attributes(self):
        m = self.manager
        return {
            "program": PROGRAM_NAMES.get(m.current_program) if m.current_program else None,
            "target_minutes": m.target_minutes if m.running else None,
            "elapsed_minutes": m.elapsed_minutes if m.running else None,
            "current_text": m.current_text,
        }
