"""Do two locked noses touch anywhere they shouldn't? Fills every part of one nose with points and looks for them inside the parts of the other.
Run: python3 work/lead/lock_clash.py [lip reach in inches]"""
import json, os, sys, itertools
import numpy as np, shapely
H = os.path.dirname(os.path.abspath(__file__)); M = json.load(open(os.path.join(H, "..", "lock-engineer", "model3d.json"), encoding="utf-8"))["parts"]
rng = np.random.default_rng(2); AX = {"x": 0, "y": 1, "z": 2}
def prep(p):
    q = dict(p)
    if p["shape"] == "extrude":
        a, b = [AX[c] for c in p["plane"]]; c = 3 - a - b; g = shapely.Polygon(p["points"], p.get("holes") or []); g = g if g.is_valid else g.buffer(0); shapely.prepare(g); q.update(ab=(a, b), c=c, g=g)
        lo, hi = [0] * 3, [0] * 3; x0, y0, x1, y1 = g.bounds; lo[a], hi[a], lo[b], hi[b], lo[c], hi[c] = x0, x1, y0, y1, p["from"], p["to"]
    elif p["shape"] == "box": lo, hi = [np.array(p["at"]) + s * np.array(p["size"]) / 2 for s in (-1, 1)]
    else:
        k = AX[p["axis"]]; e = np.full(3, p["radius"]); e[k] = p["length"] / 2; lo, hi = np.array(p["at"]) - e, np.array(p["at"]) + e
    q.update(lo=np.array(lo, float), hi=np.array(hi, float)); return q
def inside(q, P):
    ok = np.all((P >= q["lo"]) & (P <= q["hi"]), axis=1)
    if not ok.any() or q["shape"] == "box": return ok
    i = np.where(ok)[0]; S = P[i]
    if q["shape"] == "extrude": good = shapely.contains_xy(q["g"], S[:, q["ab"][0]], S[:, q["ab"][1]])
    else: k = AX[q["axis"]]; o = [z for z in range(3) if z != k]; good = ((S[:, o] - np.array(q["at"])[o]) ** 2).sum(1) <= q["radius"] ** 2
    ok[i] = good; return ok
FACE = 262.0
def clash(parts, n=60000, skip=("hook-plate", "link")):
    Q = [prep(p) for p in parts if p["group"] in ("nose", "hook-plate", "link", "servo", "power-head")]; hits = []
    for a in Q:
        P = rng.uniform(a["lo"], a["hi"], (n, 3)); P = P[inside(a, P)]
        if not len(P): continue
        R = P * [-1, -1, 1] + [0, 2 * FACE, 0]                        # the other car's nose is this one turned half round
        vol = np.prod(a["hi"] - a["lo"]) / n
        for b in Q:
            if a["group"] in skip and b["group"] in skip or a["name"].startswith("Spring") or b["name"].startswith("Spring") or "ower" in a["name"] and "ower" in b["name"]: continue      # hooks, links, pads and power pins are meant to meet
            k = inside(b, R)
            if k.sum() * vol > .02: hits.append((round(float(k.sum() * vol), 2), a["name"], b["name"], [round(float(x), 1) for x in R[k].min(0)], [round(float(x), 1) for x in R[k].max(0)]))
    return sorted(hits, reverse=True)
def lips(parts, out):
    r = []
    for p in parts:
        if p["name"] in ("Top guide lip", "Bottom guide lip"):
            s = 1 if p["name"][0] == "T" else -1; f = out - 3.35; p = dict(p, points=[[262.0, 34.5 + s * 3.35], [262 + f, 34.5 + s * out], [262 + f, 34.5 + s * (out + .6)], [262.0, 34.5 + s * 4.2]])
        r.append(p)
    return r
if __name__ == "__main__":
    out = float(sys.argv[1]) if len(sys.argv) > 1 else 8.2
    print(f"LIPS OUT TO {out} in, reach {out - 2.55:.2f} in up or down. Cubic inches where two locked noses overlap:")
    for v, a, b, lo, hi in clash(lips(M, out)): print(f"  {v:6.2f}  {a:42s} in {b:42s} from {lo} to {hi}")
