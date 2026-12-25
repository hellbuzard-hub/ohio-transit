"""Writes route.geojson for the map: one line for each stretch, with its miles, cross-section, reason and cost, plus points for exits and ends.

Run: python3 work/line-engineer/make_route.py        Needs numpy. Points are [longitude, latitude].
Every line has from_i71_mile, to_i71_mile, i71_mile (its middle), cross_section, base_plan, why, and cost per mile in $ million: low, likely, high.
Costs are all in and leave out the power cable. The lines in the middle of I-71 are good to a few feet; the farmland line to about half a mile.
"""
import json
import math
import os

import numpy as np
from shapely.geometry import LineString

import corridor as c
import costs

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
S = np.array(json.load(open(D("i71_shape.json"))))
N = np.array(json.load(open(D("i71_shape_N.json"))))
FT = 364567.0


def middle(m, aside_ft=0):
    """Half way between the two roadways; aside_ft moves it to the north or west side of the highway."""
    lon, lat = np.interp(m, S[:, 0], S[:, 1]), np.interp(m, S[:, 0], S[:, 2])
    k = math.cos(math.radians(lat))
    X, Y = (N[:, 1] - lon) * k * FT, (N[:, 2] - lat) * FT
    sx, sy = np.diff(X), np.diff(Y)
    t = np.clip(-(X[:-1] * sx + Y[:-1] * sy) / np.maximum(sx * sx + sy * sy, 1e-9), 0, 1)
    px, py = X[:-1] + t * sx, Y[:-1] + t * sy
    j = int(np.hypot(px, py).argmin())
    x, y = px[j] / 2, py[j] / 2
    if aside_ft:
        d = np.array([(np.interp(m + .05, S[:, 0], S[:, i]) - np.interp(m - .05, S[:, 0], S[:, i])) * f for i, f in ((1, k * FT), (2, FT))])
        d /= np.hypot(*d)
        x, y = x - d[1] * aside_ft, y + d[0] * aside_ft
    return [round(float(lon + x / k / FT), 5), round(float(lat + y / FT), 5)]


def line(a, b, aside=lambda m: 0):
    pts = [middle(m, aside(m)) for m in np.r_[np.arange(a, b, .1), min(b, S[-1, 0])]]
    return [list(p) for p in LineString(pts).simplify(0.00008).coords]


def per_mile(f, miles):
    t = [x / miles / 1e6 for x in costs.three(f)]
    return {"cost_low_musd_per_mile": round(t[0], 1), "cost_likely_musd_per_mile": round(t[1], 1), "cost_high_musd_per_mile": round(t[2], 1)}


def features():
    out = []
    for s in c.STRETCHES:
        a, b, kind, base, why = s
        bump = (lambda m: 300 * math.sin(math.pi * (m - a) / (b - a)) ** .5) if kind == "river bridge" else (lambda m: 0)
        out.append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": line(a, b, bump)},
                    "properties": {"layer": "stretch", "from_i71_mile": a, "to_i71_mile": b, "i71_mile": round((a + b) / 2, 1), "miles": round(b - a, 1), "cross_section": kind, "base_plan": base, "why": why,
                                   **per_mile(lambda v: costs.stretch_cost(s, v), b - a)}})
    P = json.load(open(D("bypass_line.json")))
    pts = [[round(p[1], 5), round(p[2], 5)] for p in P["points"]]
    pts = [middle(c.LEAVES)] + pts[1:-1] + [middle(c.RETURNS)]
    out.append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": [list(p) for p in LineString(pts).simplify(0.0001).coords]},
                "properties": {"layer": "stretch", "from_i71_mile": c.LEAVES, "to_i71_mile": c.RETURNS, "i71_mile": round((c.LEAVES + c.RETURNS) / 2, 1), "miles": round(P["miles"], 1), "cross_section": "farmland", "base_plan": True,
                               "why": "Columbus fills the middle of I-71 from mile 100.5 to 122.5, and Rickenbacker and Intel both lie east of the city. The line goes past both on its own land. Good to about half a mile.",
                               **per_mile(costs.farm_cost, c.bypass_miles())}})
    B = np.array(P["points"])
    at = lambda r: [round(float(np.interp(r, B[:, 0], B[:, 1])), 5), round(float(np.interp(r, B[:, 0], B[:, 2])), 5)]
    point = lambda xy, name, what, **k: {"type": "Feature", "geometry": {"type": "Point", "coordinates": xy}, "properties": {"layer": "point", "name": name, "what": what, **k}}
    fly, ex = [round(x / 1e6, 1) for x in costs.three(lambda v: costs.all_in(costs.flyover(v), v))], [round(x / 1e6, 1) for x in costs.three(lambda v: costs.all_in(costs.exit_ramp(v), v))]
    for m, n in ((26.5, "South end, by Mason and Lebanon (Cincinnati)"), (231.4, "North end, at North Royalton and Strongsville (Cleveland)")):
        out.append(point(middle(m), n, "end of the line: both tracks leave the middle", i71_mile=m, cost_musd=fly))
    for m, n in ((c.LEAVES, "Out of the middle to farmland"), (c.RETURNS, "Back into the middle"), (34.2, "Out to the river bridge"), (36.1, "Back from the river bridge")):
        out.append(point(middle(m), n, "flyover for both tracks", i71_mile=m, cost_musd=fly))
    for m, n in ((67.0, "Jeffersonville"), (173.0, "Mansfield")):
        out.append(point(middle(m), n, "port exit over one side of the highway", i71_mile=m, cost_musd=ex))
    for r, n in ((11.5, "Rickenbacker"), (46.3, "Intel and New Albany")):
        out.append(point(at(r), n, "port exit in farmland, plain switches", route_mile=r))
    return out


if __name__ == "__main__":
    F = features()
    with open(os.path.join(HERE, "route.geojson"), "w", encoding="utf-8") as h:
        json.dump({"type": "FeatureCollection", "name": "Ohio Swarm Line, I-71 line, work/line-engineer/make_route.py", "features": F}, h, separators=(",", ":"))
    L = [f for f in F if f["geometry"]["type"] == "LineString"]
    print(f"route.geojson: {len(L)} stretches, {len(F) - len(L)} points, {os.path.getsize(os.path.join(HERE, 'route.geojson')) / 1000:.0f} kB, {sum(len(f['geometry']['coordinates']) for f in L)} line points")
