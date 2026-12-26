"""The sharpest curves on the first line's new route, and how hard our long car pushes the rail there.
Run: python3 work/lead/curve_own/curve.py      Needs numpy. Uses the car engineer's ride model, unchanged. Reads work/route-own/route_own.geojson. Writes curve.json."""
import json, math, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); sys.path[:0] = [os.path.join(W, "car-engineer"), os.path.join(W, "break-physics")]
import curves as C, ride_model as rm
LINE = sorted((q for q in json.load(open(os.path.join(W, "route-own", "route_own.geojson"), encoding="utf-8"))["features"] if q["geometry"]["type"] == "LineString"), key=lambda q: q["properties"]["miles_from_south_end"][0])
KX, KY = math.cos(math.radians(40.2)) * 69.17, 69.05; P = []
for q in LINE:
    a, b = q["properties"]["miles_from_south_end"]; X = q["geometry"]["coordinates"]; d = np.r_[0, np.cumsum([math.hypot((v[0] - u[0]) * KX, (v[1] - u[1]) * KY) for u, v in zip(X, X[1:])])]
    P += [(a + (b - a) * t / d[-1], *x[:2]) for t, x in zip(d, X)]
P = sorted({round(p[0], 5): p for p in P}.values()); s, r = C.radii(P, .3); order = np.argsort(r); seen = []
for i in order:
    if all(abs(s[i] - s[j]) > 1 for j in seen): seen.append(i)
    if len(seen) == 8: break
print("sharpest places, one a mile:", ", ".join(f"mile {s[i]:.1f} {r[i]:,.0f} ft" for i in seen)); print(f"under 3,000 ft {(r < 3000).mean():.1%} of the line, under 6,000 ft {(r < 6000).mean():.1%}")
out = dict(tightest_ft=round(float(r.min())), at_mile=round(float(s[r.argmin()]), 1), under_3000=round(float((r < 3000).mean()), 4), under_6000=round(float((r < 6000).mean()), 4), push={})
for ft in (1350, 1980, 2144, 2300, 2500, 3000, 3800):
    row = []
    for b in rm.BOXES:
        lv, _, ang = C.model(b, wheelbase_ft=28.0).curve(ft, 45, rm.TRACK[4]["twist"], 57.5, 3.0); row.append((b, round(float(lv), 3), round(float(ang), 2)))
    out["push"][ft] = row; print(f"{ft:6,d} ft at 45 mph: side push over load " + ", ".join(f"{b} {lv:.2f}" for b, lv, _ in row) + f"; the wheel sits {row[0][2]:.2f} degrees off the rail (limit 1.0)")
json.dump(out, open(os.path.join(H, "curve.json"), "w"), indent=1)
