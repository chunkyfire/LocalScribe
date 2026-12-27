"""Medizinisches Basiswörterbuch: korrigiert Fehlschreibungen, lässt Richtiges in Ruhe. Dazu das aufgeräumte Lexikon:
Gestrichenes fehlt, wird aber nie verbogen; gelernte und eigene Wörter der Nutzer bleiben."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from diktat import config, engine

failed = []


def check(name, ok, extra=""):
    print("OK  " if ok else "FAIL", name, extra)
    if not ok:
        failed.append(name)


base = engine.base_dictionary()
data = json.loads(engine.BASE_FILE.read_text(encoding="utf-8"))
check("Wörterbuch geladen", len(base) > 5000, f"({len(base)} Fehlschreibungen, {len(data)} Begriffe)")
right = {t.lower() for t in data}
check("Kein richtig geschriebener Begriff steht als Fehlschreibung drin", not (right & set(base)), str(sorted(right & set(base))[:5]))

cfg = dict(config.DEFAULTS, dictionary={}, snippets={}, commands={}, trailing_space=False)
fixed = engine.postprocess("Die Lipaase ist erhöht, das Kreatinin liegt bei 1,4 mg pro Dziliter. Wir geben Metoprollol und Apiksaban.", cfg)
check("Fehlschreibungen werden korrigiert",
      fixed == "Die Lipase ist erhöht, das Kreatinin liegt bei 1,4 mg pro Deziliter. Wir geben Metoprolol und Apixaban.", fixed)

normal = ("Der Patient stellt sich mit seit drei Tagen bestehenden Oberbauchschmerzen vor. Die Lipase ist deutlich erhöht. "
          "Wir beginnen mit Metoprolol, Ramipril und Apixaban, pausieren Metformin und kontrollieren Kreatinin und Kalium. "
          "Bei Verdacht auf Pankreatitis, Cholezystitis oder Pneumonie erfolgt eine Sonografie des Abdomens. "
          "Kannst du mir bis Freitag kurz Rückmeldung geben? Dann plane ich den Termin fest ein und schicke das Protokoll. "
          "Einkaufen: Brot, Kaffee, Tomaten, Zwiebeln und etwas für das Abendessen mit Familie Schmidt aus Köln-Lindenthal. "
          "The patient presents with abdominal pain. We will start intravenous fluids and repeat the blood tests tomorrow. "
          "Karzinom, Carcinom, Zystitis, Cystitis, Sonographie, Sonografie, Glukose, Glucose, Kalzium, Calcium.")
check("Richtig geschriebener Text bleibt unverändert", engine.postprocess(normal, cfg) == normal,
      str([a for a, b in zip(engine.postprocess(normal, cfg).split(), normal.split()) if a != b]))
sound = engine.postprocess("Tachükardie, Flegmone, Kolezüstitis, Hüpokaliämie, Glomerulonefritis, Rabdomüolüse und Nefrolithiasis.", cfg)
check("Fachbegriffe werden am Klang erkannt",
      sound == "Tachykardie, Phlegmone, Cholezystitis, Hypokaliämie, Glomerulonephritis, Rhabdomyolyse und Nephrolithiasis.", sound)
keep = "Pankreatitiden, Prozessus, Processus, Lied, Wahl, Mayer, Fischer, Organomegalie, Kolitis, Colitis."
check("Beugungsformen, Schreibvarianten und Alltagswörter bleiben", engine.postprocess(keep, cfg) == keep, engine.postprocess(keep, cfg))
check("Abschaltbar", engine.postprocess("Lipaase", dict(cfg, base_dictionary=False)) == "Lipaase")
check("Gilt nicht für das mehrsprachige Modell", engine.postprocess("Lipaase", dict(cfg, model_choice="multi")) == "Lipaase")
check("Eigenes Wörterbuch hat Vorrang", engine.postprocess("Lipaase", dict(cfg, dictionary={"Lipaase": "Lipase-Wert"})) == "Lipase-Wert")

# ---- aufgeräumtes Wörterbuch (werkzeug/woerterbuch/aufraeumen.py): gestrichen.txt fällt heraus, nachtrag.txt kommt dazu
import gzip
import tempfile
import types

sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "werkzeug" / "woerterbuch"))
import aufraeumen
from diktat import fach, wortschatz

lex = json.loads(fach.FILE.read_text(encoding="utf-8"))
terms = {t.lower() for t in lex["begriffe"]}
gone = aufraeumen.struck()
stay = ("Kreatinkinase Laktatdehydrogenase Tranexamsäure Kaliumchlorid Ipratropiumbromid Azetabulumfraktur Neuromyelitis "
        "Lasix Tavor Beloc Nierenersatztherapie Schockraum").split()
away = "Adenosintriphosphatase Vinbarbital Trichlorfon Phenylquecksilber Chlorotrianisen Natriumhypochlorit Handerfrierung Fetusentwicklung Servelle".split()
check("Was im Brief gesagt wird, steht im Lexikon", all(w.lower() in terms for w in stay), str([w for w in stay if w.lower() not in terms]))
check("Forschungs-Chemie, fremde Wirkstoffe und Katalog-Bruchstücke stehen nicht mehr drin",
      not any(w.lower() in terms or w.lower() in right for w in away), str([w for w in away if w.lower() in terms or w.lower() in right]))
check("Gestrichenes fehlt in Lexikon, Kernliste und Basiswörterbuch",
      not (set(gone) & terms) and not (set(gone) & {t.lower() for t in lex["kern"]}) and not (set(gone) & right))
check("Die Kernliste steht ganz im Lexikon", all(t.lower() in terms for t in lex["kern"]))
bent = [w for w, _ in gone.values() if fach.correct(w) != w or fach.correct(w.lower()) != w.lower()]
check("Kein gestrichenes Wort wird verbogen, wenn es doch jemand diktiert", not bent, str(bent[:5]))
known = set(gzip.open(fach.KNOWN, "rt", encoding="utf-8").read().split())
check("Beide Dateien entsprechen dem Filter", aufraeumen.lexicon(lex, known) == lex and aufraeumen.base(data, lex["begriffe"]) == data)

# gelernte und eigene Wörter der Nutzer bleiben, auch wenn ein Wort aus dem Lexikon gefallen ist
config.DIR = pathlib.Path(tempfile.mkdtemp())
config.FILE, config.LOG = config.DIR / "config.json", config.DIR / "diktat.log"
mine = {"learned": ["Vinbarbital", "Natriumhypochlorit", "Furosemid"], "vocabulary": ["Chlorotrianisen", "Stationsname"],
        "dictionary": {"Winbarbital": "Vinbarbital"}}
config.FILE.write_text(json.dumps(mine, ensure_ascii=False), encoding="utf-8")
user = config.load()
check("Gelernte und eigene Wörter überstehen das Laden", all(user[k] == v for k, v in mine.items()), str({k: user.get(k) for k in mine}))
config.save(user)
again = config.load()
check("… und das Speichern", all(again[k] == v for k, v in mine.items()), str({k: again.get(k) for k in mine}))
bonus = wortschatz.terms(user)
check("Sie behalten den Bonus beim Erkennen", all(w in bonus for w in mine["learned"] + mine["vocabulary"]))
wortschatz.grow(user, "Die Patientin hat eine Sonnenurtikaria und bekommt Furosemid und Natriumhypochlorit.")
check("Lernen aus Texten löscht nichts und nimmt Gestrichenes nicht neu auf",
      user["learned"][:3] == mine["learned"] and user["learned"][3:] == ["Sonnenurtikaria"] and user["learned"].count("Natriumhypochlorit") == 1, str(user["learned"]))
said = engine.postprocess("Wir geben Vinbarbital, Chlorotrianisen und Winbarbital.", dict(cfg, vocabulary=user["vocabulary"], dictionary=user["dictionary"]))
check("Im Diktat bleiben sie stehen, das eigene Wörterbuch gilt", said == "Wir geben Vinbarbital, Chlorotrianisen und Vinbarbital.", said)
print("FEHLER:" if failed else "ALLES OK", failed or "")
sys.exit(1 if failed else 0)
