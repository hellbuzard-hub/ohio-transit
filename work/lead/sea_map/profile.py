"""Heights along the chosen line to the sea: the ground and our track every quarter mile, thinned for drawing. Reads work/sea-line/sea.py's own sums, writes profile.json.
Run from the project root: python3 work/lead/sea_map/profile.py"""
import importlib.util, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", "..")
spec = importlib.util.spec_from_file_location("sea", os.path.join(R, "work", "sea-line", "sea.py")); sea = importlib.util.module_from_spec(spec); spec.loader.exec_module(sea)
X = sea.load("nj_i70_i76_i78"); z = sea.grade_line(X); g = X["g"]; s = X["s"]
cells = sea.price_cells(X, z); what = [c[0] for c in cells]
runs = []
for i, w in enumerate(what):
    if w in ("tunnel", "river bridge"):
        if runs and runs[-1][0] == w and runs[-1][2] >= s[i] - .3: runs[-1][2] = float(s[i]) + .25
        else: runs.append([w, float(s[i]), float(s[i]) + .25])
step = 2                                                                    # half a mile is finer than the paper shows
out = dict(miles=[round(float(v), 2) for v in s[::step]], ground=[round(float(v)) for v in g[::step]], track=[round(float(v)) for v in z[::step]], runs=runs,
           top_ground=round(float(g.max())), top_track=round(float(z.max())), climb=round(float(np.maximum(np.diff(z), 0).sum())), drop=round(float(np.maximum(-np.diff(z), 0).sum())))
json.dump(out, open(os.path.join(H, "profile.json"), "w"), separators=(",", ":"))
print(len(out["miles"]), "points; ground tops out at", out["top_ground"], "ft, track at", out["top_track"], "ft; climbs", out["climb"], "drops", out["drop"], "ft"); [print(r) for r in runs]
