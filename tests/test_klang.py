"""Eingesprochene Wörter: Klangvorlagen, Sperre für echte Wörter, Ablage, Eintragen. Läuft ohne Windows und ohne Modell."""
import copy
import pathlib
import sys
import tempfile
import types

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
try:
    import sounddevice  # noqa: F401
except Exception:
    sys.modules["sounddevice"] = types.ModuleType("sounddevice")
from diktat import beam, config, engine, klang, nachlernen, training, wortschatz

ok = True


def check(name, good, extra=""):
    global ok
    ok = ok and bool(good)
    print(("  ok    " if good else "  FEHLER ") + name + ("" if good else f"  {extra}"), flush=True)


config.DIR = pathlib.Path(tempfile.mkdtemp())
config.FILE = config.DIR / "config.json"
rnd = np.random.default_rng(0)
klang._mean = np.zeros(64, np.float32)
LETTERS = " abcdefghijklmnopqrstuvwxyzäöüßABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜ0123456789-.,"
vocab = {i: c for i, c in enumerate(LETTERS)}
for piece in (" Das", " Wort", " lautet", " Der", " Patient", " hat", " Dys", "pnoe", " Hyper", " Hypo", "tonie", " mg", " 20"):
    vocab[len(vocab)] = piece
SOUND = {}


def frames(*parts):
    """Künstliche Hörschicht: gleiches Wort, ähnliche Rahmen. Gibt (Rahmen, Beginn je Wort) zurück."""
    out, at = [], []
    for name, n in parts:
        base = SOUND.setdefault(name, rnd.normal(size=(12, 64)))
        pick = np.linspace(0, 11, n).round().astype(int)
        at.append(sum(map(len, out)))
        out.append(base[pick] + 0.35 * rnd.normal(size=(n, 64)))
    return np.concatenate(out).astype(np.float32), at


def tokens(words, starts):
    ids, times = [], []
    for w, t in zip(words, starts):
        for piece in klang.spell(vocab, w):
            ids.append(piece)
            times.append(t)
    return ids, times


def text(ids):
    return "".join(vocab[i] for i in ids).strip()


# ----- Wortstücke
check("Text zerlegt sich in Wortstücke und zurück", text(klang.spell(vocab, "Dyspnoe,")) == "Dyspnoe,")
check("Unbekanntes Zeichen: keine Zerlegung", klang.spell(vocab, "Łódź") is None)
check("Wörter mit ihrem Beginn", [w[:2] for w in klang.words(vocab, *tokens(["Das", "Dyspnoe"], [0, 7]))] == [["Das", 0], ["Dyspnoe", 7]])

# ----- Vorlage schneiden und wiederfinden
f, at = frames(("das", 3), ("wort", 3), ("lautet", 5), ("dyspnoe", 10))
tpl = klang.cut(vocab, *tokens(["Das", "Wort", "lautet", "Dysphne."], at), f, len(f))
check("Vorlage beginnt nach „lautet“", tpl is not None and len(tpl) == 10)
check("Ohne den Satz keine Vorlage", klang.cut(vocab, *tokens(["Dysphne"], [0]), f, len(f)) is None)
g, at = frames(("der", 3), ("patient", 7), ("hat", 3), ("dyspnoe", 13), ("stille", 6))
score, a, b = klang.match(tpl, klang.unit(g))
check("Langsamer gesprochen, trotzdem gefunden", score > 0.7 and abs(a - 13) <= 1 and abs(b - 25) <= 1, str((score, a, b)))
S = klang.Sounds([("Dyspnoe", tpl, {"disney"})])


def said(word, sounds=S):
    parts = word.split()
    ids, times = sounds.apply(vocab, *tokens(["Der", "Patient", "hat", *parts], at[:4] + [at[3] + 6] * (len(parts) - 1)), g)
    return text(ids) if len(ids) == len(times) else "LÄNGE"


check("Unleserliches wird ersetzt, das Satzzeichen bleibt", said("Dysphne.") == "Der Patient hat Dyspnoe.", said("Dysphne."))
check("Auch auf zwei Wörter verteilt", said("Dysp nöhe") == "Der Patient hat Dyspnoe", said("Dysp nöhe"))
check("Beim Einsprechen verhörtes Alltagswort wird ersetzt", said("Disney") == "Der Patient hat Dyspnoe", said("Disney"))
check("Steht das Wort schon da, bleibt alles", said("Dyspnoe") == "Der Patient hat Dyspnoe")
h, _ = frames(("der", 3), ("patient", 7), ("hat", 3), ("husten", 12), ("stille", 6))
ids, _ = S.apply(vocab, *tokens(["Der", "Patient", "hat", "Dysphne"], at), h)
check("Anderer Klang: bleibt stehen", text(ids) == "Der Patient hat Dysphne", text(ids))

# ----- Was Sinn ergibt, bleibt (am Klang sind Hypertonie und Hypotonie kaum zu trennen)
twin = klang.Sounds([("Hypertonie", tpl, {"hypotonie"})])
for word in ("Hypotonie", "Hypokaliämie", "Husten", "Bandscheibenvorwölbung", "20 mg", "120", "mg"):
    check(f"Bleibt stehen, auch wenn der Klang passt: {word}", said(word, twin) == f"Der Patient hat {word}", said(word, twin))
check("Fachbegriff, den die Nachbearbeitung selbst findet, geht vor", klang.makes_sense("Tachükardie", "Bradykardie"))

# ----- Aufheben, laden, löschen
audio = (0.1 * rnd.normal(size=16000)).astype(np.float32)
result = {"heard": "Dysphne", "raw": "Dysphne", "right": False, "template": tpl, "audio": audio, "now": "Dyspnoe"}
cfg = copy.deepcopy(config.DEFAULTS)
from diktat import hub  # noqa: E402
note, good = hub.teach(cfg, "Dyspnoe", result)
check("Eingesprochen: im Wortschatz, mit Vorlage und Hinweis", good and cfg["vocabulary"] == ["Dyspnoe"] and klang.count() == 1
      and note == "Bisher: „Dysphne“. Ab jetzt: „Dyspnoe“.", note)
check("Der Verhörer steht im Wörterbuch", cfg["dictionary"].get("Dysphne") == "Dyspnoe", str(cfg["dictionary"]))
loaded, missing = klang.load(cfg)
check("Vorlage kommt zurück", len(loaded) == 1 and missing == 0 and np.abs(loaded.entries[0][1] - tpl).max() < 1e-2
      and loaded.entries[0][2] == {"dysphne"}, str(loaded.entries and loaded.entries[0][2]))
hub.teach(cfg, "Dyspnoe", result)
check("Noch einmal eingesprochen: eine Aufnahme, ein Eintrag", klang.count() == 1 and cfg["vocabulary"] == ["Dyspnoe"]
      and len(list(klang.store().glob("*.wav"))) == 1)
for path in klang.store().glob("*.npy"):
    path.unlink()
check("Vorlage fehlt (anderer Rechner): wird gemeldet", klang.load(cfg)[1] == 1)
loaded, missing = klang.load(cfg, build=lambda audio, word: tpl if word == "Dyspnoe" and len(audio) == 16000 else None)
check("… und aus der Aufnahme neu gerechnet", len(loaded) == 1 and missing == 0 and len(list(klang.store().glob("*.npy"))) == 1)
check("Ohne Eintrag im Wortschatz zählt die Vorlage nicht", len(klang.load(dict(cfg, vocabulary=[]))[0]) == 0)
before = klang.stamp()
klang.forget(["dyspnoe"])
check("Gelöscht: Aufnahme und Vorlage sind weg", klang.count() == 0 and not list(klang.store().glob("*.[wn][ap][vy]")) and klang.stamp() != before)
n, _ = training.kept()
check("Eingesprochene Wörter zählen nicht als Übungssätze", n == 0)

# ----- Rückmeldungen
fresh = copy.deepcopy(config.DEFAULTS)
check("Fehler wird gemeldet, nichts eingetragen", not hub.teach(fresh, "Dyspnoe", "Mikrofon weg")[1] and fresh["vocabulary"] == [])
silent = dict(result, heard="", raw="", template=None)
check("Nichts gesagt: nichts eingetragen", not hub.teach(fresh, "Dyspnoe", silent)[1] and fresh["vocabulary"] == [])
note, good = hub.teach(fresh, "Dyspnoe", dict(result, heard="Dyspnoe", right=True))
check("Schon richtig: bevorzugt, ohne Aufnahme", good and fresh["vocabulary"] == ["Dyspnoe"] and klang.count() == 0, note)
note, good = hub.teach(fresh, "Cave", dict(result, heard="Kabel", raw="Kabel", template=None))
check("Echtes Wort gehört: bevorzugt, aber keine feste Ersetzung", "Cave" in fresh["vocabulary"] and not fresh["dictionary"], str(fresh["dictionary"]))

# ----- Verhörte Fachbegriffe bekommen beim Erkennen den Bonus
c2 = copy.deepcopy(config.DEFAULTS)
own, learned = wortschatz.prefer(c2, ["Voriconazol", "Zupabase", "Wolke", "Kreatinin", "mg"])
check("Fachbegriff gelernt, neuer Begriff in den Wortschatz, Alltag und Kernliste nirgends", learned == ["Voriconazol"] and own == ["Zupabase"], str((own, learned)))
check("Beides steht beim Dekodieren zur Verfügung", {"Voriconazol", "Zupabase"} <= set(wortschatz.terms(c2)))
c3 = copy.deepcopy(config.DEFAULTS)
rec = nachlernen.apply(c3, [("Vorikonasohl", "Voriconazol")], [])
check("Aus einer Verbesserung: der Fachbegriff wird bevorzugt", c3["learned"] == ["Voriconazol"], str(rec))
nachlernen.undo(c3, rec)
check("… und Rückgängig nimmt ihn wieder heraus", c3["learned"] == [] and c3["dictionary"] == {}, str(c3["learned"]))


# ----- Einhängen ins Dekodieren
class Asr:
    _vocab = vocab
    _decoder_joint = object()

    def _decode_tokens(self, ids, a, b):
        return types.SimpleNamespace(text=text(ids))

    def _decoding(self, enc, lens, /, **kw):
        for _ in enc:
            yield (*tokens(["Der", "Patient", "hat", "Dysphne"], at), None)


asr, plain = Asr(), beam.decode
beam.decode = lambda a, e, b, bias, nbest=1: [(*tokens(["Der", "Patient", "hat", "Dysphne"], at), 0.0)]
heard, beam.decode = beam.decode, lambda a, e, b, bias, nbest=1: [(*tokens(["Der", "Patient", "hat", "Dyspnoe"], at), 0.0)]
beam.install(asr, ["Dyspnoe"], 8)
got = next(iter(asr._decoding(np.zeros((1, 40, 1024), np.float32), [40], need_logprobs="yes")))
check("Der Wortschatz gilt auch, wenn Zeitpunkte verlangt werden (Sprecher trennen, Abschnitte)",
      text(got[0]) == "Der Patient hat Dyspnoe" and got[2] is None, text(got[0]))
beam.decode = heard
beam.install(asr, ["Dyspnoe"], 8, sounds=S)
ids, times, _ = next(iter(asr._decoding(g[None], np.array([len(g)]))))
check("Die Erkennung schreibt das eingesprochene Wort", text(ids) == "Der Patient hat Dyspnoe" and len(ids) == len(times), text(ids))
beam.install(asr, ["Dyspnoe"], 8, sounds=types.SimpleNamespace(apply=lambda *a: 1 / 0, __len__=lambda: 1))
ids, _, _ = next(iter(asr._decoding(g[None], np.array([len(g)]))))
check("Scheitert der Klangvergleich, bleibt der erkannte Text", text(ids) == "Der Patient hat Dysphne", text(ids))
beam.decode = plain
print("ALLES OK" if ok else "FEHLER")
sys.exit(0 if ok else 1)
