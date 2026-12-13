"""Aus Verbesserungen lernen (diktat/nachlernen.py) mit einem nachgebildeten Textfeld; läuft ohne Windows."""
import copy
import pathlib
import sys
import time
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import config, engine, nachlernen

failed = []


def check(name, ok, extra=""):
    print("OK  " if ok else "FAIL", name, "" if ok else extra)
    if not ok:
        failed.append(name)


P = "Ich habe den Code in der Superbase abgelegt und auf Gitthab gestellt. "
# ----- Stelle im Feld wiederfinden
t = nachlernen.Track(P)
check("Anker im Feld gefunden", t.anchor("Hallo Tom,\r\n\r\n" + P + "\r\nGruß"))
check("Unverändert: Mitte ist das Eingefügte", t.middle("Hallo Tom,\n\n" + P + "\nGruß") == P.strip())
check("Geändert: Mitte ist die neue Fassung", "Supabase" in (t.middle("Hallo Tom,\n\n" + P.replace("Superbase", "Supabase") + "\nGruß") or ""))
check("Davor geändert: Anker weg", t.middle("Hi Tom,\n\n" + P + "\nGruß") is None)
check("Viel dazugeschrieben: nicht vergleichbar", t.middle("Hallo Tom,\n\n" + P + "Und noch ein ganzer langer Satz dazu, der nichts berichtigt. \nGruß") == "")
check("Nicht im Feld: kein Beobachten", not nachlernen.Track(P).anchor("etwas ganz anderes"))

# ----- Was gelernt wird
l, o = nachlernen.pairs(P, P.replace("Superbase", "Supabase").replace("Gitthab", "GitHub"))
check("Zwei Hörfehler gelernt", sorted(l) == [("Gitthab", "GitHub"), ("Superbase", "Supabase")] and not o, str((l, o)))
l, o = nachlernen.pairs(P, "Der Code liegt jetzt woanders, das erkläre ich dir morgen in Ruhe am Telefon.")
check("Umgeschrieben: nichts gelernt", not l and not o, str((l, o)))
l, o = nachlernen.pairs(P, P.replace("abgelegt", "gespeichert"))
check("Anderes Wort ohne ähnlichen Klang: nichts gelernt", not l and not o, str((l, o)))
l, o = nachlernen.pairs("Der Patient ist wach und orientiert.", "Die Patientin ist wach und orientiert.")
check("Gebeugt oder abgeleitet: nichts gelernt", not l and not o, str((l, o)))
l, o = nachlernen.pairs("Kabel Penicillinallergie, sonst keine Besonderheiten bekannt.", "Cave Penicillinallergie, sonst keine Besonderheiten bekannt.")
check("Echtes Wort statt eines anderen: als Berichtigung gemerkt", not l and o == [("Kabel", "Cave")], str((l, o)))
l, o = nachlernen.pairs("Heute kam Herr Meier in die Ambulanz.", "Heute kam Herr Maier in die Ambulanz.")
check("Name hinter Anrede wird nicht gelernt", not l and not o, str((l, o)))
l, o = nachlernen.pairs(P, P + "Danke dir!")
check("Nur angehängt: nichts gelernt", not l and not o, str((l, o)))

# ----- Eintragen und Zurücknehmen
cfg = copy.deepcopy(config.DEFAULTS)
cfg.update(dictionary={"Lipaze": "Lipase"}, vocabulary=["Trimbow"], corrections=[])
before = copy.deepcopy({k: cfg[k] for k in ("dictionary", "vocabulary", "corrections")})
rec = nachlernen.apply(cfg, [("Superbase", "Zupabase"), ("Lipaze", "Lipasen")], [("Kabel", "Cave")])
check("Wörterbuch, Wortschatz und Berichtigung eingetragen",
      cfg["dictionary"]["Superbase"] == "Zupabase" and "Zupabase" in cfg["vocabulary"] and ["Kabel", "Cave"] in cfg["corrections"], str(rec))
check("Bekanntes Wort kommt nicht in den Wortschatz", "Lipasen" not in cfg["vocabulary"], str(cfg["vocabulary"]))
check("Anzeige nennt alle drei", len(rec["shown"]) == 3, str(rec["shown"]))
text = engine.postprocess("Das steht in der Superbase.", dict(cfg, snippets={}, commands={}, trailing_space=False))
check("Gelerntes wirkt beim nächsten Diktat", text == "Das steht in der Zupabase.", text)
nachlernen.undo(cfg, rec)
check("Rückgängig stellt den alten Stand her", {k: cfg[k] for k in before} == before, str({k: cfg[k] for k in before}))


# ----- Beobachten mit nachgebildetem Feld
class Fake:
    field = ""
    focus = True
    released = 0

    def focused(self):
        return "el" if self.focus else None

    def text(self, el):
        return self.field

    def release(self, el):
        Fake.released += 1


got = []
w = nachlernen.Watcher(lambda i, l, o: got.append((i, l, o)), reader=Fake, delay=0.01, poll=0.03)
Fake.field = "Betreff\n" + P
n = w.start(P)
time.sleep(0.15)
check("Ohne Änderung keine Meldung", got == [], str(got))
Fake.field = "Betreff\n" + P.replace("Superbase", "Supab")
time.sleep(0.04)
Fake.field = "Betreff\n" + P.replace("Superbase", "Supabase")
time.sleep(0.25)
check("Erst die fertige Berichtigung wird gemeldet", got == [(n, [("Superbase", "Supabase")], [])], str(got))
Fake.field = "Betreff\n" + P.replace("Superbase", "Supabase").replace("Gitthab", "GitHub")
time.sleep(0.25)
check("Zweite Berichtigung: ganzer Stand", got[-1] == (n, [("Superbase", "Supabase"), ("Gitthab", "GitHub")], []), str(got[-1]))
Fake.field = "Betreff\n" + P
time.sleep(0.25)
check("Zurückgeändert: Stand wieder leer", got[-1] == (n, [], []), str(got[-1]))
got.clear()
Fake.field = "Betreff\n" + P.replace("Gitthab", "GitHub")
w.flush()
time.sleep(0.15)
check("Vor dem nächsten Diktat wird noch einmal verglichen", got == [(n, [], [("Gitthab", "GitHub")])] or got == [(n, [("Gitthab", "GitHub")], [])], str(got))
got.clear()
Fake.field = "nur anderer Text"
w.start(P)
time.sleep(0.2)
Fake.field = "nur anderer Text " + P.replace("Superbase", "Supabase")
time.sleep(0.2)
check("Text nicht im Feld: nichts wird beobachtet", got == [], str(got))
Fake.focus = False
w.start(P)
time.sleep(0.1)
check("Kein lesbares Feld: nichts geschieht", got == [])

print("FEHLER:", failed if failed else "keine")
sys.exit(1 if failed else 0)
