"""Packs the engineers' 3D parts into web/data/models.js for the web page. Run: python3 web/build_models.py

Nothing is redrawn here: the car, lock and port come straight from the engineers' model3d.json files. The car is the lead's
version with no engine (work/lead/car2), which is the car engineer's car with a second battery where the engine was.
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def tidy(x): return round(x, 2) if isinstance(x, float) else [tidy(y) for y in x] if isinstance(x, list) else {k: tidy(v) for k, v in x.items()} if isinstance(x, dict) else x
out = {}
for who, where in (("car", ("lead", "car2")), ("long", ("car-engineer", "long53")), ("lock", ("lock-engineer",)), ("port", ("port-engineer",))):      # long: the sister car for 53 ft boxes
    m = json.load(open(os.path.join(ROOT, "work", *where, "model3d.json"), encoding="utf-8"))
    for p in m["parts"]:
        p.pop("name", None)
        if p.get("turn") == [0, 0, 0]: p.pop("turn")
        if p.get("holes") == []: p.pop("holes")
    out[who] = tidy({k: m[k] for k in ("parts", "moves", "labels")})
path = os.path.join(ROOT, "web", "data", "models.js")
open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_models.py from the engineers' model3d.json files. Inches; x across, y along, z up from the rail.\nwindow.MODELS=" + json.dumps(out, separators=(",", ":")) + ";\n")
print("wrote", os.path.relpath(path, ROOT), os.path.getsize(path) // 1000, "kB,", {k: len(v["parts"]) for k, v in out.items()}, "parts")
