"""Aus Verbesserungen lernen: Berichtigt man im eingefügten Text ein Wort, merkt LocalScribe es sich.

Ablauf: Nach dem Einfügen eines Diktats liest LocalScribe das Feld, in dem der Cursor steht, über die
Bedienungshilfen von Windows (UI Automation), sucht darin den eben eingefügten Text und sieht anderthalb Minuten
lang alle anderthalb Sekunden nach, ob sich diese Stelle geändert hat. Steht eine Änderung drei Sekunden still,
wird sie mit dem Eingefügten verglichen. Gelernt wird nur ein Wort, das ähnlich klingt wie das, was dastand
(training.learn): Umformulieren, Ergänzen und Löschen lehren nichts.

Was nie geschieht: Der gelesene Text wird nicht gespeichert, nicht protokolliert und verlässt den Rechner nicht;
er liegt nur für den Vergleich im Arbeitsspeicher. Kennwortfelder und die eigenen Fenster werden nicht gelesen.
Ein Wort, das die Namenserkennung (schutz.py) für einen Namen hält, wird nicht gelernt. Findet sich der eingefügte
Text im Feld nicht wieder (Programm ohne Bedienungshilfen, sehr langes Dokument), wird nichts beobachtet.

Gelernt wird in die Einstellungen des Profils: eine Fehlschreibung ins Wörterbuch, ein neuer Begriff in den eigenen
Wortschatz, und was nur der Zusammenhang klärt (ein echtes Wort statt eines anderen), als Berichtigung für die
Fachkorrektur. apply() gibt zurück, was es eingetragen hat; undo() nimmt genau das wieder heraus.
"""
import logging
import os
import queue
import threading
import time

from . import fach, training

log = logging.getLogger("diktat")
DELAY = 0.7         # so lange nach Strg+V, bis der Text im Feld steht
POLL = 1.5
STABLE = 2          # so viele gleiche Lesungen hintereinander, bevor verglichen wird
WATCH = 90.0
LIMIT = 60000       # mehr Zeichen werden aus einem Feld nicht gelesen
MOST = 4            # mehr Berichtigungen in einem Diktat sind ein Umschreiben, kein Berichtigen


def available() -> bool:
    return os.name == "nt"


# ---------- Vergleich (ohne Windows prüfbar) ----------
def clean(text: str) -> str:
    return (text or "").replace("\r\n", "\n").replace("\r", "\n").replace(" ", " ").replace("​", "")


class Track:
    """Die Stelle des eingefügten Textes in einem Feld: was davor und dahinter steht, bleibt der Anker."""

    def __init__(self, pasted: str):
        self.pasted = clean(pasted).strip()
        self.before = self.after = ""

    def anchor(self, text: str) -> bool:
        text = clean(text)
        at = text.rfind(self.pasted) if len(self.pasted) >= 3 else -1
        if at < 0:
            return False
        self.before, self.after = text[:at], text[at + len(self.pasted):]
        return True

    def middle(self, text: str):
        """Was jetzt an der Stelle steht. None: Die Anker stimmen nicht mehr. "": gerade nicht vergleichbar."""
        text = clean(text)
        if len(text) < len(self.before) + len(self.after) or not text.startswith(self.before) \
                or not text.endswith(self.after):
            return None
        mid = text[len(self.before):len(text) - len(self.after)]
        if abs(len(mid) - len(self.pasted)) > max(30, 0.3 * len(self.pasted)):
            return ""                               # es wird weitergeschrieben oder gelöscht: kein Berichtigen
        return mid


def _same_stem(a: str, b: str) -> bool:
    """Nur gebeugt oder abgeleitet (Patient/Patientin, einem/einen)? Das ist Umformulieren."""
    a, b = a.lower(), b.lower()
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n >= max(3, min(len(a), len(b)) - 2)


def _names(text: str) -> list:
    """Stellen, die die Namenserkennung für Namen hält; das Erkennungsmodell nur, wenn es schon geladen ist."""
    try:
        from . import schutz
        return [(a, b) for a, b, kind in schutz.find(text, model=schutz._session is not None) if kind == "NAME"]
    except Exception:
        log.debug("Namenserkennung für das Lernen nicht nutzbar", exc_info=True)
        return []


def pairs(original: str, edited: str):
    """(gelernt, offen) wie training.learn, aber vorsichtiger, weil niemand gefragt wird."""
    original, edited = clean(original).strip(), clean(edited).strip()
    if not edited or edited == original:
        return [], []
    a, b = training.TOKEN.findall(original.lower()), training.TOKEN.findall(edited.lower())
    if not a or not b:
        return [], []
    import difflib
    same = sum(m.size for m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks())
    if same < 0.7 * max(len(a), len(b)) and len(a) - same > 2:
        return [], []                               # zu viel geändert: umgeschrieben
    read, learned, open_ = training.learn(edited, original)
    if not read or len(learned) + len(open_) > MOST:
        return [], []
    spans = _names(edited)

    def named(word):
        at = edited.find(word)
        return at >= 0 and any(s <= at < e or s < at + len(word) <= e for s, e in spans)
    learned = [(w, r) for w, r in learned if not named(r)]
    open_ = [(w, r) for w, r in open_ if not named(r) and not _same_stem(w, r)]
    return learned, open_


# ---------- Eintragen und Zurücknehmen ----------
def _known(word: str) -> bool:
    low = word.lower()
    from . import alltag
    return low in fach.load()[0] or low in fach.near()[0] or low in alltag.words()


def apply(cfg: dict, learned, open_) -> dict:
    """Trägt das Gelernte in die Einstellungen ein. Gibt zurück, was sich geändert hat (für undo und die Anzeige)."""
    rec = {"dictionary": [], "vocabulary": [], "corrections": [], "shown": []}
    data = dict(cfg.get("dictionary") or {})
    vocab = list(cfg.get("vocabulary") or [])
    have = {v.lower() for v in vocab}
    for wrong, right in learned:
        if data.get(wrong) != right:
            rec["dictionary"].append([wrong, right, data.get(wrong)])
            data[wrong] = right
            rec["shown"].append((wrong, right))
    for wrong, right in list(learned) + list(open_):
        # ein neuer Begriff (kein Alltagswort, kein Fachbegriff der App) kommt in den eigenen Wortschatz:
        # Dann bevorzugt ihn schon die Erkennung
        if len(right) >= 4 and right.isalpha() and right.lower() not in have and not _known(right):
            vocab.append(right)
            have.add(right.lower())
            rec["vocabulary"].append(right)
            if (wrong, right) not in rec["shown"]:
                rec["shown"].append((wrong, right))
    memory = [list(x) for x in cfg.get("corrections") or []]
    for wrong, right in open_:
        if [wrong, right] not in memory:
            memory.append([wrong, right])
            rec["corrections"].append([wrong, right])
            if (wrong, right) not in rec["shown"]:
                rec["shown"].append((wrong, right))
    if rec["dictionary"]:
        cfg["dictionary"] = data
    if rec["vocabulary"]:
        cfg["vocabulary"] = vocab
    if rec["corrections"]:
        cfg["corrections"] = memory[-200:]
    return rec


def undo(cfg: dict, rec: dict):
    data = dict(cfg.get("dictionary") or {})
    for wrong, right, old in rec.get("dictionary", []):
        if data.get(wrong) == right:
            if old is None:
                data.pop(wrong, None)
            else:
                data[wrong] = old
    cfg["dictionary"] = data
    gone = {v.lower() for v in rec.get("vocabulary", [])}
    cfg["vocabulary"] = [v for v in cfg.get("vocabulary") or [] if v.lower() not in gone]
    drop = [list(x) for x in rec.get("corrections", [])]
    cfg["corrections"] = [list(x) for x in cfg.get("corrections") or [] if list(x) not in drop]


# ---------- Feld lesen: Windows UI Automation über ctypes ----------
_CLSID_UIA = "FF48DBA4-60EF-4201-AA87-54103EEF594E"
_IID_UIA = "30CBE57D-D9D0-452A-AB13-7AC5AC4825EE"
_IID_VALUE = "A94CD8B1-0844-4CD6-9D2D-640537AB39E9"
_IID_TEXT = "32EBA289-3583-42C9-9C59-3B6D9A1E9B6A"
_VALUE, _TEXT = 10002, 10014


class Reader:
    """Liest Textfelder anderer Programme. Alle Aufrufe aus demselben Faden."""

    def __init__(self):
        import ctypes
        from .stille import _guid
        self.c = ctypes
        ctypes.windll.ole32.CoInitializeEx(None, 0)
        self.uia = ctypes.c_void_p()
        hr = ctypes.windll.ole32.CoCreateInstance(ctypes.byref(_guid(_CLSID_UIA)), None, 1,
                                                  ctypes.byref(_guid(_IID_UIA)), ctypes.byref(self.uia))
        if hr < 0 or not self.uia.value:
            raise OSError(f"UI Automation nicht erreichbar: 0x{hr & 0xFFFFFFFF:08X}")

    def _out(self, ptr, index, *args, types=()):
        from .stille import _call
        out = self.c.c_void_p()
        _call(ptr, index, tuple(types) + (self.c.POINTER(self.c.c_void_p),), *args, self.c.byref(out))
        return out.value

    def _int(self, ptr, index) -> int:
        from .stille import _call
        out = self.c.c_int()
        _call(ptr, index, (self.c.POINTER(self.c.c_int),), self.c.byref(out))
        return out.value

    def _bstr(self, ptr) -> str:
        if not ptr:
            return ""
        try:
            return self.c.wstring_at(ptr)
        finally:
            free = self.c.windll.oleaut32.SysFreeString
            free.argtypes = (self.c.c_void_p,)
            free(ptr)

    def focused(self):
        """Das Feld mit dem Cursor, oder None (eigenes Fenster, Kennwortfeld, nichts)."""
        return self._usable(self._out(self.uia.value, 8))

    def from_handle(self, hwnd):
        return self._usable(self._out(self.uia.value, 6, self.c.c_void_p(hwnd), types=(self.c.c_void_p,)), own=True)

    def _usable(self, element, own=False):
        if not element:
            return None
        try:
            if (self._int(element, 20) == os.getpid() and not own) or self._int(element, 35):
                self.release(element)
                return None
        except OSError:
            self.release(element)
            return None
        return element

    def release(self, element):
        from .stille import _release
        _release(element)

    def text(self, element):
        """Der Text des Felds (höchstens LIMIT Zeichen) oder None."""
        from .stille import _query, _release
        c = self.c
        for pattern, iid in ((_TEXT, _IID_TEXT), (_VALUE, _IID_VALUE)):
            raw = face = rng = None
            try:
                raw = self._out(element, 16, pattern, types=(c.c_int,))
                if not raw:
                    continue
                face = _query(raw, iid)
                if pattern == _TEXT:
                    rng = self._out(face, 7)
                    if rng:
                        return self._bstr(self._out(rng, 12, LIMIT, types=(c.c_int,)))
                else:
                    return self._bstr(self._out(face, 4))
            except OSError:
                continue
            finally:
                for p in (rng, face, raw):
                    if p:
                        _release(p)
        return None


# ---------- Beobachten ----------
class Watcher:
    """Beobachtet das Feld nach einem eingefügten Diktat. on_result(Nummer, gelernt, offen) kommt aus dem
    eigenen Faden; der Aufrufer bringt es in seinen Faden. Jede Meldung nennt den ganzen Stand zu diesem Diktat."""

    def __init__(self, on_result, reader=None, delay=DELAY, poll=POLL):
        self.on_result = on_result
        self.make = reader
        self.delay, self.poll = delay, poll
        self.jobs = queue.Queue()
        self.count = 0
        self.idle = threading.Event()
        self.idle.set()
        if reader is not None or available():
            threading.Thread(target=self._run, daemon=True, name="nachlernen").start()

    def start(self, text: str) -> int:
        self.count += 1
        self.idle.clear()
        self.jobs.put(("start", self.count, text))
        return self.count

    def flush(self):
        """Gleich beginnt das nächste Diktat: einmal noch nachsehen, dann aufhören."""
        self.jobs.put(("flush",))

    def stop(self):
        self.jobs.put(("stop",))

    def _run(self):
        reader, w = None, None

        def end():
            nonlocal w
            if w and reader:
                reader.release(w["el"])
            w = None

        def judge(mid):
            if mid and mid != w["judged"]:
                w["judged"] = mid
                result = pairs(w["track"].pasted, mid)
                if result != w["sent"]:
                    w["sent"] = result
                    self.on_result(w["id"], result[0], result[1])

        while True:
            try:
                job = self.jobs.get(timeout=self.poll if w else None)
            except queue.Empty:
                job = ("tick",)
            try:
                if reader is None:
                    reader = self.make() if self.make else Reader()
                if job[0] == "start":
                    end()
                    time.sleep(self.delay)
                    el = reader.focused()
                    track = Track(job[2])
                    if el and track.anchor(reader.text(el) or ""):
                        w = {"id": job[1], "el": el, "track": track, "last": track.pasted, "same": 0, "fails": 0,
                             "judged": track.pasted, "sent": ([], []), "until": time.time() + WATCH}
                    elif el:
                        reader.release(el)
                elif job[0] == "stop":
                    end()
                elif w:
                    text = reader.text(w["el"])
                    mid = w["track"].middle(text) if text is not None else None
                    if job[0] == "flush":
                        judge(mid)
                        end()
                    elif mid is None:
                        w["fails"] += 1
                        if w["fails"] >= 3:
                            end()
                    else:
                        w["fails"] = 0
                        if mid == w["last"]:
                            w["same"] += 1
                            if w["same"] >= STABLE:
                                judge(mid)
                        elif mid:
                            w["last"], w["same"] = mid, 0
                        if w and time.time() > w["until"]:
                            end()
            except Exception:
                log.debug("Beobachten des Felds abgebrochen", exc_info=True)   # nie der gelesene Text
                w = None
            if w is None and self.jobs.empty():
                self.idle.set()
