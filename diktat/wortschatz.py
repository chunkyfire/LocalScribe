"""Der Wortschatz für das Dekodieren (beam.py): Kernbegriffe, eigene Begriffe und gelernte Fachwörter.

Das Wörterbuch hilft beim Dekodieren nur, wenn es die Wörter enthält, die man wirklich diktiert; ein riesiges
allgemeines Lexikon schadet (werkzeug/messen/ERGEBNIS.md). Deshalb sammelt LocalScribe aus dem mitgelieferten
Lexikon genau die Fachwörter heraus, die in den eigenen Diktaten und in eigenen Texten (Briefe, Befunde)
vorkommen. Gemerkt werden einzelne Wörter aus dem Lexikon, nie Sätze, und nichts, was nicht im Lexikon steht:
Namen von Patienten können so nicht in die Liste geraten. Alles bleibt in der Einstellungsdatei auf diesem Rechner.
"""
import json
import logging
import re
import zipfile
from pathlib import Path

from . import alltag, fach, haus

log = logging.getLogger("diktat")
LIMIT = 4000        # mehr gelernte Wörter bringen nichts mehr und kosten Genauigkeit
MIN = 5
WORDS = re.compile(r"[A-Za-zÄÖÜäöüßéèáàç]{%d,}" % MIN)
# diktierte Satzzeichen: als ganze Wörter bevorzugt, sonst kleben sie am Vorwort („Exanthempunkt“)
SPOKEN = ["Punkt", "Komma", "Doppelpunkt", "Absatz", "Zeile", "Semikolon", "Fragezeichen", "Ausrufezeichen", "Klammer",
          "Bindestrich", "Schrägstrich", "Anführungszeichen"]
_lex = None


def lexicon() -> dict:
    """Alle Fachwörter der App: klein geschrieben -> richtige Schreibweise."""
    global _lex
    if _lex is None:
        _lex = dict(fach.load()[0])
        try:
            base = json.loads(Path(__file__).with_name("basiswoerterbuch.json").read_text(encoding="utf-8"))
            for term in base:
                if WORDS.fullmatch(term):
                    _lex.setdefault(term.lower(), term)
        except Exception:
            log.exception("Basiswörterbuch nicht lesbar")
        for term in fach._kern:
            _lex.setdefault(term.lower(), term)
    return _lex


def from_text(text: str) -> list:
    """Fachwörter aus dem Lexikon, die im Text vorkommen (in der Schreibweise des Lexikons, ohne Doppelte)."""
    lex, out, seen = lexicon(), [], set()
    for word in WORDS.findall(text or ""):
        low = word.lower()
        if low in lex and low not in seen:
            seen.add(low)
            out.append(lex[low])
    return out


def read(path) -> str:
    """Text aus einer Datei: .docx, .odt, sonst als Textdatei (.txt, .md, .rtf, .html)."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix in (".docx", ".odt"):
        inner = "word/document.xml" if suffix == ".docx" else "content.xml"
        with zipfile.ZipFile(path) as z:
            xml = z.read(inner).decode("utf-8", "replace")
        return re.sub(r"<[^>]+>", " ", xml)
    if suffix == ".pdf":
        from pypdf import PdfReader             # nur wenn vorhanden; sonst meldet der Aufrufer die Datei als nicht lesbar
        return " ".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
    data = path.read_bytes()
    for enc in ("utf-8", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def grow(cfg: dict, text: str) -> int:
    """Fachwörter aus einem Text in die gelernte Liste aufnehmen. Gibt die Zahl der neuen Wörter zurück."""
    if not cfg.get("learn_terms", True):
        return 0
    learned = cfg.setdefault("learned", [])
    fach.load()
    have = {t.lower() for t in learned} | {t.lower() for t in fach._kern}
    new = [t for t in from_text(text) if t.lower() not in have]
    if new:
        learned.extend(new)
        del learned[:-LIMIT]                    # die ältesten fallen heraus
    return len(new)


def _everyday(word: str) -> bool:
    """Alltagswort oder Begriff, den die App schon kennt?"""
    low = word.lower()
    return low in lexicon() or low in fach.near()[0] or low in alltag.words()


def prefer(cfg: dict, words) -> tuple:
    """Verhörte Wörter ab jetzt beim Erkennen bevorzugen. Im Lexikon der App zu stehen reicht dafür nicht; einen Bonus
    bekommt nur, was in einer der beiden Listen steht (gemessen an 90 schweren Begriffen: 34 % ohne, 65 % mit Eintrag).
    Fachbegriffe der App kommen zu den gelernten, neue Begriffe in den eigenen Wortschatz; Alltagswörter nirgends hin.
    Gibt (neu im eigenen Wortschatz, neu gelernt) zurück."""
    lex = lexicon()
    own, learned = list(cfg.get("vocabulary") or []), list(cfg.get("learned") or [])
    have = {w.lower() for w in own + learned + list(fach._kern)}
    new_own, new_learned = [], []
    for word in words:
        low = word.lower()
        if len(word) < 4 or not word.isalpha() or low in have:
            continue
        if low in lex:
            new_learned.append(lex[low])
        elif not _everyday(word):
            new_own.append(word)
        else:
            continue
        have.add(low)
    if new_own:
        cfg["vocabulary"] = own + new_own
    if new_learned:
        cfg["learned"] = (learned + new_learned)[-LIMIT:]
    return new_own, new_learned


def learn_files(cfg: dict, paths) -> tuple:
    """Eigene Texte einlesen. Gibt (neue Wörter, nicht lesbare Dateien) zurück."""
    added, failed = 0, []
    for path in paths:
        try:
            added += grow(dict(cfg, learn_terms=True, learned=cfg.setdefault("learned", [])), read(path))
        except Exception as e:
            log.warning("Text %s nicht lesbar: %s", Path(path).name, e)
            failed.append(Path(path).name)
    return added, failed


def terms(cfg: dict) -> list:
    """Alles, was beim Dekodieren einen Bonus bekommt."""
    fach.load()
    return (sorted(fach._kern) + SPOKEN + alltag.terms() + haus.get().vocabulary + list(cfg.get("vocabulary") or [])
            + list(cfg.get("learned") or []))
