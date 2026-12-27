"""Are any of the film's loading yards on a park or other protected land, and how many buildings stand near each? Looks at every yard in web/data/land/index.js. Cleveland's stands on a track of its own, off to the side of I-71 (work/lead/world/port_way.py); find.py searched for its spot. Also notes each yard's true mile and place on the map, which farther.py reads.
Source of the parks: US Geological Survey, Protected Areas Database (see parks.py). Run from work/lead/world: python3 ../north_yard/yards_check.py     Prints, and writes yards_check.json beside it."""
import json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(".")); import build_world as B, port_way as W
from parks import URL, owner, title
def ask(box):
    p = dict(where="1=1", geometry=",".join(f"{v:.5f}" for v in box), geometryType="esriGeometryEnvelope", inSR=4326, spatialRel="esriSpatialRelIntersects", outFields="Unit_Nm,Loc_Own,Own_Type,Des_Tp", returnGeometry="true", outSR=4326, maxAllowableOffset=.00005, f="json")
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(p), timeout=60) as r: j = json.load(r)
    assert "error" not in j, j; return j["features"]
ROOT = os.path.join(H, "..", "..", ".."); read = lambda t: json.loads(t.split("=", 1)[1].rstrip().rstrip(";")); L = read(open(os.path.join(ROOT, "web", "data", "land", "index.js"), encoding="utf-8").read()); jobs = []
for which, q in L.items():
    if "yards" not in q: continue          # the lake's shore
    (E, N, Z, G, M), X, DATA, name = B.route_of(which); s = np.arange(len(E)) * B.STEP; te, tn = np.gradient(E, s), np.gradient(N, s); hz = np.load(os.path.join(DATA, "homes.npz")); T = LineString(np.column_stack([E, N])); he, hn = B.tm(hz["lon"], hz["lat"]); near = shapely.dwithin(T, shapely.points(he, hn), 700); tree = shapely.STRtree(shapely.points(he[near], hn[near]))
    for y in q["yards"]:
        o = W.SPOT["off"] if y[0] == "North end" else 0          # how far its own main tracks lie from the line
        c, sd = float(y[1]), y[2]; e, n, a, b = (float(np.interp(c, s, v)) for v in (E, N, te, tn)); k = np.hypot(a, b); a, b = a / k, b / k; f = lambda u, w: (e + a * u + b * sd * w, n + b * u - a * sd * w)
        P = Polygon([f(-380, o + 6), f(380, o + 6), f(380, o + 90), f(-380, o + 90)]); spot = [round(float(v[0]), 5) for v in B.inv(np.array([f(0, o + 48)[0]]), np.array([f(0, o + 48)[1]]))]; lon, lat = B.inv(np.array([v[0] for v in P.buffer(1500).envelope.exterior.coords]), np.array([v[1] for v in P.buffer(1500).envelope.exterior.coords])); jobs.append((which, y[0], P, (lon.min(), lat.min(), lon.max(), lat.max()), len(tree.query(P.buffer(150), "contains")), len(tree.query(P.buffer(300), "contains")), round(float(np.interp(c, s, M)), 2), spot))          # M: the line's own true miles; meters in this file run a little long, so don't turn them into miles by hand
with ThreadPoolExecutor(4) as ex: got = list(ex.map(lambda j: ask(j[3]), jobs))
out = []
for (which, nm, P, box, h150, h300, mile, spot), fs in zip(jobs, got):
    best = (9999, "none within a mile")
    for g in fs:
        for r in g["geometry"]["rings"]:
            q = np.array(r); en = np.column_stack(B.tm(q[:, 0], q[:, 1]))
            if len(en) > 3: best = min(best, (round(shapely.make_valid(Polygon(en)).distance(P)), f"{title(g['attributes'])} ({owner(g['attributes'])})"))
    out.append(dict(line=which, yard=nm, true_mile=mile, lon_lat=spot, park_m=best[0], park=best[1], buildings_150m=h150, buildings_300m=h300)); print(f"{which:7s}{nm:26s} nearest park or protected land {best[0]:5d} m  {best[1][:60]:62s} buildings within 150 m {h150:3d}, 300 m {h300:3d}")
json.dump(out, open(os.path.join(H, "yards_check.json"), "w", encoding="utf-8"), indent=1)
