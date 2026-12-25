"""Das Fenster ohne Bildschirm aufbauen und prüfen: Seite Aufnahme (Startzustand in jeder Fenstergröße ohne
Überlappen und Abschneiden, laufende Aufnahme), Zeile der Aufträge, Warten auf die Namenserkennung."""
import copy
import os
import pathlib
import sys
import tempfile
import time
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from PySide6 import QtWidgets

from diktat import config, llm, pcton, schutz, sprecher, visite
from diktat.ui import Store

pcton.available = lambda: True       # die Aufnahme nimmt auch den Ton des PCs auf, auch wo dieser Test ohne Windows läuft

config.DIR = pathlib.Path(tempfile.mkdtemp())
config.FILE = config.DIR / "config.json"
(config.DIR / "aufnahmen").mkdir()
llm.get_key = lambda *a: ""
sprecher.ready = lambda: True
failed = []


def check(name, ok, extra=""):
    print(("OK   " if ok else "FAIL ") + name, extra if not ok else "")
    if not ok:
        failed.append(name)


class Ctl:
    ready = True
    transcriber = listener = None

    class _S:
        def connect(self, f):
            pass
    sig_heard = _S()
    sig_taught = _S()

    def __init__(self):
        self.cfg = copy.deepcopy(config.DEFAULTS)
        self.cfg["llm"].update(enabled=True, model="m", base_url="https://openrouter.ai/api/v1")
        self.store = Store(tempfile.mktemp(suffix=".sqlite"))
        self.shield_calls, self.shield_answer = [], False

    def shield_start(self, force=False, retry=False):
        self.shield_calls.append((force, retry))
        return self.shield_answer

    def listen_start(self, who=None): return ""
    def listen_stop(self): pass
    def remember(self, *a): pass
    def keep_awake(self, on): pass
    def mute_others(self, reason, on): pass
    def create_shortcuts(self): pass
    def apply_cfg(self): pass
    def rework(self, t, n): pass
    def seen(self): pass
    def input_devices(self): return ["Mikrofon"]
    def parse_keys(self, t): return [x for x in t.replace(" ", "").split("+") if x]
    def autostart_enabled(self): return False
    def set_autostart(self, on): pass


app = QtWidgets.QApplication(sys.argv)
from diktat.hub import Hub

ctl = Ctl()
hub = Hub(ctl)
hub.show()
hub.show_page(1)
V = hub.pages[1][1]


def settle(n=6):
    for _ in range(n):
        app.processEvents()


def hero(size):
    """Liegen Zeit, Wellenform, Startknopf und „Datei laden“ ganz im Bereich, untereinander und in voller Höhe?"""
    hub.resize(*size)
    settle()
    H = V.hero
    parts = [H.clock] + ([H.wave] if H.wave.isVisible() else []) + [H.go, H.file]
    rects = [w.geometry() for w in parts]
    inside = all(H.rect().contains(r) for r in rects)
    below = all(rects[i].bottom() < rects[i + 1].top() for i in range(len(rects) - 1))
    whole = H.clock.height() == H.clock.high and H.go.height() >= 48
    return inside and below and whole and V.hero.isVisible(), (H.height(), H.scale, [(r.top(), r.bottom()) for r in rects])


check("Prompts der Aufnahme: Visite, Meeting-Protokoll, Arztbrief, Pflegebericht", V.task_names == list(config.ON_RECORD), V.task_names)
ok, why = hero((1000, 680))
check("Startzustand in der üblichen Fenstergröße: nichts überlappt, nichts abgeschnitten", ok and V.hero.scale == (1.0, True), why)
check("Übliche Fenstergröße: Der Knopf heißt ausgeschrieben „Neue Aufnahme“", "Neue Aufnahme" in V.new_btn.text()
      and V.title.width() >= V.title.sizeHint().width())
ok, why = hero((860, 560))
check("Startzustand im kleinsten Fenster", ok, why)
check("Kleinstes Fenster: Überschrift und Knopf für die neue Aufnahme sind nicht abgeschnitten",
      V.title.width() >= V.title.sizeHint().width() and V.new_btn.width() >= V.new_btn.sizeHint().width()
      and V.new_btn.text() == "＋", (V.title.width(), V.title.sizeHint().width(), V.new_btn.text()))
hub.set_download(0.07, "Sprachmodell wird einmalig geladen · 7 % (66 von 910 MB)")
ok, why = hero((1000, 680))
check("Startzustand mit dem Band für den Download darüber", ok, why)
ok, why = hero((860, 560))
check("Startzustand im kleinsten Fenster mit Band", ok, why)
hub.set_download(None, "")
hub.resize(1000, 680)
settle()
V.info("Mikrofon nicht gefunden.", bad=True)
ok, why = hero((1000, 680))
check("Fehlermeldung im Startzustand hat Platz", ok and V.hero.note.isVisible(), why)
V.info("")
check("Zeit: jede Ziffer gleich breit", (lambda c: (c.setText("11:11"), c.width())[1] == (c.setText("00:00"), c.width())[1])(V.live_clock))
V.live_clock.setText("1:02:03")
check("Zeit über einer Stunde wird breiter, nicht abgeschnitten", V.live_clock.width() > (V.live_clock.setText("00:00"), V.live_clock.width())[1])

# laufende Aufnahme: Knopf, Zeit und Pegel
V.recording = True
V._rec_look(True)
V._state()
settle()
check("Aufnahme läuft: Knopf heißt Stopp, Zeile mit Zeit und Pegel ist da, der Startzustand weg",
      V.rec.text().strip() == "Stopp" and V.rec.objectName() == "recPillOn" and V.pulse.isVisible() and not V.hero.isVisible())
V.live_wave.feed(0.1)
check("Pegel kommt an", max(V.live_wave.levels) > 0.3)
V.recording = False
V._rec_look(False)
V._state()
settle()
check("Aufnahme beendet: Knopf wieder Aufnahme, Zeile weg", V.rec.text().strip() == "Aufnahme" and not V.pulse.isVisible())

# Zur Aufnahme gehört auch, was der PC abspielt: ohne Schalter und ohne Nachfrage
check("Aufnahme: kein Schalter für den Ton des PCs", not hasattr(V.hero, "pc") and not hasattr(V, "pc_bar"))
started, muted, pc_asked = [], [], []
pc_exec = QtWidgets.QDialog.exec
QtWidgets.QDialog.exec = lambda self: pc_asked.append(self.windowTitle()) or 0
real_start, real_stop, real_mute = V.job.start_recording, V.job.stop_recording, ctl.mute_others
V.job.start_recording = lambda pc=False: started.append(pc)
V.job.stop_recording = lambda: None
ctl.mute_others = lambda reason, on: muted.append((reason, on))
V._record()
settle()
check("Aufnahme: nimmt ohne Nachfrage auch auf, was der PC abspielt, und schaltet deshalb nichts stumm",
      started == [True] and not pc_asked and ("aufnahme", True) not in muted and V.recording
      and V.state.text() == "Nimmt auf … Der Text läuft mit.", (started, pc_asked, muted, V.state.text()))
V._record()
V._recorded("", 0.0, "")
settle()
ctl.cfg["microphone"], old_mic = "Funkmikrofon", ctl.cfg.get("microphone")
V._record()
settle()
check("Aufnahme: Fehlt das gewählte Mikrofon, steht das da, und die Aufnahme läuft trotzdem",
      V.recording and "nicht angeschlossen" in V.state.text(), V.state.text())
V._record()
V._recorded("", 0.0, "")
settle()
ctl.cfg["microphone"], started[1:] = old_mic, []
ctl.cfg["system_audio"] = False                      # nur in der Datei abschaltbar
started.clear(), muted.clear()
V._record()
check("Aufnahme: In der Datei abgeschaltet gilt nur das Mikrofon, und andere Töne werden wie bisher stumm",
      started == [False] and ("aufnahme", True) in muted, (started, muted))
V._record()
V._recorded("", 0.0, "")
ctl.cfg["system_audio"] = True
pcton.available = lambda: False
started.clear()
V._record()
check("Aufnahme: Wo es den Ton des PCs nicht gibt, bleibt es beim Mikrofon", started == [False], started)
V._record()
V._recorded("", 0.0, "")
pcton.available = lambda: True
QtWidgets.QDialog.exec = pc_exec
V.job.start_recording, V.job.stop_recording, ctl.mute_others = real_start, real_stop, real_mute
V.info("")
check("Aufnahme: ab Werk an, kein Schalter in den Einstellungen", config.DEFAULTS["system_audio"] is True
      and "pc_audio" not in config.DEFAULTS and "pc_audio_ack" not in config.DEFAULTS)
check("Einstellungen: Stummschalten gilt fürs Diktat",
      hub.settings.mute.text() == "Andere Töne am PC stumm schalten, solange ich diktiere", hub.settings.mute.text())
V.refresh()
settle()

# Auftrag bei fehlender Namenserkennung: laden und danach von selbst weitermachen, keine Fehlermeldung
state = {"blocked": True}
schutz.blocked = lambda server: state["blocked"]
llm.run = lambda server, instruction, text, key=None: "ERGEBNIS"
V.text.setPlainText("Herr Beispiel in Zimmer 12.")
V._state()
ctl.shield_answer = True
V._task("Pflegebericht")
check("Fehlt die Namenserkennung, wird sie geladen und der Auftrag wartet",
      "wird einmalig geladen" in V.note.text() and len(hub.shield_queue) == 1 and "Pflegebericht" not in V.waiting
      and ctl.shield_calls == [(True, False)], (V.note.text(), ctl.shield_calls))
hub.set_shield(0.43, "Namenserkennung wird einmalig geladen · 43 % (126 von 293 MB)")
check("Der Stand steht unten links", hub.shield_bar.isVisible() and "43 %" in hub.shield_note.text())
state["blocked"] = False
hub.set_shield(None, "")
end = time.time() + 5
while time.time() < end and not ((V.result or {}).get("texts") or {}).get("Pflegebericht"):
    settle(2)
    time.sleep(0.02)
check("Danach läuft der Auftrag von selbst", ((V.result or {}).get("texts") or {}).get("Pflegebericht") == "ERGEBNIS"
      and not hub.shield_queue and not hub.shield_bar.isVisible(), V.result)

def missing(*a, **k):
    raise llm.LlmError(schutz.MISSING)
state["blocked"], ctl.shield_answer, ctl.shield_calls, llm.run = True, False, [], missing
V._task("Visite")
end = time.time() + 5
while time.time() < end and "Visite" not in (V.errors.get("text_errors") or {}):
    settle(2)
    time.sleep(0.02)
check("Lässt sie sich nicht laden: eine Meldung, kein Kreislauf", ctl.shield_calls == [(True, False)] and "Visite" in (V.errors.get("text_errors") or {}), (ctl.shield_calls, V.errors))

# Einstellungen, LLM: eine Liste „Anbieter“ mit Noirdoc, kurze Modellliste, eigener Modellname, Schlüssel bleibt beim Anbieter
keys, asked = {"OpenRouter": "or-geheim"}, []
llm.get_key = lambda profile="": keys.get(profile, "")
llm.set_key = lambda key, profile="": keys.__setitem__(profile, key) if key else keys.pop(profile, None)
answers = {"api.noirdoc.de": ["gemini-3.1-flash-lite", "gemini-4-hydrogen", "gpt-6-luna"]}


def fake_models(server, key=None):
    asked.append((llm.host_of(server["base_url"]), key))
    return answers.get(llm.host_of(server["base_url"]), [])


def wait(done):
    end = time.time() + 5
    while time.time() < end and not done():
        settle(2)
        time.sleep(0.02)
    return done()


def pick(name):
    """Einen Anbieter in der Liste wählen, wie ein Klick."""
    i = L.provider.findText(name)
    L.provider.setCurrentIndex(i)
    L._provider_picked(i)
    settle()


llm.list_models = fake_models
hub.show_page(3)
S = hub.pages[3][1]
S.show_tab(2)
L = S.pages[2]
A = hub.system
A.refresh()
settle()
area = L.findChildren(QtWidgets.QScrollArea)[0]
hub.resize(1000, 680)
settle()
check("Einstellungen, KI: Die Karten sind nicht breiter als das Fenster, kein Knopf ist abgeschnitten",
      area.widget().width() <= area.viewport().width() and L.fetch.geometry().right() <= L.fetch.parentWidget().width(),
      (area.widget().width(), area.viewport().width()))
check("Modell für Brief und Übergabe: Der Eintrag ist von vorn zu lesen", L.v_writer.lineEdit().cursorPosition() == 0
      and L.v_writer.currentText().startswith("Standard"), L.v_writer.currentText())
names = [L.provider.itemText(i) for i in range(L.provider.count()) if L.provider.itemText(i)]
check("Eine Liste „Anbieter“: OpenRouter, Noirdoc, IONOS, STACKIT, die lokalen, zuletzt die eigene Adresse",
      names[:2] == ["OpenRouter", "Noirdoc"] and names[-1].startswith("Eigene Adresse") and len(names) == 7
      and not hasattr(L, "preset"), names)
check("Gewählt ist der gespeicherte Anbieter; die Adresse steht nur bei eigenen Servern daneben",
      L.provider.currentText() == "OpenRouter" and L.url.isHidden() and L.delete.isHidden(), L.provider.currentText())
check("Die bisherige Wahl bleibt wählbar und gewählt", L.model_name() == "m" and L.active == "OpenRouter", (L.model_name(), L.active))
check("Bei OpenRouter steht die kurze Liste oben, Gemini 4 Hydrogen zuerst",
      [L.model.itemData(i) for i in range(4)] == [m for m, _ in llm.picks("https://openrouter.ai/api/v1")]
      and L.model.itemData(0) == "google/gemini-4-hydrogen@low", [L.model.itemData(i) for i in range(L.model.count())])
from PySide6 import QtCore, QtGui
from PySide6.QtCore import Qt
before = L.model.currentIndex()
for _ in range(3):
    QtWidgets.QApplication.sendEvent(L.model, QtGui.QWheelEvent(
        QtCore.QPointF(10, 10), L.model.mapToGlobal(QtCore.QPoint(10, 10)).toPointF(), QtCore.QPoint(0, 0), QtCore.QPoint(0, 120),
        Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False))
check("Das Mausrad über einem Auswahlfeld verstellt nichts", L.model.currentIndex() == before and L.model_name() == "m",
      (before, L.model.currentIndex()))
pick("Noirdoc")
check("Noirdoc gewählt: Adresse und Vorgabe Gemini 4 Hydrogen mit wenig Nachdenken",
      L.url.text() == "https://api.noirdoc.de/v1" and L.model_name() == "gemini-4-hydrogen@low" and L.active == "Noirdoc"
      and L.url.isHidden(), (L.url.text(), L.model_name(), L.active))
check("Der Schlüssel von OpenRouter geht nicht an Noirdoc", L._live()[1] == "" and not asked
      and "einfügen" in L.key.placeholderText(), (L._live()[1], asked, L.key.placeholderText()))
check("Hinweis zu Noirdoc steht sichtbar unter der Adresse, als ein Satz",
      "Noirdoc" in L.advice.text() and not L.advice.isHidden() and L.advice.text().count(".") <= 1, L.advice.text())
L.key.setText("px-probe")
L.save()
check("Speichern legt den Anbieter Noirdoc mit eigenem Schlüssel an; der von OpenRouter bleibt",
      keys == {"OpenRouter": "or-geheim", "Noirdoc": "px-probe"}
      and [p["name"] for p in ctl.cfg["llm_profiles"]] == ["OpenRouter", "Noirdoc"]
      and ctl.cfg["llm"]["profile"] == "Noirdoc" and ctl.cfg["llm"]["model"] == "gemini-4-hydrogen@low"
      and L.provider.currentText() == "Noirdoc", (keys, ctl.cfg["llm_profiles"], ctl.cfg["llm"]))
check("Nach dem Speichern eines Schlüssels fragt LocalScribe die Modellliste ab",
      wait(lambda: "Verbunden" in L.status.text()) and asked == [("api.noirdoc.de", None)], (L.status.text(), asked))
names = [L.model.itemData(i) for i in range(L.model.count())]
check("Liste vom Server: nur was er meldet, die kurze Liste oben, der Rest unter dem Strich",
      names == ["gemini-4-hydrogen@low", "gemini-3.1-flash-lite", None, "gemini-4-hydrogen", "gpt-6-luna"]
      and L.model_name() == "gemini-4-hydrogen@low", names)
ask = QtWidgets.QInputDialog.getText
QtWidgets.QInputDialog.getText = staticmethod(lambda *a, **k: ("mein-modell@low", True))
L._add_model()
check("Eigener Modellname über +: gewählt, gemerkt, entfernbar",
      L.model_name() == "mein-modell@low" and ctl.cfg["llm_models"] == {"api.noirdoc.de": ["mein-modell@low"]}
      and not L.drop.isHidden(), (L.model_name(), ctl.cfg.get("llm_models")))
QtWidgets.QInputDialog.getText = staticmethod(lambda *a, **k: ("google/gemma-4-31B-it", True))
L._add_model()
check("Ein Modell eines Anbieters ohne Verschwiegenheitsverpflichtung nimmt LocalScribe bei Noirdoc nicht an",
      L.model_name() == "mein-modell@low" and "nicht an" in L.note.text(), (L.model_name(), L.note.text()))
L._drop_model()
check("Entfernen: zurück zur Vorgabe", L.model_name() == "gemini-4-hydrogen@low" and ctl.cfg["llm_models"]["api.noirdoc.de"] == []
      and L.drop.isHidden(), (L.model_name(), ctl.cfg["llm_models"]))
asked.clear()
pick("OpenRouter")
check("Zurück zu OpenRouter: dessen Modell und Schlüssel kommen mit",
      L.active == "OpenRouter" and L.model_name() == "m" and L._live()[1] is None and "gespeichert" in L.key.placeholderText()
      and wait(lambda: asked == [("openrouter.ai", None)]), (L.active, L.model_name(), asked))
pick("Eigene Adresse …")
check("Eigene Adresse: Das Feld für die Adresse erscheint, kein fremder Schlüssel geht mit",
      not L.url.isHidden() and L.url.text() == "" and L.active == "" and L._live()[1] == "", (L.active, L._live()[1]))
L.url.setText("https://ki.klinik.example/v1")
QtWidgets.QInputDialog.getText = staticmethod(lambda *a, **k: ("haus-modell", True))
L._add_model()
L.key.setText("haus-geheim")
L.save()
check("Speichern macht daraus einen eigenen Anbieter mit eigenem Schlüssel, in der Liste unter den bekannten",
      keys.get("ki.klinik.example") == "haus-geheim" and ctl.cfg["llm"]["profile"] == "ki.klinik.example"
      and L.provider.currentText() == "ki.klinik.example" and not L.delete.isHidden() and not L.url.isHidden()
      and ctl.cfg["llm"]["model"] == "haus-modell", (keys, ctl.cfg["llm"], L.provider.currentText()))
L._delete()
check("Löschen nimmt den eigenen Anbieter und seinen Schlüssel wieder heraus",
      "ki.klinik.example" not in keys and [p["name"] for p in ctl.cfg["llm_profiles"]] == ["OpenRouter", "Noirdoc"], keys)
QtWidgets.QInputDialog.getText = ask
pick("Noirdoc")
L.save()
schutz.blocked = lambda server: False

# Einstellungen, Prompts: Sammlung, drei Haken; die Menüpunkte links stehen im Reiter App
S.show_tab(3)
P = S.pages[3]
settle()
check("Fünf Reiter: Diktat, Profile, KI, Prompts, App; die Sammlung der Prompts steht unter Prompts",
      [S.tabs.button(i).text() for i in range(5)] == ["Diktat", "Profile", "KI", "Prompts", "App"]
      and P.list.count() == len(ctl.cfg["prompts"]) and not hasattr(L, "list"))
row = [p["name"] for p in ctl.cfg["prompts"]].index("E-Mail")
P.list.setCurrentRow(row)
check("Ab Werk: Was kein Knopf auf der Seite Aufnahme ist, steht in der Auswahlliste „Meine Prompts“",
      not P.on_record.isChecked() and P.on_list.isChecked() and not P.on_pin.isChecked())
P.new_prompt(name="Tumorboard-Notiz", text="Schreibe eine Notiz für das Tumorboard.")
P.on_pin.setChecked(True)
P.save()
hub.rebuild_nav()
pinned = [b.property("prompt") for b in hub.pins]
check("Angepinnter Prompt steht als Menüpunkt links, unter Aufnahme",
      pinned == ["Tumorboard-Notiz"] and hub.nav.indexOf(hub.pins[0]) == hub.nav.indexOf(hub.buttons.button(1)) + 1, pinned)
ctl.cfg["menu_hidden"] = ["Wortschatz", "Verlauf"]          # aus einer Fassung bis 2.4.0: zählt nicht mehr
hub.rebuild_nav()
check("Die Leiste zeigt immer alle vier Seiten; es gibt dafür keine Einstellung mehr",
      not any(hub.buttons.button(i).isHidden() for i in range(4)) and not hasattr(A, "menu")
      and "Leiste links" not in [w.text() for w in A.findChildren(QtWidgets.QLabel)])
ctl.cfg["menu_hidden"] = []

# Einstellungen, Prompts: Das Zeichen neben der Anweisung formuliert aus oder verbessert (wie auf der Seite Aufnahme)
hub.show_page(3)
S.show_tab(3)
P.list.setCurrentRow(P.list.count() - 1)
polished = []
llm.chat = lambda server, system, user, json_mode=False, key=None: polished.append((server["model"], system, user)) or "„Schreibe eine kurze Notiz für das Tumorboard. Übernimm nur, was gesagt wurde, und erfinde nichts.“"
before = P.text.toPlainText()
P._spark()
check("Reiter Prompts: Das KI-Zeichen schreibt die Anweisung neu, mit dem eingestellten Modell, Name und Eingabe gehen mit",
      wait(lambda: P.text.toPlainText().startswith("Schreibe eine kurze Notiz")) and polished[-1][1] == config.POLISH
      and polished[-1][0] == ctl.cfg["llm"]["model"] and before in polished[-1][2] and P.name.text() in polished[-1][2]
      and P.spark.isEnabled() and "nicht gespeichert" in P.note.text(), (polished[-1:], P.note.text()))
P.text.undo()
check("Strg + Z holt die alte Anweisung zurück", P.text.toPlainText() == before, P.text.toPlainText())
P.text.setPlainText("")
P._spark()
check("Ohne Text fragt das Zeichen niemanden", len(polished) == 1 and "Erst Stichworte" in P.note.text(), P.note.text())
P.text.setPlainText(before)
hub.show_page(1)

# Seite Aufnahme: Auswahlliste, eigener Prompt, angepinnter Prompt
ran = []
llm.run = lambda server, instruction, text, key=None: ran.append((instruction, text)) or "ERGEBNIS"
hub.show_page(1)
V._new()
settle()
check("Neben der Überschrift steht „Neue Aufnahme“; der kleine Knopf „Neu“ in der Leiste ist weg",
      "Neue Aufnahme" in V.new_btn.text() and not [b for b in V.bar.findChildren(QtWidgets.QPushButton) if b.text() == "Neu"])
V.text.setPlainText("Herr Beispiel in Zimmer 12.")
V._state()
settle()
listed = [a.text() for a in V.more.menu().actions() if a.text()]
check("Auswahlliste „Meine Prompts“: was nicht als Knopf dasteht, dazu der Weg in die Sammlung",
      "Tumorboard-Notiz" in listed and "E-Mail" in listed and "Visite" not in listed and listed[-1].startswith("Sammlung"), listed)
check("Zeile „Eigener Prompt“ steht unter den Knöpfen; ohne Text ist „Ausführen“ aus",
      V.own.isVisible() and not V.own_run.isEnabled() and V.own_keep.isHidden())
V.own_text.setPlainText("Zusammenfassung mit Fokus auf den Zeitplan")
V._own_run()
check("Eigener Prompt: läuft mit genau diesem Text als Anweisung, Ergebnis als eigener Block",
      wait(lambda: ((V.result or {}).get("texts") or {}).get(V.OWN) == "ERGEBNIS")
      and ran[-1] == ("Zusammenfassung mit Fokus auf den Zeitplan", "Herr Beispiel in Zimmer 12."), ran[-1:])
# Hinweiszeilen der Klinik-Prompts: unter dem Eintrag zu sehen, aber nicht in dem, was „Kopieren“ nimmt
import diktat.hub as hubmod
copies, _button = [], hubmod.copy_button
hubmod.copy_button = lambda get_text, text="Kopieren": copies.append(get_text) or _button(get_text, text)
llm.run = lambda server, instruction, text, key=None: "S:\n- Befinden gut\n\nNicht diktiert: Untersuchungsbefund, Beurteilung"
V._task("Visite")
wait(lambda: "Nicht diktiert" in (((V.result or {}).get("texts") or {}).get("Visite") or ""))
settle()
hubmod.copy_button = _button
box = next(b for b in V.text_boxes if b.findChild(QtWidgets.QLabel, "boxTitle").text() == "Visite")
hints = [l.text() for l in box.findChildren(QtWidgets.QLabel, "hint")]
shown = [l.text() for l in box.findChildren(QtWidgets.QLabel) if l.objectName() not in ("hint", "boxTitle", "muted")]
copied = [get() for get in copies]
check("„Nicht diktiert“ steht als Hinweis unter dem Eintrag und wird nicht mitkopiert",
      hints == ["Nicht diktiert: Untersuchungsbefund, Beurteilung"] and "S:\n- Befinden gut" in shown
      and "S:\n- Befinden gut" in copied and not [c for c in copied if "Nicht diktiert" in c], (hints, shown, copied))
llm.run = lambda server, instruction, text, key=None: ran.append((instruction, text)) or "ERGEBNIS"
sent = []
llm.chat = lambda server, system, user, json_mode=False, key=None: sent.append((server["model"], system, user)) or "„Fasse zusammen. Übernimm nur, was gesagt wurde, und erfinde nichts.“"
V._spark()
check("Das KI-Zeichen formuliert die kurze Eingabe aus: schnelles Modell, Eingabe und Transkript gehen mit, ohne Anführungszeichen",
      wait(lambda: V.own_text.toPlainText().startswith("Fasse zusammen")) and sent[-1][0] == "gemini-3.1-flash-lite"
      and sent[-1][1] == config.SPARK and "Fokus auf den Zeitplan" in sent[-1][2] and "Zimmer 12" in sent[-1][2]
      and V.spark.isEnabled(), sent[-1:])
QtWidgets.QInputDialog.getText = staticmethod(lambda *a, **k: ("Zeitplan", True))
V._own_keep()
QtWidgets.QInputDialog.getText = ask
kept = config.prompt_by_name(ctl.cfg, "Zeitplan")
check("In die Sammlung: als Prompt gespeichert und sofort in der Auswahlliste",
      kept and kept["text"].startswith("Fasse zusammen") and "Zeitplan" in [a.text() for a in V.more.menu().actions()], kept)
hub._nav(hub.PIN)
settle()
check("Angepinnter Prompt: eigene Seite mit seinem Namen, die Aufnahme beginnt leer, die vorige liegt unter Gespeichert",
      V.pin == "Tumorboard-Notiz" and V.title.toolTip() == "Tumorboard-Notiz" and hub.pins[0].isChecked() and V.hero.isVisible()
      and "Tumorboard-Notiz" in V.hero.hint.text() and len(V.store.rows()) >= 1, (V.pin, V.title.text()))
ran.clear()
V.text.setPlainText("Fall eins im Tumorboard.")
V._recorded("Fall eins im Tumorboard.", 12.0, "")
check("Nach dem Stopp läuft der angepinnte Prompt von selbst",
      wait(lambda: ((V.result or {}).get("texts") or {}).get("Tumorboard-Notiz") == "ERGEBNIS")
      and ran[-1][0] == "Schreibe eine Notiz für das Tumorboard.", ran)
hub.show_page(1)
check("Zurück zu „Aufnahme“: wieder die normale Seite", V.pin == "" and V.title.text() == "Aufnahme" and hub.buttons.button(1).isChecked()
      and not V.hero.hint.isVisible())

# Listen: Klick öffnet, Stift und X beim Überfahren, Papierkorb mit Zurückholen
V._tab(1)
settle()
rows = [V.lists[0][1].itemAt(i).widget() for i in range(V.lists[0][1].count() - 1)]
count = len(rows)
check("Gespeichert: eine Zeile je Aufnahme, die Zeichen erscheinen erst beim Überfahren, unten keine Knöpfe mehr",
      count >= 2 and all(b.isHidden() for b in rows[0].signs) and [b.toolTip() for b in rows[0].signs] == ["Umbenennen", "In den Papierkorb"])
rows[0].enterEvent(QtGui.QEnterEvent(QtCore.QPointF(5, 5), QtCore.QPointF(5, 5), QtCore.QPointF(5, 5)))
check("Beim Überfahren stehen Stift und X da", all(not b.isHidden() for b in rows[0].signs))
rows[0].signs[1].click()
settle()
check("X legt die Zeile in den Papierkorb, ohne Auswählen",
      V.lists[0][1].count() - 1 == count - 1 and V.lists[1][1].count() - 1 == 1 and "(1)" in V.tabs.button(2).text())
V._tab(2)
settle()
gone = V.lists[1][1].itemAt(0).widget()
check("Papierkorb: Zurückholen und endgültig löschen", [b.toolTip() for b in gone.signs] == ["Zurückholen", "Endgültig löschen"])
gone.signs[0].click()
settle()
check("Zurückholen bringt die Zeile wieder", V.lists[0][1].count() - 1 == count and V.lists[1][1].count() - 1 == 0)
V._tab(1)
settle()
first = V.lists[0][1].itemAt(0).widget()
first.on_open()
settle()
check("Klick auf die Zeile öffnet die Aufnahme", V.stack.currentIndex() == 0 and V.case is not None and V.text.toPlainText().strip() != "")

# Übergabe: keine eigene Seite mehr, sondern eine Auswahl auf der Seite Aufnahme
hub.resize(1000, 680)
hub.show_page(1)
V._new()
V.text.setPlainText("95-jährige Patientin, Sturz auf den Kopf, nimmt Apixaban. Kurz bewusstlos, jetzt wach.")
settle()
check("Es gibt vier Seiten; die Seite Übergabe ist weg", [name for name, _ in hub.pages] == ["Verlauf", "Aufnahme", "Wortschatz", "Einstellungen"])
check("Aufnahme: „Übergabe“ steht bei den Prompts und bietet die drei Bereiche an",
      V.hand.isVisible() and [a.text() for a in V.hand.menu().actions()] == ["Notaufnahme", "Normalstation", "Intensivstation"])
check("In der Standardgröße stehen alle Knöpfe in einer Zeile; das Wort „Daraus machen:“ weicht dafür",
      not V.task_label.isVisible() and len({V.task_row.itemAt(k).geometry().y() // 20 for k in range(1, V.task_row.count())}) == 1)
hub.resize(1300, 800)
settle()
check("Im breiten Fenster steht „Daraus machen:“ davor", V.task_label.isVisible())
hub.resize(1000, 680)
settle()
calls = []
JEV = {"noul": {"admission": 0.91, "shock_red": 0.04, "shock_orange": 0.31, "ecg": 0.97, "iv_access": 0.93, "blood": 0.96,
                "monitoring": 0.88, "sepsis_screening": 0.05, "img_sono": 0.12, "img_xray": 0.35, "img_ct": 0.98,
                "img_mri": 0.03, "img_echo": 0.41},
       "choice": {"placement": {"choice": "emergency_department", "p": 0.99}, "specialty": {"choice": "trauma_surgery", "p": 0.62},
                  "lab_profile": {"choice": "basis2", "p": 0.7}, "ct_contrast": {"choice": "without_contrast", "p": 0.93}},
       "model": "typesafe/jev-1.14", "at": 0}
DOC = {"documentation": {"anamnese": "Sturz mit Kopfanprall unter Apixaban.", "befund": "GCS 15."},
       "safetyAlerts": [{"severity": "warning", "context": "Sturz unter Antikoagulation", "suggestion": "cCT."}],
       "followUpQuestions": [{"question": "Wann war die letzte Einnahme von Apixaban?", "rationale": "Blutungsrisiko.", "priority": "critical"},
                             {"question": "Gab es eine Bewusstlosigkeit vor dem Sturz?", "rationale": "Synkope.", "priority": "high"},
                             {"question": "Besteht die Dyspnoe erst seit dem Sturz?", "rationale": "Rippenfraktur.", "priority": "medium"}],
       "codes": [{"code": "S01.0", "description": "Offene Wunde der behaarten Kopfhaut"}],
       "patientHandout": {"title": "Information", "content": "Sie sind gestürzt."}}
visite.triage = lambda cfg, text, request=None, frame="zna": calls.append(("jev", frame, text)) or {**JEV, "frame": frame}
visite.analyse = lambda cfg, text, ask=None, frame="zna": calls.append(("brief", frame, text)) or {**DOC, "frame": frame}
answer = [QtWidgets.QDialog.Rejected]
asked = []
real_exec = QtWidgets.QDialog.exec
QtWidgets.QDialog.exec = lambda self: asked.append(self.windowTitle()) or answer[0]
V._handover("zna")
settle()
check("Vor der ersten Übergabe kommt der Hinweis „kein Medizinprodukt“; ohne „Verstanden“ läuft nichts",
      asked == ["Übergabe"] and not calls and not ctl.cfg.get("handover_ack") and not V.deck.isVisible())
answer[0] = QtWidgets.QDialog.Accepted
from diktat import jev
real_available = jev.available
jev.available = lambda server: True
V._handover("zna")
check("Nach „Verstanden“ läuft die Übergabe: Ersteinschätzung und Dokument, für den gewählten Bereich",
      wait(lambda: len(calls) == 2 and not V.waiting) and {c[:2] for c in calls} == {("jev", "zna"), ("brief", "zna")}
      and ctl.cfg.get("handover_ack") is True, calls)
settle()
spots = {k: V.cards.getItemPosition(V.cards.indexOf(b)) for k, b in V.boxes.items()}
check("Das Ergebnis steht auf der Seite Aufnahme: Zeile mit Bereich und „Neu erzeugen“, darunter sechs Blöcke",
      V.deck.isVisible() and V.deck_title.text() == "ÜBERGABE · NOTAUFNAHME" and V.again.isEnabled() and len(V.boxes) == 6
      and V.col.indexOf(V.deck) == 0, V.deck_title.text())
check("Zwei Spalten: Einschätzung und Sicherheitsnetz nebeneinander, Rückfragen und Dokument über die ganze Breite",
      spots["jev"] == (0, 0, 1, 1) and spots["netz"] == (0, 1, 1, 1) and spots["fragen"] == (1, 0, 1, 2)
      and spots["brief"] == (2, 0, 1, 2) and spots["codes"] == (3, 0, 1, 1) and spots["info"] == (3, 1, 1, 1), spots)
check("Einschätzung und Sicherheitsnetz sind gleich breit und gleich hoch",
      abs(V.boxes["jev"].width() - V.boxes["netz"].width()) <= 1 and V.boxes["jev"].height() == V.boxes["netz"].height(),
      (V.boxes["jev"].size(), V.boxes["netz"].size()))
from diktat.hub import Tiles
tiles = V.boxes["fragen"].findChild(Tiles)
check("Die Rückfragen stehen zu zweit nebeneinander, die dritte füllt die Breite",
      tiles is not None and tiles.cols == 2 and tiles.grid.getItemPosition(2) == (1, 0, 1, 2), tiles and tiles.cols)
edge = lambda w: w.mapTo(V, QtCore.QPoint(w.width(), 0)).x()
check("Reiter, Titel, Text und Ergebnis enden an derselben Kante",
      len({edge(V.tabs.button(2)), edge(V.name), edge(V.text), edge(V.again), edge(V.boxes["netz"]), edge(V.boxes["brief"])}) == 1,
      [edge(w) for w in (V.tabs.button(2), V.name, V.text, V.again, V.boxes["netz"], V.boxes["brief"])])
check("Der Rollbalken steht daneben und nimmt dem Ergebnis keine Breite",
      V.area.verticalScrollBar().isVisible() and edge(V.area) > edge(V.boxes["brief"]))
calls.clear()
asked.clear()
V._answer(1, "Wann war die letzte Einnahme von Apixaban?", "heute Morgen gegen 8 Uhr")
settle()
check("Eine beantwortete Rückfrage liegt in der Ablage, mit der Antwort auf dem Kärtchen",
      len(V.items) == 1 and V.tray.isVisible() and "heute Morgen" in V.tray_row.itemAt(1).widget().text(), V.items)
V.again.click()
check("„Neu erzeugen“ wertet mit der Antwort aus, ohne den Hinweis noch einmal zu zeigen",
      wait(lambda: len(calls) == 2 and not V.waiting) and all("heute Morgen gegen 8 Uhr" in c[2] for c in calls) and not asked, calls)
jev.available = lambda server: False                 # ein Anbieter ohne Jev, etwa Noirdoc oder ein Server im Haus
V._handover("its")
check("Ein anderer Bereich wertet neu aus und steht in der Zeile; ohne Jev kommt das Dokument trotzdem an",
      wait(lambda: len(calls) == 3 and not V.waiting) and calls[-1][:2] == ("brief", "its")
      and V.deck_title.text() == "ÜBERGABE · INTENSIVSTATION" and ctl.cfg.get("handover_frame") == "its"
      and (V.result or {}).get("frame") == "its" and "documentation" in (V.result or {}) and "jev" not in (V.result or {}),
      (calls[-1][:2], V.deck_title.text(), sorted(V.result or {})))
jev.available = real_available
V._task("Visite")
check("Ein Prompt danach steht über der Übergabe: Was zuletzt erzeugt wurde, steht oben",
      wait(lambda: ((V.result or {}).get("texts") or {}).get("Visite") == "ERGEBNIS") and V.col.indexOf(V.deck) == 1
      and V.texts_host.isVisible())
case = V.case
V._new()
check("Neue Aufnahme: die Zeile der Übergabe ist weg", not V.deck.isVisible() and not V.items)
V._open(case)
settle()
check("Der gespeicherte Fall kommt mit Bereich, Ablage und Reihenfolge zurück",
      V.deck.isVisible() and V.deck_title.text() == "ÜBERGABE · INTENSIVSTATION" and len(V.items) == 1 and V.frame() == "its"
      and V.col.indexOf(V.deck) == 1, (V.deck_title.text(), V.frame()))
old = V.store.save(None, "Bett 7", "Verlauf, erfunden.", {"items": [{"label": "Eintrag 1", "content": "Aufnahme, erfunden."}], "frame_next": "station"})
V._open(old)
settle()
check("Ein übernommener Fall ohne Auswertung zeigt seine Ablage und „Auswerten“",
      V.deck.isVisible() and V.tray.isVisible() and V.again.text() == "Auswerten" and V.again.isEnabled() and not V.boxes
      and len(V.items) == 1, (V.deck.isVisible(), V.again.text(), len(V.boxes)))
calls.clear()
V.again.click()
check("„Auswerten“ dort wertet Ablage und Text zusammen aus, für den Bereich, den der Fall hatte",
      wait(lambda: len(calls) >= 1 and not V.waiting) and all("Aufnahme, erfunden." in c[2] and "Verlauf, erfunden." in c[2] for c in calls)
      and {c[1] for c in calls} == {"station"} and V.deck_title.text() == "ÜBERGABE · NORMALSTATION"
      and V.again.text() == "Neu erzeugen" and len(V.boxes) == 6, calls)
V._new()
QtWidgets.QDialog.exec = real_exec
hub.show_page(3)
S.show_tab(3)
PP = S.pages[3]
PP._discard()                                     # frühere Prüfungen haben die Seite verändert
PP.offer.click()                                  # Reiter Prompts, Karte Übergabe: ein Klick gilt sofort
hub.show_page(1)
settle()
check("Im Reiter Prompts abgewählt, verschwindet die Auswahl „Übergabe“ von der Seite Aufnahme",
      ctl.cfg["menu_hidden"] == ["Übergabe"] and V.task_hand is False and not PP.dirty
      and "Übergabe  ▾" not in [V.task_row.itemAt(k).widget().text() for k in range(V.task_row.count())],
      (ctl.cfg["menu_hidden"], V.task_hand, PP.dirty))
hub.show_page(3)
PP.offer.click()
check("Wieder angekreuzt, steht die Übergabe wieder auf der Seite Aufnahme", ctl.cfg["menu_hidden"] == [] and PP.offer.isChecked())
S.show_tab(0)
settle()
check("Sprecher trennen steht in den Einstellungen und ist ab Werk an; in der Leiste der Aufnahme steht es nicht mehr",
      hub.settings.speakers.isChecked() and ctl.cfg["speakers"] is True and not V.split.isVisibleTo(V))
hub.settings.speakers.setChecked(False)
hub.settings.save()
check("Abschalten in den Einstellungen gilt", ctl.cfg["speakers"] is False)
hub.settings.speakers.setChecked(True)
hub.settings.save()

# Keine Seite ist breiter als ihr Fenster: Sonst schneidet das Fenster die Karten rechts ab (so bis 2.1.1 unter
# Einstellungen, damals Reiter Allgemein, wegen eines Ankreuzfelds mit einem Text von 960 Pixeln in einer Zeile).
from diktat.hub import Check
wide = []
for size in ((1000, 680), (860, 560)):
    hub.resize(*size)
    settle()
    for i, (name, page) in enumerate(hub.pages):
        hub.show_page(i)
        for k, sub in enumerate(getattr(page, "pages", None) or [page]):
            if hasattr(page, "show_tab"):
                page.show_tab(k)
            settle()
            if sub.minimumSizeHint().width() > sub.width():
                wide.append((size, name, k, "Seite", sub.minimumSizeHint().width(), sub.width()))
            for area in sub.findChildren(QtWidgets.QScrollArea):
                inner = area.widget()
                if inner is not None and area.isVisible() and inner.width() > area.viewport().width() + 1:
                    wide.append((size, name, k, inner.width(), area.viewport().width()))
check("Keine Seite ist breiter als ihr Fenster, in der Standardgröße und in der kleinsten Größe", not wide, wide)
hub.resize(1000, 680)
settle()
long = Check("Einmal am Tag von selbst nach Updates fragen (bei GitHub; von dir wird dabei nichts übertragen). "
             "Gibt es eines, leuchtet unten links der Knopf „Update“.")
check("Ankreuzfeld mit langem Text: Der Text bricht um, statt Breite zu fordern",
      long.minimumSizeHint().width() < 200 and long.heightForWidth(300) > long.heightForWidth(900) >= 18
      and long.text().startswith("Einmal am Tag"), (long.minimumSizeHint().width(), long.heightForWidth(300), long.heightForWidth(900)))
long.resize(400, long.heightForWidth(400))
long.click()
check("Es bleibt ein Ankreuzfeld: Klick schaltet um, auch auf dem Text", long.isChecked() and long.hitButton(QtCore.QPoint(300, 30)))
check("Einstellungen: Die Ankreuzfelder mit langen Texten brechen um",
      all(isinstance(w, Check) for w in (hub.system.auto_check, hub.settings.signs, hub.settings.warm, L.protect, L.fix)))

# Vorschau der laufenden Äußerung (grau) und fertiger Text: Der fertige Text darf das Grau nicht erben
from PySide6 import QtCore as _QtCore, QtGui as _QtGui


def grey_at(edit, pos):
    c = _QtGui.QTextCursor(edit.document())
    c.setPosition(pos)
    c.setPosition(pos + 1, _QtGui.QTextCursor.KeepAnchor)
    brush = c.charFormat().foreground()
    return brush.style() != _QtCore.Qt.NoBrush and brush.color().name() == "#7a7a7a"


_V = hub.pages[1][1]                        # Seite Aufnahme
_V.before = ""
_V.text.setPlainText("")
_V._live("", "eins zwei")
first = grey_at(_V.text, 0)
_V._live("Eins zwei.")
check("Aufnahme: Der fertige Text erbt nicht das Grau der Vorschau", first and not grey_at(_V.text, 0), (first, _V.text.toPlainText()))
_V._live("Eins zwei.", "drei vier")
check("Aufnahme: Die Vorschau steht grau hinter dem fertigen Text", not grey_at(_V.text, 0) and grey_at(_V.text, len("Eins zwei.") + 2))
_V._live("Eins zwei. Drei vier.")
check("Aufnahme: Nach der Vorschau hat wieder der ganze Text die Textfarbe", not grey_at(_V.text, 0) and not grey_at(_V.text, 15))
_V.text.setPlainText("")

# ---- 2.4.0: Profile ab Werk, Einstellungen in fünf Reitern, Speichern ohne vergessbaren Knopf ----
import json as _json
import zipfile as _zipfile
from diktat.hub import initials

config.PROFILE_ROOT = pathlib.Path(tempfile.mkdtemp()) / "profile"
ctl.cfg["profile_label"] = "Dr. Sommer"
hub.profile_refresh()
menu = QtWidgets.QMenu()
hub.profile_actions(menu)
entries = [a.text() for a in menu.actions() if a.text()]
check("Profil-Knopf ist ohne Einschalten da und nennt das Profil dieses Rechners",
      hub.profile_btn.isVisibleTo(hub) and "Dr. Sommer" in hub.profile_btn.text() and not config.PROFILE_ROOT.exists(),
      hub.profile_btn.text())
check("Profil-Menü: dieser Rechner, anlegen, exportieren, importieren, verwalten",
      entries == ["Dr. Sommer  ·  dieser Rechner", "Neues Profil …", "Profil exportieren …", "Profil importieren …",
                  "Profile verwalten …"], entries)
check("Rundes Zeichen: Anfangsbuchstaben", initials("Cem Özel") == "CÖ" and initials("Station 3 Nacht") == "S3"
      and initials("mbeispiel") == "M" and initials("") == "?")

# Reiter Diktat: Ein Klick gilt sofort, ohne Knopf „Speichern“
hub.show_page(3)
S.show_tab(0)
D = hub.settings
settle()
seen = []
ctl.apply_cfg = lambda: seen.append(1)
before = bool(ctl.cfg.get("mute_others"))
D.mute.click()
check("Diktat: Ein Klick auf einen Schalter ist sofort gespeichert",
      ctl.cfg["mute_others"] is (not before) and len(seen) == 1 and D.note.text() == "Gespeichert"
      and not D.findChildren(QtWidgets.QPushButton, "primary"), (ctl.cfg.get("mute_others"), seen, D.note.text()))
D.mute.click()
D.hold.setText("f7")
D.hold.sig_changed.emit()
check("Diktat: Eine neue Taste gilt sofort", ctl.cfg["hotkey_hold"] == ["f7"], ctl.cfg["hotkey_hold"])
D.hold.setText("ctrl+win")
D.hold.sig_changed.emit()
ctl.cfg["microphone"] = "Headset am Dock"
D.refresh()
D.clip.click(); D.clip.click()
check("Diktat: Ein gewähltes Mikrofon, das gerade nicht angeschlossen ist, bleibt gewählt",
      ctl.cfg["microphone"] == "Headset am Dock" and "nicht angeschlossen" in D.mic.currentText(), D.mic.currentText())
ctl.cfg["microphone"] = None
D.refresh()

# Reiter KI: Schalter sofort, Anbieter und Modell mit der Leiste „Ungespeicherte Änderungen“
S.show_tab(2)
settle()
was = L.url.text()
check("KI: Ohne Änderung ist keine Leiste da", not L.dirty and L.bar.isHidden() and S.tabs.button(2).text() == "KI")
n = len(seen)
L.fix.click()
check("KI: Die Schalter gelten sofort und brauchen die Leiste nicht",
      ctl.cfg["llm_fix"] is L.fix.isChecked() and len(seen) == n + 1 and not L.dirty)
L.fix.click()
L.url.setText("https://ki.example/v1")
L.url.textEdited.emit("https://ki.example/v1")
settle()
check("KI: Eine geänderte Adresse zeigt die Leiste und einen Punkt am Reiter",
      L.dirty and L.bar.isVisibleTo(L) and S.tabs.button(2).text() == "KI •" and S.strips[0].button(2).text() == "KI •")
S.show_tab(0)
S.show_tab(2)
check("KI: Nach dem Wechsel des Reiters steht die Eingabe noch da", L.url.text() == "https://ki.example/v1" and L.dirty)
L._discard()
check("KI: „Verwerfen“ stellt den gespeicherten Stand wieder her", L.url.text() == was and not L.dirty
      and L.bar.isHidden() and S.tabs.button(2).text() == "KI")

# Reiter Prompts: Übergabe gehört dazu und wird mit der Seite gespeichert
S.show_tab(3)
P._discard()                                # weiter oben blieb ein ausformulierter Prompt ungespeichert stehen
settle()
check("Prompts: Der Prompt für die Notaufnahme und die Hausregeln stehen hier, nicht mehr unter KI",
      hasattr(P, "v_prompt") and hasattr(P, "v_rules") and not hasattr(L, "v_prompt") and hasattr(L, "v_writer")
      and P.v_prompt.toPlainText().strip() == visite.PROMPT.strip() and not P.dirty)
P.v_rules.setPlainText("Schockraum ab NEWS 7.")
check("Prompts: Getippte Hausregeln sind eine ungespeicherte Änderung", P.dirty and S.tabs.button(3).text() == "Prompts •")
P.save()
check("Prompts: „Speichern“ in der Leiste sichert sie", ctl.cfg["visite_rules"] == "Schockraum ab NEWS 7." and not P.dirty
      and ctl.cfg["visite_prompt"] == "")
P.v_rules.setPlainText("")
P.save()

# Reiter Profile: Zeilen, anlegen, exportieren, importieren, umbenennen, löschen
ctl.cfg["dictionary"] = {"Riba": "RIVA"}
ctl.cfg["vocabulary"] = ["Apixaban"]
config.save(ctl.cfg)
S.show_tab(1)
settle()
F = hub.people
rows = lambda: [F.rows.itemAt(i).widget() for i in range(F.rows.count())]
texts = lambda w: " | ".join(x.text() for x in w.findChildren(QtWidgets.QLabel) if x.text())
check("Profile: Das Profil dieses Rechners steht als Zeile da, gewählt, mit Zahlen und ohne „Löschen“",
      len(rows()) == 1 and rows()[0].objectName() == "personOn" and "Dr. Sommer" in texts(rows()[0])
      and "Wörterbuch 1" in texts(rows()[0]) and "Wortschatz 1" in texts(rows()[0])
      and [b.text() for b in rows()[0].findChildren(QtWidgets.QPushButton)] == ["Umbenennen", "Exportieren"], texts(rows()[0]))
out = config.PROFILE_ROOT.parent / "sommer.lsprofil"
hub.profile_export("", str(out))
inner = _json.loads(_zipfile.ZipFile(out).read("profil.json"))
check("Profile: Export schreibt nur Persönliches und sagt, was fehlt",
      inner["dictionary"] == {"Riba": "RIVA"} and "llm" not in inner and "microphone" not in inner
      and "exportiert" in F.people_note.text() and "Nicht in der Datei" in F.people_note.text(), F.people_note.text())
hub.profile_import(str(out), "new", "Station 3")
settle()
check("Profile: Import als neues Profil legt es an und wählt es",
      config.ACTIVE == "Station 3" and config.profile_names() == ["Station 3"] and len(rows()) == 2
      and rows()[1].objectName() == "personOn" and rows()[0].objectName() == "person"
      and "Station 3" in hub.profile_btn.text() and "angelegt und gewählt" in F.people_note.text(),
      (config.ACTIVE, F.people_note.text()))
check("Profile: Ein weiteres Profil lässt sich wählen, umbenennen, exportieren und löschen",
      [b.text() for b in rows()[0].findChildren(QtWidgets.QPushButton)] == ["Wählen", "Umbenennen", "Exportieren"]
      and [b.text() for b in rows()[1].findChildren(QtWidgets.QPushButton)] == ["Umbenennen", "Exportieren", "Löschen"])
other = config.PROFILE_ROOT.parent / "kollegin.json"
other.write_text(_json.dumps({"kind": "profil", "name": "Kollegin", "config_version": 10, "dictionary": {"riba": "X", "Kwick": "Quick"},
                              "vocabulary": ["Edoxaban"], "prompts": [{"name": "Konsil", "hotkey": ["f9"], "text": "Konsil.", "pin": True}]}),
                 encoding="utf-8")
hub.profile_import(str(other), "merge")
check("Profile: Einfügen bringt nur Neues, überschreibt nichts und sagt, wie viel",
      ctl.cfg["dictionary"] == {"Riba": "RIVA", "Kwick": "Quick"} and ctl.cfg["vocabulary"] == ["Apixaban", "Edoxaban"]
      and ctl.cfg["prompts"][-1] == {"name": "Konsil", "hotkey": [], "text": "Konsil.", "pin": False}
      and "1 im Wörterbuch" in F.people_note.text() and "1 Prompts" in F.people_note.text(), F.people_note.text())
hub.profile_rename("Station 3", "Station 3 Nacht")
check("Profile: Umbenennen gilt überall", config.ACTIVE == "Station 3 Nacht" and "Station 3 Nacht" in hub.profile_btn.text()
      and config.profile_names() == ["Station 3 Nacht"] and "heißt jetzt" in F.people_note.text())
hub.profile_rename("", "Frau Dr. Sommer")
check("Profile: Das Profil dieses Rechners bekommt einen Anzeigenamen", config.local_name(ctl.cfg) == "Frau Dr. Sommer"
      and "Frau Dr. Sommer" in texts(rows()[0]))
hub.profile_delete("Station 3 Nacht", sure=False)
check("Profile: Löschen ohne Bestätigung löscht nichts", config.profile_names() == ["Station 3 Nacht"])
hub.profile_delete("Station 3 Nacht", sure=True)
settle()
kept = list((config.DIR / "sicherung").glob("profil-Station 3 Nacht-*.lsprofil"))
check("Profile: Löschen legt vorher eine Sicherung ab und wechselt auf diesen Rechner",
      config.profile_names() == [] and config.ACTIVE == "" and len(kept) == 1 and len(rows()) == 1
      and "Sicherung liegt in" in F.people_note.text() and ctl.cfg["dictionary"] == {"Riba": "RIVA"}, F.people_note.text())
hub.profile_import(str(kept[0]), "new", "Wieder da")
check("Profile: Aus der Sicherung lässt sich das gelöschte Profil wieder importieren",
      config.ACTIVE == "Wieder da" and ctl.cfg["dictionary"].get("Kwick") == "Quick")
hub.profile_pick("")
hub.profile_delete("Wieder da", sure=True)
F.history.click()
check("Profile: Der Schalter für den Verlauf gilt sofort", ctl.cfg["history_enabled"] is F.history.isChecked())
F.history.click()

# Keine Info-Zeichen mehr; ein Hinweis beim Überfahren ist höchstens ein kurzer Satz
_signs = hub.findChildren(QtWidgets.QLabel, "info")
_tips = [w.toolTip() for w in hub.findChildren(QtWidgets.QWidget) if w.toolTip()]
_long = [t for t in _tips if len(t) > 90 or "gilt sofort" in t.lower()]
check("Fenster: kein Info-Zeichen „i“, kein langer Hinweis beim Überfahren", not _signs and not _long, (len(_signs), _long[:3]))

# Wortschatz, Wörterbuch: Lernschalter und das Profil, in das geschrieben wird
hub.show_page(2)
hub.pages[2][1].show_tab(0)
W = hub.pages[2][1].pages[0]
settle()
check("Wörterbuch: Der Lernschalter steht auch hier und gilt sofort",
      W.edits.isChecked() is bool(ctl.cfg.get("learn_edits", True)) and W.badge.text() == "Profil: Frau Dr. Sommer", W.badge.text())
W.edits.setChecked(False)
check("Wörterbuch: Abgeschaltet ist das Lernen aus Verbesserungen aus", ctl.cfg["learn_edits"] is False)
W.edits.setChecked(True)
ctl.cfg["dictionary"], ctl.cfg["vocabulary"] = {}, []
# Wortschatz, Einsprechen: eine Runde schwere Wörter
import numpy as np
from diktat import klang

T = hub.pages[2][1]
T.show_tab(1)
P = T.pages[1]
settle()
said, mic = [], [""]
ctl.listen_start = lambda who=None: setattr(ctl, "listener", who) or mic[0]
ctl.listen_stop = lambda word="": said.append(word)
before = {k: copy.deepcopy(ctl.cfg.get(k)) for k in ("vocabulary", "dictionary", "say_done", "say_field")}


def speak(heard="", right=False, now=None, template=True):
    """Knopf halten, vorlesen, loslassen, Ergebnis abwarten."""
    P.speak.pressed.emit()
    P.speak.released.emit()
    word = said[-1]
    P._taught({"heard": word if right else heard, "raw": heard, "right": right, "now": word if now is None else now,
               "template": np.ones((8, 4), np.float32) if template else None, "audio": np.zeros(16000, np.float32)})
    settle()
    return word


check("Einsprechen: eigener Reiter, im Wörterbuch gibt es dafür keine zweite Stelle",
      T.names == ["Wörterbuch", "Einsprechen", "Stimmtraining", "Textbausteine"] and not hasattr(T.pages[0], "speak"), T.names)
check("Einsprechen: beginnt mit 20 Wörtern der Fachrichtung", P.topic.currentText() == "Notfallmedizin" and len(P.items) == 20
      and P.items == klang.lists()["Notfallmedizin"][:20] and P.count.text().startswith("1 von 20"), (P.topic.currentText(), P.count.text()))
check("Einsprechen: Der Knopf hat den Fokus, so hält ihn die Leertaste", hub.focusWidget() is P.speak, hub.focusWidget())
first = speak("Kauder Welsch")
check("Einsprechen: Neues Wort gelernt, abgehakt, im Wortschatz, das nächste steht da",
      P.states[0] == "new" and P.pos == 1 and first in ctl.cfg["vocabulary"] and first.lower() in ctl.cfg["say_done"] and P.big.word == P.items[1])
speak(right=True)
check("Einsprechen: Konnte die App schon", P.states[1] == "known" and P.pos == 2)
third = speak("", template=False)
check("Einsprechen: Nichts verstanden, dasselbe Wort noch einmal mit Hinweis", P.pos == 2 and not P.note.isHidden() and third not in ctl.cfg["vocabulary"])
speak("Kauder Welsch", now="Kauderwelsch")
check("Einsprechen: Klappt es noch nicht, bleibt das Wort offen und wird nicht abgehakt",
      P.states[2] == "open" and P.pos == 3 and third.lower() not in ctl.cfg["say_done"] and P.note.isHidden())
mic[0] = "Mikrofon nicht verfügbar: nichts da"
n = len(said)
P.speak.pressed.emit()
P.speak.released.emit()
check("Einsprechen: Ohne Mikrofon steht der Grund da, die Runde bleibt stehen", P.pos == 3 and len(said) == n and P.note.text() == mic[0])
mic[0] = ""
P._skip()
check("Einsprechen: Übersprungenes kommt nicht noch einmal", P.states[3] == "skip" and P.items[3].lower() in ctl.cfg["say_done"]
      and P.items[3] not in ctl.cfg["vocabulary"])
while "" in P.states:
    speak(right=True)
settle()
check("Einsprechen: Ergebnis mit den drei Zahlen", P.result.isVisible() and not P.big.isVisible()
      and [P.numbers[k].text() for k in ("new", "known", "open")] == ["1", "17", "1"] and P.again.isVisible(), [w.text() for w in P.numbers.values()])
P.again.click()
check("Einsprechen: Unsichere wiederholen", P.items == [third] and P.count.text().startswith("1 von 1"), P.items)
speak(right=True)
P.go.click()
check("Einsprechen: Die nächsten Wörter, ohne die erledigten", P.items == [w for w in klang.lists()["Notfallmedizin"] if w.lower() not in ctl.cfg["say_done"]][:20]
      and first not in P.items)
P.own.setText(" Station Morgenrot, Musterstadtmab;  musterstadtmab, X ")
P._own()
check("Einsprechen: Eigene Wörter, ohne Doppelte", P.items == ["Station Morgenrot", "musterstadtmab"] and P.own.text() == "", P.items)
speak("Kauder Welsch")
speak("Kauder Welsch")
check("Einsprechen: Danach geht es mit der Fachrichtung weiter", P.go.text() == "Weiter mit Notfallmedizin", P.go.text())
P.go.click()
for name, words in klang.lists().items():
    if name == "Notfallmedizin":
        ctl.cfg["say_done"] = [w.lower() for w in words]
P.start()
check("Einsprechen: Liste durch", P.count.text() == "Alle Wörter dieser Liste sind durch." and P.go.text() == "Liste von vorn", (P.count.text(), P.go.text()))
P.go.click()
check("Einsprechen: Von vorn", P.items == klang.lists()["Notfallmedizin"][:20])
longest = max((w for words in klang.lists().values() for w in words), key=len)
P.big.set(longest)
for size in ((1000, 680), (860, 560)):
    hub.resize(*size)
    settle()
    _, face, _ = P.big.fit(P.big.width())
    check(f"Einsprechen: Das längste Wort passt bei {size[0]} Punkten", QtGui.QFontMetrics(face).horizontalAdvance(longest) <= P.big.width())
    check(f"Wortschatz: Die Überschrift ist bei {size[0]} Punkten ganz zu lesen", P.title.width() >= P.title.sizeHint().width(),
          (P.title.width(), P.title.sizeHint().width()))
hub.resize(1000, 680)
ctl.cfg["vocabulary"] = [first]
ctl.cfg["say_done"] = [first.lower()]
T.show_tab(0)
W.table.selectAll()
W.remove()
check("Wörterbuch: Gelöschtes Wort kommt beim Einsprechen wieder dran", ctl.cfg["vocabulary"] == [] and ctl.cfg["say_done"] == [], ctl.cfg["say_done"])
ctl.cfg.update(before)
ctl.cfg["profile_label"] = ""
ctl.apply_cfg = lambda: None
config.PROFILE_ROOT = None
hub.profile_refresh()


print("FEHLER:" if failed else "ALLES OK", failed or "")
sys.exit(1 if failed else 0)
