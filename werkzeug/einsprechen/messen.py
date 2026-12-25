"""Welche Wörter schreibt die App ab Werk falsch? Künstliche Stimmen sprechen jeden Kandidaten in einem Satz, die App
erkennt ihn auf ihrem eigenen Weg (Schnitt, Dekodieren mit Wortschatz, Nachbearbeitung).

    python messen.py sprechen <Ordner> <Stimme.onnx> <Nummer>      braucht piper-tts und scipy; je Stimme ein Aufruf
    python messen.py hoeren <Ordner> <Nummer> [Modellordner]       schreibt gehoert_<Nummer>.jsonl
    python messen.py sammeln <Ordner>                              schreibt gemessen.json neben dieses Skript

gemessen.json: Wort, klein geschrieben -> [wie viele Stimmen falsch, wie viele Stimmen]. Daraus baut bauen.py die Listen der Seite
„Einsprechen“. Künstliche Stimmen sprechen seltene Wörter mitunter selbst falsch aus: Die Zahl taugt zum Auswählen,
nicht als Fehlerquote für echte Sprecher.
"""
import json
import pathlib
import random
import re
import sys
import wave

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
SENTENCES = ["Im Verlauf wurde {} besprochen.", "Bei Aufnahme war {} bereits bekannt.", "Bitte {} in den Brief aufnehmen."]


def candidates() -> dict:
    """kandidaten.txt: „# Fachrichtung“, darunter die Wörter, die wichtigsten zuerst."""
    out, name = {}, None
    for line in (HERE / "kandidaten.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            name = line[2:].strip()
            out[name] = []
        elif line.strip():
            out[name] += [w for w in line.split() if w not in out[name]]
    return out


def words() -> list:
    return list(dict.fromkeys(w for group in candidates().values() for w in group))


def key(text) -> str:
    """Schreibvarianten desselben Worts gleichsetzen: Computertomographie, Procalcitonin, Zitrat. Wort für Wort, damit
    über eine Wortgrenze hinweg nichts zusammenfällt."""
    out = []
    for t in re.findall(r"[a-zäöüß]+", text.lower().replace("é", "e").replace("è", "e")):
        for a, b in (("ph", "f"), ("th", "t"), ("rh", "r"), ("oe", "ö"), ("ae", "ä"), ("ue", "ü"), ("ck", "k"), ("ß", "ss"), ("y", "i")):
            t = t.replace(a, b)
        out.append(re.sub(r"z(?=[eiäö])", "c", t).replace("k", "c"))
    return "".join(out)


def speak(folder, voice, number):
    from math import gcd

    import numpy as np
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    from scipy.signal import resample_poly
    v = PiperVoice.load(voice, config_path=voice + ".json")
    rate = v.config.sample_rate
    g = gcd(16000, rate)
    out = folder / f"v{number}"
    out.mkdir(parents=True, exist_ok=True)
    for i, word in enumerate(words()):
        q = random.Random(f"{number}{word}satz")
        how = SynthesisConfig(length_scale=q.uniform(0.92, 1.12), noise_scale=q.uniform(0.55, 0.75), noise_w_scale=q.uniform(0.65, 0.9))
        text = SENTENCES[(i + number) % len(SENTENCES)].format(word)
        a = np.frombuffer(b"".join(c.audio_int16_bytes for c in v.synthesize(text, how)), dtype=np.int16).astype(np.float32) / 32768
        a = np.pad(resample_poly(a, 16000 // g, rate // g) if rate != 16000 else a, 4000)
        a = a + np.random.default_rng(number * 10000 + i).normal(0, 0.002, len(a)).astype(np.float32)      # leises Rauschen
        with wave.open(str(out / f"{i:04d}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def hear(folder, number, models=""):
    import tempfile

    import numpy as np

    from diktat import config, engine
    cfg = dict(config.DEFAULTS, model_dir=models, trailing_space=False)
    config.DIR = pathlib.Path(tempfile.mkdtemp())                     # nicht die eigenen Einstellungen: der Stand ab Werk zählt
    config.FILE = config.DIR / "config.json"
    t = engine.Transcriber(cfg)
    t.load()
    with open(folder / f"gehoert_{number}.jsonl", "w", encoding="utf-8") as f:
        for i, word in enumerate(words()):
            with wave.open(str(folder / f"v{number}" / f"{i:04d}.wav")) as w:
                a = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
            f.write(json.dumps({"t": word, "h": engine.postprocess(t.transcribe(a), cfg)}, ensure_ascii=False) + "\n")


def collect(folder):
    out = {}
    for path in sorted(folder.glob("gehoert_*.jsonl")):
        for line in open(path, encoding="utf-8"):
            r = json.loads(line)
            word = r["t"].lower()
            wrong, n = out.get(word, (0, 0))
            out[word] = (wrong + (key(word) not in key(r["h"])), n + 1)
    text = ",\n".join(f" {json.dumps(w, ensure_ascii=False)}: [{a}, {b}]" for w, (a, b) in sorted(out.items()))
    (HERE / "gemessen.json").write_text("{\n" + text + "\n}\n", encoding="utf-8")
    print(len(out), "Wörter;", sum(1 for a, b in out.values() if a), "von mindestens einer Stimme falsch,",
          sum(1 for a, b in out.values() if 2 * a > b), "von der Mehrheit")


if __name__ == "__main__":
    mode, where = sys.argv[1], pathlib.Path(sys.argv[2])
    if mode == "sprechen":
        speak(where, sys.argv[3], int(sys.argv[4]))
    elif mode == "hoeren":
        hear(where, int(sys.argv[3]), *sys.argv[4:5])
    else:
        collect(where)
