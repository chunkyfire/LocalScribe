"""Wörterbuch aufräumen: Was nicht in einen Arztbrief, einen Befund oder eine Übergabe gehört, fällt aus Fachlexikon und
Basiswörterbuch; was dort üblich ist und fehlte, kommt ins Fachlexikon.

    python werkzeug/woerterbuch/aufraeumen.py            gestrichen.txt und nachtrag.txt auf die ausgelieferten Dateien anwenden
    python werkzeug/woerterbuch/aufraeumen.py pruefen    nichts ändern, nur zählen

gestrichen.txt   ein Wort je Zeile, dahinter der Grund (die Buchstaben stehen im Kopf der Datei). Ein Wort zurückholen:
                 seine Zeile löschen und dieses Skript laufen lassen.
nachtrag.txt     Begriffe, die im Lexikon fehlten.
Beide Dateien werden nicht ausgeliefert. lexikon_bauen.py und bauen.py rufen dieselben Funktionen auf: Auch ein Neubau aus
Wikidata läuft durch diesen Filter.

Ein gestrichenes Wort ist kein Ziel der Klangkorrektur mehr und wird nicht mehr aus Texten gelernt. Wer es trotzdem diktiert,
bekommt es unverändert: Würde die Klangkorrektur es in einen anderen Begriff verwandeln, kommt es unter die geschützten Wörter.
Gelernte und eigene Wörter der Nutzer stehen in deren Einstellungen und bleiben, wie sie sind.
"""
import gzip
import json
import pathlib
import sys
import tempfile
import types

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import fach  # noqa: E402

LEXICON, BASE, KNOWN = ROOT / "diktat" / "fachlexikon.json", ROOT / "diktat" / "basiswoerterbuch.json", ROOT / "diktat" / "bekannt.txt.gz"


def _lines(name):
    return [line.strip() for line in (HERE / name).read_text(encoding="utf-8").splitlines() if line.strip() and not line.startswith("#")]


def struck() -> dict:
    """Gestrichene Wörter: klein geschrieben -> (Schreibweise, Grund)."""
    return {word.lower(): (word, why) for word, _, why in (line.partition("\t") for line in _lines("gestrichen.txt"))}


def added() -> list:
    return _lines("nachtrag.txt")


def _fresh(path):
    """fach liest das Lexikon einmal; für die Probe mit einer anderen Datei alles Gemerkte verwerfen."""
    fach.FILE = pathlib.Path(path)
    fach._data = fach._near = fach._wide = fach._corekeys = None
    fach._own = (None, {}, set())
    fach._kern.clear()
    fach._short.clear()


def _bent(data, words) -> set:
    """Welche dieser Wörter würde die Klangkorrektur mit diesem Lexikon verändern? Ändert an fach nichts Bleibendes."""
    before, out = fach.FILE, set()
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "fachlexikon.json"
        try:
            for _ in range(4):                      # ein neu geschütztes Wort kann kein weiteres verbiegen; zur Sicherheit wiederholt
                path.write_text(json.dumps(dict(data, geschuetzt=sorted(set(data["geschuetzt"]) | out)), ensure_ascii=False), encoding="utf-8")
                _fresh(path)
                more = {w.lower() for w in words for form in {w, w.lower(), w.capitalize()} if fach.correct(form) != form} - out
                if not more:
                    break
                out |= more
        finally:
            _fresh(before)
    return out


def lexicon(data: dict, known: set) -> dict:
    """Das Fachlexikon ohne die gestrichenen Wörter und mit dem Nachtrag; geschuetzt und kurz hängen an begriffe und entstehen neu.

    data: begriffe (nach Häufigkeit geordnet), eszett, kern, kurz. known: alle Wörter, die die App als echte Wörter kennt (bekannt.txt.gz).
    """
    gone = struck()
    have = {t.lower() for t in data["begriffe"]}
    terms = [t for t in data["begriffe"] if t.lower() not in gone]
    terms += [t for t in dict.fromkeys(added()) if t.lower() not in have and t.lower() not in gone]
    low = {t.lower() for t in terms}
    keys = {fach.key(t) for t in low}
    out = {"begriffe": terms, "eszett": data["eszett"], "kern": [t for t in data["kern"] if t.lower() not in gone],
           "geschuetzt": sorted(w for w in known if w not in low and any(k in keys for k in fach.alternates(w))),
           "kurz": sorted(w for w in data["kurz"] if w not in low)}
    out["geschuetzt"] = sorted(set(out["geschuetzt"]) | _bent(out, [word for word, _ in gone.values()]))
    return out


def base(data: dict, terms=()) -> dict:
    """Das Basiswörterbuch (Begriff -> Fehlschreibungen) ohne gestrichene Begriffe; eine Fehlschreibung, die selbst Begriff ist, entfällt."""
    gone, low = struck(), {t.lower() for t in terms}
    out = {}
    for right, wrongs in data.items():
        wrongs = sorted(w for w in wrongs if w.lower() not in low)
        if right.lower() not in gone and wrongs:
            out[right] = wrongs
    return out


def main(write=True):
    old = json.loads(LEXICON.read_text(encoding="utf-8"))
    old_base = json.loads(BASE.read_text(encoding="utf-8"))
    known = set(gzip.open(KNOWN, "rt", encoding="utf-8").read().split())
    new = lexicon(old, known)
    new_base = base(old_base, new["begriffe"])
    if write:
        LEXICON.write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        BASE.write_text(json.dumps(new_base, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    gone = struck()
    print(f"gestrichen.txt {len(gone)} Wörter, nachtrag.txt {len(added())} Wörter")
    for key in ("begriffe", "kern", "geschuetzt", "kurz"):
        print(f"  {key:11s} {len(old[key]):6d} -> {len(new[key]):6d}")
    print(f"  Basiswörterbuch {len(old_base)} -> {len(new_base)} Begriffe, {sum(map(len, old_base.values()))} -> {sum(map(len, new_base.values()))} Fehlschreibungen")
    print(f"  gestrichen und jetzt geschützt, weil die Klangkorrektur sie sonst verändert: {len(set(new['geschuetzt']) & set(gone))}")
    print("geschrieben" if write else "nichts geändert (pruefen)")


if __name__ == "__main__":
    main(write=sys.argv[1:] != ["pruefen"])
