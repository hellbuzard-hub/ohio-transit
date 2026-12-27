"""Puts each highway's middle line in order, east to west, as one string of points a tenth of a mile apart. Run: python3 work/route-branches/highway.py     Reads data/highways.json, writes data/highway_lines.json"""
from net import *
import math
import numpy as np
W = json.load(open(D("highways.json"))); true = lambda lon, lat: np.hypot(np.diff(lon) * 69.172 * np.cos(np.radians((lat[1:] + lat[:-1]) / 2)), np.diff(lat) * 69.03)
def ordered(rows, keep):
    """pieces on the counting side only, tied end to end by the nearest free end, starting at the most easterly end"""
    P = [np.array(p)[:, :2] for r in rows if keep(r["NLF_ID"]) for p in r["paths"] if len(p) > 1]; e = [(p[0], p[-1]) for p in P]; left = set(range(len(P))); i, f = max(((i, f) for i in left for f in (0, 1)), key=lambda q: e[q[0]][q[1]][0]); line = [P[i] if f == 0 else P[i][::-1]]; left.discard(i); jumps = []
    while left:
        at = line[-1][-1]; d, i, f = min((math.hypot((e[i][f][0] - at[0]) * 52, (e[i][f][1] - at[1]) * 69), i, f) for i in left for f in (0, 1))
        if d > 1.5: jumps.append((round(d, 2), len(left))); break
        if d > .05: jumps.append(round(d, 2))
        line.append(P[i] if f == 0 else P[i][::-1]); left.discard(i)
    q = np.vstack(line); k = np.r_[True, np.hypot(*np.diff(q, axis=0).T) > 1e-7]; q = q[k]; d = np.r_[0, np.cumsum(true(q[:, 0], q[:, 1]))]; t = np.linspace(0, d[-1], int(round(d[-1] / .1)) + 1); return np.column_stack([np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]), d[-1], jumps, len(left)
out = {}
for nm, src, keep in (("Turnpike", "I-80", lambda n: n.endswith("*KC")), ("US-35", "US-35", lambda n: n.endswith("**C")), ("I-71", "I-71", lambda n: n.endswith("**C"))):
    q, m, j, left = ordered(W[src], keep); out[nm] = np.round(q, 6).tolist(); print(nm, f"{m:.1f} miles,", len(q), "points; joints wider than 0.05 mile:", j, "pieces left over:", left)
    for i in range(0, len(q), 50): print(f"   {i / 10:5.1f} {q[i, 0]:.4f} {q[i, 1]:.4f}", end=";" if (i // 50) % 5 != 4 else "\n")
    print()
json.dump(out, open(D("highway_lines.json"), "w"), separators=(",", ":"))
