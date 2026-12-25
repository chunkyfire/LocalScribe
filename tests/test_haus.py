"""Die Datei des Hauses (diktat/haus.py): Wortschatz, Wörterbuch und Textbausteine für alle, zusätzlich zu den
eigenen. Sie legt nichts fest und sperrt nichts. Läuft ohne Windows und ohne Netz."""
import copy
import json
import os
import pathlib
import sys
import tempfile
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from PySide6 import QtWidgets

from diktat import config, engine, haus, llm, ort, sprecher, wortschatz
from diktat.ui import Store

tmp = pathlib.Path(tempfile.mkdtemp(prefix="ls_haus_"))
config.DIR = tmp / "konto"
config.FILE = config.DIR / "config.json"
(config.DIR / "aufnahmen").mkdir(parents=True)
llm.get_key = lambda *a: ""
sprecher.ready = lambda: True
failed = []


def check(name, ok, extra=""):
    print(("OK   " if ok else "FAIL ") + name, extra if not ok else "")
    if not ok:
        failed.append(name)


def house(data=None, text=None):
    """Eine Datei des Hauses anlegen (oder mit None: keine) und neu lesen."""
    folder = pathlib.Path(tempfile.mkdtemp(dir=tmp))
    if text is not None:
        (folder / "haus.json").write_text(text, encoding="utf-8")
    elif data is not None:
        (folder / "haus.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    haus.PATH = folder / "haus.json"
    haus.reset()
    return haus.get()


FULL = {"wortschatz": ["Musterstadtmab", "Stationsblick"], "woerterbuch": {"Riba": "RIVA", "Haus A": "Haus Alpha"},
        "textbausteine": {"Hausstandard Sturz": "Sturzereignis gemäß Hausstandard dokumentiert."}}
own = {"dictionary": {"Riba": "Rivaroxaban"}, "snippets": {}, "base_dictionary": False, "trailing_space": False, "commands": {}}

# ---------- ohne Datei
h = house()
check("Ohne Datei trägt das Haus nichts bei", not h.vocabulary and not h.dictionary and not h.snippets and not h.problem)
check("Ohne Datei: nur das eigene Wörterbuch", engine.postprocess("Riba in Haus A.", own) == "Rivaroxaban in Haus A."
      and "Musterstadtmab" not in wortschatz.terms({"vocabulary": []}))
haus.PATH = None
haus.reset()
check("Aus dem Quelltext gibt es keinen Programmordner und keine Datei", ort.root() is None and not haus.get().vocabulary
      and not haus.get().problem)

# ---------- lesen
h = house(FULL)
check("Die Datei wird gelesen", h.vocabulary == ["Musterstadtmab", "Stationsblick"] and h.dictionary == FULL["woerterbuch"]
      and h.snippets == FULL["textbausteine"] and not h.problem, (h.vocabulary, h.dictionary, h.snippets, h.problem))
text = engine.postprocess("Riba in Haus A, hausstandard sturz.", own)
check("Wörterbuch des Hauses gilt; bei gleichem Eintrag zählt der eigene", text.startswith("Rivaroxaban in Haus Alpha"), text)
check("Textbaustein des Hauses gilt", "Sturzereignis gemäß Hausstandard dokumentiert." in text, text)
mine = {"snippets": {"Hausstandard Sturz": "Mein Text."}, "base_dictionary": False, "trailing_space": False}
check("Beim Textbaustein zählt ebenso der eigene", engine.postprocess("hausstandard sturz", mine) == "Mein Text.",
      engine.postprocess("hausstandard sturz", mine))
terms = wortschatz.terms({"vocabulary": ["Eigenwort"]})
check("Wortschatz des Hauses hilft der Erkennung, der eigene bleibt", {"Musterstadtmab", "Stationsblick", "Eigenwort"} <= set(terms))

# ---------- die Datei legt nichts fest
before = copy.deepcopy(config.DEFAULTS)
before["llm"].update(enabled=True, base_url="https://irgendwo.example/v1", model="m", protect=False)
before.update(learn_edits=True, update_check=True, llm_fix=True, history_days=0, system_audio=True)
before["phone"]["enabled"] = True
h = house({**FULL, "gesperrt": ["ki", "handy", "updates"], "erzwungen": ["schutz"], "server": ["nur.dieser.example"],
           "verlauf_tage": 1, "haus": "Klinikum Musterstadt", "irgendwas": 7})
config.save(copy.deepcopy(before))
after = config.load()
same = all(after[k] == before[k] for k in ("learn_edits", "update_check", "llm_fix", "history_days", "system_audio", "phone"))
check("Unbekanntes in der Datei wird übergangen: Die Einstellungen bleiben, wie sie sind", same and not h.problem
      and after["llm"]["enabled"] is True and after["llm"]["base_url"] == "https://irgendwo.example/v1"
      and after["llm"]["protect"] is False and h.vocabulary == FULL["wortschatz"], (same, h.problem, after["llm"]))
check("haus.py kennt keine Sperren", not any(hasattr(haus, n) for n in ("enforce", "LOCKS", "FORCED"))
      and not any(hasattr(h, n) for n in ("off", "forces", "server_ok", "model_ok", "handover_ok", "days", "summary")))
check("Kein Modul fragt die Datei, ob es etwas darf", not hasattr(llm, "house_error"))
config.FILE.unlink(missing_ok=True)

# ---------- nachsichtig lesen
h = house({"wortschatz": ["  Rand  ", "", 7, None, "Rand2"], "woerterbuch": {"a": "b", "": "x", "c": 5, " d ": "e"},
           "textbausteine": ["falsch"]})
check("Falsche Einträge fallen weg, der Rest gilt", h.vocabulary == ["Rand", "Rand2"] and h.dictionary == {"a": "b", "d": "e"}
      and h.snippets == {} and not h.problem, (h.vocabulary, h.dictionary, h.snippets))
h = house({"wortschatz": "kein Feld", "woerterbuch": ["keine Paare"]})
check("Falsche Art eines Felds: Das Feld gilt nicht, sonst nichts", not h.vocabulary and not h.dictionary and not h.problem)
h = house({"wortschatz": [f"Wort{i}" for i in range(haus.MOST_WORDS + 50)]})
check("Vom Wortschatz zählen höchstens tausend Wörter", len(h.vocabulary) == haus.MOST_WORDS == 1000 and h.vocabulary[-1] == "Wort999")
h = house(text="\ufeff" + json.dumps(FULL))
check("Eine Datei mit BOM (Windows-Editor) wird gelesen", h.vocabulary == FULL["wortschatz"] and not h.problem)
h = house(text='{\n  "wortschatz": ["A",]\n}')
check("Kein gültiges JSON: Die Datei gilt nicht, und ein Satz nennt die Zeile", not h.vocabulary and not h.dictionary
      and h.problem == "Die Datei des Hauses (haus.json) ist kein gültiges JSON, Zeile 2.", h.problem)
check("Mit einer unlesbaren Datei läuft alles wie ohne", engine.postprocess("Riba in Haus A.", own) == "Rivaroxaban in Haus A.")
h = house(text="[1, 2]")
check("Kein Objekt: gilt nicht", not h.vocabulary and h.problem.startswith("Die Datei des Hauses (haus.json) ist kein gültiges JSON"), h.problem)
folder = pathlib.Path(tempfile.mkdtemp(dir=tmp))
(folder / "haus.json").mkdir()
haus.PATH = folder / "haus.json"
haus.reset()
h = haus.get()
check("Nicht lesbar (hier: ein Ordner): gilt nicht, ein Satz sagt es", not h.vocabulary
      and h.problem == "Die Datei des Hauses (haus.json) lässt sich nicht lesen.", h.problem)

# ---------- wo die Datei liegt
real_root = ort.root
place = pathlib.Path(tempfile.mkdtemp(dir=tmp))
(place / "haus.json").write_text(json.dumps({"wortschatz": ["Programmordnerwort"]}), encoding="utf-8")
ort.root = lambda: place
haus.PATH = None
haus.reset()
check("Die Datei liegt im Programmordner, neben LocalScribe.exe", haus.get().vocabulary == ["Programmordnerwort"])
reads = []
real_load = haus.load
haus.load = lambda: reads.append(1) or real_load()
haus.reset()
haus.get(), haus.get(), haus.get()
check("Gelesen wird einmal je Programmlauf", len(reads) == 1, reads)
haus.load, ort.root = real_load, real_root


# ---------- das Fenster
class Ctl:
    ready = True
    transcriber = listener = None

    class _S:
        def connect(self, f):
            pass
    sig_heard = _S()
    sig_taught = _S()

    def __init__(self):
        self.cfg = config.load()
        self.store = Store(tempfile.mktemp(suffix=".sqlite"))

    def shield_start(self, force=False, retry=False): return False
    def listen_start(self, who=None): return ""
    def listen_stop(self): pass
    def remember(self, *a): pass
    def keep_awake(self, on): pass
    def mute_others(self, reason, on): pass
    def create_shortcuts(self): pass
    def apply_cfg(self): config.save(self.cfg)
    def rework(self, t, n): pass
    def seen(self): pass
    def input_devices(self): return ["Mikrofon"]
    def parse_keys(self, t): return [x for x in t.replace(" ", "").split("+") if x]
    def autostart_enabled(self): return False
    def set_autostart(self, on): pass


app = QtWidgets.QApplication(sys.argv)
from diktat.hub import Hub


def settle(n=6):
    for _ in range(n):
        app.processEvents()


def window():
    config.FILE.unlink(missing_ok=True)
    ctl = Ctl()
    hub = Hub(ctl)
    hub.show()
    hub.show_page(2)
    settle()
    return ctl, hub


def shut(hub):
    """Fenster schließen und ganz abbauen, bevor das nächste entsteht (sonst stürzt Qt am Ende beim Aufräumen ab)."""
    hub.close()
    hub.deleteLater()
    settle()
    QtWidgets.QApplication.sendPostedEvents(None, 52)       # 52 = DeferredDelete
    settle()


def notes(hub):
    words, say, voice, bricks = hub.pages[2][1].pages
    return [getattr(p, "house_note", None) for p in (words, bricks)]


def everywhere(hub):
    return [w.text() for w in hub.findChildren(QtWidgets.QLabel) if "des Hauses" in w.text() or "haus.json" in w.text()]


house()
ctl, hub = window()
check("Ohne Datei: kein Satz im Fenster", notes(hub) == [None, None] and everywhere(hub) == [], everywhere(hub))
shut(hub)

house(FULL)
ctl, hub = window()
words, bricks = notes(hub)
check("Wörterbuch: ein leiser Satz nennt, was vom Haus dazukommt (Wörterbuch und Wortschatz)", words is not None
      and words.text() == "Dazu gelten 4 Einträge aus der Datei des Hauses." and words.objectName() == "muted", words and words.text())
check("Textbausteine: ebenso, in der Einzahl", bricks is not None
      and bricks.text() == "Dazu gilt 1 Eintrag aus der Datei des Hauses.", bricks and bricks.text())
check("Sonst steht im Fenster nichts vom Haus", sorted(everywhere(hub)) == sorted([words.text(), bricks.text()]), everywhere(hub))
S, P, K, R, A = hub.settings, hub.people, hub.ai, hub.prompts_page, hub.system
free = [S.phone, S.learn, S.mute, K.enabled, K.fix, K.protect, R.offer, P.history, P.days, A.check_button, A.auto_check]
check("Nichts ist gesperrt oder versteckt", all(w.isEnabled() and not w.isHidden() for w in free),
      [w.text() if hasattr(w, "text") else w for w in free if not w.isEnabled() or w.isHidden()])
table = hub.pages[2][1].pages[0].table
shown = [table.item(r, 1).text() for r in range(table.rowCount())]
check("Die eigene Tabelle zeigt nur Eigenes", "RIVA" not in shown and "Musterstadtmab" not in shown, shown)
check("Die Einträge des Hauses landen nicht in den eigenen Einstellungen", "Riba" not in (ctl.cfg.get("dictionary") or {})
      and "Musterstadtmab" not in (ctl.cfg.get("vocabulary") or []) and "Hausstandard Sturz" not in (ctl.cfg.get("snippets") or {}))
shut(hub)

house(text="{kaputt")
ctl, hub = window()
words, bricks = notes(hub)
check("Kein gültiges JSON: Das Wörterbuch sagt es in einem leisen Satz, sonst niemand", words is not None and bricks is None
      and words.text() == "Die Datei des Hauses (haus.json) ist kein gültiges JSON, Zeile 1." and words.objectName() == "muted"
      and everywhere(hub) == [words.text()], (words and words.text(), everywhere(hub)))
free = [hub.settings.phone, hub.ai.enabled, hub.ai.protect, hub.system.check_button]
check("Auch dann ist nichts gesperrt", all(w.isEnabled() and not w.isHidden() for w in free))
shut(hub)
house()

del hub, ctl, words, bricks, table, free, S, P, K, R, A
print("FEHLER:", failed if failed else "keine", flush=True)
sys.exit(1 if failed else 0)
