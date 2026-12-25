"""Wie lang darf ein Diktat sein? Erfundene Diktate von 1, 10 und 60 Minuten gehen durch die Prompts und die
Übergabe, auf demselben Weg wie in der App. Festgehalten wird je Lauf: Wörter, Tokens der Eingabe und der Ausgabe,
warum die Antwort endete, die Dauer und wie viele der diktierten Zahlen im Ergebnis noch vorkommen. So zeigt sich,
ab welcher Länge ein Modell abschneidet, zu lange braucht oder still Inhalt verliert.

    python werkzeug/freigabe/laenge.py [--modell NAME] [--minuten 1,10,60] [--nur Protokoll,Übergabe] [--warten 600]

Ohne --warten gilt die Wartezeit aus den Einstellungen, wie in der App. Das Ergebnis steht danach in
tests/_freigabe/laenge.json (nicht im Repository).
"""
import argparse
import json
import pathlib
import re
import sys
import threading
import time
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import diktate  # noqa: E402
import gemeinsam  # noqa: E402
from diktat import llm, visite  # noqa: E402

FORMS = (("Glätten", "klinik"), ("Visite", "klinik"), ("Arztbrief", "klinik"), ("Pflegebericht", "klinik"),
         ("Protokoll", "besprechung"), ("Übergabe", "klinik"))
_seen = threading.local()


def _spy():
    """Mitlesen, was der Server zu Tokens, Modell und Ende der Antwort sagt (llm.note schreibt dasselbe ins Protokoll)."""
    real = llm._request

    def request(server, path, body=None, key=None):
        data = real(server, path, body, key=key)
        if path == "/chat/completions" and isinstance(data, dict):
            usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
            _seen.last = {"eingabe_tokens": usage.get("prompt_tokens"), "ausgabe_tokens": usage.get("completion_tokens"),
                          "ende": llm._end(data), "modell": data.get("model") or (body or {}).get("model")}
        return data
    llm._request = request
    return real


def _numbers(text: str) -> Counter:
    return Counter(n.replace(".", ",") for n in re.findall(r"\d+(?:[.,]\d+)?", text))


def numbers(text: str, output: str):
    """(gefunden, genannt): wie viele der diktierten Zahlen im Ergebnis vorkommen, jede so oft, wie sie diktiert
    wurde. Ein grobes Maß dafür, ob Inhalt verloren ging; ein Protokoll oder ein Brief darf kürzen, ein geglätteter
    Text nicht."""
    said, got = _numbers(text), _numbers(output)
    return sum(min(n, got[k]) for k, n in said.items()), sum(said.values())


def one(cfg: dict, form: str, kind: str, minutes: float, wait: float = 0) -> dict:
    text = diktate.KINDS[kind](minutes)
    row = {"form": form, "minuten": minutes, "woerter": len(text.split())}
    cfg = dict(cfg, llm=dict(cfg["llm"], **({"timeout": wait} if wait else {})))
    _seen.last = {}
    start = time.time()
    try:
        if form == "Übergabe":
            output = json.dumps(visite.analyse(cfg, text), ensure_ascii=False)
        else:
            prompt = next(p for p in cfg["prompts"] if p["name"] == form)
            output = llm.run(cfg["llm"], prompt["text"], text)
        row["ausgabe_woerter"] = len(output.split())
        row["zahlen"] = "{} von {}".format(*numbers(text, output))
    except llm.LlmError as e:
        row["fehler"] = str(e)
    row["sekunden"] = round(time.time() - start, 1)
    row.update(getattr(_seen, "last", {}) or {})
    return row


def run(cfg: dict, minutes=(1, 10, 60), only=None, wait: float = 0, say=print) -> dict:
    real = _spy()
    rows = []
    try:
        for form, kind in FORMS:
            if only and not any(form.lower().startswith(o.lower()) for o in only):
                continue
            for m in minutes:
                row = one(cfg, form, kind, m, wait)
                rows.append(row)
                say(line(row))
    finally:
        llm._request = real
    return {"kopf": gemeinsam.head(cfg), "wartezeit": wait or "wie eingestellt", "laeufe": rows}


def line(row: dict) -> str:
    def n(key):
        return "?" if row.get(key) is None else row[key]
    end = {"stop": "fertig", "length": "abgeschnitten", "": "?"}.get(row.get("ende", ""), row.get("ende"))
    note = row.get("fehler") or (f"Zahlen {row['zahlen']}" if "zahlen" in row else "")
    return (f"{row['form']:<14} {row['minuten']:>4} min {row['woerter']:>6} Wörter | Eingabe {n('eingabe_tokens'):>6} "
            f"Ausgabe {n('ausgabe_tokens'):>6} Tokens | {end:<13} {row['sekunden']:>6} s | {note}")


def complete(result: dict) -> list:
    """Läufe, die kein vollständiges Ergebnis geliefert haben (Fehler, abgeschnitten)."""
    return [r for r in result["laeufe"] if r.get("fehler") or r.get("ende") == "length"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    gemeinsam.options(ap)
    ap.add_argument("--minuten", default="1,10,60")
    ap.add_argument("--nur", default="", help="nur diese Formen, durch Komma getrennt")
    ap.add_argument("--warten", type=float, default=0, help="Wartezeit je Anfrage in Sekunden statt der eingestellten")
    args = ap.parse_args()
    cfg = gemeinsam.settings(args.modell, args.einstellungen)
    problem = gemeinsam.ready(cfg)
    if problem:
        sys.exit(problem)
    print(gemeinsam.head(cfg), flush=True)
    result = run(cfg, [float(m) for m in args.minuten.split(",")], [s for s in args.nur.split(",") if s.strip()], args.warten,
                 say=lambda s: print(s, flush=True))
    print("Ergebnis:", gemeinsam.keep("laenge", result))
    sys.exit(1 if complete(result) else 0)
