# Méditation guidée pour Home Assistant

Intégration personnalisée Home Assistant de méditation guidée en français (type Petit Bambou) avec synthèse vocale (TTS), sons d'ambiance MP3 intégrés, suivi de progression et carte Lovelace dédiée (www/meditation-zen-card.js).

## Installation via HACS (Dépôt personnalisé)

1. Dans HACS, ajoutez https://github.com/cob94440/ha-meditation comme dépôt personnalisé de type **Intégration**.
2. Installez **Méditation guidée** et redémarrez Home Assistant.
3. Ajoutez l'intégration depuis **Paramètres → Appareils et services → Ajouter une intégration → Méditation guidée**.
4. (Optionnel) Copiez www/meditation-zen-card.js dans /config/www/ et ajoutez /local/meditation-zen-card.js dans les ressources Lovelace.