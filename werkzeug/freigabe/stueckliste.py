"""Stückliste der Modelle und Bibliotheken (AI-BOM): als CycloneDX 1.7 (JSON) und lesbar als Text.

    python werkzeug/freigabe/stueckliste.py                 schreibt docs/LocalScribe.cdx.json und docs/STUECKLISTE.txt
    python werkzeug/freigabe/stueckliste.py --nach ORDNER   schreibt beide Dateien dorthin (build.ps1: ins Paket)
    python werkzeug/freigabe/stueckliste.py --pruefen       vergleicht die Dateien in docs mit dem Quelltext

Die Angaben zu den Modellen kommen aus dem Quelltext, nicht aus dieser Datei: welches Modell, in welcher Fassung
(Revision) und mit welcher Prüfsumme die App lädt, steht in config.MODELS, schutz.py und sprecher.py. Zweck und Lizenz
stehen hier und in THIRD_PARTY.md. Die Versionen der Bibliotheken sind die der Umgebung, in der dieses Skript läuft;
im Paket also die, mit denen gebaut wurde.

Drei Gruppen: Modelle, die auf dem Rechner laufen (festgeschrieben); Sprachmodelle bei Anbietern, die die App beim
Namen nennt (nicht festgeschrieben: hinter einem Namen kann der Anbieter das Modell ändern; ab Werk ist keines
eingeschaltet); Bibliotheken. Welchen Anbieter ein Haus nutzt und welche Verträge es dazu hat, steht nicht hier.
"""
import argparse
import hashlib
import json
import pathlib
import sys
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gemeinsam  # noqa: E402
from diktat import __version__, config, jev, llm, schutz, sprecher, visite  # noqa: E402

ROOT = gemeinsam.ROOT
JSON_NAME, TEXT_NAME = "LocalScribe.cdx.json", "STUECKLISTE.txt"
LOCAL, REMOTE = "auf dem Rechner", "beim Anbieter"


def _sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _hf(repo: str) -> str:
    return f"https://huggingface.co/{repo}"


def _model(ref, name, version, task, purpose, licence, source, where, pinned, packaged, files=(), supplier="", hashes=()):
    comp = {"type": "machine-learning-model", "bom-ref": ref, "name": name, "version": version,
            "description": purpose,
            "modelCard": {"modelParameters": {"task": task}},
            "properties": [{"name": "localscribe:ort", "value": where},
                           {"name": "localscribe:festgeschrieben", "value": pinned},
                           {"name": "localscribe:im_paket", "value": packaged}]}
    if licence:
        comp["licenses"] = [{"license": {"id": licence}}]
    if supplier:
        comp["supplier"] = {"name": supplier}
    if source:
        comp["externalReferences"] = [{"type": "distribution", "url": source}]
    if hashes:
        comp["hashes"] = [{"alg": "SHA-256", "content": h} for h in hashes]
    if files:
        comp["components"] = [{"type": "file", "bom-ref": f"{ref}/{f}", "name": f,
                               "hashes": [{"alg": "SHA-256", "content": digest}]} for f, digest in files]
    return comp


def local_models() -> list:
    """Modelle, die auf dem Rechner laufen. Fassung und Prüfsummen stammen aus dem Quelltext."""
    de, multi = config.MODELS["de"], config.MODELS["multi"]
    release = de["release"]
    out = [
        _model("modell:spracherkennung-de", release["name"], release["name"], "automatic-speech-recognition",
               "Spracherkennung Deutsch (Parakeet, auf Deutsch nachtrainiert; Gewichte auf 8 Bit gekürzt)", "CC-BY-4.0",
               release["url"], LOCAL, "ja: Name der Veröffentlichung und SHA-256 je Datei",
               "im Komplettpaket; sonst beim ersten Start geladen",
               files=[(name, digest) for name, (_, digest) in sorted(release["files"].items())], supplier="primeline / NVIDIA"),
        _model("modell:spracherkennung-de-quelle", de["repo"], de["revision"], "automatic-speech-recognition",
               "Ausgangsgewichte der deutschen Spracherkennung (ONNX), aus denen die gekürzte Fassung entstand",
               "CC-BY-4.0", _hf(de["repo"]), LOCAL, "ja: Revision", "nein", supplier="primeline / NVIDIA"),
        _model("modell:spracherkennung-mehrsprachig", multi["repo"], multi["revision"], "automatic-speech-recognition",
               "Spracherkennung in 25 europäischen Sprachen, wahlweise", "CC-BY-4.0", _hf(multi["repo"]), LOCAL,
               "ja: Revision", "nein, wird bei Auswahl geladen", supplier="NVIDIA"),
        _model("modell:namenserkennung", schutz.REPO, schutz.REVISION, "token-classification",
               "erkennt Namen, Orte und Einrichtungen, bevor Text an ein Sprachmodell außerhalb des Rechners geht",
               "Apache-2.0", _hf(schutz.REPO), LOCAL, "ja: Revision", "im Komplettpaket; sonst auf Knopfdruck geladen"),
        _model("modell:stimmabdruck", sprecher.REPO, sprecher.REVISION, "speaker-verification",
               "Stimmabdrücke für „Sprecher trennen“", "CC-BY-4.0", _hf(sprecher.REPO), LOCAL, "ja: Revision",
               "im Komplettpaket; sonst beim ersten Einschalten geladen", supplier="WeSpeaker"),
        _model("modell:sprechersegmente", "pyannote/segmentation-3.0", "3.0", "voice-activity-detection",
               "erkennt für „Sprecher trennen“, wer wann spricht (ONNX-Fassung aus sherpa-onnx)", "MIT",
               _hf("pyannote/segmentation-3.0"), LOCAL, "ja: Datei im Paket, SHA-256", "ja (diktat/segmentierung.onnx)",
               hashes=[_sha(ROOT / "diktat" / "segmentierung.onnx")], supplier="CNRS"),
        _model("modell:sprechergruppen", "pyannote/speaker-diarization-community-1 (PLDA)", "1.0", "speaker-verification",
               "sagt für „Sprecher trennen“, wie stark der Abdruck einer Stimme schwankt (umgerechnet, 0,2 MB)", "CC-BY-4.0",
               _hf("pyannote/speaker-diarization-community-1"), LOCAL, "ja: Datei im Paket, SHA-256", "ja (diktat/stimmen.npz)",
               hashes=[_sha(ROOT / "diktat" / "stimmen.npz")], supplier="pyannote"),
        _model("modell:sprechpausen", "silero-vad", "", "voice-activity-detection", "erkennt Sprechpausen", "MIT",
               "https://github.com/snakers4/silero-vad", LOCAL, "ja: Datei im Paket, SHA-256", "ja (diktat/silero_vad.onnx)",
               hashes=[_sha(ROOT / "diktat" / "silero_vad.onnx")], supplier="Silero"),
    ]
    for comp in out:
        if not comp["version"]:
            del comp["version"]
    return out


def remote_models() -> list:
    """Sprachmodelle bei Anbietern, die die App beim Namen nennt. Wählbar ist jedes Modell des eingetragenen Servers."""
    uses = {}

    def add(host, name, use):
        uses.setdefault((host, llm.model_of({"model": name})[0]), []).append(use)
    for host, picks in llm.PICKS.items():
        for name, _ in picks:
            add(host, name, "Auswahlliste für Prompts")
    for host, name in llm.QUICK.items():
        add(host, name, "Fachkorrektur")
    add("openrouter.ai", visite.WRITER, "Übergabe (Vorgabe)")
    for _, name in visite.WRITERS:
        if name:
            add("openrouter.ai", name, "Übergabe (wählbar)")
    add("openrouter.ai", jev.MODEL, "Ersteinschätzung in der Übergabe (experimentell); Zeiger auf die jeweils neueste Fassung")
    out = []
    for (host, name), use in sorted(uses.items()):
        out.append(_model(f"sprachmodell:{host}/{name}", name, "", "text-generation", "; ".join(dict.fromkeys(use)), "",
                          f"https://{host}", f"{REMOTE} ({host})",
                          "nein: Name beim Anbieter; welches Modell dahinter antwortet, steht je Lauf im Protokoll",
                          "nein", supplier=host))
        del out[-1]["version"]
    return out


LIBRARIES = (   # (Name bei PyPI, wofür, Lizenz); dieselben Angaben wie in THIRD_PARTY.md
    ("onnx-asr", "führt das Sprachmodell aus", "MIT"),
    ("onnxruntime", "Rechenkern", "MIT"),
    ("numpy", "Rechnen mit Audiodaten", "BSD-3-Clause"),
    ("PySide6", "Oberfläche (Qt)", "LGPL-3.0-only"),
    ("av", "liest Audio- und Videodateien (PyAV mit FFmpeg; FFmpeg in den fertigen Paketen GPL-3.0)", "BSD-3-Clause"),
    ("sounddevice", "Mikrofon (PortAudio)", "MIT"),
    ("pynput", "Tastenkürzel, Einfügen", "LGPL-3.0-only"),
    ("keyring", "API-Schlüssel in der Windows-Anmeldeinformationsverwaltung", "MIT"),
    ("huggingface_hub", "lädt Modelle", "Apache-2.0"),
    ("certifi", "Zertifikatsliste für den Modell-Download", "MPL-2.0"),
    ("tokenizers", "zerlegt Text für die Namenserkennung", "Apache-2.0"),
    ("cryptography", "Zertifikat für „Handy als Mikrofon“", "Apache-2.0 OR BSD-3-Clause"),
    ("segno", "zeichnet den QR-Code", "BSD-3-Clause"),
)


def libraries() -> list:
    from importlib import metadata
    out = []
    for name, purpose, licence in LIBRARIES:
        try:
            version = metadata.version(name)
        except metadata.PackageNotFoundError:
            version = ""
        comp = {"type": "library", "bom-ref": f"bibliothek:{name}", "name": name, "description": purpose,
                "licenses": [{"expression": licence}] if " OR " in licence else [{"license": {"id": licence}}]}
        if version:
            comp["version"] = version
            comp["purl"] = f"pkg:pypi/{name.lower().replace('_', '-')}@{version}"
        out.append(comp)
    return out


def build(with_libraries: bool = True) -> dict:
    components = local_models() + remote_models() + (libraries() if with_libraries else [])
    bom = {"$schema": "http://cyclonedx.org/schema/bom-1.7.schema.json", "bomFormat": "CycloneDX", "specVersion": "1.7",
           "version": 1,
           "metadata": {"component": {"type": "application", "bom-ref": "localscribe", "name": "LocalScribe",
                                      "version": __version__, "licenses": [{"license": {"id": "GPL-3.0-or-later"}}],
                                      "externalReferences": [{"type": "vcs", "url": "https://github.com/chunkyfire/LocalScribe"}]}},
           "components": components,
           "dependencies": [{"ref": "localscribe", "dependsOn": [c["bom-ref"] for c in components]}]}
    # dieselbe Stückliste bekommt dieselbe Nummer: Sie ändert sich genau dann, wenn sich der Inhalt ändert
    digest = hashlib.sha256(json.dumps(bom, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return {**{k: bom[k] for k in ("$schema", "bomFormat", "specVersion")},
            "serialNumber": f"urn:uuid:{uuid.UUID(digest[:32])}", **{k: v for k, v in bom.items() if k not in ("$schema", "bomFormat", "specVersion")}}


def _prop(comp, name):
    return next((p["value"] for p in comp.get("properties", []) if p["name"] == name), "")


def _licence(comp) -> str:
    return ", ".join(x.get("expression") or x["license"]["id"] for x in comp.get("licenses", []))


def text(bom: dict) -> str:
    app = bom["metadata"]["component"]
    lines = [f"Stückliste der Modelle und Bibliotheken: {app['name']} {app['version']}",
             "=" * 60,
             "Dieselben Angaben maschinenlesbar: LocalScribe.cdx.json (CycloneDX 1.7).",
             "",
             "Modelle auf dem Rechner (festgeschrieben)",
             "-----------------------------------------"]
    models = [c for c in bom["components"] if c["type"] == "machine-learning-model"]
    for c in (c for c in models if _prop(c, "localscribe:ort") == LOCAL):
        lines += [c["name"], f"  Zweck:      {c['description']}", f"  Fassung:    {c.get('version', 'siehe Prüfsumme')}",
                  f"  Lizenz:     {_licence(c)}", f"  Quelle:     {c['externalReferences'][0]['url']}",
                  f"  Im Paket:   {_prop(c, 'localscribe:im_paket')}"]
        for h in c.get("hashes", []):
            lines.append(f"  SHA-256:    {h['content']}")
        for f in c.get("components", []):
            lines.append(f"  SHA-256:    {f['hashes'][0]['content']}  {f['name']}")
        lines.append("")
    lines += ["Sprachmodelle bei Anbietern (nicht festgeschrieben)",
              "---------------------------------------------------",
              "Ab Werk ist kein Sprachmodell eingeschaltet. Server und Modell wählt, wer die App betreibt; wählbar ist",
              "jedes Modell des eingetragenen Servers, auch eines im eigenen Netz. Hier stehen nur die Namen, die die App",
              "selbst nennt. Hinter einem Namen kann der Anbieter das Modell ändern; welches Modell geantwortet hat,",
              "steht je Lauf im Protokoll (diktat.log). Nutzungsbedingungen und Vereinbarungen zur Auftragsverarbeitung",
              "schließt der Betreiber mit dem Anbieter; sie stehen nicht in dieser Stückliste.",
              ""]
    for c in (c for c in models if _prop(c, "localscribe:ort") != LOCAL):
        lines.append(f"{c['supplier']['name']:<16} {c['name']:<34} {c['description']}")
    lines += ["", "Bibliotheken", "------------"]
    for c in (c for c in bom["components"] if c["type"] == "library"):
        lines.append(f"{c['name']:<16} {c.get('version', '(Version der Bauumgebung)'):<12} {_licence(c):<26} {c['description']}")
    return "\n".join(lines) + "\n"


def _models_of(bom: dict) -> list:
    return [c for c in bom["components"] if c["type"] == "machine-learning-model"]


def stale(folder: pathlib.Path = None) -> str:
    """Leer, wenn die Stückliste im Ordner zu den Modellen im Quelltext passt; sonst der Grund in einem Satz."""
    path = (folder or ROOT / "docs") / JSON_NAME
    try:
        kept = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return f"{path.name} fehlt oder ist nicht lesbar."
    if _models_of(kept) != _models_of(build(with_libraries=False)):
        return f"{path.name} passt nicht mehr zu den Modellen im Quelltext: neu erzeugen mit stueckliste.py."
    return ""


def write(folder: pathlib.Path) -> None:
    bom = build()
    folder.mkdir(parents=True, exist_ok=True)
    (folder / JSON_NAME).write_text(json.dumps(bom, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    (folder / TEXT_NAME).write_text(text(bom), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--nach", default="", help="Ordner, in den beide Dateien geschrieben werden (sonst docs)")
    ap.add_argument("--pruefen", action="store_true", help="nur vergleichen, nichts schreiben")
    args = ap.parse_args()
    if args.pruefen:
        problem = stale()
        print(problem or "Die Stückliste passt zum Quelltext.")
        sys.exit(1 if problem else 0)
    target = pathlib.Path(args.nach) if args.nach else ROOT / "docs"
    write(target)
    print("geschrieben:", target / JSON_NAME, "und", target / TEXT_NAME)
