"""Grundwortschatz für Büro, Verwaltung, IT und KI (diktat/alltag.py, grundwortschatz.json)."""
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import alltag, config, engine, fach, wortschatz

failed = []


def check(name, ok, extra=""):
    print("OK  " if ok else "FAIL", name, "" if ok else extra)
    if not ok:
        failed.append(name)


cfg = dict(config.DEFAULTS, dictionary={}, snippets={}, commands={}, trailing_space=False)
post = lambda t: engine.postprocess(t, cfg)

t = post("Das liegt auf Git Hub und in der Superbase.")
check("Auseinander Geschriebenes und Fehlschreibung", t == "Das liegt auf GitHub und in der Supabase.", t)
t = post("iphone und Scharepoint, Olama, Chatboot, Kickoff und Chat GPT.")
check("Feste Schreibweise und Klang", t == "iPhone und SharePoint, Ollama, Chatbot, Kick-off und ChatGPT.", t)
t = post("Iphone ist ein Telefon. Linkedin auch nicht.")
check("Satzanfang: iPhone bleibt iPhone", t == "iPhone ist ein Telefon. LinkedIn auch nicht.", t)
t = post("Der Patient Herr Olamer hat eine Lipaze von 300 und nimmt Tor Asemid.")
check("Medizin wie bisher, Name bleibt", "Olamer" in t and "Lipase" in t, t)
t = post("Wir haben die Entscheidung auf die nächste Sitzung vertagt, der Termin am Donnerstag passt.")
check("Gewöhnlicher Text bleibt unverändert", t == "Wir haben die Entscheidung auf die nächste Sitzung vertagt, der Termin am Donnerstag passt.", t)
t = post("Im Workflow steht Supabase neben Lovable, Notion und Obsidian.")
check("Richtig Geschriebenes bleibt (keine Klangsuche des Fachlexikons)", t == "Im Workflow steht Supabase neben Lovable, Notion und Obsidian.", t)

terms = alltag.terms()
check("Liste hat vier Gruppen und bleibt klein", len(alltag.raw()["gruppen"]) == 4 and 400 < len(terms) < 900, str(len(terms)))
check("Keine doppelten Begriffe je Gruppe", all(len(g) == len({x.lower() for x in g}) for g in alltag.raw()["gruppen"].values()))
check("Begriffe stehen im Wortschatz fürs Dekodieren", {"GitHub", "Supabase", "Schockraum", "Verweildauer"} <= set(wortschatz.terms({})))
check("Begriffe sind vor der Klangsuche geschützt", {"github", "lovable", "verweildauer"} <= fach.load()[1])
known = fach.near()[0]
lex = fach.load()[0]
bad = [w for w in alltag.variants() if " " not in w and (w in lex or (w in known and w.replace("-", "") not in
       {r.lower().replace("-", "").replace(" ", "") for r in alltag.raw()["schreibweisen"]}))]
check("Fehlschreibungen sind keine echten Wörter", not bad, str(bad))
case, keys = alltag.maps()
clash = [k for k, term in keys.items() if any(k == fach.key(w) for w in ("cloud", "teams")) and term.lower() not in ("cloud", "teams")]
check("Klangschlüssel eindeutig", not clash, str(clash))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "werkzeug" / "woerterbuch"))
import grundwortschatz
check("Datei entspricht dem Bauskript", grundwortschatz.build()["gruppen"] == alltag.raw()["gruppen"]
      and grundwortschatz.build()["schreibweisen"] == alltag.raw()["schreibweisen"])
check("Prüfung des Bauskripts ohne Befund", not grundwortschatz.check(grundwortschatz.build()), str(grundwortschatz.check(grundwortschatz.build())))

print("FEHLER:", failed if failed else "keine")
sys.exit(1 if failed else 0)
