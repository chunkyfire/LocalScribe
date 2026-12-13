"""gw_<Name>.jsonl auswerten: Wortfehlerrate und Trefferquote der Zielbegriffe, roh und nach der Nachbearbeitung der App."""
import json, pathlib, sys, types, collections, re
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import config, engine, training
cfg = dict(config.DEFAULTS, dictionary={}, snippets={}, commands={}, trailing_space=False)
show = "-v" in sys.argv
for path in [a for a in sys.argv[1:] if a != "-v"]:
    W = collections.defaultdict(lambda: [0, 0]); H = collections.defaultdict(lambda: [0, 0, 0]); miss = collections.Counter()
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        text = engine.postprocess(r["hyp"], cfg)
        ref, hyp = training.plain(r["ref"]), training.plain(text)
        e = min(training.errors(ref, hyp), len(ref))
        for k in (r["cat"], "alle"):
            W[k][0] += e; W[k][1] += len(ref)
        for term in r["terms"]:
            ok_i = term.lower() in text.lower(); ok_c = term in text
            for k in (r["cat"], "alle"):
                H[k][0] += ok_i; H[k][1] += ok_c; H[k][2] += 1
            if not ok_c:
                miss[term] += 1
        if show and e:
            print(r["voice"], "|", text)
    print(pathlib.Path(path).name)
    for k in W:
        h = H[k]
        print(f"  {k:17s} WER {100 * W[k][0] / W[k][1]:5.1f} %   Begriffe {h[0]}/{h[2]} ({100 * h[0] / max(1, h[2]):.0f} %), mit Schreibweise {h[1]}/{h[2]} ({100 * h[1] / max(1, h[2]):.0f} %)")
    print("  fehlt:", ", ".join(f"{t} {n}" for t, n in miss.most_common(70)))
