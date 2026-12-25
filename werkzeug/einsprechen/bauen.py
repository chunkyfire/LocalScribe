"""Wortlisten der Seite „Einsprechen“ bauen: diktat/einsprechen.json.

    python werkzeug/einsprechen/bauen.py

Aus den Kandidaten einer Fachrichtung (kandidaten.txt, die wichtigsten zuerst) kommt hinein, was die App ab Werk
messbar falsch schreibt: bei mindestens MIN von fünf künstlichen Stimmen (gemessen.json, siehe messen.py). Zuerst steht,
was die meisten Stimmen betrifft; bei Gleichstand gilt die Reihenfolge der Kandidaten.
Ein Wort steht so da, wie es im Satz geschrieben wird: „suprapubisch“ klein, sonst schriebe die App es immer groß.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import messen  # noqa: E402

MIN, MOST = 2, 40
TARGET = HERE.parent.parent / "diktat" / "einsprechen.json"


def build() -> dict:
    heard = json.loads((HERE / "gemessen.json").read_text(encoding="utf-8"))
    lists = {}
    for name, group in messen.candidates().items():
        hard = [w for w in group if heard.get(w.lower(), (0, 0))[0] >= MIN]
        lists[name] = sorted(hard, key=lambda w: 2 * heard[w.lower()][0] <= heard[w.lower()][1])[:MOST]
    return {"hinweis": "Gebaut mit werkzeug/einsprechen/bauen.py; dort ändern, nicht hier.", "listen": lists}


if __name__ == "__main__":
    data = build()
    text = ",\n".join(f"  {json.dumps(n, ensure_ascii=False)}: {json.dumps(w, ensure_ascii=False)}" for n, w in data["listen"].items())
    TARGET.write_text(f'{{\n "hinweis": {json.dumps(data["hinweis"], ensure_ascii=False)},\n "listen": {{\n{text}\n }}\n}}\n', encoding="utf-8")
    for name, group in data["listen"].items():
        print(f"{name:36s} {len(group):3d}")
    print(sum(map(len, data["listen"].values())), "Einträge,", len({w for g in data["listen"].values() for w in g}), "verschiedene Wörter")
