"""Andere Töne stumm, solange LocalScribe aufnimmt.

Windows führt für jedes Programm, das Ton ausgibt, eine Audiositzung mit eigenem Stummschalter (dieselben Schalter
wie im Lautstärkemixer). Beginnt eine Aufnahme, schaltet LocalScribe auf jedem Wiedergabegerät jede Sitzung stumm,
die nicht schon stumm ist und nicht zu LocalScribe gehört; Sitzungen, die während der Aufnahme dazukommen, ebenso.
Nach dem Stopp hebt es genau diese Stummschaltungen wieder auf; was vorher schon stumm war, bleibt stumm. Die
eigenen Töne von LocalScribe laufen weiter, die Lautstärke wird nicht angefasst.

Gegen Absturz und Abbruch: Bevor eine Sitzung stumm wird, steht sie in stumm.json. Ein kleiner Wächterprozess
(dieselbe LocalScribe.exe mit --stumm-waechter, ohne Fenster, ohne Qt und ohne Modell) wartet auf das Ende von
LocalScribe und hebt dann auf, was in der Datei steht. Der nächste Start räumt ebenso auf. Ist eine Sitzung beim
Aufräumen schon weg (Programm beendet), bleibt ihr Eintrag zwei Tage stehen und wird aufgehoben, sobald dasselbe
Programm wieder Ton ausgibt, denn Windows merkt sich die Stummschaltung je Programm. Solange etwas aussteht, sieht
LocalScribe deshalb alle paar Sekunden nach, nicht erst beim nächsten Start.

Bewusst nur ctypes und die Standardbibliothek: Der Wächter soll schnell starten und wenig Speicher brauchen.
"""
import json
import logging
import os
import queue
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

log = logging.getLogger("diktat")
FLAG = "--stumm-waechter"
KEEP = 2 * 86400            # so lange wartet ein Eintrag auf ein Programm, das gerade nicht läuft
SOON, SELDOM = 3.0, 20.0    # Abstand, in dem danach gesehen wird: gleich nach dem Diktat und später

_CLSID_ENUMERATOR = "BCDE0395-E52F-467C-8E3D-C4579291692E"
_IID_ENUMERATOR = "A95664D2-9614-4F35-A746-DE8DB63617E6"
_IID_MANAGER2 = "77AA99A0-1BD6-484F-8BC7-2C654C9A9B6F"
_IID_CONTROL2 = "BFB7FF88-7239-4FC9-8FA2-07C950BE9C6D"
_IID_VOLUME = "87CE5498-68D6-44E5-9215-6DA47EF883D8"
_CLSCTX_ALL = 23
_RENDER, _ACTIVE = 0, 1
_EXPIRED = 2


def available() -> bool:
    return os.name == "nt"


# ---------- Windows Core Audio über ctypes ----------
if available():
    import ctypes
    from ctypes import POINTER, byref, c_int, c_uint, c_void_p

    class _GUID(ctypes.Structure):
        _fields_ = [("data", ctypes.c_ubyte * 16)]

    def _guid(text):
        g = _GUID()
        ctypes.memmove(byref(g), uuid.UUID(text).bytes_le, 16)
        return g

    def _fn(ptr, index, restype, argtypes):
        table = ctypes.cast(c_void_p(ptr), POINTER(POINTER(c_void_p)))[0]
        return ctypes.WINFUNCTYPE(restype, c_void_p, *argtypes)(table[index])

    def _call(ptr, index, argtypes, *args):
        hr = _fn(ptr, index, ctypes.c_long, argtypes)(ptr, *args)
        if hr < 0:
            raise OSError(f"Windows-Audio: Fehler 0x{hr & 0xFFFFFFFF:08X}")
        return hr

    def _release(ptr):
        if ptr:
            _fn(ptr, 2, ctypes.c_ulong, ())(ptr)

    def _query(ptr, iid):
        out = c_void_p()
        _call(ptr, 0, (POINTER(_GUID), POINTER(c_void_p)), byref(_guid(iid)), byref(out))
        return out.value

    def _text(ptr, index):
        out = c_void_p()
        _call(ptr, index, (POINTER(c_void_p),), byref(out))
        try:
            return ctypes.wstring_at(out.value) if out.value else ""
        finally:
            ctypes.windll.ole32.CoTaskMemFree(out)

    def _visit(fn):
        """fn(info, volume) für jede Audiositzung jedes aktiven Wiedergabegeräts. info: instance, session, pid, state.
        volume ist ein ISimpleAudioVolume, das nach fn wieder freigegeben wird."""
        ole = ctypes.windll.ole32
        hr = ole.CoInitializeEx(None, 0)             # eigene Fäden: MTA; im Qt-Faden gilt dessen Wohnung weiter
        enum = c_void_p()
        try:
            hr2 = ole.CoCreateInstance(byref(_guid(_CLSID_ENUMERATOR)), None, _CLSCTX_ALL,
                                       byref(_guid(_IID_ENUMERATOR)), byref(enum))
            if hr2 < 0:
                raise OSError(f"Windows-Audio nicht erreichbar: 0x{hr2 & 0xFFFFFFFF:08X}")
            devices = c_void_p()
            _call(enum.value, 3, (c_uint, c_uint, POINTER(c_void_p)), _RENDER, _ACTIVE, byref(devices))
            try:
                count = c_uint()
                _call(devices.value, 3, (POINTER(c_uint),), byref(count))
                for i in range(count.value):
                    device = c_void_p()
                    try:
                        _call(devices.value, 4, (c_uint, POINTER(c_void_p)), i, byref(device))
                        _visit_device(device.value, fn)
                    except OSError as e:
                        log.debug("Wiedergabegerät %d übersprungen: %s", i, e)
                    finally:
                        _release(device.value)
            finally:
                _release(devices.value)
        finally:
            _release(enum.value)
            if hr in (0, 1):
                ole.CoUninitialize()

    def _visit_device(device, fn):
        manager, sessions = c_void_p(), c_void_p()
        _call(device, 3, (POINTER(_GUID), c_uint, c_void_p, POINTER(c_void_p)),
              byref(_guid(_IID_MANAGER2)), _CLSCTX_ALL, None, byref(manager))
        try:
            _call(manager.value, 5, (POINTER(c_void_p),), byref(sessions))
            try:
                count = c_int()
                _call(sessions.value, 3, (POINTER(c_int),), byref(count))
                for i in range(count.value):
                    control, control2, volume = c_void_p(), None, None
                    try:
                        _call(sessions.value, 4, (c_int, POINTER(c_void_p)), i, byref(control))
                        control2 = _query(control.value, _IID_CONTROL2)
                        volume = _query(control.value, _IID_VOLUME)
                        state, pid = c_int(), c_uint()
                        _call(control.value, 3, (POINTER(c_int),), byref(state))
                        _call(control2, 14, (POINTER(c_uint),), byref(pid))
                        info = {"instance": _text(control2, 13), "session": _text(control2, 12),
                                "pid": pid.value, "state": state.value}
                        fn(info, volume)
                    except OSError as e:
                        log.debug("Audiositzung übersprungen: %s", e)
                    finally:
                        _release(volume)
                        _release(control2)
                        _release(control.value)
            finally:
                _release(sessions.value)
        finally:
            _release(manager.value)

    def _muted(volume) -> bool:
        out = c_int()
        _call(volume, 6, (POINTER(c_int),), byref(out))
        return bool(out.value)

    def _mute(volume, on: bool):
        _call(volume, 5, (c_int, c_void_p), 1 if on else 0, None)


# ---------- Datei mit den stumm geschalteten Sitzungen ----------
def _read(path: Path) -> list:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return [e for e in data if isinstance(e, dict) and e.get("session")] if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _write(path: Path, entries: list):
    path = Path(path)
    try:
        if not entries:
            if path.exists():
                path.write_text("[]", encoding="utf-8")      # leeren statt löschen: Löschen ist nicht überall erlaubt
            return
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, path)
    except OSError as e:
        log.warning("stumm.json nicht schreibbar: %s", e)


def _unmute(path: Path, entries: list, only=None, loose=True) -> int:
    """Die Einträge aufheben. Eine Sitzung, die noch läuft, wird aufgehoben, wenn sie stumm ist. Ist sie weg, wird
    eine stumme Sitzung desselben Programms aufgehoben (Windows gibt einem neu gestarteten Programm die gemerkte
    Stummschaltung mit); findet sich keine, bleibt der Eintrag bis KEEP in der Datei. Gibt die Zahl zurück."""
    live = {}

    def look(info, volume):
        if only is None or info["pid"] in only:
            live[info["instance"]] = dict(info, muted=_muted(volume))
    _visit(look)
    plan, left = set(), []
    for e in entries:
        if e.get("instance") in live:
            if live[e["instance"]]["muted"]:
                plan.add(e["instance"])
            continue
        same = [i for i, x in live.items() if loose and x["session"] == e.get("session") and x["muted"]
                and i not in {y.get("instance") for y in entries}]
        if same:
            plan.update(same)
        else:
            left.append(e)
    done = 0

    def act(info, volume):
        nonlocal done
        if info["instance"] in plan and _muted(volume):
            _mute(volume, False)
            done += 1
    if plan:
        _visit(act)
    now = time.time()
    rest = [e for e in _read(path) if not any(e == x for x in entries)]        # was inzwischen dazukam
    _write(path, rest + [e for e in left if now - float(e.get("since") or now) < KEEP])
    return done


def restore(path: Path, only=None) -> int:
    """Alles aufheben, was in der Datei steht (nach einem Absturz, beim Start, im Wächter)."""
    entries = _read(path)
    if not entries or not available():
        return 0
    try:
        return _unmute(path, entries, only)
    except OSError as e:
        log.warning("Stummschaltung nicht aufzuheben: %s", e)
        return 0


# ---------- Wächter ----------
def guard(parent: int, path: str):
    """Im eigenen Prozess: warten, bis LocalScribe endet, dann aufheben, was noch stumm ist."""
    if available():
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = ctypes.c_void_p
        k.WaitForSingleObject.argtypes = (ctypes.c_void_p, ctypes.c_uint)
        k.CloseHandle.argtypes = (ctypes.c_void_p,)
        handle = k.OpenProcess(0x00100000, False, int(parent))          # SYNCHRONIZE
        if handle:
            k.WaitForSingleObject(handle, 0xFFFFFFFF)
            k.CloseHandle(handle)
        time.sleep(0.3)
        restore(Path(path))


def _start_guard(path: Path):
    if getattr(sys, "frozen", False):
        args = [sys.executable, FLAG, str(os.getpid()), str(path)]
    else:
        root = str(Path(__file__).resolve().parent.parent)
        code = f"import sys; sys.path.insert(0, {root!r}); from diktat import stille; stille.guard(*sys.argv[1:])"
        exe = Path(sys.executable)
        exe = exe.with_name("python.exe") if exe.name.lower() == "pythonw.exe" and exe.with_name("python.exe").exists() else exe
        args = [str(exe), "-c", code, str(os.getpid()), str(path)]
    return subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            close_fds=True, creationflags=0x08000000 | 0x00000200)   # kein Fenster, eigene Gruppe


# ---------- im laufenden LocalScribe ----------
class Quiet:
    """Schaltet andere Töne stumm, solange mindestens ein Grund („diktat“, „aufnahme“) besteht.
    Alle Windows-Aufrufe laufen in einem eigenen Faden: Start und Stopp einer Aufnahme warten nicht darauf."""

    def __init__(self, path: Path, only=None, guard=True):
        self.path = Path(path)
        self.only = only                 # nur für Tests: nur Sitzungen dieser Prozesse anfassen
        self.reasons = set()
        self.muted = []                  # Einträge, wie sie in stumm.json stehen
        self.seen = set()                # Instanzen, die in dieser Aufnahme schon geprüft sind
        self.late = 0.0                  # Sekunden bis zum nächsten Blick auf Einträge, deren Programm weg war; 0 = keine
        self.watch = guard
        self.guard = None
        self.jobs = queue.Queue()
        self.idle = threading.Event()
        self.idle.set()
        if available():
            threading.Thread(target=self._run, daemon=True, name="stille").start()
            self.jobs.put("restore")     # Reste eines Absturzes aufheben

    def set(self, reason: str, on: bool):
        if on:
            self.reasons.add(reason)
        else:
            self.reasons.discard(reason)
        if available():
            self.idle.clear()
            self.jobs.put("change")

    def close(self, wait=2.0):
        """Beim Beenden: alles aufheben und kurz darauf warten."""
        self.reasons.clear()
        if available():
            self.idle.clear()
            self.jobs.put("change")
            self.idle.wait(wait)

    def _run(self):
        while True:
            try:
                job = self.jobs.get(timeout=1.0 if self.reasons else self.late or None)
            except queue.Empty:
                job = "tick" if self.reasons else "late"
            try:
                if job in ("restore", "late"):
                    n = restore(self.path, self.only)
                    if n:
                        log.info("Stummschaltung nachträglich aufgehoben: %d Sitzung(en)", n)
                    self.late = min(SELDOM, max(SOON, self.late * 1.5)) if _read(self.path) else 0.0
                elif self.reasons:
                    self._mute_new()
                elif self.muted or self.seen:
                    self._undo()
            except Exception:
                log.exception("Andere Töne stumm schalten fehlgeschlagen")
            if self.jobs.empty():
                self.idle.set()

    def _mute_new(self):
        if self.watch and (self.guard is None or self.guard.poll() is not None):
            try:
                self.guard = _start_guard(self.path)
            except OSError as e:
                log.warning("Wächter für die Stummschaltung nicht gestartet: %s", e)
                self.guard = False
        me = os.getpid()

        def visit(info, volume):
            inst = info["instance"]
            if inst in self.seen:
                return
            self.seen.add(inst)
            if info["pid"] == me or info["state"] == _EXPIRED:
                return
            if self.only is not None and info["pid"] not in self.only:
                return
            if _muted(volume):
                return                                   # war schon stumm: bleibt so, wird nicht angefasst
            entry = {"instance": inst, "session": info["session"], "since": time.time()}
            self.muted.append(entry)
            _write(self.path, _read(self.path) + [entry])  # erst aufschreiben, dann stumm schalten
            try:
                _mute(volume, True)
            except OSError:
                self.muted.remove(entry)
                _write(self.path, [e for e in _read(self.path) if e.get("instance") != inst])
                raise
        _visit(visit)

    def _undo(self):
        mine, self.muted, self.seen = self.muted, [], set()
        if mine:
            _unmute(self.path, mine, self.only, loose=False)
            self.late = SOON if _read(self.path) else 0.0
