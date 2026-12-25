"""Finds a farmland route round the east of Columbus, from I-71 near mile 95 past Rickenbacker and Intel and back to I-71 near mile 134.

Why: from mile 100.5 to 122 the middle of I-71 is 12 to 40 ft wide, too narrow for two tracks, and both plants sit east of the city.
How: a grid of 0.2 mile squares. Open country costs 1 a mile, inside a big town's limit 2, a built-up area 3, a village 15. Each road through a square
     adds 1.3 (a bridge), and squares packed with streets (over 0.35 mile of street) cost far more, because streets close together mean
     houses. The script takes the cheapest path through the two must-reach points, straightens it, rounds the corners, then asks ODOT
     which roads and railroads, and the US Geological Survey which streams, it meets.
Run: python3 work/line-engineer/bypass.py            Needs numpy, shapely, data/bypass_base.json (fetch_bypass.py) and a network the first time.
Writes: data/bypass_line.json (points and miles) and data/bypass_crossings.csv (every road, railroad and named stream it meets)
This is good to about half a mile: enough to count crossings and price it, not enough to buy land.
"""
import csv
import heapq
import json
import math
import os
import urllib.parse
import urllib.request

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, shape
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
BASE = json.load(open(D("bypass_base.json")))
C = np.array(json.load(open(D("i71_shape.json"))))
LAT0, LON0 = 39.62, -83.36
KX, KY = 69.172 * math.cos(math.radians(40.03)), 69.03          # miles per degree here
xy = lambda lon, lat: ((lon - LON0) * KX, (lat - LAT0) * KY)
ll = lambda x, y: (LON0 + x / KX, LAT0 + y / KY)
i71 = lambda m: (float(np.interp(m, C[:, 0], C[:, 1])), float(np.interp(m, C[:, 0], C[:, 2])))
STEP = 0.2
W, H = int(0.96 * KX / STEP), int(0.84 * KY / STEP)
START, END_CHOICES, END = 94.8, [134.5, 139.2], 139.2
# Leaves at 94.8: just past Big Darby Creek (a protected river I-71 already bridges at 92.6) and exit 94, before Young Road's bridge at 95.4.
# Returns at 139.2: past the four lowest bridges in open country (134.0, 135.2, 136.5, 138.6), before State Route 61's bridge at 140.1.
MUST = [("fields just south of the Rickenbacker warehouses and rail yard", (-82.938, 39.7692)), ("between Intel and the New Albany business park", (-82.712, 40.098))]


def polys(kind):
    out = []
    for t in BASE[kind]:
        rings = [Polygon([xy(*p[:2]) for p in r]) for r in t["rings"] if len(r) > 3]
        out.append((t["name"], unary_union([r.buffer(0) for r in rings])))
    return out


def weights():
    gx, gy = np.meshgrid((np.arange(W) + .5) * STEP, (np.arange(H) + .5) * STEP)
    w = np.ones((H, W))
    for kind, cost in (("towns", 2.0), ("urban", 3.0)):
        zone = unary_union([p for _, p in polys(kind)])
        shapely.prepare(zone)
        w = np.where(shapely.contains_xy(zone, gx, gy), np.maximum(w, cost), w)
    villages = unary_union([p.buffer(0.15) for _, p in polys("towns") if p.area < 3])          # a town under 3 square miles is all houses: stay 0.15 mile off
    w = np.where(shapely.contains_xy(villages, gx, gy), 15.0, w)
    streets = np.load(D("bypass_streets.npy"))                      # fetch_streets.py: miles of street in each square
    return w + 1.3 * streets / STEP + 30 * np.maximum(streets - 0.35, 0) / STEP


MOVES = [(a, b) for a in range(-3, 4) for b in range(-3, 4) if math.gcd(abs(a), abs(b)) == 1]


def path(w, a, b):
    s, t = [tuple(int(v / STEP) for v in xy(*p)) for p in (a, b)]
    best, back, heap = {s: 0.0}, {}, [(0.0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == t:
            break
        if d > best[u]:
            continue
        for dx, dy in MOVES:
            v = (u[0] + dx, u[1] + dy)
            if 0 <= v[0] < W and 0 <= v[1] < H:
                n = max(abs(dx), abs(dy))
                cost = np.mean([w[u[1] + round(dy * k / n), u[0] + round(dx * k / n)] for k in range(n + 1)])
                e = d + math.hypot(dx, dy) * STEP * cost
                if e < best.get(v, 1e9):
                    best[v], back[v] = e, u
                    heapq.heappush(heap, (e, v))
    out = [t]
    while out[-1] != s:
        out.append(back[out[-1]])
    pts = [((x + .5) * STEP, (y + .5) * STEP) for x, y in out[::-1]]
    pts[0], pts[-1] = xy(*a), xy(*b)
    return pts, best[t]


def smooth(pts, spread=0.24):
    """Straighten to within 0.15 mile, then blur the corners (a bell curve 0.24 mile wide), which leaves wide, even curves."""
    L = LineString(LineString(pts).simplify(0.15))
    n = int(L.length / 0.05)
    p = np.array([L.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)])
    step, reach = L.length / n, int(3 * spread / (L.length / n))
    k = np.exp(-0.5 * (np.arange(-reach, reach + 1) * step / spread) ** 2)
    k /= k.sum()
    wide = np.vstack([2 * p[0] - p[reach:0:-1], p, 2 * p[-1] - p[-2:-reach - 2:-1]])          # mirror the ends so they stay put
    return np.column_stack([np.convolve(wide[:, j], k, "valid") for j in (0, 1)])


def tightest(p):
    best = 1e9
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        ab, bc, ca = math.dist(a, b), math.dist(b, c), math.dist(c, a)
        area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        if area > 1e-9:
            best = min(best, ab * bc * ca / (4 * area))
    return best * 5280


def ask(url, q):
    d = json.load(urllib.request.urlopen(url, data=urllib.parse.urlencode(q).encode(), timeout=150))
    if "error" in d:
        raise SystemExit(str(d["error"]))
    return d["features"]


def crossings(p):
    """Every public road, railroad and stream the line meets, from ODOT's road file and the US Geological Survey's stream file."""
    geo = [list(map(lambda v: round(v, 6), ll(*q))) for q in p]
    line = json.dumps({"paths": [geo], "spatialReference": {"wkid": 4326}})
    q = {"geometry": line, "geometryType": "esriGeometryPolyline", "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "f": "json"}
    L = LineString(p)
    rows = []
    f = ask("https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0/query",
            {**q, "outFields": "NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD", "returnGeometry": "true"})
    for x in f:
        a = x["attributes"]
        for part in x["geometry"]["paths"]:
            if len(part) < 2:
                continue
            hit = LineString([xy(*c[:2]) for c in part]).intersection(L)
            for g in getattr(hit, "geoms", [hit]):
                if not g.is_empty:
                    rows.append(["road", L.project(shapely.centroid(g)), a["NLF_ID"], a["ROUTE_TYPE"], f"{a['ROUTE_TYPE']} {str(a['ROUTE_NBR'] or '').lstrip('0')} {a.get('STREET_NAME') or ''}".strip(), a["LANES_NBR"], a["ADT_TOTAL_NBR"]])
    for t in BASE["rails"]:
        for part in t["paths"]:
            hit = LineString([xy(*c[:2]) for c in part]).intersection(L) if len(part) > 1 else None
            if hit is not None:
                for g in getattr(hit, "geoms", [hit]):
                    if not g.is_empty:
                        rows.append(["railroad", L.project(shapely.centroid(g)), "", "", t["name"], "", ""])
    for x in ask("https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query", {**q, "outFields": "gnis_name,ftype,lengthkm", "returnGeometry": "true"}):
        a = {k.lower(): v for k, v in x["attributes"].items()}
        for part in x["geometry"]["paths"]:
            hit = LineString([xy(*c[:2]) for c in part]).intersection(L) if len(part) > 1 else None
            if hit is not None:
                for g in getattr(hit, "geoms", [hit]):
                    if not g.is_empty:
                        rows.append(["stream", L.project(shapely.centroid(g)), "", str(a.get("ftype")), a.get("gnis_name") or "unnamed", "", ""])
    return rows


if __name__ == "__main__":
    w = weights()
    legs = [path(w, i71(START), MUST[0][1]), path(w, MUST[0][1], MUST[1][1])]
    ends = []
    for m in END_CHOICES:
        q, c = path(w, MUST[1][1], i71(m))
        ends.append((m, q))
        whole = LineString(smooth(legs[0][0] + legs[1][0][1:] + q[1:])).length
        print(f"  back to I-71 at mile {m}: {whole:.1f} miles of farmland route, {whole + END_CHOICES[-1] - m:.1f} miles of new line to reach mile {END_CHOICES[-1]}")
    end, q = [e for e in ends if e[0] == END][0]
    pts = legs[0][0] + legs[1][0][1:] + q[1:]
    p = smooth(pts)
    L = LineString(p)
    print(f"leaves I-71 at mile {START}, returns at mile {end}; {L.length:.1f} miles long against {end - START:.1f} on I-71; tightest curve {tightest(p):,.0f} ft radius")
    for kind in ("towns", "urban"):
        inside = [(n, L.intersection(g).length) for n, g in polys(kind)]
        print(f"  miles inside {kind}:", ", ".join(f"{n.title()} {v:.1f}" for n, v in inside if v > 0.05) or "none")
    for n, spot in MUST:
        print(f"  {n}: mile {L.project(shapely.Point(xy(*spot))):.1f} of the route")
    json.dump({"leaves_i71_mile": START, "returns_i71_mile": end, "miles": round(L.length, 2),
               "points": [[round(L.project(shapely.Point(a)), 3), *map(lambda v: round(v, 6), ll(*a))] for a in p]}, open(D("bypass_line.json"), "w"))
    rows = sorted(crossings(p), key=lambda r: r[1])
    seen, keep = [], []
    for r in rows:                                            # divided roads and overlaps show up twice; keep one per 0.03 mile and name
        near = [t for t in seen[-8:] if abs(r[1] - t[1]) < 0.06 and r[0] == t[0]]
        if any(r[4] == t[4] or (r[2] and r[2][:14] == t[2][:14]) or r[0] == "railroad" for t in near):       # two railroads side by side need one bridge
            continue
        if r[0] == "road" and not r[5] and any(abs(r[1] - t[1]) < 0.02 for t in rows if t is not r and t[0] == "road" and t[5]):
            continue                                          # a second name for the same road
        seen.append(r)
        keep.append(r)
    with open(D("bypass_crossings.csv"), "w", newline="", encoding="utf-8") as h:
        o = csv.writer(h)
        o.writerow(["route_mile", "what", "type", "name", "lanes", "vehicles_a_day"])
        o.writerows([round(r[1], 2), r[0], r[3], r[4], r[5], r[6]] for r in keep)
    n = {}
    for r in keep:
        n[(r[0], r[3])] = n.get((r[0], r[3]), 0) + 1
    print("  meets:", n)
