"""Gestionnaire de séances de méditation."""
from __future__ import annotations

import asyncio
import contextlib
import logging
import time
from datetime import date, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.network import NoURLAvailableError, get_url
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    AMBIENTS,
    CONF_AMBIENT_PLAYER,
    CONF_AMBIENT_VOLUME,
    CONF_LANGUAGE,
    CONF_TTS_ENTITY,
    CONF_VOICE_PLAYER,
    DEFAULT_AMBIENT_VOLUME,
    DEFAULT_LANGUAGE,
    DOMAIN,
    EVENT_ENDED,
    EVENT_STARTED,
    MAX_SESSIONS,
    SIGNAL_UPDATE,
    STATIC_URL,
    STORAGE_KEY,
    STORAGE_VERSION,
)
from .programs import PROGRAMS

_LOGGER = logging.getLogger(__name__)

SPEECH_CHARS_PER_SEC = 12.0   # estimation de la vitesse de lecture TTS
BELL_SECONDS = 10.0           # durée approximative d'un bol
PLAYING_STATES = ("playing", "buffering")


class MeditationManager:
    """Pilote les séances et conserve l'historique."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.sessions: list[dict[str, Any]] = []
        self._task: asyncio.Task | None = None
        self._stats_cache: tuple[Any, dict[str, Any]] | None = None

        # Choix courants (restaurés par les entités select/number)
        self.program_id: str = "respiration"
        self.duration: int = 10
        self.ambient_id: str | None = None

        # État de séance
        self.running = False
        self.current_program: str | None = None
        self.target_minutes: float = 0
        self.current_text: str | None = None
        self._t0: float = 0.0

    # ------------------------------------------------------------------ config
    @property
    def config(self) -> dict[str, Any]:
        return {**self.entry.data, **self.entry.options}

    # ---------------------------------------------------------------- stockage
    async def async_load(self) -> None:
        data = await self._store.async_load()
        if data:
            self.sessions = data.get("sessions", [])

    async def _async_save(self) -> None:
        await self._store.async_save({"sessions": self.sessions[-MAX_SESSIONS:]})

    # ------------------------------------------------------------- statistiques
    @property
    def stats(self) -> dict[str, Any]:
        today = dt_util.now().date()
        key = (today, len(self.sessions))
        if self._stats_cache and self._stats_cache[0] == key:
            return self._stats_cache[1]

        per_day: dict[date, float] = {}
        last = None
        total = 0.0
        for s in self.sessions:
            start = dt_util.parse_datetime(s["start"])
            if start is None:
                continue
            d = dt_util.as_local(start).date()
            per_day[d] = per_day.get(d, 0.0) + float(s["minutes"])
            total += float(s["minutes"])
            if last is None or start > last:
                last = start

        week_start = today - timedelta(days=today.weekday())
        cursor = today if today in per_day else today - timedelta(days=1)
        streak = 0
        while cursor in per_day:
            streak += 1
            cursor -= timedelta(days=1)

        stats = {
            "minutes_today": round(per_day.get(today, 0.0), 1),
            "minutes_week": round(sum(v for d, v in per_day.items() if d >= week_start), 1),
            "streak": streak,
            "total_sessions": len(self.sessions),
            "total_minutes": round(total, 1),
            "last_session": last,
        }
        self._stats_cache = (key, stats)
        return stats

    @property
    def elapsed_minutes(self) -> float:
        if not self.running:
            return 0.0
        return round((time.monotonic() - self._t0) / 60, 1)

    def notify(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL_UPDATE.format(self.entry.entry_id))

    # ---------------------------------------------------------------- commandes
    async def async_start(
        self,
        program: str | None = None,
        duration: int | None = None,
        ambient: str | None = None,
    ) -> None:
        if self.running:
            raise HomeAssistantError("Une séance est déjà en cours.")
        program_id = program or self.program_id
        if program_id not in PROGRAMS:
            raise HomeAssistantError(f"Programme inconnu : {program_id}")
        minutes = int(duration or self.duration)
        ambient_id = self.ambient_id if ambient is None else (ambient or None)
        if ambient_id and ambient_id not in AMBIENTS.values():
            raise HomeAssistantError(f"Ambiance inconnue : {ambient_id}")
        self._url("bol_debut.mp3")  # lève une erreur claire si aucune URL n'est dispo

        self.running = True
        self.current_program = program_id
        self.target_minutes = minutes
        self.current_text = None
        self._t0 = time.monotonic()
        self._task = self.entry.async_create_background_task(
            self.hass, self._run(program_id, minutes, ambient_id), "meditation_session"
        )
        self.notify()

    async def async_stop(self) -> None:
        task = self._task
        if task and not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task

    # ------------------------------------------------------------------ outils
    def _url(self, filename: str) -> str:
        try:
            base = get_url(self.hass, prefer_external=False, allow_ip=True)
        except NoURLAvailableError as err:
            raise HomeAssistantError(
                "Aucune URL interne de Home Assistant n'est configurée "
                "(Paramètres > Système > Réseau)."
            ) from err
        return f"{base}{STATIC_URL}/{filename}"

    async def _call(self, domain: str, service: str, data: dict[str, Any]) -> None:
        await self.hass.services.async_call(domain, service, data, blocking=True)

    async def _play(self, player: str, filename: str) -> None:
        await self._call(
            "media_player",
            "play_media",
            {
                "entity_id": player,
                "media_content_id": self._url(filename),
                "media_content_type": "music",
            },
        )

    async def _wait_idle(self, player: str, max_wait: float = 180.0) -> None:
        """Attend que le lecteur ait démarré puis terminé sa lecture."""
        loop = asyncio.get_running_loop()
        start = loop.time()
        started = False
        while loop.time() - start < 10:
            st = self.hass.states.get(player)
            if st and st.state in PLAYING_STATES:
                started = True
                break
            await asyncio.sleep(0.5)
        if not started:
            return
        while loop.time() - start < max_wait:
            st = self.hass.states.get(player)
            if not st or st.state not in PLAYING_STATES:
                return
            await asyncio.sleep(0.5)

    async def _bell(self, player: str, filename: str) -> None:
        await self._play(player, filename)
        await self._wait_idle(player, max_wait=30)

    async def _say(self, text: str) -> None:
        cfg = self.config
        player = cfg[CONF_VOICE_PLAYER]
        self.current_text = text
        self.notify()
        await self._call(
            "tts",
            "speak",
            {
                "entity_id": cfg[CONF_TTS_ENTITY],
                "media_player_entity_id": player,
                "message": text,
                "language": cfg.get(CONF_LANGUAGE, DEFAULT_LANGUAGE),
                "cache": True,
            },
        )
        await self._wait_idle(player)

    async def _ticker(self) -> None:
        while True:
            await asyncio.sleep(10)
            self.notify()

    async def _ambient_loop(self, player: str, name: str) -> None:
        while True:
            await self._play(player, f"{name}.mp3")
            await self._wait_idle(player, max_wait=120)
            await asyncio.sleep(0.3)

    @staticmethod
    def _estimate(steps: list[dict]) -> float:
        return sum(len(s.get("say", "")) / SPEECH_CHARS_PER_SEC + s.get("pause", 0) for s in steps)

    # -------------------------------------------------------------- déroulement
    async def _run(self, program_id: str, minutes: int, ambient_id: str | None) -> None:
        cfg = self.config
        prog = PROGRAMS[program_id]
        voice = cfg[CONF_VOICE_PLAYER]
        ambient_player = cfg.get(CONF_AMBIENT_PLAYER)
        use_ambient = bool(ambient_id and ambient_player and ambient_player != voice)
        target = minutes * 60.0
        started = dt_util.utcnow()
        t0 = self._t0
        completed = False
        ambient_task: asyncio.Task | None = None
        ticker: asyncio.Task | None = None

        self.hass.bus.async_fire(
            EVENT_STARTED, {"program": program_id, "minutes": minutes, "ambient": ambient_id}
        )
        try:
            ticker = self.entry.async_create_background_task(
                self.hass, self._ticker(), "meditation_ticker"
            )
            if use_ambient:
                await self._call(
                    "media_player",
                    "volume_set",
                    {
                        "entity_id": ambient_player,
                        "volume_level": cfg.get(CONF_AMBIENT_VOLUME, DEFAULT_AMBIENT_VOLUME),
                    },
                )
                ambient_task = self.entry.async_create_background_task(
                    self.hass, self._ambient_loop(ambient_player, ambient_id), "meditation_ambient"
                )

            await self._bell(voice, "bol_debut.mp3")

            if "cycle" in prog:
                await self._run_steps(prog["intro"])
                outro_time = self._estimate(prog["outro"])
                cycle_time = self._estimate(prog["cycle"])
                while target - (time.monotonic() - t0) > outro_time + cycle_time + BELL_SECONDS:
                    await self._run_steps(prog["cycle"])
                await self._run_steps(prog["outro"])
            elif prog.get("steps"):
                steps = prog["steps"]
                speech = sum(len(s["say"]) / SPEECH_CHARS_PER_SEC for s in steps)
                pauses = sum(s["pause"] for s in steps)
                available = target - speech - 2 * BELL_SECONDS
                factor = max(0.25, available / pauses) if pauses else 1.0
                await self._run_steps(steps, factor)
            else:
                await asyncio.sleep(max(1.0, target - 2 * BELL_SECONDS))

            await self._bell(voice, "bol_fin.mp3")
            completed = True
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001
            _LOGGER.exception("La séance de méditation a échoué")
        finally:
            for task in (ambient_task, ticker):
                if task:
                    task.cancel()
            if not completed:
                for player in {voice, ambient_player if use_ambient else None}:
                    if player:
                        with contextlib.suppress(Exception):
                            await self._call("media_player", "media_stop", {"entity_id": player})
            elif use_ambient:
                with contextlib.suppress(Exception):
                    await self._call("media_player", "media_stop", {"entity_id": ambient_player})

            elapsed = time.monotonic() - t0
            self.running = False
            self.current_program = None
            self.current_text = None
            if elapsed >= 60:
                self.sessions.append(
                    {
                        "start": started.isoformat(),
                        "minutes": round(elapsed / 60, 1),
                        "program": program_id,
                        "completed": completed,
                    }
                )
                await self._async_save()
            self.hass.bus.async_fire(
                EVENT_ENDED,
                {
                    "program": program_id,
                    "minutes": round(elapsed / 60, 1),
                    "completed": completed,
                },
            )
            self.notify()

    async def _run_steps(self, steps: list[dict], factor: float = 1.0) -> None:
        voice = self.config[CONF_VOICE_PLAYER]
        for step in steps:
            if step.get("say"):
                await self._say(step["say"])
            if step.get("bell"):
                await self._bell(voice, "clochette.mp3")
            pause = step.get("pause", 0) * factor
            if pause > 0:
                await asyncio.sleep(pause)
