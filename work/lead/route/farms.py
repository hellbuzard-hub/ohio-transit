"""Which farms does the first line really cut in two, and how much land ends up on the wrong side? The law helper guessed it from farm sizes (work/law-and-permits/own_land_sums.py); this measures it on the state's map of land pieces.
Ohio law lets a farm of 15 acres or more that is cut in two ask for its own crossing at our cost (https://codes.ohio.gov/ohio-revised-code/section-4955.27).
Only shapes and the land-use code are asked for. No names, no addresses, nothing about any owner is fetched or kept.
Run: python3 work/lead/route/farms.py      After work/route-own/line.py. Needs a network, about a minute. Writes farms.json
Source: Ohio's statewide parcel map, https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0"""
import contextlib, io, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, shapely
from shapely.geometry import LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); U = "https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0/query"
sys.path.insert(0, os.path.join(W, "line-engineer"))
with contextlib.redirect_stdout(io.StringIO()): import costs as C
ACRE, BIG, HALF = 43560, 15, 60                                             # square feet; acres in the law; half of our 120 ft strip
def ask(q):
    for k in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(U, data=urllib.parse.urlencode({**q, "f": "json"}).encode(), headers={"User-Agent": "python-urllib"}), timeout=90))
            if "error" not in d: return d
            print("  server says", str(d["error"])[:120], flush=True)
        except Exception as e: print("  try again:", str(e)[:80], flush=True)
        time.sleep(2 * (k + 1))
    raise SystemExit("no answer")
L = json.load(open(os.path.join(W, "route-own", "data", "line.json"))); mile, lon, lat, kind = (np.array(L[k]) for k in ("mile", "lon", "lat", "kind"))
runs = [r for r in np.split(np.arange(len(kind)), np.flatnonzero(kind[1:] != kind[:-1]) + 1) if kind[r[0]] in ("own", "farm") or kind[r[0]].startswith(("own", "farm"))]; parts = [r[a:a + 151] for r in runs for a in range(0, len(r) - 1, 150)]
def ids(r):
    p = [[round(float(x), 6), round(float(y), 6)] for x, y in zip(lon[r][::3], lat[r][::3])]
    return ask({"where": f"Shape__Area >= {BIG * ACRE}", "geometry": json.dumps({"paths": [p], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryPolyline", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "returnIdsOnly": "true"}).get("objectIds") or []
t0 = time.time()
with ThreadPoolExecutor(3) as ex: got = list(ex.map(ids, parts))
first = {}
for r, g in zip(parts, got):
    for i in g: first.setdefault(i, r)
todo = sorted(first); print(f"{len(todo)} pieces of {BIG} acres or more touch the middle of the line, {time.time() - t0:.0f} s", flush=True)
def shapes(k):
    d = ask({"objectIds": ",".join(map(str, k)), "outFields": "OBJECTID,StateLUC", "returnGeometry": "true", "outSR": 4326, "geometryPrecision": 6, "maxAllowableOffset": .00001})
    return [(f["attributes"]["OBJECTID"], str(f["attributes"].get("StateLUC") or ""), f["geometry"]["rings"]) for f in d["features"] if f.get("geometry")]
with ThreadPoolExecutor(3) as ex: F = [q for g in ex.map(shapes, [todo[a:a + 60] for a in range(0, len(todo), 60)]) for q in g]
print(f"{len(F)} shapes, {time.time() - t0:.0f} s", flush=True)
M = 5280 * 69.055                                                           # feet in a degree of latitude near 40 north; the small error is under 0.2%
def flat(xy, lo, la): xy = np.asarray(xy, float); return np.column_stack([(xy[:, 0] - lo) * M * 1.0032 * np.cos(np.radians(la)), (xy[:, 1] - la) * M])
rows, seen = [], set()
for oid, luc, rings in F:
    lo, la = rings[0][0]; key = tuple(rings[0][0]) + tuple(rings[0][len(rings[0]) // 2]) + (len(rings[0]),)
    if key in seen: continue                                                # the same piece is sometimes in the map twice
    seen.add(key); poly = None
    for g in rings:
        q = Polygon(flat(g, lo, la)).buffer(0); poly = q if poly is None else poly.symmetric_difference(q)
    r = first[oid]; near = np.flatnonzero((np.abs(lon - lo) < .06) & (np.abs(lat - la) < .05)); ln = LineString(flat(np.column_stack([lon[near], lat[near]]), lo, la)) if len(near) > 1 else None
    if ln is None or not ln.intersects(poly): continue
    left = poly.difference(ln.buffer(HALF, cap_style="flat")); bits = sorted((g.area / ACRE for g in getattr(left, "geoms", [left]) if g.area > .25 * ACRE), reverse=True); at = ln.interpolate(ln.project(poly.centroid)); j = near[int(np.argmin(np.hypot(*(flat(np.column_stack([lon[near], lat[near]]), lo, la) - [at.x, at.y]).T)))]
    rows.append(dict(mile=round(float(mile[j]), 1), kind=str(kind[j]), farm=luc[:1] == "1", acres=round(poly.area / ACRE, 1), taken=round((poly.area - left.area) / ACRE, 2), cut_off=round(sum(bits[1:]), 2)))
one = lambda sel: dict(pieces=len(sel), cut=sum(q["cut_off"] >= 1 for q in sel), cut_off_acres=round(sum(q["cut_off"] for q in sel if q["cut_off"] >= 1)), middle_cut_off=round(float(np.median([q["cut_off"] for q in sel if q["cut_off"] >= 1] or [0])), 1), taken_acres=round(sum(q["taken"] for q in sel)))
farms = [q for q in rows if q["farm"]]; R = dict(all=one(rows), farms=one(farms), farms_own=one([q for q in farms if q["kind"].startswith("own")]), farms_round_columbus=one([q for q in farms if q["kind"].startswith("farm")]), codes={})
price = [v["land"] * v["land_times"] for v in C.V]; n, a = R["farms"]["cut"], R["farms"]["cut_off_acres"]; rng = np.random.default_rng(7); N = 40000; tri = lambda x, y, z: rng.triangular(x, y, z, N); q3 = lambda z: [round(float(v), 1) for v in np.percentile(z, (5, 50, 95))]
def bridge(v): return C.all_in(120 * 16 * v["bridge"] + 24300 * v["move_earth"], v, highway=False)                                          # the law helper's farm bridge
share = tri(.15, .4, .8); back = tri(.5, .7, .9); buy = share * a * C.V[1]["land"] / 1e6                                                        # share of the cut-off land whose owner has no other road to it and won't swap: guess. back: the share of the price we get when a neighbor buys it: the law helper's guess
R["price_an_acre"] = price; R["buy_every_cut_off_side_musd"] = round(a * C.V[1]["land"] / 1e6, 1); R["bridge_for_every_one_musd"] = [round(n * bridge(v) / 1e6) for v in C.V]; R["buy_musd"] = q3(buy); R["after_resale_musd"] = q3(buy * (1 - back)); R["bridges_musd"] = q3(share * n * tri(*(bridge(v) / 1e6 for v in C.V)))
R["share_guess"] = [.15, .4, .8]; R["miles"] = round(float(sum(mile[r[-1]] - mile[r[0]] for r in runs)), 1); json.dump(dict(**R, rows=rows), open(os.path.join(H, "farms.json"), "w", encoding="utf-8", newline="\n"), indent=0); print(json.dumps(R, indent=0)); print(f"{time.time() - t0:.0f} s")
