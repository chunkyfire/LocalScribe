"""Grundwortschatz außerhalb der Medizin-Kernliste: Büro, Besprechung, Verwaltung, IT und KI, dazu klinische Begriffe
aus Notaufnahme, Chirurgie, Neurologie, Anästhesie, Psychiatrie und Radiologie (grundwortschatz.json).

Das Sprachmodell schreibt englische Wörter, Marken und feste Namen oft nach Gehör („Superbase“, „Git Hub“,
„Scharepoint“). Die Begriffe wirken an drei Stellen:
  - beim Dekodieren bekommen sie denselben Bonus wie die Kernliste (wortschatz.terms),
  - die Klangsuche des Fachlexikons lässt sie in Ruhe (fach.load nimmt sie unter die geschützten Wörter),
  - in der Nachbearbeitung bekommen sie ihre feste Schreibweise: bekannte Fehlschreibungen und auseinander
    Geschriebenes (engine.base_dictionary), Groß- und Kleinschreibung (GitHub, iPhone) und unbekannte Wörter, die
    genauso klingen wie genau ein Begriff (Olama -> Ollama).
Die Liste ist klein und von Hand gewählt (werkzeug/woerterbuch/grundwortschatz.py): Ein großes allgemeines Lexikon
schadet beim Dekodieren (werkzeug/messen/ERGEBNIS.md).
"""
import json
import logging
import re
from pathlib import Path

log = logging.getLogger("diktat")
FILE = Path(__file__).with_name("grundwortschatz.json")
WORD = re.compile(r"[A-Za-zÄÖÜäöüß]+")
MIN = 5          # Klangsuche erst ab dieser Länge; kürzere Wörter gleichen zu leicht Namen
_raw = None
_maps = None


def raw() -> dict:
    global _raw
    if _raw is None:
        try:
            _raw = json.loads(FILE.read_text(encoding="utf-8"))
        except Exception:
            log.exception("Grundwortschatz nicht lesbar")
            _raw = {"gruppen": {}, "schreibweisen": {}}
    return _raw


def terms() -> list:
    """Alle Begriffe, wie sie geschrieben werden."""
    return [t for group in raw()["gruppen"].values() for t in group]


def words() -> set:
    """Die einzelnen Wörter der Begriffe, klein: Sie gelten als bekannte Wörter und werden nie ersetzt."""
    return {w.lower() for t in terms() for w in WORD.findall(t) if len(w) >= 3}


def variants() -> dict:
    """Fehlschreibung (klein, ein oder zwei Wörter) -> richtige Schreibweise."""
    return {wrong: right for right, wrongs in raw()["schreibweisen"].items() for wrong in wrongs}


def _special(term: str) -> bool:
    return term[1:] != term[1:].lower() or term[0].islower()


def maps():
    global _maps
    if _maps is None:
        from . import fach
        case, keys, dead = {}, {}, set()
        for term in terms():
            if not WORD.fullmatch(term):
                continue
            if _special(term):
                case[term.lower()] = term
            if len(term) >= MIN:
                k = fach.key(term.lower())
                if k in keys and keys[k].lower() != term.lower():
                    dead.add(k)                      # zwei Begriffe klingen gleich: keiner wird geraten
                keys.setdefault(k, term)
        for k in dead:
            del keys[k]
        _maps = (case, keys)
    return _maps


def correct(text: str) -> str:
    """Feste Schreibweise für die Begriffe des Grundwortschatzes."""
    from . import fach
    case, keys = maps()
    if not case and not keys:
        return text
    lex, protected = fach.load()[0], fach.load()[1]
    own = words()

    def fix(m):
        word = m.group()
        low = word.lower()
        if low in case:
            return case[low]
        if len(low) < MIN or low in own or low in lex or low in fach.near()[0]:
            return word
        term = keys.get(fach.key(low))
        return term if term else word
    return WORD.sub(fix, text)
