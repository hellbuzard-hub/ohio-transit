"""Prints the numbers of the shared sheet whose name or note holds a word. python work/model3d-design/tools/sheetnum.py mill box"""
import json, sys, pathlib
d = json.loads((pathlib.Path(__file__).resolve().parents[3] / "spec" / "numbers.json").read_text(encoding="utf-8")); out = []
def walk(o, path):
    if isinstance(o, dict):
        if "value" in o or "v" in o: out.append((path, o.get("value", o.get("v")), o.get("unit", ""), str(o.get("note", o.get("what", o.get("source", ""))))[:150])); return
        for k, v in o.items(): walk(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list): [walk(v, f"{path}[{i}]") for i, v in enumerate(o)]
    else: out.append((path, o, "", ""))
walk(d, "")
for p, v, u, n in out:
    if any(w.lower() in (p + " " + n).lower() for w in sys.argv[1:]): print(f"{p} = {v} {u}  {n}")
