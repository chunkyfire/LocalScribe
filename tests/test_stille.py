"""Andere Töne stumm (diktat/stille.py) gegen nachgebildete Windows-Audiositzungen; läuft ohne Windows."""
import os
import pathlib
import sys
import tempfile
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from diktat import stille

failed = []


def check(name, ok):
    print(("OK   " if ok else "FAIL ") + name)
    if not ok:
        failed.append(name)


SESSIONS = []


def session(inst, sid, pid, muted=False):
    s = {"instance": inst, "session": sid, "pid": pid, "state": 1, "m": muted}
    SESSIONS.append(s)
    return s


def fake_visit(fn):
    for s in list(SESSIONS):
        fn({k: s[k] for k in ("instance", "session", "pid", "state")}, s)


stille.available = lambda: True
stille._visit = fake_visit
stille._muted = lambda v: v["m"]
stille._mute = lambda v, on: v.__setitem__("m", bool(on))


def settle(q):
    time.sleep(0.05)
    q.idle.wait(3)


path = pathlib.Path(tempfile.mkdtemp()) / "stumm.json"
video = session("i-video", "s-browser", 111)
before = session("i-musik", "s-musik", 222, muted=True)
own = session("i-selbst", "s-selbst", os.getpid())

q = stille.Quiet(path, guard=False)
settle(q)
q.set("diktat", True)
settle(q)
check("Video stumm während der Aufnahme", video["m"])
check("Eigene Töne bleiben hörbar", not own["m"])
check("Schon Stummes bleibt stumm", before["m"])
check("stumm.json nennt nur das Video", [e["instance"] for e in stille._read(path)] == ["i-video"])

late = session("i-neu", "s-neu", 333)
time.sleep(1.6)
check("Neue Tonquelle während der Aufnahme wird stumm", late["m"])
video["m"] = False                                  # Benutzer schaltet von Hand wieder laut
time.sleep(1.6)
check("Von Hand laut Geschaltetes wird nicht wieder stumm", not video["m"])
q.set("diktat", False)
settle(q)
check("Nach dem Stopp alles wie vorher", not video["m"] and not late["m"] and before["m"] and not own["m"])
check("stumm.json leer nach dem Stopp", stille._read(path) == [])

# zwei Gründe: erst wenn beide vorbei sind, wird aufgehoben
q.set("diktat", True); q.set("aufnahme", True); settle(q)
q.set("diktat", False); settle(q)
check("Zweiter Grund hält stumm", video["m"])
q.set("aufnahme", False); settle(q)
check("Beide vorbei: laut", not video["m"])

# Absturz: Der Prozess ist weg, stumm.json bleibt; restore (Wächter oder nächster Start) hebt auf
q2 = stille.Quiet(path, guard=False)
q2.set("diktat", True); settle(q2)
check("Vor dem Absturz stumm", video["m"])
q2.reasons.clear()                                  # Prozess „stirbt“: nichts mehr aufgehoben
check("Absturz: restore hebt auf", stille.restore(path) >= 1 and not video["m"] and not late["m"])
check("Absturz: schon Stummes bleibt stumm", before["m"])
check("Absturz: Datei danach leer", stille._read(path) == [])

# Programm während der Aufnahme beendet: Eintrag bleibt, neue Sitzung desselben Programms wird später laut
q3 = stille.Quiet(path, guard=False)
q3.set("diktat", True); settle(q3)
SESSIONS.remove(video)
q3.set("diktat", False); settle(q3)
check("Beendetes Programm bleibt vermerkt", [e["instance"] for e in stille._read(path)] == ["i-video"])
again = session("i-video-2", "s-browser", 444, muted=True)   # Windows gibt die Stummschaltung mit
q4 = stille.Quiet(path, guard=False)                 # nächster Start
settle(q4)
check("Neu gestartetes Programm wird beim nächsten Start laut", not again["m"])
check("Datei danach leer", stille._read(path) == [])

# close() beim Beenden mitten in der Aufnahme
q4.set("aufnahme", True); settle(q4)
check("Vor dem Beenden stumm", again["m"])
q4.close()
check("Beenden hebt auf", not again["m"])

print("FEHLER:", failed if failed else "keine")
sys.exit(1 if failed else 0)
