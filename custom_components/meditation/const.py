"""Constantes de l'intégration Méditation guidée."""

DOMAIN = "meditation"

CONF_VOICE_PLAYER = "voice_player"
CONF_AMBIENT_PLAYER = "ambient_player"
CONF_TTS_ENTITY = "tts_entity"
CONF_LANGUAGE = "language"
CONF_AMBIENT_VOLUME = "ambient_volume"

DEFAULT_LANGUAGE = "fr_FR"
DEFAULT_AMBIENT_VOLUME = 0.25

STATIC_URL = "/meditation_static"
STORAGE_KEY = "meditation.sessions"
STORAGE_VERSION = 1
MAX_SESSIONS = 2000

EVENT_STARTED = "meditation_session_started"
EVENT_ENDED = "meditation_session_ended"
SIGNAL_UPDATE = "meditation_update_{}"

# libellé -> fichier (None = pas d'ambiance)
AMBIENTS: dict[str, str | None] = {
    "Aucune": None,
    "Pluie": "pluie",
    "Océan": "ocean",
    "Forêt": "foret",
    "Bol tibétain (drone)": "drone",
}
