"""Die Aufnahme hört auch, was der PC abspielt.

Das Mikrofon hört nur, wer im Raum spricht. In einer Besprechung am Rechner (Videokonferenz, Telefon über den PC)
kommen die anderen aus dem Lautsprecher oder dem Kopfhörer. Windows gibt den Ton, den ein Wiedergabegerät gerade
abspielt, auf Wunsch als Aufnahme zurück („Loopback“). LocalScribe liest ihn bei jeder Aufnahme vom Standardgerät
und vom Standard-Kommunikationsgerät, macht daraus einen Kanal mit 16 kHz und legt ihn unter den Ton des Mikrofons.
Danach läuft alles wie immer: Der Text läuft mit, Sprecher werden getrennt, der Ton wird nach dem Schreiben gelöscht.

Zeitlich passt der Ton des PCs zum Mikrofon, weil er in dem Augenblick entnommen wird, in dem das Mikrofon
liefert (Capture.take im Tonfaden der Aufnahme). Ein kleiner Vorrat (LEAD) gleicht aus, dass beide Quellen in
Schüben liefern. Spielt der PC nichts ab, liefert Windows nichts; dann kommt Stille dazu. Gibt Windows den Ton
nicht her (kein Wiedergabegerät, Fernsitzung), läuft die Aufnahme nur mit dem Mikrofon; das steht im Protokoll.

Bewusst nur ctypes und numpy, keine weitere Bibliothek. Die Hilfen für Windows-Audio stehen in stille.py.
"""
import logging
import os
import threading

import numpy as np

log = logging.getLogger("diktat")
RATE = 16000
LEAD = int(0.12 * RATE)     # so viel Ton sammelt sich an, bevor entnommen wird
HIGH = 3 * LEAD             # liegt mehr bereit, läuft die Uhr des Wiedergabegeräts schneller als die des Mikrofons:
                            # dann wird der Ton um 2 % schneller entnommen (für Sprache ohne Belang), bis es wieder passt
MOST = RATE                 # Notbremse, falls niemand entnimmt: Älteres wird verworfen


def available() -> bool:
    return os.name == "nt"


class Resample:
    """Ein Kanal in beliebiger Abtastrate -> 16 kHz, Block für Block ohne Naht.

    Jeder Ausgangswert ist der Mittelwert des Eingangs über seine Dauer (bei 48 kHz genau drei Werte, bei
    44,1 kHz 2,76 Werte, die Ränder anteilig). Das dämpft, was über 8 kHz liegt, und reicht für Sprache. Die
    Positionen werden mit ganzen Zahlen gerechnet, damit der Ton nicht davon abhängt, in welchen Stücken er
    ankommt, und die Länge auch nach Stunden stimmt."""

    def __init__(self, rate):
        self.rate = int(rate)
        self.rest = np.zeros(0, np.float32)
        self.base = 0                               # Nummer des ersten Werts in rest, gezählt seit Beginn
        self.k = 0                                  # Nummer des nächsten Ausgangswerts

    def feed(self, block) -> np.ndarray:
        buf = np.concatenate([self.rest, np.asarray(block, np.float32)])
        guess = len(buf) * RATE // self.rate + 2
        edge = (self.k + np.arange(guess + 1, dtype=np.int64)) * self.rate      # Grenzen der Ausgangswerte, mal RATE
        whole, part = edge // RATE - self.base, (edge % RATE) / RATE
        n = int(np.count_nonzero(whole[1:] + (part[1:] > 0) <= len(buf)))       # so viele Werte sind schon ganz da
        if not n:
            self.rest = buf
            return np.zeros(0, np.float32)
        whole, part = whole[:n + 1], part[:n + 1]
        total = np.concatenate([[0.0], np.cumsum(buf, dtype=np.float64)])
        area = total[whole] + part * np.concatenate([buf, [0.0]])[whole]        # Fläche unter dem Eingang bis zur Grenze
        out = ((area[1:] - area[:-1]) * (RATE / self.rate)).astype(np.float32)
        self.k += n
        cut = int(whole[n])
        self.rest, self.base = buf[cut:], self.base + cut
        return out


class Mix:
    """Vorrat für den Ton eines Wiedergabegeräts (16 kHz, ein Kanal).

    feed() kommt aus dem Lesefaden, take() aus dem Tonfaden des Mikrofons. Entnommen wird erst, wenn LEAD
    beisammen ist; läuft der Vorrat leer, beginnt das Sammeln von vorn. Ein kurzer Rest, auf den nichts mehr
    folgt, wird nach kurzem Warten trotzdem ausgegeben."""

    def __init__(self):
        self.buf = np.zeros(0, np.float32)
        self.flowing = False
        self.waited = 0
        self.lock = threading.Lock()

    def feed(self, block):
        if not len(block):
            return
        with self.lock:
            self.buf = np.concatenate([self.buf, block])
            if len(self.buf) > MOST + LEAD:
                self.buf = self.buf[-LEAD:]

    def take(self, n) -> np.ndarray:
        with self.lock:
            if not self.flowing:
                if not len(self.buf):
                    self.waited = 0
                    return np.zeros(n, np.float32)
                self.waited += n
                if len(self.buf) < LEAD and self.waited < 2 * LEAD:
                    return np.zeros(n, np.float32)
                self.flowing, self.waited = True, 0
            if len(self.buf) > HIGH and n > 1:              # aufholen, ohne etwas wegzuwerfen
                m = min(len(self.buf), n + max(1, n // 50))
                piece, self.buf = self.buf[:m], self.buf[m:]
                return np.interp(np.linspace(0, m - 1, n), np.arange(m), piece).astype(np.float32)
            out, self.buf = self.buf[:n], self.buf[n:]
            if len(out) < n:
                out = np.concatenate([out, np.zeros(n - len(out), np.float32)])
                self.flowing = False
            return out

    def trim(self):
        """Was sich vor dem Beginn der Aufnahme angesammelt hat, gehört nicht dazu."""
        with self.lock:
            self.buf = self.buf[-LEAD:]


def downmix(frames, centre=None) -> np.ndarray:
    """Mehrere Kanäle -> einer: Mittel aus vorn links und vorn rechts, dazu die Mitte, wenn es sie gibt.
    Tiefton und hintere Lautsprecher bleiben weg."""
    front = frames[:, :2].astype(np.float32)
    mono = front.mean(axis=1)
    if centre is not None and frames.shape[1] > centre:
        mono += 0.7 * frames[:, centre].astype(np.float32)
    return mono


if available():
    import ctypes
    from ctypes import POINTER, byref, c_int, c_longlong, c_uint, c_ushort, c_void_p

    from .stille import _CLSCTX_ALL, _CLSID_ENUMERATOR, _GUID, _IID_ENUMERATOR, _call, _guid, _release, _text

    _IID_CLIENT = "1CB9AD4C-DBFA-4C32-B178-C2F568A703B2"
    _IID_READER = "C8ADBD64-E71E-48A0-A4DE-185C395CD317"
    _SHARED, _LOOPBACK, _SILENT = 0, 0x00020000, 0x2
    _RENDER = 0
    _ROLES = (0, 2)                                 # Standardgerät, Standard-Kommunikationsgerät

    class _Format(ctypes.Structure):
        _pack_ = 1
        _fields_ = [("tag", c_ushort), ("channels", c_ushort), ("rate", c_uint), ("per_second", c_uint),
                    ("align", c_ushort), ("bits", c_ushort), ("extra", c_ushort)]

    class _Endpoint:
        """Ein Wiedergabegerät, dessen Ton mitgelesen wird (IAudioClient im Loopback-Betrieb)."""

        def __init__(self, device):
            self.client = self.reader = None
            try:
                client = c_void_p()
                _call(device, 3, (POINTER(_GUID), c_uint, c_void_p, POINTER(c_void_p)),
                      byref(_guid(_IID_CLIENT)), _CLSCTX_ALL, None, byref(client))
                self.client = client.value
                fmt = c_void_p()
                _call(self.client, 8, (POINTER(c_void_p),), byref(fmt))
                try:
                    f = ctypes.cast(fmt, POINTER(_Format)).contents
                    self.channels, self.rate, self.align = f.channels, f.rate, f.align
                    tag, self.centre = f.tag, None
                    if tag == 0xFFFE and f.extra >= 22:          # erweitertes Format: Lautsprecher und Art stehen dahinter
                        mask = int.from_bytes(ctypes.string_at(fmt.value + 20, 4), "little")
                        tag = int.from_bytes(ctypes.string_at(fmt.value + 24, 2), "little")
                        if mask & 0x4 and mask & 0x3 == 0x3 and self.channels > 2:
                            self.centre = 2                      # vorn links, vorn rechts, Mitte: Sprache liegt oft in der Mitte
                    self.kind = {(3, 32): "<f4", (1, 16): "<i2", (1, 32): "<i4"}.get((tag, f.bits))
                    if self.kind is None or not self.channels:
                        raise OSError(f"Tonformat des Wiedergabegeräts nicht lesbar (Art {tag}, {f.bits} Bit)")
                    _call(self.client, 3, (c_int, c_uint, c_longlong, c_longlong, c_void_p, c_void_p),
                          _SHARED, _LOOPBACK, 10_000_000, 0, fmt, None)
                finally:
                    ctypes.windll.ole32.CoTaskMemFree(fmt)
                reader = c_void_p()
                _call(self.client, 14, (POINTER(_GUID), POINTER(c_void_p)), byref(_guid(_IID_READER)), byref(reader))
                self.reader = reader.value
                _call(self.client, 10, ())
            except Exception:
                self.close()
                raise
            self.resample, self.mix = Resample(self.rate), Mix()

        def read(self):
            """Alle wartenden Pakete lesen und in den Vorrat legen."""
            size, frames, flags, data = c_uint(), c_uint(), c_uint(), c_void_p()
            while True:
                _call(self.reader, 5, (POINTER(c_uint),), byref(size))
                if not size.value:
                    return
                _call(self.reader, 3, (POINTER(c_void_p), POINTER(c_uint), POINTER(c_uint), c_void_p, c_void_p),
                      byref(data), byref(frames), byref(flags), None, None)
                try:
                    n = frames.value
                    if flags.value & _SILENT or not data.value or not n:
                        mono = np.zeros(n, np.float32)
                    else:
                        raw = np.frombuffer(ctypes.string_at(data.value, n * self.align), dtype=self.kind)
                        mono = downmix(raw.reshape(-1, self.channels), self.centre)
                        if self.kind != "<f4":
                            mono /= 32768.0 if self.kind == "<i2" else 2147483648.0
                finally:
                    _call(self.reader, 4, (c_uint,), frames.value)
                self.mix.feed(self.resample.feed(mono))

        def close(self):
            if self.client:
                try:
                    _call(self.client, 11, ())
                except OSError:
                    pass
            _release(self.reader)
            _release(self.client)
            self.reader = self.client = None

    class Capture:
        """Liest den Ton der Wiedergabegeräte in einem eigenen Faden und hält ihn für die Aufnahme bereit."""

        def __init__(self):
            self.error, self.level = "", 0.0
            self._ends, self._lock = [], threading.Lock()
            self._halt = threading.Event()
            self._thread, self._fresh = None, True

        def start(self):
            """Den Lesefaden starten. Wartet nicht und wirft nicht: Bis die Geräte offen sind oder wenn Windows den
            Ton nicht hergibt, liefert take() Stille, und die Aufnahme läuft mit dem Mikrofon allein."""
            self._thread = threading.Thread(target=self._run, daemon=True, name="pcton")
            self._thread.start()

        def stop(self):
            self._halt.set()
            if self._thread is not None and self._thread is not threading.current_thread():
                self._thread.join(2)

        def take(self, n) -> np.ndarray:
            """n Werte (16 kHz) für genau jetzt; Stille, wenn der PC nichts abspielt."""
            out = np.zeros(n, np.float32)
            with self._lock:
                ends = list(self._ends)
            if self._fresh:                              # die Aufnahme beginnt mit dem ersten Block des Mikrofons
                self._fresh = False
                for end in ends:
                    end.mix.trim()
            for end in ends:
                out += end.mix.take(n)
            self.level = float(np.sqrt(np.mean(out * out))) if n else 0.0
            return out

        def _open(self, enum, only_ids=False):
            """Die Standardgeräte öffnen. only_ids: nur ihre Kennungen, um einen Wechsel zu bemerken."""
            ends, seen = [], []
            for role in _ROLES:
                device = c_void_p()
                try:
                    _call(enum, 4, (c_uint, c_uint, POINTER(c_void_p)), _RENDER, role, byref(device))
                    ident = _text(device.value, 5)
                    if ident not in seen:
                        if not only_ids:
                            ends.append(_Endpoint(device.value))
                        seen.append(ident)
                except OSError as e:
                    if not only_ids:
                        self.error = str(e)
                finally:
                    _release(device.value)
            return seen if only_ids else (ends, seen)

        def _run(self):
            ole = ctypes.windll.ole32
            hr = ole.CoInitializeEx(None, 0)
            enum, ends, ids, rounds, said = c_void_p(), [], [], 0, False
            try:
                hr2 = ole.CoCreateInstance(byref(_guid(_CLSID_ENUMERATOR)), None, _CLSCTX_ALL,
                                           byref(_guid(_IID_ENUMERATOR)), byref(enum))
                if hr2 < 0:
                    raise OSError(f"Windows-Audio nicht erreichbar: 0x{hr2 & 0xFFFFFFFF:08X}")
                while not self._halt.is_set():
                    if not ends:                     # am Anfang, nach einem Gerätewechsel, nach dem Abziehen
                        ends, ids = self._open(enum.value)
                        with self._lock:
                            self._ends = ends
                        if not ends:                 # kein Gerät: Die Aufnahme läuft mit dem Mikrofon; später wieder nachsehen
                            if not said:
                                log.info("Ton des PCs nicht verfügbar, Aufnahme nur mit Mikrofon: %s",
                                         self.error or "kein Wiedergabegerät")
                                said = True
                            self._halt.wait(1.0)
                            continue
                        self.error, said = "", False
                    if self._halt.wait(0.01):
                        break
                    rounds += 1
                    try:
                        for end in ends:
                            end.read()
                        if rounds % 200 or self._open(enum.value, only_ids=True) == ids:
                            continue                 # alle zwei Sekunden: Ist noch dasselbe Gerät Standard?
                        log.info("Ton des PCs: anderes Wiedergabegerät ist jetzt Standard, öffne neu")
                    except OSError as e:             # Gerät abgezogen oder abgeschaltet
                        log.info("Ton des PCs unterbrochen (%s), öffne neu", e)
                    with self._lock:
                        self._ends = []
                    for end in ends:
                        end.close()
                    ends = []
            except Exception as e:                   # die Aufnahme läuft in jedem Fall mit dem Mikrofon weiter
                self.error = str(e)
                log.info("Ton des PCs nicht verfügbar, Aufnahme nur mit Mikrofon: %s: %s", type(e).__name__, e)
            finally:
                with self._lock:
                    self._ends = []
                for end in ends:
                    end.close()
                _release(enum.value)
                if hr in (0, 1):
                    ole.CoUninitialize()
else:
    class Capture:
        """Platzhalter außerhalb von Windows."""
        error, level = "", 0.0

        def start(self):
            pass

        def stop(self):
            pass

        def take(self, n) -> np.ndarray:
            return np.zeros(n, np.float32)
