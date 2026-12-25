"""Was nicht verloren gehen darf und was nicht hängen bleiben darf. Läuft ohne Windows und ohne Netz (Daten in einem
Wegwerf-Ordner): beschädigte und gesperrte Einstellungen, Diktat trotz gescheitertem Speichern, Textbausteine in der
Aufnahme, Stummschaltung, Löschen schreibgeschützter Ordner, Verbindungsabbrüche, Handy-Server."""
import json
import logging
import os
import pathlib
import queue
import shutil
import socket
import ssl
import sys
import tempfile
import threading
import time
import types
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
TMP = pathlib.Path(tempfile.mkdtemp())
os.environ["LOCALAPPDATA"] = str(TMP / "lokal")
os.environ["APPDATA"] = str(TMP / "roaming")
if os.name != "nt":                      # auf anderen Systemen fehlen Mikrofon und Windows-Anbindung
    sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
    fake = types.ModuleType("diktat.winio")
    fake.__getattr__ = lambda name: (lambda *a, **k: None)
    sys.modules["diktat.winio"] = fake
from diktat import app, config, engine, handy, haus, llm, longform, pflege, stille, visite  # noqa: E402

config.DIR = TMP / "daten"
config.FILE, config.LOG = config.DIR / "config.json", config.DIR / "diktat.log"
config.DIR.mkdir(parents=True)
failed = []
logging.getLogger().addHandler(logging.NullHandler())


def check(name, ok, *extra):
    print(("OK   " if ok else "FAIL ") + name, *([] if ok else extra), flush=True)
    if not ok:
        failed.append(name)


# ---------- Einstellungen ----------
cfg = config.load()
cfg["dictionary"] = {"Riba": "RIVA"}
config.save(cfg)
check("Erster Start: keine Kopie, keine beschädigte Datei", not (config.DIR / config.GOOD).exists()
      and not (config.DIR / config.BROKEN).exists())
cfg = config.load()
check("Start legt eine Kopie der lesbaren Einstellungen an",
      json.loads((config.DIR / config.GOOD).read_text(encoding="utf-8"))["dictionary"] == {"Riba": "RIVA"})
for name, body in (("leer", b""), ("halb", config.FILE.read_bytes()[:400]), ("Nullen", b"\0" * 900), ("keine Einstellungen", b"[1, 2]")):
    config.FILE.write_bytes(body)
    cfg = config.load()
    check(f"config.json {name}: Wörterbuch vom letzten Start gilt", cfg["dictionary"] == {"Riba": "RIVA"}, cfg["dictionary"])
    check(f"config.json {name}: beschädigte Datei bleibt daneben, die neue ist heil",
          (config.DIR / config.BROKEN).read_bytes() == body
          and json.loads(config.FILE.read_text(encoding="utf-8"))["dictionary"] == {"Riba": "RIVA"})
(config.DIR / config.GOOD).unlink()
backup = config.backup("vor-2.5.0")
config.FILE.write_bytes(b"{")
cfg = config.load()
check("Ohne Kopie gilt die neueste Sicherung", backup is not None and cfg["dictionary"] == {"Riba": "RIVA"})

real = pathlib.Path.read_bytes
held = {"n": 3}


def busy(self):
    if self == config.FILE and held["n"]:
        held["n"] -= 1
        raise PermissionError(13, "gesperrt")
    return real(self)


cfg["dictionary"]["Trimbo"] = "Trimbow"
config.save(cfg)
pathlib.Path.read_bytes = busy
cfg = config.load()
check("Kurz gesperrt: noch einmal versucht, nichts verloren", cfg["dictionary"] == {"Riba": "RIVA", "Trimbo": "Trimbow"}, cfg["dictionary"])
held["n"] = 99
cfg = config.load()
before = real(config.FILE)
check("Länger gesperrt: der Start schreibt nichts, es gilt die Kopie",
      json.loads(before)["dictionary"].get("Trimbo") == "Trimbow" and "Riba" in cfg["dictionary"])
held["n"] = 0
pathlib.Path.read_bytes = real
config.save(cfg)
check("Vor dem ersten Schreiben danach liegt die ungelesene Datei als Kopie da", (config.DIR / config.BROKEN).read_bytes() == before)
stamp = config.FILE.stat().st_mtime_ns
config.load(write=False)
check("Nur lesen ändert die Datei nicht", config.FILE.stat().st_mtime_ns == stamp)

replace, calls = os.replace, {"n": 2}


def held_replace(a, b):
    if calls["n"]:
        calls["n"] -= 1
        raise PermissionError(13, "gesperrt")
    return replace(a, b)


config.os.replace = held_replace
cfg["dictionary"]["Lipaze"] = "Lipase"
config.save(cfg)
check("Speichern wartet, wenn ein Virenscanner die Datei kurz festhält",
      json.loads(config.FILE.read_text(encoding="utf-8"))["dictionary"].get("Lipaze") == "Lipase" and not calls["n"])
calls["n"] = 99
began = time.time()
try:
    config._write(TMP / "netz" / "profil.json", {"a": 1})
    raised = False
except PermissionError:
    raised = True
check("Außerhalb des Datenordners (Netzlaufwerk) wird nicht gewartet", raised and time.time() - began < 0.05)
config.os.replace = replace


def both(k):
    for i in range(25):
        cfg["dictionary"] = {**cfg["dictionary"], f"w{k}": str(i)}
        config.save(cfg)


threads = [threading.Thread(target=both, args=(k,)) for k in range(4)]
[t.start() for t in threads]
[t.join() for t in threads]
check("Vier Fäden speichern gleichzeitig: Datei heil", isinstance(json.loads(config.FILE.read_text(encoding="utf-8")), dict))

# Profil am Programmordner: gerade nicht lesbar heißt nicht verschwunden
config.PROFILE_ROOT = TMP / "programm" / "profile"
config.profile_create("Station 3", cfg)
config.profile_use(cfg, "Station 3")
file = config.PROFILE_ROOT / "Station 3" / config.PROFILE_FILE
good = file.read_bytes()
file.write_bytes(b"")
cfg = config.load()
check("Profildatei nicht lesbar: Profil bleibt gewählt, die Kopie gilt",
      config.ACTIVE == "Station 3" and cfg["dictionary"].get("Riba") == "RIVA", config.ACTIVE)
file.write_bytes(good)

# ---------- Löschen ----------
folder = config.PROFILE_ROOT / "Station 3"
if os.name == "nt":
    import ctypes
    for d in (folder,):
        ctypes.windll.kernel32.SetFileAttributesW(str(d), 0x11)          # Ordner, schreibgeschützt: so setzt es OneDrive
kept = config.profile_delete(cfg, "Station 3")
check("Profil in einem schreibgeschützten Ordner lässt sich löschen", not folder.exists() and kept.exists())
prog = TMP / "app"
for v in ("1.0.0", "1.1.0.weg", "2.0.0"):
    deep = prog / "fassungen" / v / "_internal" / "av"
    deep.mkdir(parents=True)
    (deep / "x.txt").write_text("x")
    (prog / "fassungen" / v / "LocalScribe.exe").write_text("x")
    (prog / "fassungen" / v / ".vollstaendig").write_text(v)
    if os.name == "nt":
        for d in (deep, deep.parent, deep.parent.parent):
            ctypes.windll.kernel32.SetFileAttributesW(str(d), 0x11)
(prog / "aktuell.txt").write_text("2.0.0")
pflege.tidy(prog)
check("Alte Fassungen verschwinden ganz, auch schreibgeschützte Ordner",
      sorted(p.name for p in (prog / "fassungen").iterdir()) == ["2.0.0"], sorted(p.name for p in (prog / "fassungen").iterdir()))

# ---------- Diktat geht hinaus, auch wenn Beiwerk scheitert ----------
results = queue.Queue()
stub = types.SimpleNamespace(jobs=queue.Queue(), cfg=dict(config.DEFAULTS, learn_terms=True, learned=[]),
                             transcriber=types.SimpleNamespace(transcribe=lambda audio: "Der Patient hat Dyspnoe."),
                             sig_result=types.SimpleNamespace(emit=results.put))
threading.Thread(target=app.Diktat._worker, args=(stub,), daemon=True).start()
save, correct, enabled = config.save, app.korrektor.correct, app.korrektor.enabled


def broken(*a, **k):
    raise OSError("Datenträger voll")


config.save = broken
stub.jobs.put({"kind": "dictation", "audio": None, "seconds": 1.0})
out = results.get(timeout=30)
check("Speichern scheitert: Das Diktat kommt trotzdem", out["text"].startswith("Der Patient hat Dyspnoe") and not out["error"], out)
config.save = save
app.korrektor.enabled, app.korrektor.correct = (lambda c: True), broken
stub.jobs.put({"kind": "dictation", "audio": None, "seconds": 1.0})
out = results.get(timeout=30)
check("Fachkorrektur scheitert: Das Diktat kommt trotzdem", out["text"].startswith("Der Patient hat Dyspnoe") and not out["error"], out)
app.korrektor.enabled, app.korrektor.correct = enabled, correct

# ---------- Textbausteine nur beim Diktat ----------
haus.PATH = TMP / "haus.json"
haus.PATH.write_text(json.dumps({"woerterbuch": {"Vier B": "4B"}, "textbausteine": {"Hausstandard": "Langer Text."}}), encoding="utf-8")
haus.reset()
said = "Auf Vier B gilt der Hausstandard."
check("Diktat: Textbaustein des Hauses gilt", "Langer Text." in engine.postprocess(said, dict(config.DEFAULTS)))
check("Aufnahme: Wörterbuch des Hauses ja, Textbaustein nein",
      engine.postprocess(said, {"dictionary": {}, "trailing_space": False}) == "Auf 4B gilt der Hausstandard.",
      engine.postprocess(said, {"dictionary": {}, "trailing_space": False}))
haus.PATH = None
haus.reset()

# ---------- Diktat zwischendurch lässt die Besprechung hörbar ----------
asked = []
job = types.SimpleNamespace(hears_pc=True)
stub = types.SimpleNamespace(cfg={"mute_others": True}, quiet=types.SimpleNamespace(set=lambda r, on: asked.append((r, on))),
                             hub=types.SimpleNamespace(hears_pc=lambda: job.hears_pc))
app.Diktat.mute_others(stub, "diktat", True)
check("Läuft eine Aufnahme mit dem Ton des PCs, wird nichts stumm", asked == [])
app.Diktat.mute_others(stub, "diktat", False)
job.hears_pc = False
app.Diktat.mute_others(stub, "diktat", True)
check("Aufheben geht immer, ohne Aufnahme wird stumm geschaltet", asked == [("diktat", False), ("diktat", True)])
lj = longform.LongJob(None)
check("LongJob: ohne Aufnahme kein Ton des PCs", lj.hears_pc is False)

# ---------- Programm, das während des Diktats endet, wird bald wieder laut ----------
SESSIONS = [{"instance": "i1", "session": "s1", "pid": 9, "state": 1, "m": False}]
if os.name != "nt":
    stille._mute = stille._muted = stille._visit = None
keep = (stille.available, stille._visit, stille._muted, stille._mute, stille.SOON)
stille.available = lambda: True
stille._visit = lambda fn: [fn({k: s[k] for k in ("instance", "session", "pid", "state")}, s) for s in list(SESSIONS)]
stille._muted, stille._mute = (lambda v: v["m"]), (lambda v, on: v.__setitem__("m", bool(on)))
stille.SOON = 0.2
q = stille.Quiet(TMP / "stumm.json", guard=False)
q.set("diktat", True)
time.sleep(0.1); q.idle.wait(3)
SESSIONS.clear()
q.set("diktat", False)
time.sleep(0.1); q.idle.wait(3)
SESSIONS.append({"instance": "i2", "session": "s1", "pid": 10, "state": 1, "m": True})      # Windows gibt die Stummschaltung mit
end = time.time() + 5
while time.time() < end and SESSIONS[0]["m"]:
    time.sleep(0.05)
time.sleep(0.4)
check("Zurückgekehrtes Programm wird im laufenden LocalScribe wieder laut", not SESSIONS[0]["m"] and stille._read(TMP / "stumm.json") == [])
check("Danach sieht niemand mehr nach", q.late == 0.0, q.late)
stille.available, stille._visit, stille._muted, stille._mute, stille.SOON = keep

# ---------- Sprachmodell: abgebrochene Verbindung ----------
server = socket.socket()
server.bind(("127.0.0.1", 0))
server.listen(2)


def drop():
    while True:
        try:
            conn, _ = server.accept()
        except OSError:
            return
        conn.recv(4096)
        conn.close()


threading.Thread(target=drop, daemon=True).start()
try:
    llm.chat({"base_url": f"http://127.0.0.1:{server.getsockname()[1]}/v1", "model": "x"}, "s", "u", key="")
    text = ""
except llm.LlmError as e:
    text = str(e)
except Exception as e:
    text = f"roh: {type(e).__name__}"
check("Verbindungsabbruch ist eine verständliche Meldung", "Verbindung zum Server ist abgebrochen" in text, text)
server.close()
check("Hinweise nennen den Reiter KI, nicht LLM", all("Einstellungen, LLM" not in p.read_text(encoding="utf-8")
                                                      for p in (ROOT / "diktat").glob("*.py")))

# ---------- Lange Texte: die Wartezeit wächst mit ----------
waits = []
old_request = llm._request
llm._request = lambda server, path, body=None, key=None: waits.append(server["timeout"]) or {"choices": [{"message": {"content": "fertig"}, "finish_reason": "stop"}]}
home = {"base_url": "http://127.0.0.1:1/v1", "model": "m", "timeout": 30, "protect": False}
for minutes in (0.2, 10, 60):
    llm.run(home, "Glätten.", "Blutdruck stabil. " * int(minutes * 50))
llm.chat(dict(home, timeout=6), "x", "y" * 9000)
llm._request = old_request
check("Wartezeit: kurz wie eingestellt, bei 10 Minuten Diktat rund 90 s, bei einer Stunde über 6 Minuten; Fachkorrektur unverändert",
      waits[0] < 33 and 80 <= waits[1] <= 100 and waits[2] > 360 and waits[3] == 6, waits)

# ---------- Handy: eine stumme Verbindung hält niemanden auf ----------
with socket.socket() as s:
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
got = []
phone = handy.Server(lambda audio: got.append(len(audio)) or "", "geheim", port, TMP / "handy")
phone.start()
idle = socket.create_connection(("127.0.0.1", port))                 # verbindet sich und schweigt
context = ssl.create_default_context()
context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
try:
    page = urllib.request.urlopen(f"https://127.0.0.1:{port}/?k=geheim", timeout=5, context=context).status
    body = b"\1\0" * 1600
    answer = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://127.0.0.1:{port}/audio?k=geheim", data=body),
                                               timeout=5, context=context).read())
except Exception as e:
    page, answer = repr(e), {}
check("Handy: Seite und Aufnahme gehen trotz einer stummen Verbindung", page == 200 and answer.get("ok") and got == [1600], page, answer)
said = []
for _ in range(5):                                                  # alter QR-Code: der Satz muss auf dem Telefon ankommen
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://127.0.0.1:{port}/audio?k=alt", data=b"\1\0" * 2_000_000), timeout=20, context=context)
    except urllib.error.HTTPError as e:
        said.append(json.loads(e.read()).get("error", ""))
    except Exception as e:
        said.append(repr(e))
check("Handy: Mit altem QR-Code kommt der Hinweis an, kein Netzfehler", all("QR-Code neu scannen" in s for s in said) and got == [1600], said)
idle.close()
phone.stop()

# ---------- Handy: Was der Rechner nicht annimmt, behält das Telefon ----------
def send(ident, body=b"\1\0" * 1600):
    return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://127.0.0.1:{port}/audio?k=geheim&n={ident}", data=body),
                                             timeout=20, context=context).read())


got, state = [], ["lädt"]


def take(audio):
    if state[0] == "lädt":
        return handy.Later("Das Sprachmodell am Rechner lädt noch.")
    if state[0] == "stumm":
        return "Es kam kein Ton an."
    if state[0] == "kaputt":
        raise RuntimeError("Absicht")
    got.append(len(audio))
    return ""


phone = handy.Server(take, "geheim", port, TMP / "handy")
phone.start()
said = send("a")
check("Handy: Lädt das Modell noch, soll das Telefon es wieder versuchen", not said["ok"] and said["again"] and not got, said)
state[0] = "kaputt"
said = send("a")
check("Handy: Ein Fehler am Rechner kostet die Aufnahme nicht", not said["ok"] and said["again"] and not got, said)
state[0] = "stumm"
said = send("b")
check("Handy: Eine Aufnahme ohne Ton wird endgültig abgelehnt", not said["ok"] and not said["again"] and not got, said)
state[0] = ""
said = [send("a"), send("a"), send("c")]
check("Handy: Dieselbe Aufnahme zweimal geschickt wird nur einmal eingefügt", all(s["ok"] for s in said) and got == [1600, 1600], said, got)
half = context.wrap_socket(socket.create_connection(("127.0.0.1", port)))    # Verbindung reißt mitten im Senden ab
half.sendall(b"POST /audio?k=geheim&n=d HTTP/1.1\r\nContent-Length: 3200\r\n\r\n" + b"\1\0" * 500)
half.close()
time.sleep(0.5)
check("Handy: Eine halb angekommene Aufnahme wird nicht eingefügt", got == [1600, 1600], got)
check("Handy: Ganz geschickt kommt sie danach an", send("d")["ok"] and got == [1600, 1600, 1600], got)
real, handy.addresses = handy.addresses, lambda: ["10.9.8.7"]
check("Handy: Der QR-Code nennt nach einem Netzwechsel die neue Adresse", phone.url().startswith("https://10.9.8.7:"), phone.url())
handy.addresses = real
phone.stop()
seconds = handy.PAGE.split("RATE*60*")[1].split(",")[0], handy.PAGE.split("HARD=FULL+RATE*")[1].split(";")[0]
check("Handy: Die Seite teilt lange Aufnahmen, bevor der Rechner sie ablehnt",
      (int(seconds[0]) * 60 + int(seconds[1])) * engine.RATE * 2 < handy.LIMIT, seconds)

# ---------- Mikrofon, das erst nach dem Start angesteckt wird ----------
class Mic:
    """Nachgebildeter Tonstrom: weiß nur, welches Gerät geöffnet wurde und ob er noch offen ist."""
    def __init__(self, device=None, **kw):
        self.device, self.closed = device, False

    def start(self):
        pass

    stop = start

    def close(self):
        self.closed = True


LAPTOP, SPEECH = "Mikrofonarray (Laptop)", "Mikrofon (Diktiermikrofon)"
plugged, library, reads = [LAPTOP], [LAPTOP], []
sd, old = engine.sd, {}
fakes = {"InputStream": Mic, "stop": lambda *a, **k: None, "_terminate": lambda: reads.append(1),
         "_initialize": lambda: library.__setitem__(slice(None), plugged), "default": types.SimpleNamespace(hostapi=0),
         "query_devices": lambda *a, kind=None, **k: (dict(name=library[0], max_input_channels=1, hostapi=0) if kind else
                                                      [dict(name=n, max_input_channels=1, hostapi=0) for n in library])}
for key, value in fakes.items():
    old[key] = getattr(sd, key, None)
    setattr(sd, key, value)
real, engine._plugged, engine._known = engine._plugged, lambda: (list(plugged), 0), ([LAPTOP], 0)
try:
    r = engine.Recorder()
    r.set_warm(False, SPEECH)
    r.start()
    check("Mikrofon fehlt: Aufnahme mit dem Standardgerät, einmal gemeldet",
          r._stream.device is None and r.substitute() and not r.substitute() and not reads, r._stream.device, reads)
    plugged.append(SPEECH)
    r.start()
    check("Nach dem Anstecken nimmt schon das nächste Diktat das gewählte Mikrofon",
          r._stream.device == 1 and not r.substitute() and len(reads) == 1, r._stream.device, reads)
    r.stop()
    r.start()
    check("Ohne Änderung wird nichts neu eingelesen", len(reads) == 1, reads)
    plugged.remove(SPEECH)
    names = engine.input_devices()
    check("Solange eine Aufnahme läuft, bleibt die Geräteliste, wie sie ist", len(reads) == 1 and SPEECH in names, reads, names)
    r.stop()
    check("Danach zeigt die Auswahl, was angesteckt ist", engine.input_devices() == [LAPTOP] and len(reads) == 2, reads)
    r.start()
    check("Wieder abgezogen: wieder gemeldet", r._stream.device is None and r.substitute(), r._stream.device)
    r.stop()
    r.set_warm(True, SPEECH)
    plugged.append(SPEECH)
    r.start()
    check("Auch ein offen gehaltenes Mikrofon wechselt beim nächsten Diktat", r._stream.device == 1 and not r.missing, r._stream.device)
    kept = r._stream
    r.stop()
    r.start()
    check("Offen gehalten bleibt offen, solange sich nichts ändert", r._stream is kept and not kept.closed)
    r.set_warm(False, SPEECH)
    r.stop()
finally:
    engine._plugged, engine._known = real, real()
    for key, value in old.items():
        delattr(sd, key) if value is None else setattr(sd, key, value)
check("Echte Abfrage: Liste und Standardgerät, oder nichts außerhalb von Windows",
      real() is None if os.name != "nt" else isinstance(real()[0], list), real())

print("FEHLER:", failed if failed else "keine", flush=True)
shutil.rmtree(TMP, ignore_errors=True)
os._exit(1 if failed else 0)
