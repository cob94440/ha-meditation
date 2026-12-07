"""Programmes de méditation (textes lus par le TTS de Home Assistant).

Deux formes :
- "steps"  : suite d'étapes dont les pauses sont étirées pour remplir la durée choisie.
- "cycle"  : intro + cycle répété (respiration) + outro ; le cycle garde son rythme.
Chaque étape : {"say": texte, "pause": secondes, "bell": bool (optionnel)}.
"""
from __future__ import annotations

PROGRAMS: dict[str, dict] = {
    "respiration": {
        "name": "Respiration apaisante",
        "minutes": 5,
        "intro": [
            {"say": "Installez-vous confortablement. Fermez les yeux, ou posez votre regard devant vous.", "pause": 6},
            {"say": "Nous allons simplement suivre la respiration. Inspirez par le nez, expirez doucement par la bouche.", "pause": 5},
        ],
        "cycle": [
            {"say": "Inspirez.", "pause": 4},
            {"say": "Expirez lentement.", "pause": 6},
        ],
        "outro": [
            {"say": "Laissez maintenant votre respiration redevenir naturelle.", "pause": 8},
            {"say": "Prenez conscience de votre corps, des sons autour de vous. Quand vous êtes prêt, ouvrez doucement les yeux.", "pause": 4},
        ],
    },
    "coherence": {
        "name": "Cohérence cardiaque (5-5)",
        "minutes": 5,
        "intro": [
            {"say": "Asseyez-vous le dos droit, les épaules relâchées. Nous allons respirer à un rythme de six respirations par minute.", "pause": 6},
        ],
        "cycle": [
            {"say": "Inspirez.", "pause": 4},
            {"say": "Expirez.", "pause": 4},
        ],
        "outro": [
            {"say": "Reprenez une respiration libre. Observez comment vous vous sentez. Merci pour cette séance.", "pause": 3},
        ],
    },
    "pleine_conscience": {
        "name": "Pleine conscience",
        "minutes": 10,
        "steps": [
            {"say": "Installez-vous confortablement, le dos droit mais sans raideur. Fermez les yeux.", "pause": 10},
            {"say": "Portez votre attention sur votre respiration. Sentez l'air qui entre, l'air qui sort. Il n'y a rien à changer.", "pause": 40},
            {"say": "Votre esprit va sans doute s'égarer. C'est normal. Remarquez simplement que vous vous êtes éloigné, et revenez doucement à votre souffle.", "pause": 50},
            {"say": "Élargissez maintenant votre attention aux sons autour de vous. Accueillez-les sans les juger, sans chercher à les nommer.", "pause": 50},
            {"say": "Observez les sensations dans votre corps : le contact avec le siège, la température de l'air sur la peau.", "pause": 50},
            {"say": "Si des pensées ou des émotions apparaissent, laissez-les passer comme des nuages dans le ciel.", "pause": 50},
            {"say": "Revenez à votre respiration, simplement. Une inspiration, une expiration.", "pause": 40},
            {"say": "Doucement, bougez les doigts, les orteils. Prenez une respiration plus profonde, et quand vous le souhaitez, ouvrez les yeux.", "pause": 5},
        ],
    },
    "scan_corporel": {
        "name": "Scan corporel",
        "minutes": 10,
        "steps": [
            {"say": "Allongez-vous ou asseyez-vous confortablement. Fermez les yeux et prenez trois respirations profondes.", "pause": 15},
            {"say": "Portez votre attention sur vos pieds. Sentez le contact, la chaleur, les picotements éventuels. Relâchez.", "pause": 40},
            {"say": "Remontez vers les jambes, les mollets, les genoux, les cuisses. Laissez-les devenir lourdes et détendues.", "pause": 50},
            {"say": "Prenez conscience du bassin, du bas du dos. Relâchez chaque tension à l'expiration.", "pause": 45},
            {"say": "Remontez le long du ventre et de la poitrine. Sentez-les se soulever et s'abaisser avec le souffle.", "pause": 45},
            {"say": "Portez votre attention sur les mains, les bras, les épaules. Laissez les épaules descendre.", "pause": 50},
            {"say": "Détendez la nuque, la mâchoire, le visage, le front. Laissez tout le visage s'adoucir.", "pause": 45},
            {"say": "Sentez maintenant votre corps dans son ensemble, détendu et présent.", "pause": 40},
            {"say": "Doucement, reprenez contact avec la pièce. Bougez les doigts, les orteils, puis ouvrez les yeux.", "pause": 5},
        ],
    },
    "gratitude": {
        "name": "Gratitude",
        "minutes": 5,
        "steps": [
            {"say": "Installez-vous, fermez les yeux, et respirez calmement.", "pause": 12},
            {"say": "Pensez à quelque chose de simple dont vous êtes reconnaissant aujourd'hui. Un repas, une rencontre, un moment de calme.", "pause": 40},
            {"say": "Ressentez dans votre corps ce que cette gratitude provoque. Une chaleur, une légèreté.", "pause": 40},
            {"say": "Pensez maintenant à une personne qui compte pour vous. Souhaitez-lui intérieurement du bien.", "pause": 45},
            {"say": "Étendez ce souhait à vous-même. Vous faites de votre mieux, et c'est suffisant.", "pause": 40},
            {"say": "Respirez profondément une dernière fois. Gardez cette sensation avec vous, et ouvrez les yeux quand vous êtes prêt.", "pause": 5},
        ],
    },
    "sommeil": {
        "name": "Endormissement",
        "minutes": 15,
        "steps": [
            {"say": "Allongez-vous confortablement dans votre lit. Fermez les yeux. Il n'y a plus rien à faire, plus nulle part où aller.", "pause": 20},
            {"say": "Respirez lentement, en allongeant un peu l'expiration. À chaque souffle, le corps devient plus lourd.", "pause": 60},
            {"say": "Relâchez les pieds, les jambes. Elles s'enfoncent dans le matelas.", "pause": 60},
            {"say": "Relâchez le ventre, la poitrine, les bras. Tout votre corps est soutenu.", "pause": 60},
            {"say": "Relâchez la nuque, le visage, les paupières. Laissez les pensées s'éloigner comme des vagues qui se retirent.", "pause": 70},
            {"say": "Si une pensée revient, ne la combattez pas. Revenez simplement au souffle, lent et régulier.", "pause": 90},
            {"say": "Vous pouvez maintenant vous laisser glisser vers le sommeil. Bonne nuit.", "pause": 30},
        ],
    },
    "silence": {
        "name": "Silence (minuteur)",
        "minutes": 10,
        "steps": [],
    },
}

PROGRAM_NAMES: dict[str, str] = {k: v["name"] for k, v in PROGRAMS.items()}
NAME_TO_ID: dict[str, str] = {v: k for k, v in PROGRAM_NAMES.items()}
