"""Grundwortschatz messen: erfundene Sätze, vier künstliche Stimmen. Encoder einmal, dann Varianten dekodieren.

    python mess.py <Name> [Datei mit zusätzlichen Begriffen, eine je Zeile | app]   -> gw_<Name>.jsonl
"app": der Wortschatz, wie ihn die App jetzt bildet (wortschatz.terms)."""
import json, pathlib, pickle, sys, types, wave, time
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
import numpy as np
from diktat import beam, config, engine, wortschatz, fach
here = pathlib.Path(__file__).resolve().parent
rows = json.loads((here / "saetze.json").read_text(encoding="utf-8"))
name = sys.argv[1]; extra = sys.argv[2] if len(sys.argv) > 2 else ""
t = engine.Transcriber(dict(config.DEFAULTS, beam=0)); t.load()
asr = beam._inner(t.model)
cache = here / "enc.pkl"
if cache.exists():
    enc = pickle.load(open(cache, "rb"))
else:
    enc = {}
    for voice in ("hedda", "p0", "p1", "p2"):
        for i in range(len(rows)):
            with wave.open(str(here / voice / f"s{i + 1:04d}.wav")) as w:
                a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            eo, el = asr._encode(*asr._preprocessor(a[None, :], np.array([len(a)], dtype=np.int64)))
            enc[(voice, i)] = eo[0, : int(el[0])].copy()
        print("Encoder", voice, flush=True)
    pickle.dump(enc, open(cache, "wb"))
fach.load()
if extra == "app":
    terms = wortschatz.terms({})
elif extra == "ohne":
    terms = []
else:
    terms = sorted(fach._kern) + wortschatz.SPOKEN
    if extra:
        terms += [l.strip() for l in open(extra, encoding="utf-8") if l.strip()]
print(len(terms), "Begriffe, aktiv:", beam.install(t.model, terms, 8, 2.0), flush=True)
start = time.time()
with open(here / f"gw_{name}.jsonl", "w", encoding="utf-8") as f:
    for (voice, i), e in enc.items():
        tokens, times, _ = next(iter(asr._decoding(e[None], np.array([e.shape[0]]))))
        hyp = asr._decode_tokens(tokens, times, None).text
        f.write(json.dumps(dict(rows[i], voice=voice, hyp=hyp), ensure_ascii=False) + "\n")
print("fertig %.0f s" % (time.time() - start), flush=True)
