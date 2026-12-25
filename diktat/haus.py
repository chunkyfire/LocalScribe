"""Eine Datei des Hauses: Wörter und Textbausteine, die alle brauchen.

Liegt neben LocalScribe.exe eine Datei haus.json, gelten ihr Wortschatz, ihr Wörterbuch und ihre Textbausteine für
alle, die dieses Programm starten, zusätzlich zu den eigenen. So trägt nicht jede Person die Namen der Stationen,
die Präparate der Hausliste und die üblichen Formulierungen selbst ein. Die Datei legt nichts fest und sperrt
nichts; ohne sie verhält sich LocalScribe wie immer.

    {
      "wortschatz": ["Musterstadt", "Station 4B"],
      "woerterbuch": {"Vier B": "4B"},
      "textbausteine": {"Hausstandard Sturz": "Sturzereignis gemäß Hausstandard dokumentiert."}
    }

wortschatz     Wörter, die die Erkennung bevorzugt. Klein halten: nur, was im Haus wirklich diktiert wird.
woerterbuch    „erkannt wird“ -> „ersetzen durch“.
textbausteine  Stichwort -> Text.

Bei gleichem Eintrag zählt der eigene. Gelesen wird einmal beim Start. Lässt sich die Datei nicht lesen, gilt sie
nicht, und die Seite Wortschatz sagt es in einem Satz. Bewusst ohne Importe aus dem Rest der App (nur ort).
"""
import json
import logging
from pathlib import Path

from . import ort

log = logging.getLogger("diktat")
NAME = "haus.json"
PATH = None                 # nur für Tests: diese Datei statt der im Programmordner
MOST_WORDS = 1000           # mehr Wörter helfen der Erkennung nicht mehr (wortschatz.py)


class House:
    """Was die Datei des Hauses beiträgt. Ohne Datei ist alles leer."""

    def __init__(self, data=None, problem=""):
        data = data if isinstance(data, dict) else {}
        self.problem = problem                   # ein Satz, warum die Datei nicht gilt; sonst leer
        words = data.get("wortschatz")
        words = [w.strip() for w in words if isinstance(w, str) and w.strip()] if isinstance(words, list) else []
        if len(words) > MOST_WORDS:
            log.warning("haus.json: wortschatz hat %d Einträge, es gelten die ersten %d", len(words), MOST_WORDS)
        self.vocabulary = words[:MOST_WORDS]
        self.dictionary = self._pairs(data.get("woerterbuch"))
        self.snippets = self._pairs(data.get("textbausteine"))

    @staticmethod
    def _pairs(value) -> dict:
        if not isinstance(value, dict):
            return {}
        return {k.strip(): v for k, v in value.items() if isinstance(k, str) and k.strip() and isinstance(v, str)}


def _place():
    if PATH is not None:
        return Path(PATH)
    root = ort.root()
    return root / NAME if root else None


def load() -> House:
    path = _place()
    if path is None:
        return House()
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return House()
    except OSError as e:
        log.warning("haus.json nicht lesbar: %s", e)
        return House(problem="Die Datei des Hauses (haus.json) lässt sich nicht lesen.")
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("kein Objekt")
    except ValueError as e:
        line = getattr(e, "lineno", 0)
        log.warning("haus.json ist kein gültiges JSON: %s", e)
        return House(problem="Die Datei des Hauses (haus.json) ist kein gültiges JSON"
                             + (f", Zeile {line}." if line else "."))
    house = House(data)
    log.info("Datei des Hauses: %d Wörter, %d Ersetzungen, %d Textbausteine", len(house.vocabulary),
             len(house.dictionary), len(house.snippets))
    return house


_house = None


def get() -> House:
    """Was die Datei des Hauses beiträgt; einmal je Programmlauf gelesen."""
    global _house
    if _house is None:
        _house = load()
    return _house


def reset() -> None:
    """Beim nächsten get() neu lesen (Tests; im Programm gilt die Datei bis zum Neustart)."""
    global _house
    _house = None
