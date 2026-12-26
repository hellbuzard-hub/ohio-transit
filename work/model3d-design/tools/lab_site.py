"""Reads the research center's real site (never writes there) and prints it in my scene's feet: X runs down the line toward Cincinnati, Y away from the line. python -B work/model3d-design/tools/lab_site.py"""
import json, math, os
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "..", ".."); load = lambda *p: json.load(open(os.path.join(R, *p), encoding="utf-8"))
LA, LO = 39.632, -83.520; kx, ky = math.cos(math.radians(LA)) * 365228.0, 364567.0; T = lambda p: ((p[0] - LO) * kx, (p[1] - LA) * ky); P = []
for f in load("work", "route-own", "route_own.geojson")["features"]:
    if f["geometry"]["type"] == "LineString": P += [T(p) for p in f["geometry"]["coordinates"]][1 if P else 0:]
LINE = LineString(P); c0 = np.array(T((-83.51698, 39.62325))); s0 = LINE.project(Point(c0)) + 900; a, b = (np.array(LINE.interpolate(s0 + k * 550).coords[0]) for k in (-1, 1)); t = (b - a) / np.hypot(*(b - a)); n = np.array([t[1], -t[0]]); n = n if (c0 - a) @ n > 0 else -n; mid = (a + b) / 2
X = lambda p: (-float((np.array(p) - mid) @ t), float((np.array(p) - mid) @ n)); r = lambda g: [[round(v) for v in X(p)] for p in g]
view = box(-2600, -400, 4300, 9600)
print("our line", r([LINE.interpolate(s0 + d).coords[0] for d in (-2500, -1500, -1000, -550, 0, 550, 1000, 1500, 2500)]))
for q in load("work", "route-own", "data", "roads.json"):
    for g in q[7]:
        L = LineString([X(T(p)) for p in g]) if len(g) > 1 else None
        if L is not None and L.intersects(view): print("road", q[:5], [[round(v) for v in p] for p in L.intersection(view.buffer(300)).simplify(12).coords] if L.intersection(view.buffer(300)).geom_type == "LineString" else "many", "length", round(L.length))
near = load("work", "research-center", "buildings_near.json"); print("buildings file", {k: v for k, v in near.items() if k != "rows"}, len(near["rows"]))
pts = sorted((round(X(T(p[:2]))[1]), round(X(T(p[:2]))[0]), p[2:]) for p in near["rows"] if view.contains(Point(X(T(p[:2]))))); print("buildings", [(x, y, *k) for y, x, k in pts])
site = [X(T(p)) for p in load("work", "research-center", "site.geojson")["features"][1]["geometry"]["coordinates"][0]]; print("outline", [[round(v) for v in p] for p in site])
for name, i in (("streams.json", 1), ("streams.json", 2)):
    try:
        for q in load("work", "route-own", "data", name):
            for g in q[i]:
                L = LineString([X(T(p)) for p in g]) if len(g) > 1 else None
                if L is not None and L.intersects(view): print(name, q[0], [[round(v) for v in p] for p in L.simplify(20).coords][:14])
    except Exception as e: print(name, i, type(e).__name__)
