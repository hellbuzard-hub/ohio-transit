"""Joins the shifted pieces, the farmland part round Columbus among them, to the parts that stay (river bridge, last 13 miles), rounds the bends, asks for the ground height every tenth of a mile
and lists every road, railroad and stream the line meets. Run: python3 work/route-own/line.py      After align.py and align_farm.py. Needs a network (about a minute). Writes data/line.json and data/meets.json.
Sources: ground, USGS 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer ; streams, USGS National Hydrography Dataset, https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6 ;
roads and railroads, Ohio DOT, already in data/roads.json, data/roads_farm.json and data/map_base.json (fetch_map.py)."""
import sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import shapely
from shapely.geometry import LineString, shape
from base import *
import hits
from review import radius_ft, homes
G = json.load(open(os.path.join(LE, "route.geojson"), encoding="utf-8"))["features"]; OLD = {(f["properties"]["from_i71_mile"], f["properties"]["to_i71_mile"], f["properties"]["cross_section"]): np.array(f["geometry"]["coordinates"]) for f in G if f["properties"]["layer"] == "stretch" and f["properties"].get("base_plan")}
XY = lambda c: np.column_stack([np.asarray(c)[:, 0] * KX, np.asarray(c)[:, 1] * KY]); LL = lambda p: (p[:, 0] / KX, p[:, 1] / KY); run = lambda p: np.r_[0, np.cumsum(true_miles(*LL(p)))]
def even(p, step=.02):
    d = run(p); m = max(2, int(round(d[-1] / step))); t = np.linspace(0, d[-1], m + 1); return np.column_stack([np.interp(t, d, p[:, i]) for i in (0, 1)])
def cut(p, a=None, b=None):
    """the part of a line between two spots on it"""
    L = LineString(p); f, t = (L.project(shapely.Point(a)) if a is not None else 0), (L.project(shapely.Point(b)) if b is not None else L.length); return np.array(shapely.ops.substring(L, f, t).coords)
import shapely.ops
RAW, FINAL = 227.73520948, 227.61853542                                                              # the line's length before the bends were rounded and after, in the build that still had the old way round Columbus. Beyond Columbus every point and every ground reading stays at the same spot as in that build, so only real changes move a height or a price
def grid(length, was, step, turn): x = np.arange(0, was, step) + length - was; return np.r_[np.arange(0, turn, step), x[(x > turn + step / 2) & (x < length)]]          # counted from the south end up to turn, and beyond it as before
LAND = ("own", "farm")                                                                                # the parts on land of our own: beside I-71, and round Columbus
def assemble():
    J = json.load(open(D("align.json"))); own = lambda p: np.column_stack(MI(*ll(np.array(p["s"]), np.array(p["n"])))); a, b, f, c = own(J["a"]["-1"]), own(J["b"]["-1"]), own(J["farm"]), own(J["c"]); last = np.vstack([XY(v) for k, v in sorted(OLD.items()) if k[1] > 218 and k[2] != "farmland"])
    q = np.linspace(7.7, 9.6, 39); m71 = lambda x: (lambda u, w: np.interp(x, u[np.argsort(u)], w[np.argsort(u)]))(*sn(LON, LA)); river = np.column_stack(MI(*ll(q, m71(q) - .057)))      # over the river it stands where the old plan drew it, 300 ft north-west of I-71; it no longer bends back into the highway at each end
    assert np.hypot(*(b[-1] - f[0])) < .02 and np.hypot(*(f[-1] - c[0])) < .02; mid = cut(last, np.array(MI(*ll(213.6, float(m71(213.6))))).ravel())
    return [("own", even(a)), ("river", even(river)), ("own", even(b)), ("farm", even(f)), ("own", even(c)), ("middle", even(mid))]
def smooth(parts, wide=.16, blend=.35, passes=2):
    """rounds the own-land and farmland parts over about a sixth of a mile each way, twice; the parts that stay move only next to a joint, and less and less away from it"""
    P = np.vstack([p for _, p in parts]); K = np.concatenate([[k] * len(p) for k, p in parts]); keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > .004]; P, K = P[keep], K[keep]; d = run(P); own = np.isin(K, LAND); near = np.array([0.0 if o else 1.0 for o in own]); edges = d[np.flatnonzero(np.diff(own.astype(int)) != 0)]
    w = np.where(own, 1.0, np.clip(1 - np.abs(d[:, None] - edges[None, :]).min(1) / blend, 0, 1)); t = grid(d[-1], RAW, .02, d[K == "farm"].mean()); Q = np.column_stack([np.interp(t, d, P[:, i]) for i in (0, 1)]); r = int(round(wide / .02)); k = np.hanning(2 * r + 3)[1:-1]; k /= k.sum()
    for _ in range(passes): S_ = np.column_stack([np.convolve(np.pad(Q[:, i], r, mode="reflect", reflect_type="odd"), k, "valid") for i in (0, 1)]); wt = np.interp(t, d, w)[:, None]; Q = Q + wt * (S_ - Q)
    j = np.searchsorted(d, t).clip(0, len(K) - 1); return Q, K[j]
def ask(url, q):
    for _ in range(8):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"}), timeout=120))
        except Exception as e: print("  try again:", str(e)[:80], flush=True); time.sleep(4)
    raise SystemExit("no answer from " + url)
def ground(lon, lat):
    """ground height in feet at each spot; what was fetched before is kept in data/heights.json"""
    U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"; f = D("heights.json"); have = json.load(open(f)) if os.path.exists(f) else {}; key = [f"{x:.5f},{y:.5f}" for x, y in zip(lon, lat)]; todo = sorted({k for k in key if k not in have})
    def one(part):
        d = ask(U, {"geometry": json.dumps({"points": [[float(q) for q in k.split(",")] for k in part], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true", "f": "json"})
        return {part[z["locationId"]]: round(float(z["value"]) / .3048, 1) for z in d["samples"] if z["value"] not in ("NoData", None, "")}
    parts = [todo[a:a + 60] for a in range(0, len(todo), 60)]
    with ThreadPoolExecutor(3) as ex:
        for n, got in enumerate(ex.map(one, parts)):
            have.update(got)
            if n % 5 == 4 or n == len(parts) - 1: json.dump(have, open(f, "w"), separators=(",", ":"))
    return np.array([have.get(k, np.nan) for k in key], float)
def meets(P, mile):
    """every road, railroad and stream that crosses the line P (map miles); mile: true mile along the whole line at each point"""
    L = LineString(P); lon, lat = LL(P); rows = []; at = lambda g: float(np.interp(L.project(shapely.centroid(g)), np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], mile)); shapely.prepare(L)
    def cross(paths, what, name, kind="", lanes=None, cars=None, id_=""):
        for p in paths:
            if len(p) < 2: continue
            q = LineString([(c[0] * KX, c[1] * KY) for c in p])
            if L.intersects(q):
                g = q.intersection(L)
                for h in getattr(g, "geoms", [g]):
                    m = at(h); i = np.searchsorted(mile, m).clip(2, len(P) - 3); u = P[i + 2] - P[i - 2]; r = q.project(shapely.centroid(h)); v = np.array(q.interpolate(min(q.length, r + .02)).coords[0]) - np.array(q.interpolate(max(0, r - .02)).coords[0]); ang = math.degrees(math.asin(min(1, abs(u[0] * v[1] - u[1] * v[0]) / (np.hypot(*u) * np.hypot(*v) + 1e-12)))); c = shapely.centroid(h); rows.append(dict(mile=round(m, 3), what=what, name=name, kind=kind, lanes=lanes, cars=cars, angle=round(ang), id=id_, lon=round(c.x / KX, 5), lat=round(c.y / KY, 5)))
    RD = {}
    for x in json.load(open(D("roads.json"))) + json.load(open(D("roads_farm.json"))): RD.setdefault((x[0], x[6], json.dumps(x[7])), x)      # the two sets overlap at the joints
    for x in RD.values(): cross(x[7], "road", f"{x[1]} {str(x[2] or '').lstrip('0')} {x[3] or ''}".strip(), x[1], x[4], x[5], x[0])
    for t in hits.B["rails"]: cross(t["paths"], "railroad", f"{t.get('PRIMARY_OPERATOR') or 'no owner on record'}, {t.get('RR_SUBDIVISION') or ''}".strip(", "), str(t.get("LINE_TYPE") or ""))
    def nhd(a): p = [[round(float(x), 6), round(float(y), 6)] for x, y in zip(lon[a:a + 260:4], lat[a:a + 260:4])]; return ask("https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query", {"geometry": json.dumps({"paths": [p], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryPolyline", "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "f": "json", "outFields": "*", "returnGeometry": "true"}).get("features", []) if len(p) > 1 else []
    seen = set()
    with ThreadPoolExecutor(3) as ex:
        for fs in ex.map(nhd, range(0, len(lon), 256)):
            for x in fs:
                a = {k.lower(): v for k, v in x["attributes"].items()}; key = a.get("permanent_identifier") or a.get("objectid")
                if key in seen: continue
                seen.add(key); cross(x["geometry"]["paths"], "stream", a.get("gnis_name") or "unnamed", str(a.get("ftype")))
    return sorted(rows, key=lambda r: r["mile"])
if __name__ == "__main__":
    t0 = time.time(); Q, K = smooth(assemble()); lon, lat = LL(Q); d = np.r_[0, np.cumsum(true_miles(lon, lat))]; s, n = sn(lon, lat); r = radius_ft(lon, lat); print(f"whole line {d[-1]:.2f} true miles; own land {sum((K[1:] == 'own') * np.diff(d)):.1f}, farmland {sum((K[1:] == 'farm') * np.diff(d)):.1f}, river bridge {sum((K[1:] == 'river') * np.diff(d)):.2f}, middle {sum((K[1:] == 'middle') * np.diff(d)):.1f}")
    for k in ("own", "river", "farm", "middle"): i = np.flatnonzero(K[6:-6] == k); print(f"  {k}: tightest curve {r[i].min():,.0f} ft at true mile {d[6 + i[r[i].argmin()]]:.1f}")
    tm = grid(d[-1], FINAL, .1, d[K == "farm"].mean()); g = ground(np.interp(tm, d, lon), np.interp(tm, d, lat)); print("ground heights", len(g), "missing", int(np.isnan(g).sum()), f"{time.time() - t0:.0f} s", flush=True); rows = []
    O = np.isin(K, LAND)
    for a, b in zip(np.flatnonzero(np.r_[O[0], O[1:] & ~O[:-1]]), np.r_[np.flatnonzero(~O[1:] & O[:-1]), [len(K) - 1] if O[-1] else []].astype(int)): rows += meets(Q[a:b + 1], d[a:b + 1]); print(f"  own land and farmland from true mile {d[a]:.1f} to {d[b]:.1f}: {len(rows)} crossings so far, {time.time() - t0:.0f} s", flush=True)
    for r, h in zip(rows, ground(np.array([r["lon"] for r in rows]), np.array([r["lat"] for r in rows]))): r["ground_ft"] = None if math.isnan(h) else round(float(h), 1)          # the height right where they meet: a railroad or a big road often lies on a bank
    json.dump(dict(mile=[round(float(x), 4) for x in d], lon=[round(float(x), 6) for x in lon], lat=[round(float(x), 6) for x in lat], s=[round(float(x), 3) for x in s], n=[round(float(x), 4) for x in n], kind=K.tolist(), ground_mile=[round(float(x), 4) for x in tm], north_shift=round(float(d[-1]) - FINAL, 5), ground_ft=[None if math.isnan(x) else round(float(x), 1) for x in g]), open(D("line.json"), "w"), separators=(",", ":")); json.dump(rows, open(D("meets.json"), "w"), indent=0)
