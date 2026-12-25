"""Die Aufnahme hört auch, was der PC abspielt (diktat/pcton.py, longform.py). Läuft ohne Windows und ohne
Tongerät: Der Lesefaden von Windows wird durch eine Quelle mit bekanntem Ton ersetzt."""
import os
import pathlib
import sys
import tempfile
import time
import types
import wave

os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sd = types.ModuleType("sounddevice")
sys.modules["sounddevice"] = sd
import numpy as np

from diktat import config, engine, pcton
from diktat.longform import LongJob

config.DIR = pathlib.Path(tempfile.mkdtemp(prefix="diktat_bespr_"))
failed = []


def check(name, ok, extra=""):
    print(("OK   " if ok else "FAIL ") + name, extra if not ok else "")
    if not ok:
        failed.append(name)


rng = np.random.default_rng(7)


def in_blocks(x, low=1, high=900):
    i = 0
    while i < len(x):
        n = int(rng.integers(low, high))
        yield x[i:i + n]
        i += n


# ---------- Abtastrate
check("Dieselbe Abtastrate wie die Erkennung", pcton.RATE == engine.RATE)
for rate in (48000, 44100, 96000, 32000, 16000, 22050):
    t = np.arange(rate * 2) / rate
    tone = (0.5 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
    whole = pcton.Resample(rate).feed(tone)
    r = pcton.Resample(rate)
    pieces = np.concatenate([r.feed(b) for b in in_blocks(tone)])
    want = len(tone) * 16000 / rate
    check(f"{rate} Hz: Länge stimmt", abs(len(whole) - want) <= 2 and abs(len(pieces) - want) <= 2, (len(whole), len(pieces), want))
    n = min(len(whole), len(pieces))
    check(f"{rate} Hz: in Blöcken derselbe Ton wie am Stück", n > 0 and len(whole) == len(pieces)
          and float(np.max(np.abs(whole[:n] - pieces[:n]))) < 1e-4)
    ref = 0.5 * np.sin(2 * np.pi * 440 * (np.arange(n) / 16000))
    lag = max(range(-8, 9), key=lambda k: float(np.dot(np.roll(ref, k)[16:n - 16], whole[16:n - 16])))
    err = float(np.sqrt(np.mean((np.roll(ref, lag)[16:n - 16] - whole[16:n - 16]) ** 2)))
    check(f"{rate} Hz: der Ton bleibt ein 440-Hz-Ton", err < 0.03, round(err, 4))
    check(f"{rate} Hz: kein Knacken an den Blockgrenzen", float(np.max(np.abs(np.diff(pieces)))) < 0.12)
short = pcton.Resample(48000)
check("Zu wenig für einen Wert: nichts geht verloren", len(short.feed(np.ones(2, np.float32))) == 0
      and len(short.feed(np.ones(1, np.float32))) == 1)
hour = pcton.Resample(44100)                         # eine Stunde am Stück: die Länge läuft nicht weg
count = sum(len(hour.feed(np.zeros(44100, np.float32))) for _ in range(3600))
check("Eine Stunde mit 44,1 kHz ergibt eine Stunde mit 16 kHz", abs(count - 3600 * 16000) <= 2, count)
slow = pcton.Resample(8000)                          # seltene Geräte unter 16 kHz: Werte werden wiederholt
check("8 kHz wird auf 16 kHz gebracht", len(slow.feed(np.ones(800, np.float32))) in (1599, 1600))

# ---------- Vorrat
m = pcton.Mix()
check("Leerer Vorrat liefert Stille", not m.take(160).any() and len(m.take(160)) == 160)
ramp = np.arange(1, 16001, dtype=np.float32) / 16000
m.feed(ramp[:pcton.LEAD - 10])
check("Unter dem Vorlauf wird noch nichts entnommen", not m.take(160).any())
m.feed(ramp[pcton.LEAD - 10:4960])
got = [m.take(160) for _ in range(31)]
check("Danach kommt der Ton lückenlos und in der richtigen Reihenfolge", np.array_equal(np.concatenate(got), ramp[:4960]))
last = m.take(160)
check("Läuft der Vorrat leer, folgt Stille", not last.any() and not m.flowing)
m.feed(ramp[:400])                                   # kurzer Rest, auf den nichts mehr folgt
out = np.concatenate([m.take(160) for _ in range(40)])
check("Ein kurzer Rest wird nach kurzem Warten trotzdem ausgegeben", np.array_equal(out[out != 0], ramp[:400]))
big = pcton.Mix()
for _ in range(40):
    big.feed(np.ones(1600, np.float32))
check("Entnimmt niemand, wächst der Vorrat nicht endlos", len(big.buf) <= pcton.MOST + pcton.LEAD)
j = pcton.Mix()                                      # beide Seiten liefern in Schüben: kein Loch im laufenden Ton
voice = (0.5 + 0.3 * np.sin(2 * np.pi * 300 * np.arange(32000) / 16000)).astype(np.float32)     # nie genau null
taken, fed = [], 0
for step in range(240):
    if step % 3 != 1:                                # Lesefaden: in zwei von drei Schritten 30 ms, im Mittel Echtzeit
        j.feed(voice[fed:fed + 480])
        fed += 480
    taken.append(j.take(320))                        # Mikrofon: alle 20 ms
flat = np.concatenate(taken)
some = np.flatnonzero(flat)
body = flat[some[0]:some[-1] + 1]
check("Schübe auf beiden Seiten: der Ton kommt ohne Loch an", np.array_equal(body, voice), (len(body), fed))
check("Der Vorlauf kostet höchstens eine Viertelsekunde", some[0] <= 4000, some[0])

# Die Uhr des Wiedergabegeräts läuft 0,5 % schneller als die des Mikrofons: Es staut sich nichts, es fehlt nichts
d = pcton.Mix()
slow = (0.5 + 0.3 * np.sin(2 * np.pi * 50 * np.arange(16080 * 600) / 16000)).astype(np.float32)   # zehn Minuten
out, fed, worst = [], 0, 0
for step in range(100 * 600):                        # alle 10 ms: 160,8 Werte kommen, 160 gehen
    n = 161 if step % 5 else 160
    d.feed(slow[fed:fed + n])
    fed += n
    out.append(d.take(160))
    worst = max(worst, len(d.buf))
flat = np.concatenate(out)
some = np.flatnonzero(flat)
body = flat[some[0]:]
check("Schnellere Uhr des PCs: Der Vorrat bleibt klein", worst <= pcton.HIGH + 400, worst)
check("Schnellere Uhr des PCs: kein Sprung im Ton, nichts wird verworfen",
      float(np.max(np.abs(np.diff(body)))) < 0.012 and float(body.min()) > 0.19, (float(np.max(np.abs(np.diff(body)))), float(body.min())))
old = pcton.Mix()
old.feed(np.ones(8000, np.float32))
old.trim()
check("Was vor dem Beginn der Aufnahme anfiel, zählt nicht mit", len(old.buf) == pcton.LEAD)

# Mehrere Kanäle: vorn links und rechts, dazu die Mitte; Tiefton und hinten bleiben weg
six = np.zeros((4, 6), np.float32)
six[:, 0], six[:, 1], six[:, 2], six[:, 3], six[:, 4] = 0.2, 0.4, 0.1, 0.9, 0.9
check("5.1: Mitte zählt mit, Tiefton und hinten nicht", np.allclose(pcton.downmix(six, 2), 0.3 + 0.07)
      and np.allclose(pcton.downmix(six), 0.3) and np.allclose(pcton.downmix(six[:, :1]), 0.2))
whole_ints = (np.array([[16384, -16384]], np.int16))
check("Stereo aus ganzen Zahlen wird zu einem Kanal", pcton.downmix(whole_ints).dtype == np.float32 and float(pcton.downmix(whole_ints)[0]) == 0.0)


# ---------- Aufnahme: Mikrofon und Ton des PCs zu einem Kanal
class FakeCapture:
    made = []

    def __init__(self):
        self.level, self.stopped, self.taken, self.started = 0.25, False, 0, False
        FakeCapture.made.append(self)

    def start(self):
        self.started = True

    def stop(self):
        self.stopped = True

    def take(self, n):
        self.taken += n
        return np.full(n, 0.25, np.float32)


class FakeStream:
    made = []

    def __init__(self, **kw):
        if kw["samplerate"] in FakeStream.refuse:
            raise RuntimeError("Rate geht nicht")
        self.kw, self.active = kw, False
        FakeStream.made.append(self)

    refuse = set()

    def start(self):
        self.active = True

    def stop(self):
        self.active = False

    def close(self):
        pass


sd.InputStream = FakeStream
sd.default = types.SimpleNamespace(hostapi=0)
sd.query_devices = lambda *a, **k: ({"name": "Mikrofon", "hostapi": 0, "max_input_channels": 1, "default_samplerate": 48000.0}
                                    if a or k else [{"name": "Mikrofon", "hostapi": 0, "max_input_channels": 1}])
pcton.Capture = FakeCapture


class Heard:
    """Ersetzt die Erkennung: merkt sich, welcher Ton ankam."""

    def __init__(self):
        self.blocks = []

    def transcribe_stream(self, blocks, on_part=None, cancelled=lambda: False, stats=None, **kw):
        for b in blocks:
            self.blocks.append(b)
        return ""


class Ctl:
    def __init__(self):
        self.cfg = {"microphone": None, "speakers": False, "live_preview": False}
        self.transcriber = Heard()


def record(pc, rate=16000, blocks=20, size=None):
    FakeStream.refuse = set() if rate == 16000 else {16000}
    ctl = Ctl()
    job = LongJob(ctl)
    job.start_recording(pc=pc)
    stream = FakeStream.made[-1]
    size = size or rate // 50
    mic = np.full((size, 1), 0.5, np.float32)
    for _ in range(blocks):
        stream.kw["callback"](mic, size, None, None)
    level, path = job.level, job.wav_path
    wav_bytes = None
    job.stop_recording()
    for _ in range(200):
        if not job.running:
            break
        time.sleep(0.01)
    return job, ctl, stream, level, path, wav_bytes


job, ctl, stream, level, path, _ = record(pc=True)
heard = np.concatenate(ctl.transcriber.blocks)
check("Mit PC-Ton: Mikrofon und PC liegen in einem Kanal", len(heard) == 20 * 320 and np.allclose(heard, 0.75), (len(heard), heard[:3]))
check("Der Ton des PCs wird im Takt des Mikrofons entnommen", FakeCapture.made[-1].taken == 20 * 320)
check("Der Pegel zeigt auch den Ton des PCs", abs(level - 0.5) < 1e-6)
check("Nach dem Stopp liest niemand mehr den Ton des PCs", FakeCapture.made[-1].stopped and job._pc is None)
check("Die Sicherungsdatei ist nach dem Schreiben gelöscht", path is not None and not path.exists())

job, ctl, stream, level, path, _ = record(pc=True, rate=48000)
heard = np.concatenate(ctl.transcriber.blocks)
check("Mikrofon mit 48 kHz: derselbe Kanal in 16 kHz", stream.kw["samplerate"] == 48000 and len(heard) == 20 * 320
      and np.allclose(heard, 0.75, atol=1e-5), (stream.kw["samplerate"], len(heard)))

FakeCapture.made.clear()
job, ctl, stream, level, path, _ = record(pc=False)
heard = np.concatenate(ctl.transcriber.blocks)
check("Ohne PC-Ton bleibt alles wie bisher", not FakeCapture.made and np.allclose(heard, 0.5) and abs(level - 0.5) < 1e-6)


class Loud(FakeCapture):
    def take(self, n):
        return np.full(n, 0.9, np.float32)


pcton.Capture = Loud
job, ctl, stream, level, path, _ = record(pc=True)
heard = np.concatenate(ctl.transcriber.blocks)
check("Lauter Ton auf beiden Seiten wird begrenzt, nicht verzerrt umgeschlagen", float(heard.max()) <= 1.0 and float(heard.min()) >= 0.99)

class Dead(FakeCapture):
    """Windows gibt den Ton nicht her: Der Lesefaden endet sofort, take() liefert Stille."""
    error = "Kein Wiedergabegerät, dessen Ton sich mitlesen lässt."

    def take(self, n):
        self.level = 0.0
        return np.zeros(n, np.float32)


pcton.Capture = Dead
job, ctl, stream, level, path, _ = record(pc=True)
heard = np.concatenate(ctl.transcriber.blocks)
check("Gibt Windows den Ton nicht her, läuft die Aufnahme mit dem Mikrofon allein weiter",
      len(heard) == 20 * 320 and np.allclose(heard, 0.5) and abs(level - 0.5) < 1e-6 and not job.running)
pcton.Capture = FakeCapture
check("Der Lesefaden startet, ohne dass die Aufnahme wartet", FakeCapture.made[-1].started)
if not pcton.available():                            # der Platzhalter außerhalb von Windows tut nichts und wirft nicht
    import importlib
    fresh = importlib.reload(pcton)
    quiet = fresh.Capture()
    quiet.start()
    check("Ohne Windows: starten geht, es kommt Stille", not quiet.take(160).any() and len(quiet.take(160)) == 160)
    quiet.stop()
    pcton.Capture = FakeCapture

FakeStream.refuse = {16000, 48000}                   # Mikrofon geht nicht auf: der Lesefaden für den PC endet wieder
ctl = Ctl()
job = LongJob(ctl)
try:
    job.start_recording(pc=True)
    raised = False
except RuntimeError:
    raised = True
check("Geht das Mikrofon nicht auf, wird auch der Ton des PCs wieder geschlossen",
      raised and FakeCapture.made[-1].stopped and job._pc is None and not job.running)
FakeStream.refuse = set()

# Sicherungsdatei enthält die Mischung (für das Nachholen nach einem Absturz)
ctl = Ctl()
job = LongJob(ctl)
job._begin()
job._queue = __import__("queue").Queue()
job.wav_path = config.DIR / "probe.wav"
job._queue.put((np.full(320, 0.5, np.float32), np.full(320, 0.25, np.float32)))
job._queue.put(None)
got = list(job._mic_blocks())
with wave.open(str(job.wav_path)) as w:
    saved = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32767
check("Die Sicherungsdatei enthält Mikrofon und PC", len(saved) == 320 and np.allclose(saved, 0.75, atol=1e-3) and np.allclose(got[0], 0.75))

print("FEHLER:", failed if failed else "keine")
sys.exit(1 if failed else 0)
