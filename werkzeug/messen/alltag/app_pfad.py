"""Dieselben Sätze über den Weg der App (Transcriber.transcribe wie beim Diktat per Taste, mit Nachbearbeitung).
    python app_pfad.py <Name>      (mit ohne.py davor: ohne Grundwortschatz)"""
import json, pathlib, sys, types, wave
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
import numpy as np
from diktat import config, engine
here = pathlib.Path(__file__).resolve().parent
rows = json.loads((here / "saetze.json").read_text(encoding="utf-8"))
t = engine.Transcriber(dict(config.DEFAULTS)); t.load()
with open(here / f"gw_{sys.argv[1]}.jsonl", "w", encoding="utf-8") as f:
    for voice in ("hedda", "p0", "p1", "p2"):
        for i, r in enumerate(rows):
            with wave.open(str(here / voice / f"s{i + 1:04d}.wav")) as w:
                a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            f.write(json.dumps(dict(r, voice=voice, hyp=t.transcribe(a)), ensure_ascii=False) + "\n")
print("fertig", flush=True)
