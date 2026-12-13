"""Die erfundenen Sätze mit den Piper-Stimmen sprechen, die schon im HF-Cache liegen (kein Download)."""
import glob, json, os, pathlib, random, sys, wave
from math import gcd
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
from scipy.signal import resample_poly
here = pathlib.Path(__file__).resolve().parent
rows = json.loads((here / "saetze.json").read_text(encoding="utf-8"))
voices = sorted(glob.glob(os.path.expanduser(r"~\.cache\huggingface\hub\models--rhasspy--piper-voices\snapshots\*\de\de_DE\*\*\*.onnx")))
print("Stimmen:", [pathlib.Path(v).stem for v in voices], flush=True)
for vi, path in enumerate(voices[:3]):
    v = PiperVoice.load(path, config_path=path + ".json"); sr = v.config.sample_rate
    out = here / f"p{vi}"; out.mkdir(exist_ok=True)
    for i, r in enumerate(rows):
        rnd = random.Random(vi * 1000 + i)
        cfg = SynthesisConfig(length_scale=rnd.uniform(0.95, 1.1), noise_scale=rnd.uniform(0.55, 0.7), noise_w_scale=rnd.uniform(0.65, 0.85))
        a = np.frombuffer(b"".join(c.audio_int16_bytes for c in v.synthesize(r["ref"], cfg)), dtype=np.int16).astype(np.float32) / 32768
        g = gcd(16000, sr); a = resample_poly(a, 16000 // g, sr // g) if sr != 16000 else a
        a = np.concatenate([np.zeros(3200, np.float32), a, np.zeros(3200, np.float32)])
        a = a + np.random.default_rng(vi * 1000 + i).normal(0, 0.002, len(a)).astype(np.float32)
        with wave.open(str(out / f"s{i + 1:04d}.wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    print("fertig", out.name, flush=True)
