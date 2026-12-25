"""Was die Prüfwerkzeuge teilen: den Quelltext finden, die Einstellungen lesen (ohne sie zu ändern), Ergebnisse ablegen."""
import copy
import datetime
import json
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import __version__, config, llm, visite  # noqa: E402

OUT = ROOT / "tests" / "_freigabe"          # Ergebnisse; der Ordner steht in .gitignore (tests/_*)


def settings(model: str = "", path: str = "") -> dict:
    """Server und Modell aus den Einstellungen dieses Windows-Kontos, dazu die Prompts ab Werk.

    Liest die Datei nur: config.load() würde sie neu schreiben. model ersetzt das eingestellte Modell für diesen
    Lauf (ein anderes Modell desselben Anbieters prüfen, ohne die Einstellungen anzufassen). path nennt eine andere
    Einstellungsdatei als die dieses Windows-Kontos."""
    cfg = copy.deepcopy(config.DEFAULTS)
    try:
        own = json.loads((pathlib.Path(path) if path else config.FILE).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        own = {}
    cfg["llm"].update(own.get("llm") or {})
    for key in ("visite_model", "visite_jev", "llm_fix"):
        if key in own:
            cfg[key] = own[key]
    if model:
        cfg["llm"]["model"] = model
        cfg["visite_model"] = model
    return cfg


def models(cfg: dict) -> dict:
    """Welches Modell wofür antwortet, so wie die App es wählt."""
    server = cfg["llm"]
    return {"server": llm.host_of(server.get("base_url") or ""), "prompts": server.get("model") or "",
            "uebergabe": visite.writer(cfg).get("model") or "", "fachkorrektur": llm.quick(server).get("model") or ""}


def ready(cfg: dict) -> str:
    """Leer, wenn ein Lauf am Sprachmodell möglich ist; sonst der Grund in einem Satz."""
    server = cfg["llm"]
    if not (server.get("base_url") or "").strip() or not (server.get("model") or "").strip():
        return "In den Einstellungen (KI) ist kein Server oder kein Modell eingetragen."
    from diktat import schutz
    if schutz.blocked(server):
        return schutz.MISSING
    return ""


def options(ap) -> None:
    """Was jedes Werkzeug annimmt, das am Sprachmodell läuft."""
    ap.add_argument("--modell", default="", help="dieses Modell statt des eingestellten")
    ap.add_argument("--einstellungen", default="", help="diese config.json statt der dieses Windows-Kontos")


def stamp() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def keep(name: str, data) -> pathlib.Path:
    """Ein Ergebnis als JSON ablegen: tests/_freigabe/<Name>.json."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def head(cfg: dict) -> dict:
    return {"zeit": stamp(), "fassung": __version__, **models(cfg)}
