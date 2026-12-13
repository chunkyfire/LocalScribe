"""Ein Messskript ohne Grundwortschatz laufen lassen (Vergleich alt gegen neu): python ohne.py <Skript> <Argumente …>"""
import pathlib, runpy, sys, types
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.modules.setdefault("sounddevice", types.ModuleType("sounddevice"))
from diktat import alltag
alltag._raw = {"gruppen": {}, "schreibweisen": {}}
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
