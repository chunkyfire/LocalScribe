"""Fassung 0.8: Schreibweisen, Stimmtraining, Sprecher trennen, Fachkorrektur mit Türsteher, Modellordner."""
import types
import json
import pathlib
import re
import sys
import tempfile
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from diktat import config, engine, korrektor, modelle, sprecher, training

failed = []


def check(name, ok, extra=""):
    print("OK  " if ok else "FAIL", name, extra)
    if not ok:
        failed.append(name)


cfg = dict(config.DEFAULTS, dictionary={}, snippets={}, commands={}, trailing_space=False)

# ----- Schreibweisen
t = engine.postprocess("Pantoprazol 40 mg100, Metoprololsuccinat 47,5 mg101, Tresiba 20 Einheiten 100.", cfg)
check("Einnahmeschema wird getrennt", "40 mg 1-0-0" in t and "47,5 mg 1-0-1" in t and "20 Einheiten 1-0-0" in t, t)
t = engine.postprocess("Glukose 5 g 100 ml, Ibuprofen 600 mg 1200 mg, Amoxicillin 1000 mg.", cfg)
check("Mengenangaben bleiben", t == "Glukose 5 g 100 ml, Ibuprofen 600 mg 1200 mg, Amoxicillin 1000 mg.", t)
t = engine.postprocess("Vitalparameter RR140 zu 90, Hertz, Frequenz 85. Limitierung 0090 Grad.", cfg)
check("Blutdruck, Herzfrequenz, Neutral-Null", t == "Vitalparameter RR 140 zu 90, Herzfrequenz 85. Limitierung 0-0-90 Grad.", t)
t = engine.postprocess("58-jähriger Patientin reduziertem Allgemeinzustand. Die Patientin klagt über Schmerzen.", cfg)
check("Patient in / Patientin", t == "58-jähriger Patient in reduziertem Allgemeinzustand. Die Patientin klagt über Schmerzen.", t)
check("Englischer Einwurf am Anfang fällt weg", engine.LEADING.sub("", "Hey! 58-jähriger Patient") == "58-jähriger Patient"
      and engine.LEADING.sub("", "Heyde-Syndrom bekannt") == "Heyde-Syndrom bekannt")
check("Eingeschobener Vokal", engine.postprocess("Moxonoidin", cfg) == "Moxonidin", engine.postprocess("Moxonoidin", cfg))
check("Wörterbuch greift über Bindestrich",
      engine.postprocess("Set-Implantation", dict(cfg, dictionary={"Set Implantation": "Stentimplantation"})) == "Stentimplantation")

voc = dict(cfg, vocabulary=["RIVA", "Trimbow", "Tresiba", "Hassenkötter"])
t = engine.postprocess("Stent im Riba, Trimbo und Trossiba, Rücksprache mit Hassenköter. Der Riva ist frei, die Rippe nicht.", voc)
check("Eigene Begriffe werden am Klang erkannt",
      t == "Stent im RIVA, Trimbow und Tresiba, Rücksprache mit Hassenkötter. Der RIVA ist frei, die Rippe nicht.", t)
check("Ohne eigene Begriffe bleibt es", "Riba" in engine.postprocess("Stent im Riba", cfg))
voc = dict(cfg, vocabulary=["RIVA", "Akne", "Hertz", "Lyse", "Pessar"])
t = "Ein Paar aus Riga legt eine Akte auf den Tisch, das Herz schlägt, lose Zähne, mehr nicht."
check("Echte Wörter mit vier Buchstaben werden nie zum eigenen Begriff", engine.postprocess(t, voc) == t, engine.postprocess(t, voc))

# ----- Stimmtraining
read, learned, open_ = training.learn(
    "Koronare Dreigefäßerkrankung, Zustand nach Stentimplantation im RIVA vor sechs Monaten.",
    "Coronare 3-Gefäßerkrankung, Zustand nach Set-Implantation im Riba vor sechs Monaten.")
check("Training lernt Hörfehler", read and ("Riba", "RIVA") in learned and ("Set Implantation", "Stentimplantation") in learned, str(learned))
read, learned, open_ = training.learn("Cave: Nierenfunktion beachten.", "Kabel Nierenfunktion beachten.")
check("Training lernt keine echten Wörter um", read and not learned and open_ == [("Kabel", "Cave")], str((learned, open_)))
read, learned, open_ = training.learn("Die Frequenz liegt bei fünfzig Hertz.", "Die Frequenz liegt bei fünfzig Herz.")
check("Training lernt auch kurze echte Wörter nicht um", read and not learned and open_ == [("Herz", "Hertz")], str((learned, open_)))
read, learned, open_ = training.learn("Im Verlauf rückläufige Entzündungsparameter.", "Im Verlauf rückläufiger Entzündungsparameter.")
check("Training lernt keine Beugungsformen", read and not learned, str(learned))
check("Anderer Satz gelesen: nichts lernen", training.learn("Pantoprazol vierzig Milligramm.", "Das Wetter ist heute schön.") == (False, [], []))
n = sum(len(v) for v in training.material().values())
check("Lesematerial vorhanden", n >= 150, f"({n} Sätze in {len(training.material())} Themen)")
# 1.6.0: neue Übungssätze je Fachrichtung, Prüfsätze getrennt, Vergleich von Sprech- und Schreibform
_flat = lambda s: " ".join(training.plain(s))
_base, _fields = training.sentences(), training.fields()
check("Stimmtraining: Grundstock rund neun Minuten, jede Fachrichtung mindestens dreißig",
      8 <= training.minutes(_base) <= 12 and _fields
      and all(training.minutes(training.sentences(f)) - training.minutes(_base) >= 30 for f in _fields),
      [(f, round(training.minutes(training.sentences(f)))) for f in _fields])
check("Stimmtraining: Fachrichtung beginnt mit dem Grundstock", all(training.sentences(f)[:len(_base)] == _base for f in _fields))
_train = {_flat(s) for f in [training.BASE] + _fields for s in training.sentences(f)}
_tests = [s for f in [training.BASE] + _fields for s in training.held_out(f)]
check("Stimmtraining: Prüfsätze kommen im Training nicht vor und es gibt genug davon",
      all(_flat(s) not in _train for s in _tests) and len(training.held_out()) >= 12
      and all(len(training.held_out(f)) >= 30 for f in _fields), len(_tests))
check("Stimmtraining: kein Satz doppelt, keiner auch in den bisherigen Themen",
      len(_train) == len({s for f in [training.BASE] + _fields for s in training.sentences(f)})
      and not _train & {_flat(s) for name in training.topics() for s in training.sentences(name)})
check("Zahlwörter: Hunderter, Tausender, zusammengesetzte; Wörter bleiben Wörter",
      [training.number(w) for w in ("einhundertsechzig", "fünfundneunzig", "zweitausendvierhundert", "zwölfhundert",
                                    "zweihundertvierzigtausend", "eins", "ein", "Einwilligung", "dreifach", "einmal")]
      == [160, 95, 2400, 1200, 240000, 1, None, None, None, None])
for _spoken, _written in (
        ("Blutdruck einhundertsechzig zu fünfundneunzig, Sättigung siebenundneunzig Prozent unter Raumluft.", "Blutdruck 160/95, Sättigung 97% unter Raumluft."),
        ("Noradrenalin null Komma drei Mikrogramm pro Kilogramm pro Minute, pH sieben Komma zwei sechs.", "Noradrenalin 0,3 µg/kg/min, pH 7,26."),
        ("Ramipril fünf Milligramm eins null null, Leukozyten neuntausendsechshundert pro Mikroliter.", "Ramipril 5 mg 1-0-0, Leukozyten 9.600/µl."),
        ("Adrenalin ein Milligramm alle vier Minuten, Heparin fünftausend Einheiten intravenös.", "Adrenalin 1 mg alle 4 Minuten, Heparin 5000 IE i.v.")):
    check("Sprechform und Schreibform gelten als gleich: " + _written[:28], training.score(_spoken, _written)[0] == 0,
          (training.plain(_spoken), training.plain(_written)))
check("Messen: ein falsches Wort ist ein Fehler", training.score("Kein Fieber, kein Husten.", "Kein Fieber, kein Hosten.") == (1, 4))
check("Vorlesen: Satz mit vielen Zahlen gilt als gelesen",
      training.learn("Blutdruck einhundertsechzig zu fünfundneunzig, Herzfrequenz achtundachtzig pro Minute, Temperatur sechsunddreißig Komma acht Grad Celsius.",
                     "Blutdruck 160/95, Herzfrequenz 88/min, Temperatur 36,8 °C.")[0])
# Die Fenster rufen nur auf, was die App wirklich hat (Zurückholen rief seit 1.3.0 eine Funktion, die es nicht gab)
_hub = (pathlib.Path(__file__).parent.parent / "diktat" / "hub.py").read_text(encoding="utf-8")
_app = (pathlib.Path(__file__).parent.parent / "diktat" / "app.py").read_text(encoding="utf-8")
_have = set(re.findall(r"^    def (\w+)\(", _app, re.M)) | set(re.findall(r"^    (\w+) = staticmethod\(", _app, re.M))
_missing = sorted(set(re.findall(r"\bctl\.(\w+)\(", _hub)) - _have)
check("Fenster ruft nur vorhandene Funktionen der App", not _missing, _missing)

# ----- Sprecher
# Zeitleiste: 0 bis 2 s Sprecher 2, Pause, 3 bis 5 s Sprecher 1 (Nummern der Gruppierung), Schritt 0,1 s
_line = np.array([2] * 20 + [0] * 10 + [1] * 20, np.int16)
_words = [("Guten", 0.2), ("Tag.", 0.8), ("Hallo.", 3.1), ("Ja.", 2.6), ("Gut.", 4.5)]
who = sprecher.assign(_words, _line, 0.1)
check("Wörter bekommen den Sprecher ihres Zeitpunkts, Nummern nach erstem Auftreten", who == [1, 1, 2, 2, 2], str(who))
check("Wort in einer Lücke: wie das zeitlich nächste", sprecher.assign([("a", 0.5), ("b", 2.4), ("c", 4.0)], _line, 0.1) == [1, 1, 2])
check("Wechsel rückt ans Satzende", sprecher._tidy("Wie geht es? Mir geht es gut.".split(), [1, 1, 1, 1, 2, 2, 2]) == [1, 1, 1, 2, 2, 2, 2]
      and sprecher._tidy("Wie geht es? Mir geht es gut.".split(), [1, 1, 2, 2, 2, 2, 2]) == [1, 1, 1, 2, 2, 2, 2])
check("Einzelnes Wort mitten im Satz ist kein Redebeitrag, ein eigener Satz schon",
      sprecher._tidy("Guten Morgen, Frau Bergmann. Ja. Bitte".split(), [1, 2, 1, 1, 2, 1]) == [1, 1, 1, 1, 2, 1])
talk = sprecher.dialogue(["Guten Tag.", "Hallo. Ja.", "Wie geht es?", "Gut."], [1, 2, 1, 2])
check("Gesprächstext", talk == "Sprecher 1: Guten Tag.\n\nSprecher 2: Hallo. Ja.\n\nSprecher 1: Wie geht es?\n\nSprecher 2: Gut.", talk)
check("Eine Stimme: keine Sprecherzeilen", sprecher.dialogue(["a", "b"], [1, 1]) == "")
check("Segmentierungsmodell liegt der App bei", sprecher.SEGMENTER.exists())
check("Schwankungsmodell der Sprechertrennung liegt der App bei", sprecher.PLDA.exists())


def _stimmen(plan, seed=0, verwandt=0):
    """Erfundene Stimmabdrücke: Sprecher und Schwankung aus dem Modell gewürfelt. plan: Abdrücke je Sprecher.
    verwandt: So viele Sprecher am Anfang klingen einander ähnlich (wie in echten Gesprächen, Kosinus um 0,3)."""
    rnd = np.random.default_rng(seed)
    sprecher._features(np.ones((1, 256)))                        # lädt das Modell
    p = sprecher._plda
    back, turn = np.linalg.pinv(p["lda"]), np.linalg.inv(p["turn"])
    common = rnd.normal(size=128) * np.sqrt(p["between"]) * 0.8
    out, who = [], []
    for k, n in enumerate(plan):
        center = rnd.normal(size=128) * np.sqrt(p["between"]) + (common if k < verwandt else 0)
        out.append(4.2 * sprecher._unit((center + rnd.normal(size=(n, 128))) @ turn @ back) + p["mean1"])
        who += [k] * n
    order = rnd.permutation(len(who))
    return np.concatenate(out)[order], np.array(who)[order]


def _gruppen(prints, seconds):
    t = object.__new__(sprecher.Turns)
    t.prints, t.seconds = list(prints), list(seconds)
    return t._groups()


def _gleich(a, b):
    return len(set(zip(a.tolist(), b.tolist()))) == len(set(a.tolist())) == len(set(b.tolist()))


_x, _w = _stimmen([60, 25])
check("Zwei Stimmen bleiben zwei", _gleich(_gruppen(_x, [3.0] * 85), _w))
_x, _w = _stimmen([80])
check("Eine Stimme bleibt eine", _gruppen(_x, [3.0] * 80).max() == 0)
_x, _w = _stimmen([40, 30, 20, 25], seed=3)
check("Vier Stimmen bleiben vier", _gleich(_gruppen(_x, [3.0] * 115), _w))
# Bis 2.5.0: Bei mehr als acht Restgruppen (Lachen, Räuspern, Musik in langen Aufnahmen) vereinte die App weiter, und
# zwar zuerst die beiden echten Sprecher, weil die sich ähnlicher sind als die Störgeräusche.
_x, _w = _stimmen([300, 120] + [1] * 14, seed=6, verwandt=2)
_g = _gruppen(_x, np.where(_w < 2, 3.0, 1.2))
check("Lange Aufnahme mit vielen Störgeräuschen: Die beiden Sprecher bleiben getrennt",
      _g.max() == 1 and _gleich(_g[_w < 2], _w[_w < 2]), f"{_g.max() + 1} Sprecher")
_t0 = time.time()
_x, _w = _stimmen([1500, 900], seed=7)
_g = _gruppen(_x, [3.0] * 2400)
check("Eine Stunde Gespräch ist schnell gruppiert", _gleich(_g, _w) and time.time() - _t0 < 15, f"{time.time() - _t0:.1f} s")
if sprecher.ready():
    import wave as _wave
    with _wave.open(str(pathlib.Path(__file__).with_name("test_de.wav"))) as _w:
        _a = np.frombuffer(_w.readframes(_w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    _t = sprecher.Turns()
    for _i in range(0, len(_a), 1600):
        _t.feed(_a[_i:_i + 1600])
    _lab, _step = _t.finish()
    check("Ein Sprecher im Testdiktat: genau eine Stimme, Sprache erkannt",
          _t.speakers == 1 and (_lab > 0).mean() > 0.5, f"{_t.speakers} Sprecher, {(_lab > 0).mean():.0%} Sprache")

# ----- Fachkorrektur
ok = [("Set", "Stent"), ("Riba", "RIVA"), ("Trossiba", "Tresiba"), ("Prägensolom", "Prednisolon"), ("Retroximab", "Rituximab")]
no = [("Monaten", "Monate"), ("Lunge", "Zunge"), ("Kabel", "Tisch"), ("Bisoprolol", "Metoprolol"), ("Tablette", "50 mg"),
      ("Patient", "Patientin ist wach und orientiert"), ("Erdjobschema", "ERGO-Schema"), ("Hydralacin", "Hydrochlorothiazid"), ("gürtelförmiger", "keilförmiger"), ("Oberbauchschmerz", "Obere Bauchschmerz")]
check("Fachkorrektur ist ab Werk aus", not korrektor.enabled(dict(config.DEFAULTS))
      and korrektor.enabled(dict(config.DEFAULTS, llm_fix=True, llm={"model": "m", "base_url": "http://localhost:1/v1"})))
check("Türsteher lässt Hörfehler durch", all(korrektor.accept(h, p) for h, p in ok), str([x for x in ok if not korrektor.accept(*x)]))
check("Türsteher hält Umformulierungen auf", not any(korrektor.accept(h, p) for h, p in no), str([x for x in no if korrektor.accept(*x)]))
text, done = korrektor.correct("Zustand nach Set-Implantation, Patient stabil.", {},
                               lambda s, u: json.dumps({"Set": "Stent", "stabil": "instabil", "Patient": "Patientin"}))
check("Korrektur übernimmt nur Geprüftes", text == "Zustand nach Stent-Implantation, Patient stabil." and done == [("Set", "Stent")], text)
text, done = korrektor.correct("Unverändert.", {}, lambda s, u: "kein JSON")
check("Kaputte Antwort ändert nichts", text == "Unverändert." and not done)

# ----- Mikrofon offen halten
class _Stream:
    def __init__(self, **kw):
        self.kw, self.open = kw, False

    def start(self):
        self.open = True

    def stop(self):
        self.open = False

    def close(self):
        pass


opened = []
engine.sd.InputStream = lambda **kw: opened.append(_Stream(**kw)) or opened[-1]
_real_device_index = engine._device_index
engine._device_index = lambda name: None
rec = engine.Recorder()
block = np.ones((1600, 1), dtype=np.float32)           # 0,1 s
rec.set_warm(True)
for _ in range(10):
    rec._callback(block * 0.5, 1600, None, None)       # eine Sekunde vor dem Tastendruck
rec.start()
for _ in range(5):
    rec._callback(block, 1600, None, None)
audio = rec.stop()
check("Offenes Mikrofon: Viertelsekunde Vorlauf, kein neuer Stream", len(opened) == 1 and opened[0].open
      and 0.5 + 0.25 <= len(audio) / 16000 <= 0.5 + 0.4 and audio[0] == 0.5 and audio[-1] == 1.0, f"{len(audio) / 16000:.2f} s")
rec.set_warm(False)
check("Ausgeschaltet: Mikrofon ist zu", not opened[0].open)
rec.start()
rec._callback(block, 1600, None, None)
audio = rec.stop()
check("Ohne Dauerbetrieb: öffnen, aufnehmen, schließen", len(opened) == 2 and not opened[1].open and len(audio) == 1600)

# ----- Vorarbeit beim Diktat per Taste: fertige Äußerungen schon beim Sprechen erkennen (engine.Ahead)
import time as _time


class _LoudVad:
    """Sprache = lauter Rahmen. Das echte Netz braucht echte Sprache; hier geht es nur um die Schnittstellen."""

    def __call__(self, frame):
        return 0.9 if float(np.sqrt(np.mean(frame * frame))) > 0.05 else 0.02


class _Heard(engine.Transcriber):
    """Erkennung, die festhält, welche Stücke sie bekommen hat."""

    def __init__(self, fail_at=None, sections=True):
        super().__init__(dict(config.DEFAULTS, sections=sections))
        self.loaded, self.seen, self.fail_at = "de", [], fail_at

    def recognize(self, chunk, words=None, pieces=None):
        if self.fail_at is not None and len(self.seen) >= self.fail_at:
            raise RuntimeError("Erkennung kaputt")
        self.seen.append(len(chunk))
        text = f"{len(chunk)}:{float(np.abs(chunk).sum()):.3f}"
        if words is not None:
            words.append((text, 0.0))
        if pieces is not None:
            pieces.extend(np.arange(0, len(chunk) / 16000, 0.3))        # überall steht etwas: keine Lücke
        return text


_vad, engine.Vad = engine.Vad, _LoudVad
_rng = np.random.default_rng(7)
_loud = lambda sec: (_rng.standard_normal(int(sec * 16000)) * 0.2).astype(np.float32)
_soft = lambda sec: (_rng.standard_normal(int(sec * 16000)) * 0.001).astype(np.float32)
_take = np.concatenate([_soft(0.4), _loud(2.1), _soft(0.7), _loud(13.5), _soft(0.5), _loud(0.9), _soft(1.2), _loud(3.3),
                        _soft(0.45), _loud(1.7), _soft(2.6), _loud(2.4), _soft(0.6), _loud(0.8), _soft(3.0), _loud(1.1)])


def _live(heard, wait=True, sizes=(160, 441, 1600, 512, 37, 3000)):
    """Ein Diktat wie vom Mikrofon: Blöcke wechselnder Größe, die Vorarbeit hört mit. Gibt (Vorarbeit, Ton) zurück."""
    rec.start()
    ahead = engine.Ahead(rec, heard)
    pos = k = 0
    while pos < len(_take):
        n = sizes[k % len(sizes)]
        rec._callback(_take[pos:pos + n].reshape(-1, 1), n, None, None)
        pos, k = pos + n, k + 1
    limit = _time.time() + 20
    while wait and ahead.samples < len(_take) and not ahead.failed and _time.time() < limit:
        _time.sleep(0.01)
    ahead.halt()
    return ahead, rec.stop()


def _cut(longest, sizes, enough=20.0):
    """Den Ton in Blöcken wechselnder Größe durch Sections schicken."""
    cut, out, pos, k = engine.Sections(longest, enough=enough), [], 0, 0
    while pos < len(_take):
        n = sizes[k % len(sizes)]
        out += cut.feed(_take[pos:pos + n])
        pos, k = pos + n, k + 1
    return out + cut.flush()


_whole, _bits = _cut(20.0, (len(_take),)), _cut(20.0, (160, 441, 1600, 512, 37, 3000))
check("Abschnitte: kein Sample geht verloren, keiner ist länger als 20 s",
      np.array_equal(np.concatenate([p.audio for p in _whole]), _take) and max(len(p.audio) for p in _whole) <= 20 * 16000)
check("Abschnitte: derselbe Schnitt bei jeder Blockgröße",
      [(len(p.audio), p.spans, p.end, p.still) for p in _whole] == [(len(p.audio), p.spans, p.end, p.still) for p in _bits],
      [len(p.audio) for p in _whole])
_said = [p for p in _whole if not p.still]
check("Abschnitte: kurze Pausen gehören dazu, eine lange trennt", len(_said) >= 4 and max(len(p.spans) for p in _said) >= 3
      and len(_said[-1].spans) == 1 and len(_said[-2].spans) == 2, [len(p.spans) for p in _said])
_key, _keyb = _cut(20.0, (len(_take),), engine.ENOUGH), _cut(20.0, (160, 441, 1600, 512, 37, 3000), engine.ENOUGH)
check("Diktat per Taste: Ab 8 s endet ein Abschnitt an der nächsten Sprechpause, bei jeder Blockgröße gleich",
      [(len(p.audio), p.spans, p.end) for p in _key] == [(len(p.audio), p.spans, p.end) for p in _keyb]
      and all(p.spans[-1][0] < 8 * 16000 for p in _key if p.spans)
      and np.array_equal(np.concatenate([p.audio for p in _key]), _take), [round(len(p.audio) / 16000, 1) for p in _key])
_seg = engine.Segmenter()
_old = [len(c) for c, still in _seg.feed(_take) + _seg.flush() if not still]
_each = [p for p in _cut(0, (160, 441, 1600)) if not p.still]
check("Abschnitte abgeschaltet: jede Äußerung für sich, wie bis 2.6.1",
      [len(p.audio) for p in _each] == _old and all(p.end == len(p.audio) for p in _each), (len(_each), len(_old)))
_live_cut = engine.Sections()
_got = _live_cut.feed(np.concatenate([_loud(1.5), _soft(2.6)]))
check("Abschnitte: Nach langer Pause wird nicht auf das nächste Wort gewartet", [p.still for p in _got if p.spans] == [False])
_t = _Heard(); _t.loaded = "multi"
check("Abschnitte nur beim deutschen Modell und abschaltbar (\"sections\")", config.DEFAULTS.get("sections") is True
      and _Heard().sections().longest == 20 * 16000 and _t.sections().longest == 0 and _Heard(sections=False).sections().longest == 0)


_t, _enough = _Heard(), []
for _t.pace in (None, 0.03, 0.12):
    _enough.append(_t.sections().enough // 16000)
check("Diktat per Taste: volle Abschnitte nur auf schnellen Rechnern; Aufnahme und Dateien immer", _enough == [8, 20, 8]
      and _t.sections(engine.SECTION).enough == 20 * 16000, _enough)


def _w(text, start=0.0, step=0.3):
    return [(w, start + i * step) for i, w in enumerate(text.split())]


_long = _w("Bitte kein Heparin geben.", 2.5)
check("Abgleich: Ein still weggelassener Satz kommt aus der einzelnen Erkennung zurück",
      " ".join(w for w, _ in engine.mend(_long, _w("Der Patient blutet."), 0.0, 2.0, True, False)) == "Der Patient blutet. Bitte kein Heparin geben.")
check("Abgleich: Ohne Lücke bleibt der Abschnitt, wie er ist", engine.mend(_long, _w("Der Patient blutet."), 0.0, 2.0, False, False) is _long)
_again = _w("ich wollte dir nur sagen", 2.5)
check("Abgleich: Ein abgebrochener Anlauf wird nicht verdoppelt", engine.mend(_again, _w("ich wollte dir"), 0.0, 2.0, True, False) is _again)
check("Abgleich: Ein erfundenes Satzende fällt weg",
      " ".join(w for w, _ in engine.mend(_w("Damit gut. Sie dürfen die Sicherheit nicht mehr so viel", 0.0), _w("Sie dürfen", 0.6), 0.6, 1.4, False, True))
      == "Damit gut. Sie dürfen")
check("Abgleich: Ein fehlendes Satzende kommt dazu",
      " ".join(w for w, _ in engine.mend(_w("Keine Allergien. Kein Fieber", 0.0), _w("Kein Fieber seit gestern Abend.", 0.6), 0.6, 2.2, False, True))
      == "Keine Allergien. Kein Fieber seit gestern Abend.")
class _Model:
    """Antwortet wie onnx-asr mit Zeitpunkten."""
    def __init__(self, *tokens):
        self.tokens = tokens

    def with_timestamps(self):
        return self

    def recognize(self, chunk, sample_rate=16000, **kw):
        return types.SimpleNamespace(text="".join(self.tokens).strip(), tokens=list(self.tokens), timestamps=[0.1 * i for i in range(len(self.tokens))])


_t = engine.Transcriber(dict(config.DEFAULTS)); _t.loaded, _t.arm = "de", lambda: None
_t.model, _ws = _Model(" Thank", " you", ".", " Der", " Bauch", " <unk>", "Redner", "wechsel", "<unk>", " ist", " weich", "."), []
check("Englischer Einwurf und Vermerk „Rednerwechsel“ fallen weg, im Text und bei den Wörtern",
      _t.recognize(np.zeros(48000, np.float32), _ws) == "Der Bauch ist weich." and [w for w, _ in _ws] == ["Der", "Bauch", "ist", "weich."], _ws)
_ref = _Heard().transcribe(_take)                              # der bisherige Weg: der ganze Ton nach dem Loslassen
_h = _Heard()
_a, audio = _live(_h)
_early, _text = _a.early, _a.finish(audio)
check("Vorarbeit: derselbe Text wie aus dem ganzen Ton; beim Loslassen fehlt nur noch der letzte Abschnitt",
      len(audio) == len(_take) and _text == _ref and _ref.count(" ") >= 3 and _early == len(_a.parts) - 1,
      f"{_early} von {len(_a.parts)} vorab")
_a, audio = _live(_Heard(), wait=False)
check("Vorarbeit: Wird losgelassen, bevor sie nachgekommen ist, holt sie den Rest aus dem fertigen Ton",
      _a.finish(audio) == _ref)
engine.log.disabled = True                                     # der erwartete Fehler soll das Protokoll nicht füllen
_a, audio = _live(_Heard(fail_at=2))
engine.log.disabled = False
check("Vorarbeit: Scheitert die Erkennung eines Stücks, entsteht der Text wie bisher aus dem ganzen Ton",
      _a.failed and _a.finish(audio) is None)
_a, audio = _live(_Heard())
_other = audio.copy()
_other[-4000:] += 0.5
check("Vorarbeit: Passt der fertige Ton nicht zum Gehörten, zählt sie nicht", _a.finish(_other) is None)
_a, audio = _live(_Heard())
check("Vorarbeit: Ist der fertige Ton kürzer als das Gehörte, zählt sie nicht", _a.finish(audio[:8000]) is None)
rec._rate = 48000
check("Vorarbeit nur, wenn das Mikrofon direkt 16 kHz liefert", not engine.Ahead.fits(rec))
rec._rate = 16000
check("Vorarbeit ist ab Werk an und in den Einstellungen abschaltbar (\"ahead\")",
      config.DEFAULTS.get("ahead") is True and engine.Ahead.fits(rec))
engine.Vad = _vad

# ----- Modellordner
with tempfile.TemporaryDirectory() as tmp:
    old = config.DIR
    config.DIR = pathlib.Path(tmp)
    path = modelle.folder() / modelle._name("a/b", "0123456789abcdef")
    path.mkdir(parents=True)
    check("Unvollständiger Download zählt nicht", modelle.find("a/b", "0123456789abcdef", ["*"]) is None)
    (path / modelle._mark(["*"])).write_text("x")
    check("Geladenes Modell wird ohne Netz gefunden", modelle.find("a/b", "0123456789abcdef", ["*"]) == str(path))
    # Modell aus einem Release: Prüfsumme, Fortsetzen, kein zweiter Download
    import hashlib
    src = pathlib.Path(tmp) / "quelle"
    src.mkdir()
    (src / "a.bin").write_bytes(b"x" * 300000)
    (src / "b.txt").write_bytes(b"hallo")
    rel = {"name": "test-1", "url": src.as_uri() + "/",
           "files": {n: [(src / n).stat().st_size, hashlib.sha256((src / n).read_bytes()).hexdigest()] for n in ("a.bin", "b.txt")}}
    steps = []
    got = modelle.fetch_release(rel, lambda a, b: steps.append((a, b)))
    check("Release-Modell geladen und geprüft", (pathlib.Path(got) / "a.bin").stat().st_size == 300000
          and steps and steps[-1] == (300005, 300005), str(steps[-2:]))
    steps.clear()
    check("Release-Modell wird nicht doppelt geladen", modelle.fetch_release(rel, lambda a, b: steps.append(a)) == got and not steps)
    bad = dict(rel, name="test-2", files=dict(rel["files"], **{"b.txt": [5, "0" * 64]}))
    try:
        modelle.fetch_release(bad)
        check("Beschädigte Datei wird verworfen", False)
    except RuntimeError:
        check("Beschädigte Datei wird verworfen", modelle.find_release(bad) is None
              and not (modelle.folder() / "test-2" / "b.txt").exists())
    config.DIR = old

# ---- 0.9.4: Tonqualität, virtuelles Standardmikrofon, weite Lautsuche, c/k/z ----
from diktat import fach
check("Stumme Aufnahme wird erkannt", engine.audio_note(np.zeros(16000, dtype=np.float32)) == "stumm")
check("Leise Aufnahme wird erkannt", engine.audio_note(np.full(16000, 0.005, dtype=np.float32)) == "leise")
loud = np.sin(np.arange(16000) / 5).astype(np.float32) * 3
check("Übersteuerte Aufnahme wird erkannt", engine.audio_note(np.clip(loud, -1, 1)) == "laut")
check("Normale Aufnahme bleibt ohne Hinweis", engine.audio_note(np.sin(np.arange(16000) / 5).astype(np.float32) * 0.3) == "")
_devs = [{"name": "Microsoft Soundmapper - Input", "max_input_channels": 2, "hostapi": 0},
         {"name": "Line 1 (Virtual Audio Cable)", "max_input_channels": 2, "hostapi": 0},
         {"name": "Mikrofon (USB Microphone)", "max_input_channels": 1, "hostapi": 0}]
_sd = engine.sd
_keep = (getattr(_sd, "query_devices", None), getattr(_sd, "default", None))
_sd.default = type("D", (), {"hostapi": 0})()
_sd.query_devices = lambda *a, kind=None, **k: _devs[1] if kind == "input" else _devs
check("Virtuelles Standardmikrofon wird übersprungen", _real_device_index(None) == 2, str(_real_device_index(None)))
check("Gewähltes Mikrofon gilt weiter", _real_device_index("Line 1 (Virtual Audio Cable)") == 1)
_sd.query_devices = lambda *a, kind=None, **k: _devs[2] if kind == "input" else _devs
check("Echtes Standardmikrofon bleibt Standard", _real_device_index(None) is None)
_sd.query_devices, _sd.default = _keep
for heard, want in [("Coronare", "Koronare"), ("exacerbierte", "exazerbierte"), ("Hydralacin", "Hydralazin"),
                    ("Lymphardenopathie", "Lymphadenopathie"), ("Lungfunktion", "Lungenfunktion"),
                    ("inhaltiger", "inhalativer"), ("Pempolyzomap", "Pembrolizumab"), ("Retroximab", "Rituximab"),
                    ("Chiprofloxacin", "Ciprofloxacin"), ("Kandesartan", "Candesartan"), ("viseralen", "viszeralen")]:
    got = fach.correct("Befund: " + heard + " heute.")
    check(f"{heard} -> {want}", want in got, got)
for word in ["Hautturgor", "Mundspatel", "Wiedervorstellung", "Stauungsbedingt", "Pulmonalvenösen", "Organomegalie",
             "Processus", "Carcinom", "Frakturspalt", "Beatmungsschwierigkeiten"]:
    got = fach.correct("Befund: " + word + " heute.")
    check(f"{word} bleibt", word in got, got)

# ---- Vorgelesene Sätze aufheben (freiwillig, ab Werk aus) ----
with tempfile.TemporaryDirectory() as tmp:
    old = config.DIR
    config.DIR = pathlib.Path(tmp)
    check("Ohne Aufnahmen ist der Zähler null", training.kept() == (0, 0.0))
    path = training.keep(np.sin(np.arange(32000) / 9).astype(np.float32) * 0.4, "Der Patient ist kardiopulmonal stabil.")
    training.keep(np.zeros(16000, dtype=np.float32), "Zweiter Satz.")
    rows = [json.loads(l) for l in open(training.store() / "index.jsonl", encoding="utf-8")]
    check("Verzeichnis nennt Datei, Satz und Dauer", rows[0]["text"] == "Der Patient ist kardiopulmonal stabil." and rows[0]["sec"] == 2.0
          and rows[0]["audio"] == path.name, str(rows[0]))
    check("Zähler stimmt", training.kept() == (2, 3.0), str(training.kept()))
    check("Löschen entfernt alles", training.clear() == 2 and training.kept() == (0, 0.0) and not list(training.store().glob("*")))
    check("Aufheben ist seit 1.6.0 ab Werk an (nur die erfundenen Übungssätze)", config.DEFAULTS.get("training_keep") is True)
    check("Von selbst fragt die App ab Werk nicht im Netz nach Updates", config.DEFAULTS.get("update_check") is False)
    config.DIR = old
# Aus Aufnahme mit Transkript lernen: Ton wird nur gelesen
with tempfile.TemporaryDirectory() as tmp:
    import wave as _wave
    wav = pathlib.Path(tmp) / "befund.wav"
    w = _wave.open(str(wav), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
    w.writeframes(np.zeros(16000, dtype="<i2").tobytes()); w.close()
    check("Ohne Textdatei kein Partner", training.partner(wav) is None)
    wav.with_suffix(".txt").write_text("Der Patient erhält Trossiba nicht, sondern Tresiba bei Bronchiektasie.", encoding="utf-8")
    check("Transkript mit gleichem Namen wird gefunden", training.partner(wav) == wav.with_suffix(".txt"))
    class _T:
        def transcribe(self, audio):
            return "Der Patient erhält Trossiba nicht, sondern Tressiba bei Bronchiektasie."
    _c = {"dictionary": {}, "learned": [], "learn_terms": False, "base_dictionary": False}
    before = sorted(p.name for p in pathlib.Path(tmp).iterdir())
    ok, new, words = training.from_recording(_T(), _c, wav, wav.with_suffix(".txt").read_text(encoding="utf-8"))
    check("Lernt Verhörer und Fachwörter aus Aufnahme und Transkript",
          ok and ("Tressiba", "Tresiba") in new and _c["dictionary"].get("Tressiba") == "Tresiba" and words >= 1
          and "Bronchiektasie" in _c["learned"], str((ok, new, words, _c)))
    check("Dabei wird nichts gespeichert", sorted(p.name for p in pathlib.Path(tmp).iterdir()) == before)
    ok, new, words = training.from_recording(_T(), _c, wav, "Ein ganz anderer Text über das Wetter von morgen früh.")
    check("Passt das Transkript nicht zur Aufnahme, wird nichts gelernt", not ok and not new and not words)

# ---- 0.9.7: kurze Namen aus der Kernliste, zerlegte Begriffe, Schreibweisen ----
for heard, want in [("Trimbo", "Trimbow"), ("Trossiba", "Tresiba"), ("Nabik", "Nabic"), ("Sdemi", "STEMI"),
                    ("Metoprololsoxinat", "Metoprololsuccinat"), ("Settimplantation", "Stentimplantation"),
                    ("Sevilla mehr", "Sevelamer"), ("Dosier Aerosol", "Dosieraerosol"), ("Pleurer Gauss", "Pleuraerguss"),
                    ("Semitendinosus Szene", "Semitendinosussehne")]:
    got = fach.correct("Befund: " + heard + " heute.")
    check(f"{heard} -> {want}", want in got, got)
for text in ["Der Patient kommt aus Sevilla.", "Herr Meyer und Frau Bergmann.", "Hallo Kowalski, bitte Kalium geben.",
             "Wir sehen mehr davon.", "Trimbow und Tresiba wie bisher."]:
    check(f"bleibt: {text}", fach.correct(text) == text, fach.correct(text))
check("30er-Regel", engine.tidy("Actrapid nach Dreißiger Regel") == "Actrapid nach 30er-Regel")
check("Grad Celsius ergänzt", engine.tidy("38 Grad Celsi Fieber, 37 Grad Celsius") == "38 Grad Celsius Fieber, 37 Grad Celsius")

# ---- 0.9.9: Sprungmarken ----
from diktat import felder
f = felder.Fields()
check("Text ohne Marken: nichts zu springen", f.pasted("Kein Feld hier. ") == 0 and f.next() is None)
t = "Anamnese: [ ]\nBefund: [Befund]\nEnde"
check("Marken werden gefunden", f.pasted(t) == 2 and f.active())
doc, caret = t, len(t)
def play(step, typed=""):
    global doc, caret
    move, n = step
    caret += move
    doc = doc[:caret] + typed + doc[caret + n:]
    caret += len(typed)
play(f.next(), "Husten seit drei Tagen")
f.pasted("Husten seit drei Tagen")           # das Diktat ins Feld beendet die Runde nicht
play(f.next(), "unauffällig")
check("Felder werden nacheinander gefüllt", doc == "Anamnese: Husten seit drei Tagen\nBefund: unauffällig\nEnde", doc)
check("Danach ist keine Marke mehr offen", f.next() is None)
f.pasted("A [ ] B [ ] ")
play_doc = "A [ ] B [ ] "
doc, caret = play_doc, len(play_doc)
play(f.next()); play(f.next())
check("Überspringen ohne Eingabe stimmt auch", doc == "A  B  ", repr(doc))

# ---- 0.10.0: Schutz vor dem Versand, diktierte Satzzeichen, Türsteher für große Modelle, Anbieter ----
from diktat import schutz, llm
m = schutz.Mask(model=False)
src = ("Herr Meier, geboren am 12.03.1957, wohnhaft Hauptstraße 12, 37073 Göttingen. Frau Dr. Schmidt-Kowalski hat angerufen, "
       "Telefon 0551 131234, Mail anna.schmidt@praxis.de, Fallnummer 20261234567. Patientin Müller klagt über Dyspnoe. "
       "Morbus Parkinson bekannt. Pantoprazol 40 mg 1-0-0, RR 140/90, Limitierung 0-0-90 Grad, Epoetin 4000 IE, Fieber 38,7.")
hidden = m.hide(src)
for secret in ["Meier", "12.03.1957", "Hauptstraße", "Göttingen", "Schmidt", "131234", "anna.schmidt", "20261234567", "Müller"]:
    check(f"Schutz: {secret} verlässt den Rechner nicht", secret not in hidden, hidden)
for keep in ["Parkinson", "Pantoprazol 40 mg 1-0-0", "RR 140/90", "0-0-90 Grad", "4000 IE", "38,7", "Dyspnoe"]:
    check(f"Schutz: {keep} bleibt lesbar", keep in hidden, hidden)
check("Schutz: Antwort wird zurückübersetzt", m.show(hidden) == src)
check("Schutz: derselbe Name bekommt denselben Platzhalter", schutz.Mask(model=False).hide("Herr Meier und Frau Meier").count("[NAME_1]") == 2)
check("Schutz gilt für fremde Server, nicht für den eigenen Rechner",
      schutz.needed({"base_url": "https://openrouter.ai/api/v1"}) and not schutz.needed({"base_url": "http://localhost:11434/v1"})
      and not schutz.needed({"base_url": "https://openrouter.ai/api/v1", "protect": False}))
_ready, schutz.ready = schutz.ready, lambda: False
check("Ohne Namenserkennung geht nichts an fremde Server",
      schutz.blocked({"base_url": "https://openrouter.ai/api/v1"}) and not schutz.blocked({"base_url": "http://localhost:11434/v1"})
      and not schutz.blocked({"base_url": "https://openrouter.ai/api/v1", "protect": False}))
try:
    llm.run({"base_url": "https://openrouter.ai/api/v1", "model": "m"}, "Glätten", "Herr Meier kam.")
    check("Ohne Namenserkennung: Nachbearbeitung sendet nicht", False)
except llm.LlmError as e:
    check("Ohne Namenserkennung: Nachbearbeitung sendet nicht", "nichts gesendet" in str(e))
check("Ohne Namenserkennung: Fachkorrektur lässt den Text unverändert und sendet nicht",
      korrektor.correct("Herr Meier hat Hahnstau.", {"base_url": "https://openrouter.ai/api/v1", "model": "m"}) == ("Herr Meier hat Hahnstau.", []))
check("Schutz: Funde des Modells, die niemanden erkennbar machen, bleiben stehen (Pronomen, E-Mail, Team, Abteilung)",
      all(schutz._plain(s, k) for s, k in (("ich", "person"), ("mich", "person"), ("E-Mail", "email"), ("Team", "organization"),
                                            ("Stationszimmer", "location"), ("Personalabteilung", "organization"),
                                            ("Radiologie", "organization"), ("Rückruf", "phone number")))
      and not any(schutz._plain(s, k) for s, k in (("Thomas", "person"), ("Klinikum Göttingen", "organization"),
                                                    ("Northeim", "location"), ("Mannheim", "address"), ("Haus Rheinblick", "organization"),
                                                    ("a@b.de", "email"), ("0551 131234", "phone number"))))
check("Schutz: Rollen ohne Namen bleiben stehen, damit das Sprachmodell weiß, wer gemeint ist",
      all(schutz._plain(s, "person") for s in ("Der Patient", "Dem Patienten", "die behandelnde Ärztin", "Der Hausarzt", "Oberarzt der Kardiologie",
                                                "Ein junger Mann", "58-jähriger Patient", "Die Pflegekraft", "Angehörige", "Teamleitung", "ein älterer Herr")))
check("Schutz: Steht ein Name dabei oder ist das Wort allein eher ein Nachname, wird ersetzt",
      not any(schutz._plain(s, "person") for s in ("Thomas Mann", "Schwester Maria", "Patientin Kowalczyk", "Der Ehemann Jürgen Baumgartner",
                                                    "frau baumgartner", "Mehmet", "Freund", "Mann", "Kraft", "Chefarzt Vogel",
                                                    "Patientin Klein", "Patient Junge", "Patient Arzt", "Patient Vater", "Schleiter", "Klein, Patientin")))
check("Schutz: Namen, die wie Rollen klingen, finden die Regeln hinter der Anrede",
      all(n not in schutz.Mask(model=False).hide(t) for t, n in (("Frau Mann kam.", "Mann"), ("Herr Freund kam.", "Freund"), ("Dr. Kraft kam.", "Kraft"))))
schutz.ready = lambda: True          # ab hier wie mit geladenem Modell; die Tests unten rechnen nur mit Regeln (Mask(model=False))
check("Name aus mehreren Wörtern hinter der Anrede wird ganz ersetzt",
      "Demirci" not in schutz.Mask(model=False).hide("Frau Aylin Demirci kam heute.") and "Lindqvist" not in schutz.Mask(model=False).hide("Hausarzt ist Dr. med. Petra Lindqvist."))
sent = {}
def fake(system, user):
    sent["text"] = user
    return '{"Kabel": "Cave", "Meier": "Maier", "Hahnstau": "Harnstau"}'
old_chat, llm.chat = llm.chat, lambda cfg, system, user, json_mode=False, key=None: fake(system, user)
fixed, done = korrektor.correct("Herr Meier hat Hahnstau. Kabel Nierenfunktion.", {"base_url": "https://openrouter.ai/api/v1", "model": "m"})
llm.chat = old_chat
check("Fachkorrektur schickt die geschützte Fassung", "Meier" not in sent["text"] and "[NAME_1]" in sent["text"], sent["text"])
check("Fachkorrektur ersetzt im Original und lässt Namen in Ruhe", fixed == "Herr Meier hat Harnstau. Cave Nierenfunktion.", fixed)

signs = engine.spoken("Operationsbericht neuer Absatz, Eingriff, Doppelpunkt Kraniotomie, neue Zeile, Operateur Doppelpunkt, Doktor Williams, "
                      "neuer Absatz. Kein Schwindelpunkt Fieber verneint, Komma, Husten auch Punkt der wichtigste Punkt ist der Zeitpunkt Punkt "
                      "Wert 3 Komma 5 Klammer auf links Klammer zu")
check("Diktierte Satzzeichen", signs == "Operationsbericht.\n\nEingriff: Kraniotomie.\nOperateur: Doktor Williams.\n\nKein Schwindel. Fieber verneint, "
      "Husten auch. Der wichtigste Punkt ist der Zeitpunkt. Wert 3,5 (links)", repr(signs))
check("Satzzeichen sind ab Werk aus", "Punkt" in engine.postprocess("Befund unauffällig Punkt", dict(config.DEFAULTS)))
check("Satzzeichen eingeschaltet", engine.postprocess("Befund unauffällig Punkt", dict(config.DEFAULTS, spoken_punctuation=True)).strip() == "Befund unauffällig.")

yes = [("Hahnstau", "Harnstau"), ("neumonischen", "pneumonischen"), ("perkotanes", "perkutanes"), ("Atem Note", "Atemnot"),
       ("und dann sind Tron", "Ondansetron"), ("Kabel", "Cave"), ("Lisenophril", "Lisinopril"), ("Belastungsdisplühl", "Belastungsdyspnoe")]
nope = [("Plumpe", "Pumpe"), ("Maria", "Mund"), ("Zuschauer", "Zuweisung"), ("Nabic", "Natriumbicarbonat"), ("Folgeschaden", "Folgeschäden"),
        ("paragelaufen", "paravasal gelaufen"), ("verätzt", "reseziert"), ("Wimmer", "Termin")]
check("Türsteher für große Modelle lässt Hörfehler durch", all(korrektor.accept(h, p) for h, p in yes), str([x for x in yes if not korrektor.accept(*x)]))
check("Türsteher für große Modelle hält Umdeutungen auf", not any(korrektor.accept(h, p) for h, p in nope), str([x for x in nope if korrektor.accept(*x)]))
long_text = "Der Befund ist unauffällig. " * 80
check("Lange Texte gehen in Stücken an das Sprachmodell", len(korrektor._pieces(long_text)) >= 3 and "".join(korrektor._pieces(long_text)) == long_text)
out = korrektor.correct("Kabel Nierenfunktion beachten, der Tisch bleibt.", {}, lambda s, u: '{"Kabel": "Cave", "Tisch": "Fisch"}', memory=[["Tisch", "Fisch"]])
check("Eigene Berichtigungen gelten ohne Türsteher", out[0] == "Cave Nierenfunktion beachten, der Fisch bleibt.", str(out))
check("Schlüssel je Anbieter getrennt", llm._account("IONOS") == "llm_api_key:IONOS" and llm._account() == "llm_api_key")
# ---- 2.1.1: Fachkorrektur wartet nicht mehr unnötig ----
_asked = []
_ask = lambda s, u: _asked.append(u) or "{}"
for _t in ("Kannst du mir bis Freitag kurz Rückmeldung geben? Dann plane ich den Termin fest ein.",
           "Im April und im September fahren wir nach Darmstadt, das wird wunderbar. Herzlichen Glückwunsch!",
           "Bitte schreibe mir eine Funktion, die eine Liste von Zahlen sortiert."):
    korrektor.correct(_t, {}, _ask)
check("Alltagstext ohne unbekanntes Wort geht nicht an das Sprachmodell", _asked == [], _asked)
for _t in ("Im Röntgen kein Infiltrat, Labor unauffällig.", "Wir erhöhen das Ramipril auf fünf Milligramm.",
           "Die Szene am rechten Knie ist intakt.", "Wunde reizlos, Fäden in zehn Tagen ziehen.",
           "Bitte den Brief an Herrn Qwertzuiop schicken."):
    korrektor.correct(_t, {}, _ask)
check("Klinischer Text und Text mit unbekanntem Wort gehen weiter hinaus", len(_asked) == 5, len(_asked))
_asked.clear()
korrektor.correct("Der Tisch bleibt, wie er ist.", {}, _ask, memory=[["Tisch", "Fisch"]])
check("Eine eigene Berichtigung im Text reicht für die Anfrage", len(_asked) == 1)
import keyring as _kr
_reads = []
_old_get = _kr.get_password
_kr.get_password = lambda service, account: _reads.append(account) or "geheim"
llm._keys.clear()
check("Schlüssel wird je Programmlauf einmal gelesen", [llm.get_key("Probe"), llm.get_key("Probe")] == ["geheim", "geheim"] and len(_reads) == 1, _reads)
llm.forget_key("Probe")
llm.get_key("Probe")
check("Nach „Schlüssel stimmt nicht“ wird neu nachgesehen", len(_reads) == 2)
_kr.get_password = _old_get
llm._keys.clear()
# ---- 0.10.1: Zielfenster ----
check("Zielfenster hat eine eigene Taste", config.DEFAULTS.get("hotkey_target") == ["shift", "f9"])
# ---- 0.11.0: Handy als Mikrofon ----
import ssl as _ssl
import tempfile as _tf
import urllib.request as _rq
from diktat import handy
got = []
srv = handy.Server(lambda audio: got.append(audio) or "", "geheim123", 0, pathlib.Path(_tf.mkdtemp()))
srv.port = 48765
srv.start()
ctx = _ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = _ssl.CERT_NONE
def _call(path, data=None):
    try:
        with _rq.urlopen(_rq.Request("https://127.0.0.1:48765" + path, data=data), context=ctx, timeout=10) as r:
            return r.status, r.read()
    except Exception as e:
        return getattr(e, "code", 0), b""
tone = (np.sin(np.arange(16000) / 10) * 12000).astype("<i2").tobytes()
check("Handy: Seite nur mit dem Kürzel aus dem QR-Code", _call("/")[0] == 403 and _call("/?k=falsch")[0] == 403 and b"Aufnehmen" in _call("/?k=geheim123")[1])
check("Handy: Ton ohne Kürzel wird abgewiesen", _call("/audio?k=x", tone)[0] == 403 and not got)
code, body = _call("/audio?k=geheim123", tone)
check("Handy: Ton kommt als Diktat an", code == 200 and json.loads(body)["ok"] and len(got) == 1 and len(got[0]) == 16000 and abs(float(got[0].max()) - 12000 / 32768) < 0.01, str((code, body)))
check("Handy: QR-Code ist ein PNG mit der Adresse", handy.qr_png(srv.url())[:4] == b"\x89PNG" and srv.url().endswith(":48765/?k=geheim123"))
srv.stop()
# ---- 0.12.0: Dekodieren mit Wortschatz ----
from diktat import beam, wortschatz
_v = {0: " Lis", 1: "ino", 2: "pril", 3: " und", 4: "eno", 5: "phril", 6: "s", 7: ","}
_b = beam.Bias(_v, ["Lisinopril"], 2.0)
def _bonus(seq):
    st, total = _b.start, 0.0
    for tok in seq:
        st, d = _b.step(st, tok)
        total += d
    return total + _b.close(st)
check("Wortschatz: ganzer Begriff behält den Bonus", _bonus([0, 1, 2, 3]) == 6.0 and _bonus([0, 1, 2, 7]) == 6.0)
check("Wortschatz: wird kein Begriff daraus, bleibt nichts", _bonus([0, 4, 5, 3]) == 0.0 and _bonus([0, 1, 3]) == 0.0)
check("Wortschatz: gebeugte Form zählt wie der Begriff, nicht mehr", _bonus([0, 1, 2, 6, 3]) == 6.0)
_cfg = {"learned": []}
_n = wortschatz.grow(_cfg, "Herr Mustermann: Diagnose Bronchiektasie, Therapie besprochen.")
check("Wortschatz: lernt Fachwörter aus dem Lexikon, keine Namen",
      _n >= 2 and "Diagnose" in _cfg["learned"] and "Mustermann" not in _cfg["learned"], str(_cfg))
check("Wortschatz: nichts doppelt, abschaltbar", wortschatz.grow(_cfg, "Diagnose") == 0
      and wortschatz.grow({"learn_terms": False, "learned": []}, "Diagnose") == 0)
_f = pathlib.Path(_tf.mkdtemp()) / "brief.txt"
_f.write_text("Diagnose: Glomerulonephritis. Therapie mit Prednisolon.", encoding="utf-8")
_c2 = {"learned": [], "learn_terms": False}
_r = wortschatz.learn_files(_c2, [_f, _f.with_name("fehlt.txt")])
check("Wortschatz: liest eigene Texte ein", _r == (len(_c2["learned"]), ["fehlt.txt"]) and "Diagnose" in _c2["learned"],
      str((_r, _c2)))
check("Wortschatz: Kernliste und eigene Begriffe zählen mit",
      {"Kreatinin", "Trimbow", "Prednisolon"} <= set(wortschatz.terms({"vocabulary": ["Trimbow"], "learned": ["Prednisolon"]})))
check("Wortschatz: ab Werk an", config.DEFAULTS.get("beam") == 8 and config.DEFAULTS.get("learn_terms") is True)
# ---- 0.14.0: Visite & Übergabe ----
from diktat import visite
_answer = 'Hier das Ergebnis:\n```json\n{"documentation": {"anamnese": "Sturz von [NAME_1].", "befund": "GCS 15", "procedere": ""}, "safetyAlerts": [{"context": "Antikoagulation", "suggestion": "cCT"}], "followUpQuestions": [{"question": "a"}, {"question": "b"}, {"question": "c"}, {"question": "d"},], "codes": []}\n```'
_r = visite.analyse({"llm": {"model": "x"}}, "Herr Müller ist gestürzt.", ask=lambda system, user: _answer)
check("Visite: liest JSON trotz Text, Code-Zaun und überzähligem Komma", _r["documentation"]["befund"] == "GCS 15", str(_r))
check("Visite: höchstens drei Rückfragen", len(_r["followUpQuestions"]) == 3)
check("Visite: Arztbrief nur aus gefüllten Abschnitten", visite.letter(_r) == "Anamnese:\nSturz von [NAME_1].\n\nBefund:\nGCS 15", visite.letter(_r))
try:
    visite.parse("Das kann ich nicht.")
    check("Visite: Antwort ohne JSON ist ein Fehler", False)
except llm.LlmError:
    check("Visite: Antwort ohne JSON ist ein Fehler", True)
_seen = {}
def _fake_chat(server, system, user, json_mode=False, key=None):
    _seen.update(system=system, user=user, timeout=server.get("timeout"))
    return '{"documentation": {"anamnese": "[NAME_1] gestürzt"}}'
_old_chat, llm.chat = llm.chat, _fake_chat
_r = visite.analyse({"llm": {"model": "x", "base_url": "https://beispiel.de/v1"}}, "Herr Müller, geboren am 03.04.1950, ist gestürzt.")
llm.chat = _old_chat
check("Visite: fremder Server sieht keine Namen und Daten", "Müller" not in _seen["user"] and "03.04.1950" not in _seen["user"], _seen.get("user", ""))
check("Visite: Namen stehen im Ergebnis wieder da", "Müller" in _r["documentation"]["anamnese"], str(_r))
check("Visite: lange Wartezeit und eigene Anweisung", _seen["timeout"] >= 120 and _seen["system"].startswith(visite.PROMPT[:40])
      and visite.prompt({"visite_prompt": "Eigene Anweisung"}) == "Eigene Anweisung")
# Visite: Jev-Ersteinschätzung und Wahl des Modells für den Arztbrief
from diktat import jev as _jev
_sent = {}
def _fake_jev(server, path, body):
    _sent.update(path=path, body=body, timeout=server.get("timeout"))
    return {"model": "typesafe/jev-test", "answers": {
        "placement": {"type": "choice", "choice": "emergency_department", "probabilities": {"emergency_department": 0.97, "urgent_care_practice": 0.03}},
        "specialty": {"type": "choice", "choice": "trauma_surgery", "probabilities": {"trauma_surgery": 0.6}},
        "lab_profile": {"type": "choice", "choice": "basis2", "probabilities": {"basis2": 0.7}},
        "ct_contrast": {"type": "choice", "choice": "without_contrast", "probabilities": {"without_contrast": 0.9}},
        "admission": {"type": "noul", "noul": 0.91}, "shock_red": {"type": "noul", "noul": 0.02},
        "shock_orange": {"type": "noul", "noul": 0.8}, "ecg": {"type": "noul", "noul": 0.95},
        "iv_access": {"type": "noul", "noul": 0.9}, "blood": {"type": "noul", "noul": 0.93},
        "monitoring": {"type": "noul", "noul": 0.4}, "img_ct": {"type": "noul", "noul": 0.98}}}
_or = {"llm": {"model": "klein", "base_url": "https://openrouter.ai/api/v1"}, "visite_rules": "Schockraum ORANGE bei SpO2 unter 90 %."}
_d = visite.triage(_or, "Sturz auf den Kopf unter Apixaban.", request=_fake_jev)
_v = _jev.view(_d)
check("Jev: eine Anfrage an /systemone mit Fall, Hausregeln und allen Fragen",
      _sent["path"] == "/systemone" and _sent["body"]["model"] == _jev.MODEL and "hausregeln" in _sent["body"]["state"]
      and "Apixaban" in _sent["body"]["state"]["fall"]["anonymisierte_eingabe"] and set(_sent["body"]["questions"]) == set(_jev.QUESTIONS)
      and _sent["body"]["questions"]["ecg"]["instructions"].endswith(_jev.RULE_HINT), str(_sent.get("path")))
check("Jev: Notaufnahme, Fallführung, Bett, Schockraum", _v["place"] == "Notaufnahme" and _v["specialty"].startswith("Unfallchirurgie")
      and _v["bed"] and _v["shock"] == ("ORANGE", 0.8), str(_v))
check("Jev: Maßnahmen mit Laborprofil und CT ohne Kontrastmittel", ("Labor", 0.93, "Basis 2") in _v["measures"]
      and ("CT", 0.98, "ohne KM") in _v["imaging"] and ("Monitoring", 0.4, "") in _v["measures"], str(_v["measures"]))
check("Jev: Text zum Kopieren", "Versorgungspfad: Notaufnahme (97 %)" in _jev.export(_d) and "Bett suchen in: Unfallchirurgie" in _jev.export(_d)
      and "12-Kanal-EKG: 95 %" in _jev.export(_d), _jev.export(_d))
_p = dict(_d, choice=dict(_d["choice"], placement={"choice": "urgent_care_practice", "p": 0.9}))
check("Jev: Notdienstpraxis braucht weder Abteilung noch Bett", _jev.view(_p)["place"].startswith("Notdienstpraxis")
      and not _jev.view(_p)["bed"] and not _jev.view(_p)["specialty"])
try:
    visite.triage({"llm": {"model": "x", "base_url": "http://localhost:11434/v1"}}, "Fall", request=_fake_jev)
    check("Jev: nur über OpenRouter", False)
except llm.LlmError:
    check("Jev: nur über OpenRouter", True)
try:
    _jev.ask(_or["llm"], "Fall", request=lambda *a: {"answers": {}})
    check("Jev: leere Antwort ist ein Fehler", False)
except llm.LlmError:
    check("Jev: leere Antwort ist ein Fehler", True)
check("Visite: Arztbrief bei OpenRouter mit dem gemessenen Standardmodell, sonst mit dem LLM-Modell, eigene Angabe gewinnt",
      visite.writer(_or)["model"] == visite.WRITER and visite.writer({"llm": {"model": "llama", "base_url": "http://localhost:11434/v1"}})["model"] == "llama"
      and visite.writer(dict(_or, visite_model="mein/modell"))["model"] == "mein/modell" and visite.writer(_or)["timeout"] >= 180)
# Denkaufwand: „modell@low“ geht bei OpenRouter als reasoning.effort hinaus, anderswo nur der Modellname
_bodies = []
_keep = llm._request
llm._request = lambda server, path, body=None, key=None: _bodies.append(body) or {"choices": [{"message": {"content": "ok"}}]}
try:
    llm.chat({"base_url": "https://openrouter.ai/api/v1", "model": "google/gemini-3.8-flash@low"}, "s", "u", json_mode=True, key="k")
    llm.chat({"base_url": "http://localhost:11434/v1", "model": "qwen3.5:9b@low"}, "s", "u", key="")
    llm.chat({"base_url": "https://openrouter.ai/api/v1", "model": "vertex/modell@2024"}, "s", "u", key="k")
    llm.run({"base_url": "https://openrouter.ai/api/v1", "model": "a/b@high", "protect": False}, "Glätte", "Text", key="k")
finally:
    llm._request = _keep
check("Denkaufwand: OpenRouter bekommt Modell und reasoning, JSON-Modus bleibt",
      _bodies[0]["model"] == "google/gemini-3.8-flash" and _bodies[0]["reasoning"] == {"effort": "low"}
      and _bodies[0]["response_format"] == {"type": "json_object"} and _bodies[0]["temperature"] == 0, _bodies[0])
check("Denkaufwand: anderer Server bekommt nur den Modellnamen", _bodies[1]["model"] == "qwen3.5:9b" and "reasoning" not in _bodies[1])
check("Denkaufwand: unbekannter Zusatz bleibt Teil des Namens", _bodies[2]["model"] == "vertex/modell@2024" and "reasoning" not in _bodies[2])
check("Denkaufwand: gilt auch für Aufträge", _bodies[3]["model"] == "a/b" and _bodies[3]["reasoning"] == {"effort": "high"}
      and _bodies[3]["temperature"] == 0.2 and _bodies[3]["stream"] is False)
check("Visite: Standardmodell ist eines der angebotenen, das erste Angebot heißt Standard",
      visite.WRITERS[0][1] == "" and llm.model_of({"model": visite.WRITER}) == ("google/gemini-3.8-flash", "low")
      and all(llm.model_of({"model": m})[0] for _, m in visite.WRITERS[1:]))
# Rahmen Station und Intensiv: eigene Fragen an Jev, eigener Auftrag, eigene Überschriften
def _fake_frame(server, path, body):
    _sent.update(body=body)
    return {"answers": {k: {"type": "noul", "noul": 0.9 if k in ("escalation", "abx_review", "deterioration", "img_echo") else 0.2}
                        for k in body["questions"]}}
_di = visite.triage(_or, "Übergabe Bett 3, septischer Schock.", request=_fake_frame, frame="its")
check("Jev Intensiv: eigene Fragen, eigener Kontext, Rahmen im Ergebnis",
      set(_sent["body"]["questions"]) == set(_jev.ITS) and "Intensivstation" in _sent["body"]["state"]["fall"]["kontext"]
      and "placement" not in _sent["body"]["questions"] and _di["frame"] == "its"
      and _sent["body"]["questions"]["sat_sbt"]["instructions"].endswith(_jev.RULE_HINT))
_vi = _jev.view(_di)
check("Jev Intensiv: Lage und „heute prüfen“", _vi["title"] == "Tages-Check" and _vi["flags"][0] == ("Eskalation droht", 0.9, "chipRed")
      and ("Antiinfektiva prüfen", 0.9, "") in _vi["measures"] and ("Echo", 0.9, "") in _vi["imaging"]
      and all(n != "MRT" for n, _, _ in _vi["imaging"]), _vi)
check("Jev Intensiv: Text zum Kopieren", _jev.export(_di).startswith("JEV-TAGES-CHECK INTENSIV") and "Eskalation droht: 90 %" in _jev.export(_di))
_ds = visite.triage(_or, "Visite Zimmer 12.", request=_fake_frame, frame="station")
check("Jev Station: eigene Fragen", set(_sent["body"]["questions"]) == set(_jev.STATION) and _ds["frame"] == "station"
      and _jev.view(_ds)["flags"][0][0] == "Verschlechterung droht" and "Normalstation" in _sent["body"]["state"]["fall"]["kontext"])
check("Jev: unbekannter Rahmen heißt Notaufnahme", visite.triage(_or, "x", request=_fake_jev, frame="quatsch")["frame"] == "zna"
      and set(_sent["body"]["questions"]) == set(_jev.QUESTIONS))
check("Jev: jede Frage der Ansichten gibt es im Fragesatz",
      all(k in _jev.SETS[f] for f, (_, flags, checks) in _jev.LAYOUT.items() for k in [x[0] for x in flags] + [x[0] for x in checks]))
_own = {"visite_prompt": "MEIN AUFTRAG"}
check("Visite: Auftrag je Rahmen, eigener Auftrag gilt für die Notaufnahme",
      visite.prompt(_own) == "MEIN AUFTRAG" and visite.prompt(_own, "its") == visite.ITS and visite.prompt({}, "station") == visite.STATION
      and "Organsystemen" in visite.ITS and "Entlass" in visite.STATION and visite.prompt({}, "quatsch") == visite.PROMPT)
check("Visite: alle Aufträge enden mit demselben Schema und warnen vor Hörfehlern",
      all(p.endswith(visite._SCHEMA) and "Hörfehler" in p and '"followUpQuestions"' in p for p in (visite.PROMPT, visite.STATION, visite.ITS)))
_ri = visite.analyse({"llm": {"base_url": "http://localhost:1/v1", "model": "m"}}, "Übergabe Bett 3", frame="its",
                     ask=lambda system, user: _seen.update(system=system) or
                     '{"documentation": {"anamnese": "72 J.", "befund": "Atmung: FiO2 0,45"}, "followUpQuestions": []}')
check("Visite Intensiv: eigener Auftrag, Rahmen im Ergebnis, eigene Überschriften",
      _seen["system"] == visite.ITS + "\n\n" + llm.GUARD + "\n\n" + llm.CLOSE and _ri["frame"] == "its"
      and visite.letter(_ri) == "Kurzvorstellung und Verlauf:\n72 J.\n\nStatus nach Organsystemen:\nAtmung: FiO2 0,45", visite.letter(_ri))
check("Visite: Namen der Blöcke je Rahmen", visite.NAMES["its"]["info"] == "Für Angehörige" and visite.NAMES["station"]["brief"] == "Visiteneintrag"
      and dict(visite.sections("zna")) == dict(visite.SECTIONS) and visite.frame_of(None) == "zna")
check("Visite: keine englische Zusammenfassung mehr in der Anweisung", "case_summary_en" not in visite.PROMPT and "ENGLISCH" not in visite.PROMPT)
# echte Wörter, die für einen Fachbegriff stehen: nur im klinischen Satz ersetzen
_base = dict(config.DEFAULTS)
check("Disney im klinischen Satz wird Dyspnoe", "mit Dyspnoe mit dem Rettungsdienst" in engine.postprocess(
      "95-jährige Patientin mit bekanntem Vorhofflimmern stellt sich vor mit Disney mit dem Rettungsdienst.", _base)
      and engine.postprocess("Keine Disney, kein Fieber.", _base).startswith("Keine Dyspnoe"))
check("Disney bleibt Disney, wo es gemeint ist", all("Dyspnoe" not in engine.postprocess(s, _base) for s in (
      "Wir waren am Wochenende im Disneyland.", "Die Kinder schauen Disney Plus.", "Disney hat gute Zahlen gemeldet.",
      "Die Patientin schaut gern Disney Filme.")))
with tempfile.TemporaryDirectory() as tmp:
    _s = visite.Store(pathlib.Path(tmp) / "v.sqlite")
    _id = _s.save(None, "Zimmer 4", "Sturz")
    _s.save(_id, "Zimmer 4", "Sturz, cCT", {"documentation": {"befund": "ok"}})
    _s.save(_id, "Zimmer 4a", "Sturz, cCT geplant")
    _s.rename(_id, " Zimmer 4a ")
    check("Visite: Fall bleibt mit Ergebnis gespeichert", _s.get(_id) == ("Zimmer 4a", "Sturz, cCT geplant", {"documentation": {"befund": "ok"}}), str(_s.get(_id)))
    check("Visite: Fallliste und Suche", len(_s.rows()) == 1 and len(_s.rows(query="cCT")) == 1 and not _s.rows(query="Lunge") and not _s.rows(True))
    check("Visite: endgültig löschen geht nur aus dem Papierkorb", _s.purge(_id) == 0 and len(_s.rows()) == 1)
    _s.trash(_id)
    check("Visite: Papierkorb", not _s.rows() and len(_s.rows(True)) == 1)
    _s.trash(_id, False)
    check("Visite: wiederherstellen", len(_s.rows()) == 1 and not _s.rows(True))
    _s.trash(_id)
    check("Visite: Papierkorb leeren", _s.purge() == 1 and _s.get(_id) is None)
    _s.db.close()
if sys.platform == "win32":
    # Tasten per Druck festlegen: der Haken meldet die Kombination, statt sie auszuwerten
    from diktat import winio as _w
    _hk = _w.Hotkey({"dictate": ["ctrl", "win"]}, "space", {}, *[lambda *a: _got.append("ausgelöst")] * 5)
    _got = []
    _hk.grab(_got.append)
    _dn, _up = _w.KEYDOWN[0], _w.KEYUP[0]
    _eat = [_hk._grab(_dn, 0xA2), _hk._grab(_dn, 0x5B), _hk._grab(_up, 0xA2)]
    check("Tasten: Kombination wird erst gemeldet, wenn alle Tasten los sind", _got == [] and all(_eat))
    _hk._grab(_up, 0x5B)
    check("Tasten: Strg + Win gemeldet, Umschalttasten zuerst, Lauschen beendet", _got == [["ctrl", "win"]] and _hk.capture is None, str(_got))
    _hk.grab(_got.append); _hk._grab(_dn, 0x76); _hk._grab(_dn, 0xA0); _hk._grab(_up, 0x76); _hk._grab(_up, 0xA0)
    check("Tasten: Umschalt + F7", _got[-1] == ["shift", "f7"], str(_got))
    _hk.grab(_got.append); _hk._grab(_dn, 0x1B)
    check("Tasten: Esc bricht ab", _got[-1] is None and _hk.capture is None)
    _hk.grab(_got.append); _hk._grab(_dn, 0x2E)
    check("Tasten: Entf leert", _got[-1] == [] and "ausgelöst" not in _got)
    check("Tasten: Anzeige und Rückweg", _w.parse_keys("Strg + Win") == ["ctrl", "win"] and _w.parse_keys("Umschalt + F7") == ["shift", "f7"]
          and _w.parse_keys("Leertaste") == ["space"])
    # Aktualisieren und Entfernen: mit einem nachgebauten Programmordner, ohne die App zu starten
    import time as _time
    import zipfile as _zip
    from diktat import pflege
    _base = pathlib.Path(tempfile.mkdtemp())
    _base = _base / "Oberärzte" / "Özel & Co"          # Umlaute, Leerzeichen und & im Pfad wie auf Kliniklaufwerken
    _prog = _base / "LocalScribe v2"
    (_prog / "modelle" / "m").mkdir(parents=True)
    (_prog / "modelle" / "stimme").mkdir()
    (_prog / "modelle" / "stimme" / "g").write_text("alt")
    (_prog / "modelle" / "m" / "gewichte").write_text("alt")
    (_prog / "LocalScribe.exe").write_text("alt")
    (_prog / "daten").mkdir()
    (_prog / "daten" / "config.json").write_text("{}")
    check("Pflege: Ordner ist änderbar", pflege.blocked(_prog) == "")
    _script = pflege.remove(_prog, False)
    for _ in range(100):
        if not _script.exists():
            break
        _time.sleep(0.2)
    check("Pflege: Entfernen löscht den Programmordner", not _prog.exists())
# Online-Update: nur geänderte Dateien kommen aus dem Paket, der Rest aus dem Programmordner
import os as _os
import zipfile as _zip2
from diktat import pflege as _pf
check("Update: 1.10.0 ist neuer als 1.9.3", _pf.number("v1.10.0") > _pf.number("1.9.3") and _pf.number("1.0.0") == (1, 0, 0))
_ub = pathlib.Path(tempfile.mkdtemp())
_have = _ub / "LocalScribe"
(_have / "_internal" / "qt").mkdir(parents=True)
_same = _os.urandom(300_000)
(_have / "_internal" / "qt" / "gross.dll").write_bytes(_same)
(_have / "_internal" / "weg.pyd").write_bytes(b"gibt es in der neuen Fassung nicht mehr")
(_have / "LocalScribe.exe").write_bytes(b"alt" * 1000)
(_have / "LIESMICH.txt").write_bytes(b"gleich")
_zipped = _ub / "paket.zip"
with _zip2.ZipFile(_zipped, "w", _zip2.ZIP_DEFLATED) as _z:
    _z.writestr("LocalScribe/LIESMICH.txt", b"gleich")
    _z.writestr("LocalScribe/_internal/qt/gross.dll", _same)
    _z.writestr("LocalScribe/LocalScribe.exe", b"neu" * 1000)
    _z.writestr("LocalScribe/_internal/dazu.dll", b"neue Datei")


class _Local(_pf.Remote):
    """Liest die Ausschnitte aus einer Datei statt aus dem Netz und zählt mit."""
    def hold(self, start, end):
        start, end = max(0, start), min(self.size, end)
        if start >= self.start and end <= self.start + len(self.data):
            return
        with open(self.url, "rb") as f:
            f.seek(start)
            self.start, self.data = start, f.read(end - start)
        self.loaded += len(self.data)


from diktat import __version__ as _own, ort as _ort
_next = ".".join(str(n) for n in (_pf.number(_own)[0] + 1, 0, 0))
with _zip2.ZipFile(_zipped, "a", _zip2.ZIP_DEFLATED) as _z:
    _z.writestr("LocalScribe/fassung.txt", _next)
    _z.writestr("LocalScribe/NEUES.txt", _pf.plain(f"## LocalScribe {_next}\n\n- **Neu.** Erster Punkt,\n  zweite Zeile.\n- Zweiter\n\n"
                                                    f"## LocalScribe {_own}\n\n- alt\n"))
    _z.writestr("LocalScribe/modelle/m/gewichte", b"gehoert nicht ins Update")
_src = _Local(str(_zipped), _zipped.stat().st_size)
check("Update: Änderungen aus dem Paket gelesen", _pf.remote_notes({"version": _next}, _Local(str(_zipped), _zipped.stat().st_size))
      == [(_next, "- Neu. Erster Punkt, zweite Zeile.\n- Zweiter")],
      _pf.remote_notes({"version": _next}, _Local(str(_zipped), _zipped.stat().st_size)))
_steps = []
check("Update: vorher zeigt nichts auf eine neue Fassung", _ort.chosen(_have, _own) is None)
_ver, _bytes, _count = _pf.fetch({}, _have, progress=lambda d, n: _steps.append((d, n)), source=_src, base=_have)
_built = _have / "fassungen" / _next
check("Update: neue Fassung vollständig im eigenen Ordner", _ver == _next and (_built / "LocalScribe.exe").read_bytes() == b"neu" * 1000
      and (_built / "_internal" / "qt" / "gross.dll").read_bytes() == _same
      and (_built / "_internal" / "dazu.dll").read_bytes() == b"neue Datei"
      and (_built / "LIESMICH.txt").read_bytes() == b"gleich" and not (_built / "_internal" / "weg.pyd").exists()
      and not (_built / "modelle").exists())
check("Update: nur die geänderten Dateien geladen", _count == 4 and _bytes < 6000, (_count, _bytes))
check("Update: Fortschritt endet bei 100 %", _steps and _steps[-1][0] == _steps[-1][1], _steps)
check("Update: laufende Fassung unberührt", (_have / "LocalScribe.exe").read_bytes() == b"alt" * 1000
      and (_have / "_internal" / "weg.pyd").exists())
check("Update: aktuell.txt zeigt auf die neue Fassung", _ort.chosen(_have, _own) == (_next, _built)
      and (_have / "aktuell.txt").read_text() == _next)
check("Update: Programmordner bleibt derselbe", _ort.root_of(_built) == _have and _ort.root_of(_have) == _have)
check("Update: noch einmal dasselbe lädt nichts", _pf.fetch({}, _have, source=_Local(str(_zipped), _zipped.stat().st_size), base=_have)[1:] == (0, 0))
# Zweite, neuere Fassung aus einer ZIP-Datei; die ältere verschwindet erst, wenn niemand mehr daraus arbeitet
_next2 = ".".join(str(n) for n in (_pf.number(_own)[0] + 1, 0, 1))
_zip3 = _ub / f"LocalScribe-{_next2}-windows.zip"
with _zip2.ZipFile(_zip3, "w") as _z:
    _z.writestr("LocalScribe/LocalScribe.exe", b"neuer")
    _z.writestr("LocalScribe/modelle/x", b"modell")
check("Update aus ZIP: Nummer aus dem Dateinamen, Modelle bleiben draußen", _pf.unpack(_zip3, _have) == _next2
      and (_have / "fassungen" / _next2 / "LocalScribe.exe").read_bytes() == b"neuer"
      and not (_have / "fassungen" / _next2 / "modelle").exists() and _ort.chosen(_have, _own)[0] == _next2)
(_have / "fassungen" / "halb").mkdir()
_busy = open(_built / "LocalScribe.exe", "rb") if sys.platform == "win32" else None
if _busy:
    check("Aufräumen: benutzte Fassung bleibt", _pf.tidy(_have) == [] and (_built / "LocalScribe.exe").exists())
    _busy.close()
check("Aufräumen: freie ältere Fassung verschwindet, aktuelle bleibt", _pf.tidy(_have) == [_next] and not _built.exists()
      and (_have / "fassungen" / _next2 / "LocalScribe.exe").exists() and (_have / "fassungen" / "halb").exists())
(_have / "aktuell.txt").write_text("Unsinn")
check("Update: unbrauchbare aktuell.txt heißt eigene Fassung", _ort.chosen(_have, _own) is None)
(_have / "aktuell.txt").write_text(_own)
check("Update: gleiche Nummer heißt eigene Fassung", _ort.chosen(_have, _own) is None)
try:
    _old = _ub / "LocalScribe-0.0.1-windows.zip"
    with _zip2.ZipFile(_old, "w") as _z:
        _z.writestr("LocalScribe/LocalScribe.exe", b"uralt")
    _pf.unpack(_old, _have)
    check("Update: ältere Fassung wird abgelehnt", False)
except RuntimeError:
    check("Update: ältere Fassung wird abgelehnt", not (_have / "fassungen" / "0.0.1").exists())
(_ub / "kaputt.zip").write_bytes(b"kein zip" * 100)
try:
    _pf.fetch({}, _have, source=_Local(str(_ub / "kaputt.zip"), 800), base=_have)
    check("Update: kaputtes Paket wird abgelehnt", False)
except RuntimeError:
    check("Update: kaputtes Paket wird abgelehnt", True)
try:
    _pf.unpack(pathlib.Path(__file__), _have)
    check("Update: falsche Datei wird abgelehnt", False)
except RuntimeError:
    check("Update: falsche Datei wird abgelehnt", True)
check("Was ist neu: Zeilenenden von Windows stören nicht", _pf.sections("LocalScribe 9.1.0\r\n\r\n- a\r\n  b\r\n- c\r\n\r\nLocalScribe 9.0.0\r\n\r\n- alt\r\n", "9.0.0")
      == [("9.1.0", "- a b\n- c")], _pf.sections("LocalScribe 9.1.0\r\n\r\n- a\r\n", "9.0.0"))
_n = _pf.notes()
check("Was ist neu: Änderungen der laufenden Fassung lesbar", _n and _n[0][0] == _own and "**" not in _n[0][1], [v for v, _ in _n[:1]])
# Modellordner: der eingestellte Ordner wird gefunden, ohne Netz
_shared = pathlib.Path(tempfile.mkdtemp())
(_shared / "fremd--modell--abcdefabcdef").mkdir()
(_shared / "fremd--modell--abcdefabcdef" / modelle._mark(["x.onnx"])).write_text("")
modelle.extra = str(_shared)
check("Modellordner aus den Einstellungen wird durchsucht",
      modelle.find("fremd/modell", "abcdefabcdef0000", ["x.onnx"]) == str(_shared / "fremd--modell--abcdefabcdef"))
modelle.extra = ""
# ---- 1.3.0: Einstellungen sichern und zurückholen, neue Aufträge (in einem eigenen Ordner, nie im echten) ----
_real = (config.DIR, config.FILE)
config.DIR = pathlib.Path(tempfile.mkdtemp(prefix="diktat_sich_"))
config.FILE = config.DIR / "config.json"
try:
    config.FILE.write_text(json.dumps({"config_version": 3, "hotkey_hold": ["ctrl", "win"], "vocabulary": ["RIVA"],
                                       "llm": {"model": "mein-modell"},
                                       "prompts": [{"name": "Arztbrief", "hotkey": [], "text": "mein eigener"}]}), encoding="utf-8")
    _c = config.load()
    _names = [p["name"] for p in _c["prompts"]]
    check("Aufträge: neue kommen einmal dazu, der eigene bleibt",
          _names == ["Arztbrief", "Protokoll", "Visite", "Pflegebericht"]
          and _c["prompts"][0]["text"] == "mein eigener" and _c["config_version"] == 11, _names)
    check("Aufträge: Aufnahme zeigt Visite, Protokoll, Arztbrief (den eigenen) und Pflegebericht; die Zusammenfassung ab Werk ist weg",
          [p["record"] for p in _c["prompts"]] == [True, True, True, True], [p["record"] for p in _c["prompts"]])
    config.FILE.write_text(json.dumps({"config_version": 4, "hotkey_hold": ["ctrl", "win"], "prompts": [
        {"name": "Zusammenfassung", "hotkey": [], "text": config.OLD_V4["Zusammenfassung"]},
        {"name": "Meeting-Protokoll", "hotkey": [], "text": "mein Protokoll", "record": False}]}), encoding="utf-8")
    _v5 = config.load()["prompts"]
    check("Aufträge: unveränderter Text von 1.3.0 wird nachgezogen; als Knopf gewählt bleibt er auch mit 2.4.1; geänderter und abgewählter bleiben",
          _v5[0]["text"] == config.SUMMARY and _v5[0]["record"] is True and _v5[1]["text"] == "mein Protokoll"
          and _v5[1]["record"] is False, _v5)
    config.FILE.write_text(json.dumps({"config_version": 3, "hotkey_hold": ["ctrl", "win"], "vocabulary": ["RIVA"],
                                       "llm": {"model": "mein-modell"},
                                       "prompts": [{"name": "Arztbrief", "hotkey": [], "text": "mein eigener"}]}), encoding="utf-8")
    _c = config.load()
    _c["prompts"] = _c["prompts"][:1]
    config.save(_c)
    check("Aufträge: gelöschte kommen nicht wieder", [p["name"] for p in config.load()["prompts"]] == ["Arztbrief"])
    check("Prompts: eine neue Installation hat sechs", [p["name"] for p in config.DEFAULTS["prompts"]]
          == ["Glätten", "E-Mail", "Protokoll", "Arztbrief", "Visite", "Pflegebericht"])
    # 1.7.1: Visite (SOAP) und Pflegebericht; die Zeile auf der Seite Aufnahme
    _row = lambda c: [p["name"] for p in c["prompts"] if p.get("record")]
    check("Aufnahme ab Werk: Visite, Protokoll, Arztbrief, Pflegebericht",
          sorted(_row(config.DEFAULTS)) == sorted(config.ON_RECORD) and config.ON_RECORD[0] == "Visite", _row(config.DEFAULTS))
    _old = lambda **rec: [{"name": n, "hotkey": ["f8"] if n == "Glätten" else [], "text": "x", **({"record": rec[k]} if (k := n.replace("-", "_").replace("ä", "ae")) in rec else {})}
                          for n in ("Glätten", "E-Mail", "Stichpunkte", "Arztbrief", "Zusammenfassung", "Meeting-Protokoll")]
    config.FILE.write_text(json.dumps({"config_version": 7, "hotkey_hold": ["ctrl", "win"], "prompts": _old(
        Glaetten=True, E_Mail=False, Stichpunkte=False, Arztbrief=False, Zusammenfassung=True, Meeting_Protokoll=True)}), encoding="utf-8")
    _c = config.load()
    check("1.7.0 -> 1.7.1, Auswahl nie geändert: neue Zeile, nichts gelöscht",
          sorted(_row(_c)) == sorted(config.ON_RECORD_V10) and len(_c["prompts"]) == 8 and _c["config_version"] == 11, _row(_c))
    check("Glätten bleibt als Auftrag mit seiner Taste", config.prompt_by_name(_c, "Glätten")["hotkey"] == ["f8"] and config.prompt_by_name(_c, "Glätten")["record"] is False)
    config.save(_c); _again = config.load()
    check("Die Umstellung läuft nur einmal", _again["prompts"] == _c["prompts"])
    config.FILE.write_text(json.dumps({"config_version": 7, "hotkey_hold": ["ctrl", "win"], "prompts": _old(
        Glaetten=True, E_Mail=True, Stichpunkte=False, Arztbrief=False, Zusammenfassung=False, Meeting_Protokoll=True)}), encoding="utf-8")
    _c = config.load()
    check("1.7.0 -> 1.7.1, Auswahl selbst geändert: bleibt, die zwei neuen kommen dazu",
          _row(_c) == ["Glätten", "E-Mail", "Meeting-Protokoll", "Visite", "Pflegebericht"], _row(_c))
    _c["prompts"] = [p for p in _c["prompts"] if p["name"] != "Pflegebericht"]; config.save(_c)
    check("Gelöschter Pflegebericht kommt nicht wieder", config.prompt_by_name(config.load(), "Pflegebericht") is None)
    # 2.1.0: Texte für die Akte eines Krankenhauses; unveränderte Texte ab Werk werden nachgezogen, eigene bleiben
    import hashlib as _hl
    _keep = dict(config.OLD_V9)
    config.OLD_V9.update({"Visite": _hl.sha256("alter Text ab Werk".encode()).hexdigest(),
                          "Pflegebericht": _hl.sha256("alter Pflegetext".encode()).hexdigest()})
    config.FILE.write_text(json.dumps({"config_version": 8, "hotkey_hold": ["ctrl", "win"], "prompts": [
        {"name": "Visite", "hotkey": [], "text": "alter Text ab Werk", "record": True, "pin": True},
        {"name": "Pflegebericht", "hotkey": [], "text": "mein eigener Pflegetext", "record": False},
        {"name": "Mein Prompt", "hotkey": [], "text": "alter Text ab Werk"}]}), encoding="utf-8")
    _c = config.load()
    check("2.0 -> 2.1: unveränderter Text ab Werk wird ersetzt, Haken bleiben; eigener Text und eigener Prompt bleiben",
          _c["prompts"][0]["text"] == config.SOAP and _c["prompts"][0].get("pin") is True
          and _c["prompts"][1]["text"] == "mein eigener Pflegetext" and _c["prompts"][2]["text"] == "alter Text ab Werk"
          and _c["config_version"] == 11, [p["text"][:20] for p in _c["prompts"]])
    config.OLD_V9.clear(); config.OLD_V9.update(_keep)
    # 2.4.1: sechs Prompts statt acht; nur Unverändertes ab Werk wird angefasst
    _v10 = [dict(p) for p in config.PROMPTS_V10] + [{"name": "Tumorboard", "hotkey": [], "text": "Notiz.", "pin": True}]
    config.FILE.write_text(json.dumps({"config_version": 10, "hotkey_hold": ["ctrl", "win"], "prompts": _v10}), encoding="utf-8")
    _c = config.load()
    check("2.4.0 -> 2.4.1: ab Werk unverändert werden es sechs, der eigene Prompt bleibt, Glätten behält F8",
          [p["name"] for p in _c["prompts"]] == ["Glätten", "E-Mail", "Arztbrief", "Protokoll", "Visite", "Pflegebericht", "Tumorboard"]
          and config.prompt_by_name(_c, "Glätten")["text"] == config.SMOOTH and config.prompt_by_name(_c, "Glätten")["hotkey"] == ["f8"]
          and config.prompt_by_name(_c, "Protokoll")["text"] == config.PROTOCOL and config.prompt_by_name(_c, "Protokoll")["record"]
          and _c["config_version"] == 11, [p["name"] for p in _c["prompts"]])
    _v10 = [dict(p) for p in config.PROMPTS_V10]
    for _p in _v10:
        if _p["name"] == "Stichpunkte": _p["hotkey"] = ["f9"]
        if _p["name"] == "Zusammenfassung": _p["text"] += " Mit Fokus auf Termine."
        if _p["name"] == "E-Mail": _p["text"] = "Meine E-Mail-Regeln."
    config.FILE.write_text(json.dumps({"config_version": 10, "hotkey_hold": ["ctrl", "win"], "prompts": _v10,
                                       "llm": {"auto_prompt": "Meeting-Protokoll"}}), encoding="utf-8")
    _c = config.load()
    check("2.4.0 -> 2.4.1: mit Taste, geändert oder für jedes Diktat eingestellt bleibt, wie es ist",
          {"Stichpunkte", "Zusammenfassung", "Meeting-Protokoll"} <= {p["name"] for p in _c["prompts"]}
          and "Protokoll" not in {p["name"] for p in _c["prompts"]}
          and config.prompt_by_name(_c, "E-Mail")["text"] == "Meine E-Mail-Regeln.", [p["name"] for p in _c["prompts"]])
    check("2.1: Prüfsummen der alten Texte für sechs Prompts, keiner davon gilt für den heutigen Text",
          len(config.OLD_V9) == 6 and all(len(h) == 64 for h in config.OLD_V9.values())
          and all(_hl.sha256(p["text"].encode()).hexdigest() != config.OLD_V9.get(p["name"]) for p in config.DEFAULTS["prompts"]))
    check("Klinik-Prompts: immer ein Eintrag, Verneinungen bleiben, Hinweis auf Fehlendes am Ende",
          all(config.ALWAYS in t and config.EXACT in t and config.MISSING in t for t in (config.SOAP, config.NURSING, config.LETTER))
          and "Durchführungsnachweis" not in config.NURSING and config.NOTES[0] in config.MISSING)
    check("Visite folgt dem SOAP-Schema und erfindet nichts", all(k in config.SOAP for k in ("S – Subjektiv", "O – Objektiv", "A – Beurteilung", "P – Plan", "erfinde nichts")))
    check("Pflegebericht: wertfrei, keine Vorschläge, Zusatzblätter", all(k in config.NURSING for k in ("ohne Wertung", "Schlage keine Pflegediagnosen", "Beobachtung:", "Maßnahme:", "Wirkung:", "Weitergabe:", "Sturzprotokoll", "[unklar: …]")))
    check("Beide Aufträge ergänzen keine Einheit, Dosis oder Häufigkeit", config.AS_SAID in config.SOAP and config.AS_SAID in config.NURSING and "keine Einheit" in config.AS_SAID)
    # ein Platzhalter, den das Modell erfindet, darf nicht im Ergebnis stehen bleiben
    _M, _rq, _rd, _seen = schutz.Mask, llm._request, schutz.ready, {}
    def _req(server, path, body=None, key=None):
        _seen["system"], _seen["user"] = body["messages"][0]["content"], body["messages"][1]["content"]
        return {"choices": [{"message": {"content": "[NAME_1] am [DATUM_1] informiert."}}]}
    schutz.Mask, llm._request, schutz.ready = (lambda: _M(model=False)), _req, (lambda: True)
    try:
        _out = llm.run({"base_url": "https://openrouter.ai/api/v1", "model": "m"}, "x", "Herr Meier kam.")
    finally:
        schutz.Mask, llm._request, schutz.ready = _M, _rq, _rd
    check("Erfundener Platzhalter wird zur sichtbaren Lücke, der echte zurückübersetzt", _out == "Meier am [?] informiert.", _out)
    check("Der Hinweis nennt nur Platzhalter, die es gibt", "[NAME_1]" in _seen["system"] and "DATUM" not in _seen["system"] and "Meier" not in _seen["user"], _seen)
    # 1.6.0: Übungssätze werden ohne Haken aufgehoben; Profil mit Stimmaufnahmen sichern und zurückholen
    config.FILE.write_text(json.dumps({"config_version": 6, "hotkey_hold": ["ctrl", "win"], "training_keep": False,
                                       "dictionary": {"Riba": "RIVA"}}), encoding="utf-8")
    _c7 = config.load()
    check("1.6.0: Übungssätze werden aufgehoben, Fachrichtung leer", _c7["training_keep"] is True and _c7["field"] == ""
          and _c7["config_version"] == 11 and _c7["training_scores"] == [])
    import numpy as _np
    training.keep(_np.zeros(16000, dtype=_np.float32), "Erster Übungssatz.")
    training.keep(_np.zeros(8000, dtype=_np.float32), "Ein Prüfsatz.", test=True)
    check("Stimmaufnahmen: Übungs- und Prüfsätze liegen getrennt", training.kept() == (1, 1.0) and training.kept(test=True) == (1, 0.5)
          and (config.DIR / "training" / "pruef" / "index.jsonl").exists())
    _prof = config.DIR / ("mein" + config.PROFILE)
    check("Profil: Einstellungen und Stimmaufnahmen in einer Datei", config.export(_prof) == 2 and _prof.stat().st_size > 500)
    check("Profil: gelöscht sind alle Aufnahmen weg", training.clear() == 2 and training.kept() == (0, 0.0) and training.kept(test=True) == (0, 0.0))
    _c7["dictionary"] = {}
    config.save(_c7)
    _back7 = config.restore(_prof)
    check("Profil: Wörterbuch und Stimmaufnahmen sind wieder da", _back7["dictionary"] == {"Riba": "RIVA"} and _back7.get("_voice") == 2
          and training.kept() == (1, 1.0) and training.kept(test=True) == (1, 0.5))
    check("Profil: zweimal zurückholen verdoppelt nichts", config.restore(_prof).get("_voice") == 0 and training.kept() == (1, 1.0))
    _json7 = config.DIR / "nur.json"
    check("Profil: nur Einstellungen als JSON geht weiter", config.export(_json7) == 0 and "_voice" not in config.restore(_json7))
    training.clear()
    # 1.5.0: Sprecher trennen einmal an, das zweite deutsche Sprachmodell gibt es nicht mehr
    config.FILE.write_text(json.dumps({"config_version": 5, "hotkey_hold": ["ctrl", "win"], "speakers": False,
                                       "model_choice": "genau"}), encoding="utf-8")
    _c6 = config.load()
    check("1.5.0: Sprecher trennen an, Canary wird Deutsch", _c6["speakers"] is True and _c6["model_choice"] == "de"
          and _c6["config_version"] == 11 and set(config.MODELS) == {"de", "multi"} and _c6["handover_frame"] == "zna", _c6.get("model_choice"))
    config.FILE.write_text(json.dumps({"config_version": 6, "hotkey_hold": ["ctrl", "win"], "speakers": False,
                                       "model_choice": "multi", "handover_frame": "its"}), encoding="utf-8")
    _c6 = config.load()
    check("2.1.1: Sprecher trennen gilt wieder überall als Vorgabe, auch wo es abgeschaltet war (einmal)",
          _c6["speakers"] is True and _c6["model_choice"] == "multi" and _c6["handover_frame"] == "its" and _c6["config_version"] == 11)
    _c6["speakers"] = False
    config.save(_c6)
    check("2.1.1: wer danach abschaltet, bleibt abgeschaltet", config.load()["speakers"] is False)
    config.FILE.write_text(json.dumps({"config_version": 3, "hotkey_hold": ["ctrl", "win"], "vocabulary": ["RIVA"],
                                       "llm": {"model": "mein-modell"},
                                       "prompts": [{"name": "Arztbrief", "hotkey": [], "text": "mein eigener"}]}), encoding="utf-8")
    _c = config.load()
    _c["prompts"] = _c["prompts"][:1]
    config.save(_c)
    _b = config.backup("vor-9.9.9")
    check("Sicherung: Kopie mit Inhalt im Datenordner", _b is not None and _b.parent == config.DIR / config.BACKUPS
          and json.loads(_b.read_text(encoding="utf-8"))["vocabulary"] == ["RIVA"])
    _out = config.DIR / "weg.json"
    config.export(_out)
    _c["vocabulary"] = []
    _c["llm"]["model"] = ""
    config.save(_c)
    _back = config.restore(_out)
    check("Zurückholen: Wortschatz und Server sind wieder da", _back["vocabulary"] == ["RIVA"] and _back["llm"]["model"] == "mein-modell"
          and json.loads(config.FILE.read_text(encoding="utf-8"))["vocabulary"] == ["RIVA"])
    check("Zurückholen: der Stand davor wurde gesichert",
          any(json.loads(f.read_text(encoding="utf-8"))["vocabulary"] == [] for f in (config.DIR / config.BACKUPS).glob("*.json")))
    for _bad in (pathlib.Path(__file__), _b.parent / "fehlt.json"):
        try:
            config.restore(_bad)
            check("Zurückholen: fremde Datei wird abgelehnt", False)
        except ValueError:
            check("Zurückholen: fremde Datei wird abgelehnt", json.loads(config.FILE.read_text(encoding="utf-8"))["vocabulary"] == ["RIVA"])
    (config.DIR / "kein.json").write_text('{"irgendwas": 1}', encoding="utf-8")
    try:
        config.restore(config.DIR / "kein.json")
        check("Zurückholen: JSON ohne Einstellungen wird abgelehnt", False)
    except ValueError:
        check("Zurückholen: JSON ohne Einstellungen wird abgelehnt", True)
    for _i in range(13):
        (config.DIR / config.BACKUPS / f"einstellungen-2000-01-{_i + 1:02d}-000000.json").write_text("{}", encoding="utf-8")
    config.backup("x")
    check("Sicherung: es bleiben zehn", len(list((config.DIR / config.BACKUPS).glob("*.json"))) == 10)
finally:
    config.DIR, config.FILE = _real

# ---- 1.7.0: Profile für mehrere Personen an einem Programmordner ----
import copy as _copy
import shutil as _shutil
import zipfile as _zipfile
_real = (config.DIR, config.FILE)
tmp = pathlib.Path(tempfile.mkdtemp())
try:

    def pc(n):                     # ein Rechner: eigener Datenordner, derselbe Programmordner
        config.DIR = tmp / f"pc{n}"; config.FILE = config.DIR / "config.json"
    config.PROFILE_ROOT = tmp / "programm" / "profile"
    M = config._merge; G = config._GONE
    check("Zusammenführen: nur die andere Seite hat geändert", M({"a":1},{"a":1},{"a":1,"b":2}) == {"a":1,"b":2})
    check("Zusammenführen: beide ergänzen ein Wörterbuch", M({"a":"A"},{"a":"A","x":"X"},{"a":"A","y":"Y"}) == {"a":"A","x":"X","y":"Y"})
    check("Zusammenführen: hier gelöscht, dort unverändert -> weg", M({"a":"A","b":"B"},{"a":"A"},{"a":"A","b":"B","c":"C"}) == {"a":"A","c":"C"})
    check("Zusammenführen: Konflikt -> dieser Rechner", M({"a":"A"},{"a":"hier"},{"a":"dort"}) == {"a":"hier"})
    check("Zusammenführen: Listen ergänzen und streichen", M(["a","b"],["a","b","c"],["b","d"]) == ["b","c","d"], M(["a","b"],["a","b","c"],["b","d"]))
    P=lambda n,t: {"name":n,"text":t}
    check("Zusammenführen: Aufträge nach Namen", [p["text"] for p in M([P("A","1"),P("B","1")],[P("A","2"),P("B","1")],[P("A","1"),P("B","1"),P("C","1")])] == ["2","1","1"])
    check("Namen: Sonderzeichen raus, reservierte nicht", config.clean_name(' Dr. A/B:C? ') == "Dr. ABC" and config.clean_name("con") == "" and config.clean_name("_x") == "")
    # ab Werk (seit 2.4.0): Profile werden angeboten, ohne dass jemand etwas einschaltet; gewählt ist das Profil dieses Rechners
    pc(1); cfg = config.load()
    check("Ab Werk werden Profile angeboten; der Ordner „profile“ entsteht erst mit dem ersten Profil",
          config.profiles_on() and config.ACTIVE == "" and not config.PROFILE_ROOT.exists() and config.profile_names() == [])
    check("Das Profil dieses Rechners hat von selbst einen Namen", config.local_name(cfg) != "" and cfg["profile_label"] == "")
    cfg["dictionary"] = {"Riba": "RIVA"}; cfg["microphone"] = "Mikro PC1"; config.save(cfg)
    config.profiles_enable(); check("Der Ordner lässt sich auch vorab anlegen", config.profiles_on() and config.profile_names() == [])
    # erstes Profil nimmt die Daten dieses Rechners mit
    name = config.profile_create("Cem", cfg); config.profile_use(cfg, name)
    check("Profil angelegt, gewählt, gemerkt", config.ACTIVE == "Cem" and cfg["profile_name"] == "Cem" and config.profile_names() == ["Cem"])
    check("Daten des Rechners sind mitgegangen", cfg["dictionary"] == {"Riba": "RIVA"})
    cfg["dictionary"]["Apikzaban"] = "Apixaban"; cfg["training_done"] = ["Satz 1"]; config.save(cfg)
    on_share = json.loads((config.PROFILE_ROOT / "Cem" / "profil.json").read_text(encoding="utf8"))
    local = json.loads(config.FILE.read_text(encoding="utf8"))
    check("Persönliches steht im Profil", on_share["dictionary"] == {"Riba": "RIVA", "Apikzaban": "Apixaban"} and "microphone" not in on_share)
    check("config.json behält die Daten von „Dieser Rechner“ und das Gerät", local["dictionary"] == {"Riba": "RIVA"} and local["microphone"] == "Mikro PC1" and local["profile_name"] == "Cem")
    check("Kein Schlüssel, kein Verlauf im Profilordner", sorted(p.name for p in (config.PROFILE_ROOT / "Cem").iterdir()) == ["profil.json"])
    # Stimmaufnahmen liegen im Profil
    training.keep(np.zeros(16000, dtype=np.float32), "Ein Satz."); training.keep(np.zeros(16000, dtype=np.float32), "Prüfsatz.", test=True)
    check("Stimmaufnahmen im Profil", training.store() == config.PROFILE_ROOT / "Cem" / "training" and training.kept()[0] == 1 and training.kept(test=True)[0] == 1)
    # zweiter Rechner, dasselbe Profil
    pc(2); cfg2 = config.load()
    check("Zweiter Rechner startet ohne Profil", config.ACTIVE == "" and cfg2["dictionary"] == {})
    cfg2["microphone"] = "Mikro PC2"; config.profile_use(cfg2, "Cem")
    check("Zweiter Rechner sieht Wörterbuch, Fortschritt, Aufnahmen", cfg2["dictionary"].get("Apikzaban") == "Apixaban" and cfg2["training_done"] == ["Satz 1"] and training.kept()[0] == 1 and cfg2["microphone"] == "Mikro PC2")
    cfg2["dictionary"]["Trimbo"] = "Trimbow"; config.save(cfg2)
    # erster Rechner arbeitet gleichzeitig weiter (hat den Stand von vorhin im Speicher)
    pc(1); config.ACTIVE = "Cem"; config.OFFLINE = False; config._base = _copy.deepcopy(on_share)
    del cfg["dictionary"]["Riba"]; cfg["dictionary"]["Lipaze"] = "Lipase"; config.save(cfg)
    check("Gleichzeitig an zwei Rechnern: beides bleibt, Gelöschtes bleibt gelöscht", cfg["dictionary"] == {"Apikzaban": "Apixaban", "Lipaze": "Lipase", "Trimbo": "Trimbow"}, cfg["dictionary"])
    # Programmordner nicht erreichbar
    share = tmp / "programm"; away = tmp / "programm-weg"; share.rename(away)
    cfg = config.load()
    check("Ordner weg: Start mit der Kopie von diesem Rechner", config.ACTIVE == "Cem" and config.OFFLINE and cfg["dictionary"].get("Trimbo") == "Trimbow")
    cfg["dictionary"]["Metoprolohl"] = "Metoprolol"; config.save(cfg)
    training.keep(np.full(16000, 0.1, dtype=np.float32), "Ohne Netz gelesen.")
    check("Ordner weg: Aufnahme landet vorerst auf dem Rechner", config.COPIES in str(training.store()) and training.kept()[0] == 1)
    # inzwischen ändert der zweite Rechner etwas (Ordner wieder da)
    away.rename(share); pc(2); cfg2 = config.load(); cfg2["dictionary"]["Kwick"] = "Quick"; config.save(cfg2)
    pc(1); cfg = config.load()
    check("Ordner wieder da: zusammengeführt", not config.OFFLINE and cfg["dictionary"].get("Metoprolohl") == "Metoprolol" and cfg["dictionary"].get("Kwick") == "Quick", cfg["dictionary"])
    check("Aufnahme von unterwegs liegt jetzt im Profil", training.kept()[0] == 2 and not (config.DIR / config.COPIES / "Cem" / "training").exists(), training.kept())
    # zurück zu „Dieser Rechner“
    config.profile_use(cfg, "")
    check("Zurück zu „Dieser Rechner“: dessen Daten unverändert", config.ACTIVE == "" and cfg["dictionary"] == {"Riba": "RIVA"} and cfg["profile_name"] == "" and training.kept()[0] == 0, cfg["dictionary"])
    # neues leeres Profil
    config.profile_create("Station 3"); config.profile_use(cfg, "Station 3")
    check("Neues leeres Profil beginnt mit der Werkseinstellung", cfg["dictionary"] == {} and config.profile_names() == ["Cem", "Station 3"] and cfg["microphone"] == "Mikro PC1")
    try: config.profile_create("cem"); dup = False
    except ValueError: dup = True
    check("Denselben Namen gibt es nicht zweimal (Groß und klein egal)", dup)
    # Profil sichern und zurückholen bei gewähltem Profil
    config.profile_use(cfg, "Cem"); f = tmp / "cem.lsprofil"; n = config.export(f)
    z = _zipfile.ZipFile(f); s = json.loads(z.read("einstellungen.json"))
    check("Profil sichern nimmt die Daten des gewählten Profils", n == 3 and s["dictionary"].get("Kwick") == "Quick" and s["microphone"] == "Mikro PC1", (n, list(s["dictionary"])))
    config.profile_use(cfg, "Station 3"); got = config.restore(f); voice = got.pop("_voice", None)
    check("Zurückholen ins gewählte Profil", config.ACTIVE == "Station 3" and got["dictionary"].get("Kwick") == "Quick" and voice == 3 and training.kept()[0] == 2, (config.ACTIVE, voice, training.kept()))
    check("„Dieser Rechner“ bleibt beim Zurückholen unberührt", json.loads(config.FILE.read_text(encoding="utf8"))["dictionary"] == {"Riba": "RIVA"})
    # gelöschtes Profil
    _shutil.rmtree(config.PROFILE_ROOT / "Station 3"); cfg = config.load()
    check("Profil gelöscht: zurück zu „Dieser Rechner“", config.ACTIVE == "" and cfg["profile_name"] == "" and cfg["dictionary"] == {"Riba": "RIVA"})

    # ---- 2.4.0: Profil dieses Rechners mit Namen, umbenennen, löschen mit Sicherung, exportieren und importieren ----
    import wave as _wave
    pc(3); c = config.load()
    config.profile_rename(c, "", "Dr. Sommer")
    check("Eigener Anzeigename für das Profil dieses Rechners", config.local_name(c) == "Dr. Sommer"
          and json.loads(config.FILE.read_text("utf8"))["profile_label"] == "Dr. Sommer" and config.ACTIVE == "")
    c["dictionary"] = {"Riba": "RIVA"}; c["vocabulary"] = ["Apixaban"]; c["snippets"] = {"nb": "Normalbefund"}; c["microphone"] = "Mikro PC3"; config.save(c)
    check("Zahlen eines Profils für die Übersicht", config.profile_info("", c) == {"dictionary": 1, "vocabulary": 1, "snippets": 1, "prompts": len(c["prompts"]), "voice": 0}, config.profile_info("", c))
    _vd = config.voice_dir(""); _vd.mkdir(parents=True)
    with _wave.open(str(_vd / "a.wav"), "wb") as _w:
        _w.setnchannels(1); _w.setsampwidth(2); _w.setframerate(16000); _w.writeframes(b"\0\0" * 100)
    (_vd / "index.jsonl").write_text(json.dumps({"audio": "a.wav", "text": "x"}) + "\n", "utf8")
    f = tmp / "sommer.lsprofil"; n = config.profile_export(f, None, c)
    with _zipfile.ZipFile(f) as _z:
        _names = _z.namelist(); _inner = json.loads(_z.read("profil.json"))
    check("Export eines Profils: nur Persönliches und die Stimmaufnahmen, nichts vom Gerät",
          n == 1 and "microphone" not in _inner and "llm" not in _inner and "phone" not in _inner and _inner["kind"] == "profil"
          and _inner["name"] == "Dr. Sommer" and _inner["dictionary"] == {"Riba": "RIVA"} and "training/a.wav" in _names, (n, _names))
    try: config.restore(f); _old = False
    except ValueError as e: _old = "lässt sich nicht lesen" in str(e)
    check("Die vollständige Rückholung (und jede ältere Fassung) lehnt eine Profildatei ab, statt das Gerät zurückzusetzen", _old)
    _pk = config.profile_peek(f)
    check("Profildatei ansehen ändert nichts", _pk["name"] == "Dr. Sommer" and _pk["voice"] == 1 and _pk["full"] is False and _pk["data"]["vocabulary"] == ["Apixaban"])
    name = config.profile_import_new(f, "Station 5")
    check("Import als neues Profil, mit Stimmaufnahmen", name == "Station 5" and "Station 5" in config.profile_names()
          and (config.PROFILE_ROOT / "Station 5" / "training" / "a.wav").is_file() and config.profile_info("Station 5")["voice"] == 1
          and config.profile_data("Station 5")["dictionary"] == {"Riba": "RIVA"} and config.ACTIVE == "")
    try: config.profile_import_new(f, "station 5"); dup = False
    except ValueError: dup = True
    check("Import: Ein vergebener Name wird abgelehnt", dup)
    _o = json.loads(json.dumps({k: c[k] for k in config.PERSONAL if k in c}))
    _o.update(dictionary={"riba": "FALSCH", "Kwick": "Quick"}, vocabulary=["apixaban", "Edoxaban"], learned=["Tresiba"], corrections=[["Kabel", "Cave"]],
              snippets={"NB": "anders", "abd": "Abdomen weich"}, hotkey_hold=["f7"],
              prompts=c["prompts"] + [{"name": "Konsil", "hotkey": ["f9"], "text": "Schreibe ein Konsil.", "pin": True}])
    g = tmp / "kollegin.json"; g.write_text(json.dumps({**_o, "kind": "profil", "name": "Kollegin", "config_version": 10}), "utf8")
    _hold = list(c["hotkey_hold"]); add = config.profile_merge(c, g)
    check("Einfügen: Nur Neues kommt dazu, nichts wird überschrieben, Tasten bleiben",
          add == {"dictionary": 1, "snippets": 1, "commands": 0, "vocabulary": 2, "corrections": 1, "prompts": 1}
          and c["dictionary"] == {"Riba": "RIVA", "Kwick": "Quick"} and c["vocabulary"] == ["Apixaban", "Edoxaban"] and c["learned"] == ["Tresiba"]
          and c["snippets"]["nb"] == "Normalbefund" and c["hotkey_hold"] == _hold
          and c["prompts"][-1] == {"name": "Konsil", "hotkey": [], "text": "Schreibe ein Konsil.", "pin": False}, add)
    check("Einfügen legt vorher eine Sicherung ab", len(list((config.DIR / "sicherung").glob("einstellungen-*vor-import.json"))) == 1)
    check("Zweimal einfügen bringt nichts Neues", sum(config.profile_merge(c, g).values()) == 0)
    c2 = config.load(); cnt = config.profile_replace(c2, f)
    check("Ersetzen: der Stand der Datei gilt, das Gerät bleibt", c2["dictionary"] == {"Riba": "RIVA"} and c2["vocabulary"] == ["Apixaban"] and cnt == 0 and c2["microphone"] == "Mikro PC3")
    config.profile_use(c2, "Station 5"); c2["dictionary"]["Neu"] = "neu"; config.save(c2)
    new = config.profile_rename(c2, "Station 5", "Station 5 Nacht")
    check("Umbenennen des gewählten Profils: Ordner, Wahl und Kopie ziehen mit",
          new == "Station 5 Nacht" and config.ACTIVE == new and c2["profile_name"] == new and new in config.profile_names()
          and "Station 5" not in config.profile_names() and config.profile_data(new)["dictionary"].get("Neu") == "neu"
          and (config.DIR / "profil-kopie" / f"{new}.json").is_file() and not (config.DIR / "profil-kopie" / "Station 5.json").exists())
    try: config.profile_rename(c2, new, "Cem"); clash = False
    except ValueError: clash = True
    check("Umbenennen auf einen vergebenen Namen wird abgelehnt", clash and config.ACTIVE == new)
    c3 = config.load()
    check("Nach einem Neustart gilt das umbenannte Profil", config.ACTIVE == new and c3["dictionary"].get("Neu") == "neu")
    try: config.profile_delete(c3, ""); nodel = False
    except ValueError: nodel = True
    check("Das Profil dieses Rechners lässt sich nicht löschen", nodel)
    kept = config.profile_delete(c3, new)
    check("Löschen: vorher eine Sicherung, dann zurück auf das Profil dieses Rechners",
          kept.is_file() and new not in config.profile_names() and config.ACTIVE == "" and c3["profile_name"] == ""
          and c3["dictionary"] == {"Riba": "RIVA"} and not (config.DIR / "profil-kopie" / f"{new}.json").exists())
    back = config.profile_import_new(kept, "Wieder da")
    check("Aus der Sicherung lässt sich das gelöschte Profil wieder importieren", config.profile_data(back)["dictionary"].get("Neu") == "neu" and config.profile_info(back)["voice"] == 1)
    full = tmp / "alt.lsprofil"; nn = config.export(full); _pk = config.profile_peek(full)
    check("Vollständige Sicherung: als Profil lesbar und als vollständig erkannt", _pk["full"] is True and _pk["data"]["dictionary"] == {"Riba": "RIVA"} and _pk["voice"] == nn == 1)
    bad = tmp / "leer.json"; bad.write_text("{}", "utf8")
    try: config.profile_peek(bad); b = False
    except ValueError as e: b = "keine Profildatei" in str(e)
    check("Eine fremde Datei wird abgelehnt", b)
finally:
    config.DIR, config.FILE = _real
    config.PROFILE_ROOT, config.ACTIVE, config.OFFLINE, config._base = None, "", False, {}
# ---- 1.8.0: Modelle, die ein anderer Programmordner dieses Windows-Kontos schon hat, werden mitbenutzt ----
from diktat import modelle as _mo
_real = (config.DIR, config.FILE)
_beside0 = _mo._beside
tmp = pathlib.Path(tempfile.mkdtemp())
try:
    config.DIR = tmp / "daten"; config.FILE = config.DIR / "config.json"
    _mo._alive.clear(); _mo._noted.clear()
    _a, _b = tmp / "A" / "modelle", tmp / "B" / "modelle"
    _m = _a / _mo._name("x/y", "0123456789abcdef"); _m.mkdir(parents=True); (_m / _mo._mark(["*.onnx"])).write_text("x")
    _mo._beside = lambda: _a
    check("Modell neben dem Programm wird gefunden", _mo.find("x/y", "0123456789abcdef", ["*.onnx"]) == str(_m))
    check("Der Ordner ist für andere Programmordner gemerkt", (config.DIR / _mo.KNOWN).read_text(encoding="utf-8").split() == [str(_a)])
    _mo._beside = lambda: _b; _mo._noted.clear()
    check("Ein zweiter Programmordner findet das Modell dort, statt es neu zu laden", _mo.find("x/y", "0123456789abcdef", ["*.onnx"]) == str(_m))
    _r = _a / "sprachmodell-1"; _r.mkdir(); (_r / _mo.MARK).write_text("x")
    check("Das gilt auch für das Sprachmodell", _mo.find_release({"name": "sprachmodell-1"}) == str(_r))
    (config.DIR / _mo.KNOWN).write_text(str(tmp / "weg") + "\n" + str(_a) + "\n", encoding="utf-8"); _mo._alive.clear()
    check("Ein verschwundener Ordner stört die Suche nicht", _mo.known() == [_a] and _mo.find("x/y", "0123456789abcdef", ["*.onnx"]) == str(_m))
    _d = _mo.folder() / "eigenes-1"; _d.mkdir(parents=True); (_d / _mo.MARK).write_text("x"); _mo._noted.clear()
    check("Der Datenordner selbst wird nicht eingetragen",
          _mo.find_release({"name": "eigenes-1"}) == str(_d) and str(_mo.folder()) not in (config.DIR / _mo.KNOWN).read_text(encoding="utf-8"))
    check("Fehlt das Modell überall, bleibt die Suche ohne Fund", _mo.find_release({"name": "gibt-es-nicht"}) is None)
finally:
    config.DIR, config.FILE = _real
    _mo._beside = _beside0; _mo._alive.clear(); _mo._noted.clear()
# 2.2.0: Die Seite Übergabe gibt es nicht mehr; ihre Fälle ziehen einmal in die Ablage der Aufnahme um
from diktat import visite as _vi
_dir = pathlib.Path(tempfile.mkdtemp())
_old = _vi.Store(_dir / "visite.sqlite")
_a = _old.save(None, "Zimmer 4", "Sturz unter Apixaban, erfunden.", {"visit": True, "frame": "zna", "documentation": {"anamnese": "Sturz."}})
_b = _old.save(None, "Bett 3", "Übergabe, erfunden.", {"visit": True, "frame": "its", "items": [{"label": "Eintrag 1", "content": "Tag 4"}]})
_old.db.close()
_new = _vi.Store(_dir / "aufnahme.sqlite")
_new.save(None, "Besprechung Montag", "Zeitplan.")
check("Übergabe zieht um: beide Fälle liegen danach bei den Aufnahmen, mit Ergebnis, Bereich und Ablage",
      _vi.adopt(_new, _dir / "visite.sqlite") == 2
      and sorted((r[0], (r[2] or {}).get("frame")) for r in (_new.get(i) for i in (1, 2, 3))) == [("Besprechung Montag", None), ("Bett 3", "its"), ("Zimmer 4", "zna")]
      and (_new.get(3)[2] or {}).get("items") == [{"label": "Eintrag 1", "content": "Tag 4"}])
check("Ein zweiter Start übernimmt nichts doppelt; die alte Datei bleibt liegen",
      _vi.adopt(_new, _dir / "visite.sqlite") == 0 and (_dir / "visite.sqlite").exists()
      and _new.db.execute("SELECT COUNT(*) FROM faelle").fetchone()[0] == 3)
check("Ohne alte Datei passiert nichts", _vi.adopt(_new, _dir / "gibtsnicht.sqlite") == 0)
check("Ab Werk: Der Hinweis vor der ersten Übergabe ist noch nicht bestätigt, Sprecher trennen ist an",
      config.DEFAULTS.get("handover_ack") is False and config.DEFAULTS.get("speakers") is True)

print("FEHLER:" if failed else "ALLES OK", failed or "")
sys.exit(1 if failed else 0)
