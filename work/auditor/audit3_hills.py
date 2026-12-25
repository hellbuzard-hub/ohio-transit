"""Auditor's own check of the hills on the Columbus to Newark line: road length, the 3% limit, the tunnels.
Own method, not sea.py's: for every quarter mile, the least cut that any line of 3% or less must make there, with fills up to F ft.
least_cut(i) = max over j of ( ground_i - ground_j - F - 3% * distance(i, j) ).  Where that is over 120 ft, a tunnel is forced.
Run: python3 work/auditor/audit3_hills.py    Reads work/sea-line/data only. Writes nothing."""
import csv, json, math, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "..", "sea-line", "data"); G = .03
P = json.load(open(os.path.join(S, "road_nj_i70_i76_i78.json"), encoding="utf-8"))["points"]
def hav(a, b):
    p, q = math.radians(a[1]), math.radians(b[1]); d = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(d))
own = sum(hav(a[1:3], b[1:3]) for a, b in zip(P, P[1:]))
print(f"road length from its own points: {own:.1f} miles (file says {P[-1][0]:.1f})")
rows = [r for r in csv.reader(open(os.path.join(S, "height_nj_i70_i76_i78.csv"), encoding="utf-8")) if r and r[0].replace(".", "", 1).isdigit()]
m = np.array([float(r[0]) for r in rows]); g = np.array([float(r[3]) for r in rows]); d = np.abs(m[:, None] - m[None, :]) * 5280
print(f"highest ground on the road {g.max():.0f} ft at mile {m[int(np.argmax(g))]:.2f}; steepest quarter mile of ground {np.max(np.abs(np.diff(g)) / 1320) * 100:.1f}%")
for F in (0, 50, 100, 200):
    need = (g[:, None] - g[None, :] - F - G * d).max(axis=1); t = need > 120; runs = []; i = 0
    while i < len(t):
        if t[i]:
            j = i
            while j + 1 < len(t) and t[j + 1]: j += 1
            runs.append((round(float(m[i]), 2), round((j - i + 1) * .25, 2), round(float(need[i:j + 1].max())))); i = j
        i += 1
    print(f"fills up to {F} ft: forced tunnels (start mile, length, deepest cut ft): {runs}; total {sum(r[1] for r in runs):.2f} miles")
