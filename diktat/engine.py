"""Aufnahme, Spracherkennung und Textnachbearbeitung."""
import collections
import ctypes
import difflib
import json
import logging
import os
import re
import threading
import time
import weakref

import numpy as np
import sounddevice as sd
from pathlib import Path

from . import alltag, config, fach, haus, klang

from .vad import FRAME, Vad

log = logging.getLogger("diktat")
RATE = 16000
# Was die Messungen an diesem Modell ergeben haben (tests/langzeit):
# 1. Ab etwa 23 s Länge verliert es Text (22,7 s vollständig, 24,2 s nur noch die Hälfte, 35 s leer).
# 2. Enthält ein Stück eine Sprechpause, lässt es danach oder davor öfter ganze Satzteile weg –
#    bei 10 bis 18 s langen Stücken fehlten in einer Stunde Diktat rund 8 % der Wörter.
# Bis 2.6.1 bekam das Modell deshalb immer nur eine zusammenhängende Äußerung: geschnitten an jeder Sprechpause ab
# MIN_PAUSE, höchstens MAX_LEN lang. Das kostet mehr, als es rettet: Ohne den Satz davor verhört sich das Modell, und
# aus Atem und Räuspern werden englische Einwürfe. Seit 2.7.0 hört es ganze Abschnitte bis SECTION; ein neuer beginnt
# nach einer Pause ab BREAK. Beim Diktat per Taste endet ein Abschnitt schon an der ersten Sprechpause nach ENOUGH: Je
# weniger beim Loslassen noch offen ist, desto früher steht der Text da. Braucht der Rechner für einen vollen Abschnitt
# höchstens QUICK, gilt auch dort SECTION. Was dabei verloren geht oder am Ende dazuerfunden wird, holt der Abgleich mit der einzelnen
# Äußerung zurück (Transcriber.section, Messung in werkzeug/messen/ERGEBNIS.md).
MIN_PAUSE, MAX_LEN, PAD = 0.3, 12.0, 0.2
SECTION, BREAK, ENOUGH, QUICK = 20.0, 2.0, 8.0, 1.0
HOLE = 0.7           # so lange darf in einer Äußerung kein Wortstück stehen, ohne dass sie einzeln nachgehört wird
GLIMPSE = 1.0        # Vorschau auf die laufende Äußerung: frühestens nach so vielen Sekunden neuem Ton
GAP = "[Stelle nicht erkannt]"


def _plugged():
    """Eingabegeräte, wie Windows sie in diesem Augenblick nennt, und welches davon Standard ist (0,2 ms)."""
    if os.name != "nt":
        return None
    try:
        from ctypes import wintypes

        class Caps(ctypes.Structure):
            _fields_ = [("mid", wintypes.WORD), ("pid", wintypes.WORD), ("version", wintypes.UINT),
                        ("name", ctypes.c_wchar * 32), ("formats", wintypes.DWORD), ("channels", wintypes.WORD),
                        ("reserved", wintypes.WORD)]
        winmm, names = ctypes.windll.winmm, []
        for i in range(winmm.waveInGetNumDevs()):
            caps = Caps()
            winmm.waveInGetDevCapsW(ctypes.c_size_t(i), ctypes.byref(caps), ctypes.sizeof(caps))
            names.append(caps.name)
        best, flags = wintypes.DWORD(), wintypes.DWORD()       # WAVE_MAPPER, DRVM_MAPPER_PREFERRED_GET
        winmm.waveInMessage(ctypes.c_void_p(-1), 0x2015, ctypes.byref(best), ctypes.byref(flags))
        return names, best.value
    except Exception:
        log.debug("Angeschlossene Mikrofone nicht abfragbar", exc_info=True)
        return None


_known = _plugged()              # Stand, den die Tonbibliothek kennt: Sie liest die Geräte nur beim Start ein
_streams = weakref.WeakSet()     # Mikrofone, die gerade offen sind


def open_input(device, rate, callback):
    """Mikrofon öffnen und starten (mono)."""
    stream = sd.InputStream(samplerate=rate, channels=1, dtype="float32", device=device, blocksize=0, callback=callback)
    _streams.add(stream)
    stream.start()
    return stream


def devices_changed() -> bool:
    """Wurde seit dem letzten Einlesen ein Mikrofon an- oder abgesteckt oder das Standardgerät gewechselt?"""
    return _plugged() != _known


def refresh_devices():
    """Die Geräteliste neu einlesen, wenn sich etwas geändert hat (25 ms). Sonst bliebe ein Mikrofon, das erst nach dem
    Start angesteckt oder in die Dockingstation gestellt wird, bis zum Neustart unbekannt. Nicht, solange ein Mikrofon
    offen ist: Das Einlesen beendet jede laufende Aufnahme."""
    global _known
    now = _plugged()
    if now == _known or any(not s.closed for s in _streams):
        return
    try:
        sd.stop()                                              # ein Signalton könnte noch offen sein
        sd._terminate()
        sd._initialize()
        _known = now
        log.info("Geräteliste neu eingelesen: %d Mikrofone", len((now or [()])[0]))
    except Exception:
        log.exception("Geräteliste nicht neu lesbar")


def input_devices() -> list[str]:
    """Namen der Eingabegeräte der Standard-Audioschnittstelle (ohne Dubletten)."""
    refresh_devices()
    try:
        host = sd.default.hostapi
        names = []
        for d in sd.query_devices():
            if d["max_input_channels"] > 0 and d["hostapi"] == host and d["name"] not in names:
                names.append(d["name"])
        return names
    except Exception:
        log.exception("Geräteliste nicht lesbar")
        return []


VIRTUAL = re.compile(r"virtual|vb-audio|\bcable\b|voicemeeter|stereo ?mix|soundmapper|loopback", re.I)


def _device_index(name):
    refresh_devices()
    host = sd.default.hostapi
    devices = list(enumerate(sd.query_devices()))
    if name:
        for i, d in devices:
            if d["max_input_channels"] > 0 and d["hostapi"] == host and d["name"] == name:
                return i
        log.warning("Mikrofon %r nicht gefunden, nutze Standardgerät", name)
    # Standardgerät: Ist es ein virtuelles Kabel (liefert ohne Zuspieler nur Stille), das erste echte Mikrofon nehmen
    try:
        default = sd.query_devices(kind="input")
    except Exception:
        return None
    if VIRTUAL.search(default["name"]):
        for i, d in devices:
            if d["max_input_channels"] > 0 and d["hostapi"] == default["hostapi"] and not VIRTUAL.search(d["name"]):
                log.info("Standardmikrofon %r ist ein virtuelles Gerät, nutze %r", default["name"], d["name"])
                return i
    return None


def audio_note(audio):
    """Hinweis zur Tonqualität einer Aufnahme: "stumm", "leise", "laut" oder "" (alles in Ordnung)."""
    if not len(audio):
        return ""
    a = np.abs(np.asarray(audio, dtype=np.float32))
    peak = float(a.max())
    if peak < 1e-4:
        return "stumm"                      # das Gerät liefert nichts: falsches Mikrofon, stummgeschaltet, Kabel ab
    if float(np.mean(a >= 0.985)) > 0.002:
        return "laut"                       # übersteuert: Silben werden abgeschnitten
    if peak < 0.02:
        return "leise"
    return ""


NOTES = {"stumm": "Das Mikrofon liefert keinen Ton – in den Einstellungen ein anderes wählen",
         "leise": "Sehr leise Aufnahme – näher ans Mikrofon oder Pegel erhöhen",
         "laut": "Aufnahme übersteuert – etwas Abstand zum Mikrofon oder Pegel senken",
         "ersatz": "Das gewählte Mikrofon ist nicht angeschlossen – aufgenommen mit dem Standardgerät"}


class Recorder:
    """Mikrofon für das Diktat per Taste.

    Normal wird das Mikrofon beim Drücken geöffnet und beim Loslassen geschlossen. Mit warm=True bleibt es
    offen: Die Aufnahme beginnt ohne Verzögerung und nimmt die letzte Viertelsekunde vor dem Tastendruck
    mit, damit die erste Silbe nicht fehlt. Außerhalb einer Aufnahme wird nur diese Viertelsekunde im
    Arbeitsspeicher gehalten und laufend überschrieben.
    """
    PREROLL = 0.25

    def __init__(self):
        self.device_name = None
        self.level = 0.0
        self.warm = False
        self._frames = []
        self._pre = []
        self._recording = False
        self._stream = None
        self._rate = RATE
        self.missing = self.told = False        # gewähltes Mikrofon fehlt; schon gesagt

    def set_warm(self, on: bool, device_name=None):
        """Dauerbetrieb ein- oder ausschalten (auch nach einem Gerätewechsel aufrufen)."""
        changed = device_name != self.device_name
        self.device_name = device_name
        self.warm = bool(on)
        if self._recording:
            return
        if (not self.warm or changed) and self._stream is not None:
            self._close()
        if self.warm and self._stream is None:
            try:
                self._open_any()
            except Exception:
                log.exception("Mikrofon lässt sich nicht dauerhaft öffnen")

    def substitute(self) -> bool:
        """Lief die Aufnahme mit dem Standardgerät, weil das gewählte Mikrofon fehlt? Nur beim ersten Mal True."""
        new, self.told = self.missing and not self.told, self.missing
        return new

    def start(self):
        if self._stream is None or not self.warm or devices_changed():
            self._close()
            self._pre = []
            self._open_any()
        self.level = 0.0
        self._frames = list(self._pre)          # die Viertelsekunde vor dem Tastendruck
        self._recording = True

    def _open_any(self):
        dev = _device_index(self.device_name)
        self.missing = bool(self.device_name) and self.device_name not in input_devices()
        try:
            self._open(dev, RATE)
        except Exception:
            # Gerät kann kein 16 kHz: in Geräterate aufnehmen, später umrechnen
            rate = int(sd.query_devices(dev, "input")["default_samplerate"])
            self._open(dev, rate)

    def _open(self, dev, rate):
        self._rate = rate
        self._stream = open_input(dev, rate, self._callback)

    def _close(self):
        s, self._stream = self._stream, None
        if s is not None:
            try:
                s.stop()
                s.close()
            except Exception:
                log.exception("Audiostream ließ sich nicht sauber schließen")

    def _callback(self, indata, frames, t, status):
        mono = indata[:, 0].copy()
        if self._recording:
            self._frames.append(mono)
            self.level = float(np.sqrt(np.mean(mono * mono))) if len(mono) else 0.0
        else:
            self._pre.append(mono)
            while len(self._pre) > 1 and sum(len(b) for b in self._pre[1:]) >= self.PREROLL * self._rate:
                self._pre.pop(0)

    def stop(self) -> np.ndarray:
        self._recording = False
        if not self.warm:
            self._close()
        self.level = 0.0
        if not self._frames:
            return np.zeros(0, dtype=np.float32)
        audio = np.concatenate(self._frames)
        self._frames = []
        if self._rate != RATE and len(audio):
            n = int(len(audio) * RATE / self._rate)
            audio = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio).astype(np.float32)
        return audio


class Segmenter:
    """Zerlegt einen Audiostrom an Sprechpausen in einzelne Äußerungen.

    feed(block) nimmt beliebig große Blöcke (float32, 16 kHz) und gibt fertige Stücke als
    (audio, still) zurück, flush() den Rest. Alle Stücke zusammen ergeben wieder exakt den Eingang.

    Ob gerade gesprochen wird, entscheidet Silero VAD (siehe vad.py) am Klang, unabhängig von der
    Lautstärke – das funktioniert bei sehr leiser Sprache ebenso wie in lauter Umgebung.

    „still“ heißt: Das Stück wird nicht erkannt, weil das Modell aus reiner Stille gelegentlich
    Wörter erfindet (gemessen: „Thank you.“ bei stummgeschaltetem Mikrofon). Dafür müssen zwei
    unabhängige Prüfungen übereinstimmen: Silero hört nirgends Sprache UND der Pegel hebt sich
    nirgends vom Grundrauschen ab. Im Zweifel (Flüstern, das Silero überhört) wird erkannt.
    """
    ENTER, STAY, STILL = 0.5, 0.35, 0.2

    def __init__(self, min_pause=MIN_PAUSE, max_len=MAX_LEN, pad=PAD):
        self.vad = Vad()
        self.min_pause = max(1, int(round(min_pause * RATE / FRAME)))
        self.max_frames = int(round(max_len * RATE / FRAME))
        self.pad = int(round(pad * RATE / FRAME))
        self.rest = np.zeros(0, np.float32)
        self.cur, self.probs, self.levels = [], [], []   # Rahmen des laufenden Stücks
        self.speech = False
        self.quiet = 0           # Rahmen ohne Sprache in Folge (in einer Äußerung)
        self.onset = 0           # Rahmen mit Sprache in Folge (in der Stille)
        self.history = collections.deque(maxlen=940)     # Pegel der letzten 30 s
        self.floor = None        # Grundrauschen; steigt nur langsam, fällt sofort
        self.count = 0
        self.voiced = collections.deque()                # je abgegebenem Stück: Äußerung oder Pause? (Sections)

    def _floor(self, rms):
        self.history.append(rms)
        self.count += 1
        if self.count >= 50 and self.count % 25 == 0:
            p10 = float(np.percentile(self.history, 10))
            self.floor = p10 if self.floor is None else min(p10, self.floor * 1.02)

    def _emit(self, out, n):
        """Die ersten n Rahmen als Stück abschließen."""
        audio = np.concatenate(self.cur[:n])
        heard = max(self.probs[:n]) >= self.STILL
        raised = self.floor is None or max(self.levels[:n]) > max(self.floor * 4.0, 1e-6)
        still = not audio.any() or (not heard and not raised)
        out.append((audio, still))
        self.voiced.append(self.speech)
        self.cur, self.probs, self.levels = self.cur[n:], self.probs[n:], self.levels[n:]

    def feed(self, block):
        out = []
        data = np.concatenate([self.rest, block]) if len(self.rest) else block
        n = len(data) // FRAME
        self.rest = data[n * FRAME:]
        for k in range(n):
            frame = data[k * FRAME:(k + 1) * FRAME]
            rms = float(np.sqrt(np.mean(frame * frame)))
            self._floor(rms)
            p = self.vad(frame)
            self.cur.append(frame)
            self.probs.append(p)
            self.levels.append(rms)
            if self.speech:
                self.quiet = 0 if p >= self.STAY else self.quiet + 1
                if self.quiet >= self.min_pause:
                    # Pause erkannt: Äußerung samt kurzem Nachlauf abschließen
                    self._emit(out, len(self.cur) - self.quiet + min(self.pad, self.quiet))
                    self.speech, self.onset = False, 0
                    continue
            else:
                self.onset = self.onset + 1 if p >= self.ENTER else 0
                if self.onset >= 2:
                    # Sprache setzt ein: Stille abschließen, kurzer Vorlauf gehört zur Äußerung
                    keep = max(0, len(self.cur) - self.onset - self.pad)
                    if keep:
                        self._emit(out, keep)
                    self.speech, self.quiet = True, 0
                    continue
            if len(self.cur) >= self.max_frames:
                # keine Pause gefunden: dort teilen, wo in der zweiten Hälfte am wenigsten Sprache ist
                half = len(self.cur) // 2
                tail = np.array(self.probs[half:]) + np.array(self.levels[half:]) / (max(self.levels[half:]) + 1e-9) * 0.01
                self._emit(out, max(1, half + int(np.argmin(tail))))
                self.quiet = min(self.quiet, len(self.cur))
        return out

    def flush(self):
        out = []
        if len(self.rest):
            if len(self.rest) >= FRAME // 2 or not self.cur:
                frame = np.concatenate([self.rest, np.zeros(FRAME - len(self.rest), np.float32)])
                self.probs.append(self.vad(frame))
                self.levels.append(float(np.sqrt(np.mean(self.rest * self.rest))))
                self.cur.append(self.rest)
            else:
                self.cur[-1] = np.concatenate([self.cur[-1], self.rest])
            self.rest = np.zeros(0, np.float32)
        if self.cur:
            self._emit(out, len(self.cur))
        self.speech, self.quiet, self.onset = False, 0, 0
        return out


Section = collections.namedtuple("Section", "audio spans end still")


class Sections:
    """Äußerungen zu Abschnitten sammeln, damit das Modell den Satz über kurze Pausen hinweg hört.

    feed(block) und flush() geben Abschnitte zurück: audio ist zusammenhängender Ton samt den Pausen darin, spans sind
    die Äußerungen als (Anfang, Ende) in Samples, end ist das Ende des letzten Tons, der kein Grundrauschen ist, still
    heißt: nichts zu erkennen. Alle Abschnitte zusammen ergeben wieder exakt den Eingang. enough: Ab dieser Länge endet
    ein Abschnitt mit der laufenden Äußerung, sonst erst, wenn die nächste nicht mehr hineinpasst. longest=0: jede Äußerung für
    sich, wie bis 2.6.1 (so weiter für das mehrsprachige Modell, an dem die Abschnitte nicht gemessen sind)."""

    def __init__(self, longest=SECTION, silence=BREAK, enough=SECTION):
        self.seg = Segmenter()
        self.longest, self.silence, self.enough = int(longest * RATE), int(silence * RATE), int(min(enough, longest) * RATE)
        self._reset()

    def _reset(self):
        self.parts, self.spans, self.size, self.end = [], [], 0, 0
        self.said = []                       # die Äußerungen des offenen Abschnitts, für die Vorschau

    def _close(self, out):
        if self.parts:
            out.append(Section(np.concatenate(self.parts), self.spans, self.end, not self.end))
        self._reset()

    def _add(self, pieces):
        out = []
        for audio, still in pieces:
            voiced, n = self.seg.voiced.popleft(), len(audio)
            # Eine lange Pause trennt. Ist sie nicht still (Flüstern, das Silero überhört), steht sie für sich.
            apart = not voiced and n >= self.silence
            if apart or not self.end or self.size + n > self.longest:
                self._close(out)                     # auch Stille vor der ersten Äußerung: Sie gehört zu keinem Abschnitt
            if voiced:
                self.spans.append((self.size, self.size + n))
                self.said.append(audio)
            self.parts.append(audio)
            self.size += n
            if not still:
                self.end = self.size
            if self.end and (apart or self.size >= self.enough):
                self._close(out)
        return out

    def feed(self, block):
        out = self._add(self.seg.feed(block))
        # Dauert die Pause schon lange genug, nicht erst auf das nächste Wort warten. Der Zuschlag hält den Schnitt genau
        # dort, wo er auch liegt, wenn der ganze Ton auf einmal kommt.
        if self.end and not self.seg.speech and len(self.seg.cur) * FRAME >= self.silence + (self.seg.pad + 3) * FRAME:
            self._close(out)
        return out

    def flush(self):
        out = self._add(self.seg.flush())
        self._close(out)
        return out


def _plain(word):
    return re.sub(r"[^a-zäöüß0-9]", "", word.lower())


def mend(heard, short, begin, end, hole, last):
    """Eine Äußerung im Abschnitt mit ihrer einzelnen Erkennung abgleichen.

    heard: Wörter des Abschnitts als (Wort, Sekunde); short: dieselbe Äußerung (begin bis end) einzeln erkannt.
    hole: In ihr steht länger als HOLE kein Wort; last: Es ist die letzte im Abschnitt.
    1. Das Modell lässt in langem Ton mitunter einen Satz weg. Fehlen mindestens zwei Wörter, gilt die einzelne
       Erkennung. Nicht, wenn sie daneben noch einmal vorkommen: ein neuer Anlauf („ich wollte dir, ich wollte dir sagen“).
    2. Bricht der Ton mitten im Satz ab, erfindet es mitunter ein Ende oder lässt den Rest weg. Was nach dem letzten
       gemeinsamen Wort steht, kommt bei zwei Wörtern Unterschied aus der einzelnen Erkennung."""
    before = [w for w in heard if w[1] < begin - 0.15]
    here = [w for w in heard if w[1] >= begin - 0.15 and (last or w[1] <= end)]
    after = [] if last else [w for w in heard if w[1] > end]
    a, b = [_plain(w) for w, _ in here], [_plain(w) for w, _ in short]
    if hole and len(b) >= len(a) + 2:
        around = set(a) | {_plain(w) for w, t in after[:12] if t <= end + 8} | {_plain(w) for w, t in before[-12:] if t >= begin - 8}
        if sum(w not in around for w in b) >= 2:
            return before + list(short) + after
    if last and short:
        same = [m for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() if m.size]
        i, k = (same[-1].a + same[-1].size, same[-1].b + same[-1].size) if same else (0, 0)
        if abs((len(a) - i) - (len(b) - k)) >= 2:
            return before + here[:i] + list(short[k:])
    return heard


def split_long(audio: np.ndarray) -> list[np.ndarray]:
    """Fertige Aufnahme (Diktat per Taste) in einzelne Äußerungen zerlegen; reine Stille fällt weg."""
    seg = Segmenter()
    return [c for c, still in seg.feed(audio) + seg.flush() if len(c) and not still]


def stream_chunks(blocks, stats=None):
    """Aus einem Strom von Audioblöcken (float32, 16 kHz) einzelne Äußerungen schneiden.
    Hält nie mehr als ein Stück im Speicher. Gibt (audio, still) zurück; alle Stücke zusammen
    ergeben wieder exakt den Eingang."""
    seg = Segmenter()
    for block in blocks:
        if block is None or not len(block):
            continue
        yield from seg.feed(block)
    yield from seg.flush()


def decode_file(path):
    """Audio- oder Videodatei öffnen. Gibt (Dauer in Sekunden oder None, Blockstrom) zurück."""
    import av
    container = av.open(str(path))
    if not container.streams.audio:
        container.close()
        raise ValueError("Die Datei enthält keine Tonspur.")
    duration = float(container.duration / av.time_base) if container.duration else None

    def blocks():
        try:
            resampler = av.AudioResampler(format="s16", layout="mono", rate=RATE)
            for frame in container.decode(audio=0):
                for out in resampler.resample(frame):
                    yield out.to_ndarray().reshape(-1).astype(np.float32) / 32768
            for out in resampler.resample(None):
                yield out.to_ndarray().reshape(-1).astype(np.float32) / 32768
        finally:
            container.close()
    return duration, blocks()


def recover_wav(path, block=RATE):
    """Sicherungsdatei einer abgebrochenen Aufnahme lesen.

    Nach einem Absturz steht im Dateikopf die Länge null; die Tondaten dahinter sind aber da.
    Deshalb wird der Kopf (44 Bytes) übersprungen und der Rest als 16-Bit-Mono gelesen.
    """
    with open(path, "rb") as f:
        f.seek(44)
        while True:
            raw = f.read(block * 2)
            if len(raw) < 2:
                return
            yield np.frombuffer(raw[: len(raw) // 2 * 2], dtype=np.int16).astype(np.float32) / 32768


def join_parts(texts) -> str:
    """Stücke zusammensetzen; nach rund 400 Zeichen beginnt am Satzende ein neuer Absatz."""
    out, para = "", 0
    for t in texts:
        t = t.strip()
        if not t:
            continue
        if not out:
            out, para = t, len(t)
        elif para >= 400 and out[-1] in ".!?":
            out, para = out + "\n\n" + t, len(t)
        else:
            out, para = out + " " + t, para + len(t) + 1
    return out


class Transcriber:
    def __init__(self, cfg):
        self.cfg = cfg
        self.model = None
        self.loaded = None       # Schlüssel des geladenen Modells aus config.MODELS
        self.kw = {}             # Zusatzangaben für das Modell (Sprache)
        self.lock = threading.Lock()   # Diktat per Taste, lange Aufnahme und Vorschau teilen sich ein Modell
        self.armed = None        # Stand des Wortschatzes, mit dem das Dekodieren eingerichtet ist
        self.pace = None         # gemessen: Rechenzeit je Sekunde Ton

    def arm(self):
        """Dekodieren mit Wortschatz einrichten; neu nur, wenn sich Wortschatz oder Einstellung geändert haben."""
        cfg = self.cfg
        on = self.loaded in config.GERMAN and int(cfg.get("beam") or 0) >= 2
        stamp = (id(self.model), on, int(cfg.get("beam") or 0), len(cfg.get("learned") or ()),
                 tuple(cfg.get("vocabulary") or ()), klang.stamp() if on else None)
        if stamp == self.armed:
            return
        try:
            from . import beam, wortschatz
            terms = wortschatz.terms(cfg) if on else []
            sounds, missing = klang.load(cfg) if on else (None, 0)
            if beam.install(self.model, terms, int(cfg.get("beam") or 0), sounds=sounds):
                log.info("Erkennung mit Wortschatz: %d Begriffe, %d Lesarten, %d Klangvorlagen", len(terms),
                         int(cfg.get("beam") or 0), len(sounds or ()))
            if missing:                         # Profil von einem anderen Rechner: Vorlagen im Hintergrund rechnen
                threading.Thread(target=self._rebuild, name="klangvorlagen", daemon=True).start()
        except Exception:
            log.exception("Dekodieren mit Wortschatz nicht einrichtbar, es bleibt beim einfachen")
        self.armed = stamp

    def frames(self, audio: np.ndarray) -> np.ndarray:
        """Ausgabe der Hörschicht für ein Stück Ton (Rahmen zu 80 ms). Der Aufrufer hält self.lock."""
        from . import beam
        asr = beam._inner(self.model)
        out, lens = asr._encode(*asr._preprocessor(audio[None, :], np.array([len(audio)], dtype=np.int64)))
        return out[0, : int(lens[0])].copy()

    def _rebuild(self):
        """Fehlende Klangvorlagen aus den Aufnahmen neu rechnen; danach gelten sie ab dem nächsten Diktat."""
        try:
            klang.load(self.cfg, build=lambda audio, word: klang.listen(self, audio, word)["template"])
            self.armed = None
        except Exception:
            log.exception("Klangvorlagen nicht neu berechenbar")

    def glimpse(self, audio: np.ndarray) -> str:
        """Schneller Blick auf eine Äußerung, die noch läuft: einfaches Dekodieren ohne Wortschatz-Suche.
        Nur zur Anzeige; der gültige Text entsteht wie immer aus der ganzen Äußerung (recognize)."""
        from . import beam
        with self.lock:
            asr = beam._inner(self.model)
            plain, full = getattr(asr, "_decoding_plain", None), getattr(asr, "_decoding", None)
            try:
                if plain is not None:
                    asr._decoding = plain
                text = (self.model.recognize(audio, sample_rate=RATE, **self.kw) or "").strip()
            finally:
                if plain is not None:
                    asr._decoding = full
        return "" if text.strip(" .!?,").lower() in PHANTOMS else LEADING.sub("", text).rstrip(".")

    def recognize(self, chunk: np.ndarray, words=None, pieces=None) -> str:
        """Ein Stück erkennen. Kurze englische Einwürfe verwirft die deutsche Erkennung: Aus einem
        Atemzug oder Räuspern vor dem ersten Wort macht das Modell gelegentlich „Hey!“ oder „Hello.“
        words: leere Liste; sie wird mit (Wort, Beginn in Sekunden ab Stückanfang) gefüllt (für die Sprechertrennung).
        pieces: leere Liste für den Zeitpunkt jedes Wortstücks."""
        self.arm()
        timed = []
        with self.lock:
            began = time.perf_counter()
            if words is None:
                text = (self.model.recognize(chunk, sample_rate=RATE, **self.kw) or "").strip()
            else:
                result = self.model.with_timestamps().recognize(chunk, sample_rate=RATE, **self.kw)
                text = (result.text or "").strip()
                for token, at in zip(result.tokens or (), result.timestamps or ()):
                    if token.startswith(" ") or not timed:
                        timed.append([token.strip(), float(at)])
                    else:
                        timed[-1][0] += token
                if pieces is not None:
                    pieces.extend(float(at) for at in result.timestamps or ())
                timed = [(w, t) for w, t in ((MARK.sub("", w), t) for w, t in timed) if w]
            if len(chunk) >= 4 * RATE:
                now = (time.perf_counter() - began) * RATE / len(chunk)
                self.pace = now if self.pace is None else 0.7 * self.pace + 0.3 * now
        if self.loaded in config.GERMAN:
            if len(chunk) < 2.5 * RATE and text.strip(" .!?,").lower() in PHANTOMS:
                return ""
            text = MARK.sub("", text).strip()
            lead = LEADING.match(text)
            if lead:                            # „Hey! 58-jähriger Patient …“
                text, timed = text[lead.end():], timed[len(lead.group().split()):]
        if words is not None:
            words.extend(timed)
        return text

    def sections(self, enough=None) -> Sections:
        """So wird der Ton geteilt: in Abschnitte beim deutschen Modell, sonst je Äußerung ("sections": false auch dort).
        enough: ab dieser Länge endet ein Abschnitt an der nächsten Sprechpause; None: Diktat, nach dem Tempo des Rechners."""
        wide = self.loaded in config.GERMAN and self.cfg.get("sections", True)
        if enough is None:
            enough = SECTION if self.pace and self.pace * SECTION <= QUICK else ENOUGH
        return Sections(SECTION if wide else 0, enough=enough)

    def section(self, part, words=None) -> str:
        """Einen Abschnitt erkennen und mit einzelnen Äußerungen abgleichen: mit der letzten immer, mit den anderen, wenn
        in ihnen eine Lücke klafft (mend)."""
        audio, heard, at = part.audio[:part.end], [], []
        text = self.recognize(audio, heard, at)
        if len(part.spans) > 1:
            was = heard
            for i, (p, q) in enumerate(part.spans):
                begin, end, last = p / RATE, q / RATE, i == len(part.spans) - 1
                marks = [begin + 0.2] + [t for t in at if begin - 0.1 <= t <= end] + [end - 0.2]
                hole = max(b - a for a, b in zip(marks, marks[1:])) > HOLE
                if hole or last:
                    short = []
                    self.recognize(audio[p:q], short)
                    heard = mend(heard, [(w, begin + t) for w, t in short], begin, end, hole, last)
            if heard is not was:
                text = " ".join(w for w, _ in heard)
        if words is not None:
            words.extend(heard)
        return text

    def load(self, progress=None):
        from . import modelle           # zuerst: stellt den Download auf sichtbaren Fortschritt ein
        import onnx_asr
        import onnxruntime as ort

        cfg = self.cfg
        modelle.extra = (cfg.get("model_dir") or "").strip()
        so = ort.SessionOptions()
        if cfg.get("threads"):
            so.intra_op_num_threads = int(cfg["threads"])
        # Encoder und Decoder haben je eigene Rechen-Threads. Lässt man sie nach getaner Arbeit weiterdrehen
        # (Voreinstellung), nehmen sie sich gegenseitig die Kerne weg: 45 s Ton brauchten 4,2 s statt 1,1 s.
        so.add_session_config_entry("session.intra_op.allow_spinning", "0")
        kw = dict(quantization=cfg.get("quantization") or None,
                  providers=[cfg.get("provider") or "CPUExecutionProvider"], sess_options=so)
        t = time.time()
        q = cfg.get("quantization")
        choice = cfg.get("model_choice") if cfg.get("model_choice") in config.MODELS else "de"
        repo, rev = config.MODELS[choice]["repo"], config.MODELS[choice]["revision"]
        try:
            ort.disable_telemetry_events()
        except Exception:
            pass
        files = ["config.json", "vocab.txt", "nemo128.onnx", f"*-model.{q}.onnx*" if q else "*-model.onnx*"]
        # liegt das Modell schon auf dem Rechner, startet die App ohne Netzwerk
        entry = config.MODELS[choice]
        if entry.get("path"):                    # Messungen mit einem Ordner
            path = entry["path"]
        elif entry.get("release") and q == "int8":
            # schonender gekürzte Fassung aus dem eigenen Release; ohne Netz oder bei Fehler die bisherige
            try:
                path = modelle.fetch_release(entry["release"], progress)
            except Exception as e:
                log.warning("Verbessertes Modell nicht ladbar (%s), nehme die bisherige Fassung", e)
                try:
                    path = modelle.fetch(repo, rev, files, progress)
                except Exception as e2:
                    log.warning("Auch die bisherige Fassung ist nicht ladbar (%s)", e2)
                    raise RuntimeError("Das Sprachmodell muss einmalig heruntergeladen werden, aber weder GitHub noch "
                                       f"Hugging Face waren von diesem Rechner aus erreichbar. Technischer Grund: {e.__cause__ or e}") from e2
        else:
            path = modelle.fetch(repo, rev, files, progress)
        model = onnx_asr.load_model(config.MODELS[choice].get("type", "nemo-conformer-tdt"), path, **kw)
        self.kw = {"language": config.MODELS[choice]["language"]} if config.MODELS[choice].get("language") else {}
        model.recognize(np.zeros(RATE, dtype=np.float32), sample_rate=RATE, **self.kw)  # aufwärmen
        fach.near()                      # Fachlexikon jetzt laden, nicht erst beim ersten Diktat
        self.model = model
        self.loaded = choice
        log.info("Modell %s bereit nach %.1f s", choice, time.time() - t)

    def transcribe_stream(self, blocks, on_part=None, cancelled=lambda: False, stats=None,
                          idle=None, on_glimpse=None) -> str:
        """Beliebig langen Audiostrom stückweise erkennen.

        on_part(bisheriger_text, sekunden_fertig) wird nach jedem Stück aufgerufen.
        Live vom Mikrofon (idle und on_glimpse gesetzt) kommt dazwischen eine Vorschau: Solange jemand spricht,
        wird der offene Abschnitt etwa jede Sekunde schnell mitgelesen und on_glimpse(vorläufiger_text) gemeldet.
        Am Ergebnis ändert das nichts, der gültige Text entsteht weiter aus dem ganzen Abschnitt. idle() sagt, ob
        gerade kein Ton wartet; hinkt der Rechner hinterher, entfällt die Vorschau.
        Scheitert ein einzelnes Stück, läuft der Rest weiter; an der Stelle steht dann GAP im Text
        und stats["failed"] zählt mit – die Tonaufnahme darf in dem Fall nicht gelöscht werden.
        Es gibt bewusst keine feste Lautstärke-Schwelle: Auch sehr leise Sprache wird erkannt.
        """
        texts, done = [], 0.0
        stats = stats if stats is not None else {}
        stats.setdefault("failed", 0)
        stats.setdefault("chunks", 0)
        cut, seen, cost = self.sections(SECTION), 0, 0.0
        shown = []                       # Vorschau der fertigen Äußerungen im offenen Abschnitt
        turns = stats.get("turns")       # sprecher.Turns oder None; die Wörter mit Zeitpunkt landen in stats["words"]

        def pieces():
            nonlocal seen, cost, idle
            nonlocal turns
            for block in blocks:
                if block is None or not len(block):
                    continue
                if turns is not None:           # Sprecher trennen: hört denselben Ton mit
                    try:
                        turns.feed(block)
                    except Exception:
                        log.exception("Sprechertrennung abgebrochen, der Text läuft ohne Sprecherzeilen weiter")
                        turns = stats["turns"] = None
                got = cut.feed(block)
                if got:
                    seen = 0
                    shown.clear()
                    yield from got
                n, new = len(seg.cur), len(cut.said) > len(shown)
                if (idle and on_glimpse and (new or (seg.speech and (n - seen) * FRAME >= max(GLIMPSE, 3 * cost) * RATE))
                        and idle() and not cancelled()):
                    began = time.time()
                    try:
                        for audio in cut.said[len(shown):]:
                            shown.append(self.glimpse(audio))
                        text = " ".join(t for t in shown + [self.glimpse(np.concatenate(seg.cur)) if seg.speech else ""] if t)
                    except Exception:
                        log.exception("Vorschau nicht berechenbar")
                        idle = None                     # nicht bei jedem Block erneut scheitern
                        text = ""
                    seen, cost = n, time.time() - began
                    if text:
                        on_glimpse(text)
            yield from cut.flush()

        seg = cut.seg
        for part in pieces():
            if cancelled():
                break
            done += len(part.audio) / RATE
            stats["chunks"] += 1
            if not part.still and part.end >= 0.2 * RATE:
                began, timed = done - len(part.audio) / RATE, [] if "words" in stats else None
                try:
                    text = self.section(part, timed)
                except Exception:
                    log.exception("Stück bei %.0f s nicht erkannt", done)
                    stats["failed"] += 1
                    text, timed = GAP, [(GAP, 0.0)] if timed is not None else None
                if text:
                    texts.append(text)
                    if timed:
                        stats["words"].extend((w, began + t) for w, t in timed)
            if on_part:
                on_part(join_parts(texts), done)
        return join_parts(texts)

    def transcribe(self, audio: np.ndarray) -> str:
        cut = self.sections()
        parts = [self.section(p) for p in cut.feed(audio) + cut.flush() if not p.still and p.end >= 0.1 * RATE]
        return " ".join(t for t in parts if t)


class Ahead:
    """Vorarbeit beim Diktat per Taste: Fertige Abschnitte werden schon erkannt, während noch gesprochen wird.

    Nach dem Loslassen fehlt dann nur noch der letzte Abschnitt; die Wartezeit wächst nicht mehr mit der Länge des
    Diktats. Am Text ändert sich nichts: Der Ton wird an denselben Stellen geteilt wie in Transcriber.transcribe
    (Segmenter und Sections arbeiten unabhängig von der Blockgröße), und jeder Abschnitt läuft durch dasselbe section().
    Passt die Vorarbeit nicht genau zum fertigen Ton oder scheitert sie, gibt finish() None zurück; der Aufrufer
    erkennt dann wie bisher den ganzen Ton.
    """

    def __init__(self, recorder, transcriber):
        self.rec, self.tr = recorder, transcriber
        self.seg = None
        self.parts = []
        self.taken = 0           # so viele Blöcke des Mikrofons sind abgeholt
        self.samples = 0         # so viele Samples hat der Segmenter gesehen
        self.tail = None         # der letzte Block, zum Abgleich mit dem fertigen Ton
        self.early = 0           # Abschnitte, die vor dem Loslassen erkannt waren
        self.failed = False
        self._halt = threading.Event()
        self._thread = threading.Thread(target=self._run, name="vorarbeit", daemon=True)
        self._thread.start()

    @staticmethod
    def fits(recorder) -> bool:
        """Nur wenn das Mikrofon direkt 16 kHz liefert: Umgerechneter Ton entsteht erst nach dem Loslassen."""
        return recorder._rate == RATE

    def _run(self):
        try:
            self.seg = self.tr.sections()
            while not self._halt.is_set():
                new = self.rec._frames[self.taken:]
                if not new:
                    self._halt.wait(0.05)
                    continue
                for block in new:
                    if self._halt.is_set():
                        return
                    self.taken += 1
                    self.samples += len(block)
                    self.tail = block
                    for part in self.seg.feed(block):
                        self._piece(part)
                        self.early = len(self.parts)
        except Exception:
            log.exception("Vorarbeit beim Diktat abgebrochen, der Text entsteht wie bisher aus dem ganzen Ton")
            self.failed = True

    def _piece(self, part):
        if not part.still and part.end >= 0.1 * RATE:
            text = self.tr.section(part)
            if text:
                self.parts.append(text)

    def halt(self):
        """Keine weiteren Blöcke vom Mikrofon holen (beim Loslassen und beim Verwerfen). Ein Stück, das gerade
        erkannt wird, läuft noch zu Ende; was danach fehlt, holt finish() aus dem fertigen Ton."""
        self._halt.set()

    def finish(self, audio):
        """Nach dem Loslassen: den Rest erkennen. Gibt den ganzen Text zurück oder None („wie bisher erkennen“)."""
        self._halt.set()
        self._thread.join()
        if self.failed or self.seg is None or self.samples > len(audio):
            return None
        n = len(self.tail) if self.tail is not None else 0
        if n and not np.array_equal(audio[self.samples - n:self.samples], self.tail):
            return None                         # der fertige Ton ist nicht der, den die Vorarbeit gehört hat
        try:
            rest = audio[self.samples:]
            for part in (self.seg.feed(rest) if len(rest) else []) + self.seg.flush():
                self._piece(part)
        except Exception:
            log.exception("Vorarbeit beim Diktat abgebrochen, der Text entsteht wie bisher aus dem ganzen Ton")
            return None
        return " ".join(self.parts)


MARK = re.compile(r"<unk>[^<]*<unk>\s?|<unk>")       # „<unk>Rednerwechsel<unk>“: Vermerk aus den Trainingstexten, kein Text
LEADING = re.compile(r"^(?:hey|hello|hi|thank you|thanks)[!.]\s+(?=\S)", re.IGNORECASE)
_UNIT = r"(?:mg|µg|g|ml|IE|I\.E\.|Einheiten|Hub|Hübe)"
TIDY = [
    (re.compile(r"\b([Zz]wanziger|[Dd]reißiger|[Vv]ierziger|[Ff]ünfziger)[- ]Regel\b"),
     lambda m: {"z": "20", "d": "30", "v": "40", "f": "50"}[m.group(1)[0].lower()] + "er-Regel"),   # Insulinschema
    (re.compile(r"\bGrad Celsi\b(?!us)"), "Grad Celsius"),      # das Modell bricht das Wort gelegentlich ab
    # Einnahmeschema: „40 mg100“ -> „40 mg 1-0-0“ (nur Ziffern 0 bis 2, nur direkt nach Dosis und Einheit)
    (re.compile(r"(\d\s?" + _UNIT + r")\s?([0-2])([0-2])([0-2])([0-2])?(?![\d,.]\d|\d|\s?(?:" + _UNIT + r"|%|l)\b)"),
     lambda m: m.group(1) + " " + "-".join(g for g in m.groups()[1:] if g)),
    (re.compile(r"\b(RR|HF|AF)(\d)"), r"\1 \2"),                               # „RR140“
    (re.compile(r"\b0([0-9])(\d{2,3}) Grad\b"), r"0-\1-\2 Grad"),              # Neutral-Null: „0090 Grad“
    (re.compile(r"\bHertz[, -]+[Ff]requenz"), "Herzfrequenz"),
    (re.compile(r"\bQuadrat[ -]?m2\b"), "Quadratmeter"),
    # „Patientin reduziertem Allgemeinzustand“: nach „Patientin“ kann kein Dativ auf -em stehen
    (re.compile(r"\b(Patient)in (?=[a-zäöü]+em\b)"), r"\1 in "),
]


def tidy(text: str) -> str:
    """Schreibweisen, die das Modell regelmäßig zusammenzieht (Dosierschema, Blutdruck, Gelenkmaße)."""
    for rx, repl in TIDY:
        text = rx.sub(repl, text)
    return text


def _phrase(key: str) -> str:
    # zwischen den Wörtern darf auch ein Bindestrich stehen („Set-Implantation“)
    return r"(?<!\w)" + r"[\s\-]+".join(re.escape(w) for w in key.split()) + r"(?!\w)"


PHANTOMS = {"hey", "hello", "hi", "thank you", "thanks", "bye", "okay", "oh", "yeah", "you", "so"}
BASE_FILE = Path(__file__).with_name("basiswoerterbuch.json")
_WORD = re.compile(r"[A-Za-zÄÖÜäöüß]+")
_base = None


def base_dictionary() -> dict:
    """Mitgeliefertes medizinisches Wörterbuch: Fehlschreibung (klein) -> richtige Schreibweise.

    Enthält nur Schreibweisen, die es als Wort nicht gibt (geprüft gegen deutsche und englische
    Wörterbücher und gegen die Fachbegriffe selbst). Richtig Geschriebenes wird nie angefasst.
    """
    global _base
    if _base is None:
        _base = {}
        try:
            for right, wrongs in json.loads(BASE_FILE.read_text(encoding="utf-8")).items():
                for wrong in wrongs:
                    _base[wrong] = right
        except Exception:
            log.exception("Basiswörterbuch nicht lesbar")
        from . import alltag
        _base.update(alltag.variants())          # Büro, IT, Verwaltung: Fehlschreibungen und auseinander Geschriebenes
    return _base


def apply_base(text: str) -> str:
    """Wörter (und Paare aufeinanderfolgender Wörter) ersetzen, die im Basiswörterbuch stehen."""
    base = base_dictionary()
    if not base:
        return text
    words = list(_WORD.finditer(text))
    out, pos, i = [], 0, 0
    while i < len(words):
        m = words[i]
        right, end = None, m.end()
        if i + 1 < len(words) and text[m.end():words[i + 1].start()] in (" ", "-"):
            right = base.get(m.group().lower() + " " + words[i + 1].group().lower())
            if right:
                end, i = words[i + 1].end(), i + 1
        right = right or base.get(m.group().lower())
        if right:
            if right[0].islower() and m.group()[0].isupper() and right[1:] == right[1:].lower():
                right = right[0].upper() + right[1:]       # Satzanfang bleibt groß
            out.append(text[pos:m.start()] + right)
            pos = end
        i += 1
    return "".join(out) + text[pos:]


SIGNS = [("neuer Absatz", "\n\n"), ("neue Zeile", "\n"), ("Doppelpunkt", ":"), ("Semikolon", ";"), ("Strichpunkt", ";"),
         ("Fragezeichen", "?"), ("Ausrufezeichen", "!"), ("Klammer auf", "("), ("Klammer zu", ")"),
         ("Schrägstrich", "/"), ("Komma", ","), ("Punkt", ".")]
_GLUED = re.compile(r"\b([A-Za-zÄÖÜäöüß]{3,}?)(doppelpunkt|punkt|komma)(neuer|neue)?\b", re.IGNORECASE)
_NO_POINT = re.compile(r"(?:\b(?:der|den|dem|des|ein|einen|einem|eines|diesem|diesen|dieser|jedem|jeden|kein|keinen|"
                       r"einzigen|wichtigste[rn]?|wichtiger|toter|toten|springende[rn]?|wunde[rn]?|ersten?|zweiten?|"
                       r"dritten?|letzten?|nächsten?|folgenden?)|-|\d\.?)\s*$", re.IGNORECASE)


def spoken(text: str) -> str:
    """Diktierte Satzzeichen: „Punkt“, „Komma“, „Doppelpunkt“, „neue Zeile“, „neuer Absatz“ … werden zu Zeichen.

    Die Erkennung hängt das Befehlswort oft an das Wort davor („Schwindelpunkt“); das wird getrennt, wenn es das
    zusammengesetzte Wort nicht gibt, den Stamm aber schon (Zeitpunkt und Standpunkt bleiben). „Punkt“ bleibt ein
    Wort hinter Artikel, Zahl oder Bindestrich („der Punkt“, „McBurney-Punkt“).
    """
    known, terms = fach.near()[0], fach.load()[0]

    def split(m):
        whole, stem = m.group().lower(), m.group(1)
        if stem.lower() == "doppel":
            return m.group()
        if whole in known or whole in terms or (m.group(3) is None and stem.lower() not in known and stem.lower() not in terms):
            return m.group()
        return f"{stem} {m.group(2).capitalize()}" + (f" {m.group(3)}" if m.group(3) else "")
    text = re.sub(r"\b(Doppelpunkt|Punkt|Komma)(neuer|neue)\b", r"\1 \2", text, flags=re.IGNORECASE)
    text = _GLUED.sub(split, text)
    for word, sign in SIGNS:
        rx = re.compile(r"[ \t,.;:]*\b" + word.replace(" ", r"[ \t,.]*") + r"\b[ \t,.;:]*", re.IGNORECASE)

        def put(m, word=word, sign=sign):
            before = text_now[0][:m.start()]
            after = text_now[0][m.end():m.end() + 2]
            if word == "Punkt" and (_NO_POINT.search(before) or after[:1].isdigit()):
                return m.group()
            if word == "Komma" and before[-1:].isdigit() and after[:1].isdigit():
                return ","
            if sign in ("\n", "\n\n"):
                lead = "" if not before.strip() or before.rstrip()[-1:] in ".:;!?\n" else "."
                return lead + sign
            if sign == "(":
                return " ("
            if sign == "/":
                return "/"
            return sign + " "
        text_now = [text]
        text = rx.sub(put, text)
    text = re.sub(r"\s+([,.;:!?)])", r"\1", text)
    text = re.sub(r"([,;:])\1+|\.{2,}", lambda m: m.group()[0], text)
    text = re.sub(r"[,;:]+([.!?])", r"\1", text)
    text = re.sub(r"([.!?]\s+)([a-zäöü])", lambda m: m.group(1) + m.group(2).upper(), text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    return re.sub(r"[ \t]{2,}", " ", text).strip(" \t")


def postprocess(text: str, cfg: dict) -> str:
    text = text.strip()
    if not text:
        return ""
    house = haus.get()             # Datei des Hauses: gilt zusätzlich; bei gleichem Eintrag zählt der eigene
    for wrong, right in {**house.dictionary, **(cfg.get("dictionary") or {})}.items():
        text = re.sub(_phrase(wrong), lambda m, r=right: r, text, flags=re.IGNORECASE)
    if cfg.get("base_dictionary", True) and cfg.get("model_choice", "de") in config.GERMAN:
        # erst die bekannten Fehlschreibungen, dann alles, was wie ein Fachbegriff klingt
        own = list(cfg.get("vocabulary") or []) + house.vocabulary if house.vocabulary else cfg.get("vocabulary")
        text = tidy(alltag.correct(fach.correct(apply_base(text), vocabulary=own)))
    if cfg.get("spoken_punctuation"):
        text = spoken(text)
    # Textbausteine gelten beim Diktat; die Seite Aufnahme schreibt mit, was gesagt wurde, und gibt keine mit
    snippets = {**house.snippets, **(cfg["snippets"] or {})} if "snippets" in cfg else {}
    for key, snippet in snippets.items():
        text = re.sub(_phrase(key) + r"[.,;:!?]?", lambda m, r=snippet: r, text, flags=re.IGNORECASE)
    for key, repl in (cfg.get("commands") or {}).items():
        # "Satz. Neue Zeile. Satz" -> "Satz.\nSatz"
        text = re.sub(r"[ \t]*" + _phrase(key) + r"[.,;:!?]?[ \t]*", lambda m, r=repl: r, text, flags=re.IGNORECASE)
    # nach einem Zeilenumbruch groß weiterschreiben
    text = re.sub(r"(\n)([a-zäöü])", lambda m: m.group(1) + m.group(2).upper(), text)
    text = text.strip(" \t")
    if cfg.get("trailing_space", True) and text and not text.endswith("\n"):
        text += " "
    return text


def tone(freqs, ms=70, volume=0.12):
    """Kurzer Signalton (eigene, synthetische Töne)."""
    try:
        sr = 44100
        out = []
        for f in freqs:
            t = np.arange(int(sr * ms / 1000)) / sr
            w = np.sin(2 * np.pi * f * t) * volume
            fade = int(sr * 0.008)
            w[:fade] *= np.linspace(0, 1, fade)
            w[-fade:] *= np.linspace(1, 0, fade)
            out.append(w)
        sd.play(np.concatenate(out).astype(np.float32), sr, blocking=False)
    except Exception:
        log.debug("Ton nicht abspielbar", exc_info=True)
