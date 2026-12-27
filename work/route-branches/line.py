"""Turns the path the fine search found into the finished line of a branch: rounds the bends, asks the ground height every 0.05 mile, and lists every road, railroad and stream it meets. The method is the first line's (work/route-own/line.py).
Run: python3 work/route-branches/line.py toledo | dayton      After fine_run.py. Needs a network (about a minute). Then "line.py dayton trim 2" (ends the line on level ground) and "line.py <branch> tangent" (no corner at the join). Writes data/line_<branch>.json and data/meets_<branch>.json; heights asked before are kept in data/heights.json.
Sources: ground, USGS 3D Elevation Program, https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer ; streams and river areas, USGS National Hydrography Dataset, https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6 and /9 ; roads and railroads, Ohio DOT (fetch_map.py)."""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from geo import *
from net import ask, NHD
def even(p, step=.01):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; k = np.r_[True, np.diff(d) > 1e-6]; p, d = p[k], d[k]; m = max(2, int(round(d[-1] / step))); t = np.linspace(0, d[-1], m + 1); return np.column_stack([np.interp(t, d, p[:, i]) for i in (0, 1)])
def smooth(p, wide=.16, passes=2, step=.01, lead=None):
    """rounds the corners the tiles leave over about a sixth of a mile each way, twice. The first point stays put, and so does the direction there: the points before it are made up straight back along the first line"""
    q = even(p, step); r = int(round(wide / step)); k = np.hanning(2 * r + 3)[1:-1]; k /= k.sum()
    for _ in range(passes):
        front = q[0] - np.arange(r, 0, -1)[:, None] * step * lead if lead is not None else 2 * q[0] - q[r:0:-1]; back = 2 * q[-1] - q[-2:-r - 2:-1]; z = np.vstack([front, q, back]); s = np.column_stack([np.convolve(z[:, i], k, "valid") for i in (0, 1)]); s[0] = q[0]; w = np.clip(np.arange(len(q)) * step / .12, 0, 1)[:, None] if lead is not None else 1; q = q + w * (s - q)
    return even(q, step)
def radius_ft(p, gap=.12, step=.01):
    g = int(round(gap / step)); a, b, c = p[:-2 * g], p[g:-g], p[2 * g:]; A, B, C_ = (np.hypot(*(u - v).T) for u, v in ((a, b), (b, c), (a, c))); area = abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2; r = A * B * C_ / (4 * np.maximum(area, 1e-12)) * 5280; return np.r_[np.full(g, r[0]), r, np.full(g, r[-1])]
def ground(lon, lat):
    """ground height in feet at each spot; what was fetched before is kept in data/heights.json"""
    U = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples"; f = D("heights.json"); have = json.load(open(f)) if os.path.exists(f) else {}; key = [f"{x:.5f},{y:.5f}" for x, y in zip(lon, lat)]; todo = sorted({k for k in key if k not in have})
    def one(part):
        d = ask(U, {"geometry": json.dumps({"points": [[float(q) for q in k.split(",")] for k in part], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryMultipoint", "returnFirstValueOnly": "true"}, tries=8); return {part[z["locationId"]]: round(float(z["value"]) / .3048, 1) for z in d["samples"] if z["value"] not in ("NoData", None, "")}
    parts = [todo[a:a + 60] for a in range(0, len(todo), 60)]
    with ThreadPoolExecutor(3) as ex:
        for n, got in enumerate(ex.map(one, parts)):
            have.update(got)
            if n % 8 == 7 or n == len(parts) - 1: json.dump(have, open(f + ".new", "w"), separators=(",", ":")); os.replace(f + ".new", f)
    return np.array([have.get(k, np.nan) for k in key], float)
def meets(P, mile, L):
    """every road, railroad and stream that crosses the line P (flat miles); mile: true mile at each point"""
    F = L.F; ln = LineString(P); lon, lat = F.ll(P[:, 0], P[:, 1]); rows = []; run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; shapely.prepare(ln)
    def cross(paths, what, name, kind="", lanes=None, cars=None, id_=""):
        for p in paths:
            if len(p) < 2: continue
            q = LineString(F.pts([c[:2] for c in p]))
            if not ln.intersects(q): continue
            g = q.intersection(ln)
            for h in getattr(g, "geoms", [g]):
                c = shapely.centroid(h); m = float(np.interp(ln.project(c), run, mile)); i = np.searchsorted(mile, m).clip(4, len(P) - 5); u = P[i + 4] - P[i - 4]; r = q.project(c); v = np.array(q.interpolate(min(q.length, r + .02)).coords[0]) - np.array(q.interpolate(max(0, r - .02)).coords[0]); ang = math.degrees(math.asin(min(1, abs(u[0] * v[1] - u[1] * v[0]) / (np.hypot(*u) * np.hypot(*v) + 1e-12)))); x, y = F.ll(c.x, c.y); rows.append(dict(mile=round(m, 3), what=what, name=name, kind=kind, lanes=lanes, cars=cars, angle=round(ang), id=id_, lon=round(float(x), 5), lat=round(float(y), 5)))
    RD = {}
    for x in L.roads: RD.setdefault((x[0], x[6], json.dumps(x[7])), x)
    for x in RD.values(): cross(x[7], "road", f"{x[1]} {str(x[2] or '').lstrip('0')} {x[3] or ''}".strip(), x[1], x[4], x[5], x[0])
    for t in L.rails: cross(t["paths"], "railroad", f"{t.get('PRIMARY_OPERATOR') or 'no owner on record'}, {t.get('RR_SUBDIVISION') or ''}".strip(", "), str(t.get("LINE_TYPE") or ""))
    def nhd(a, layer):
        p = [[round(float(x), 6), round(float(y), 6)] for x, y in zip(lon[a:a + 520:8], lat[a:a + 520:8])]
        return ask(NHD + f"{layer}/query", {"geometry": json.dumps({"paths": [p], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryPolyline", "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "true"}, tries=8).get("features", []) if len(p) > 1 else []
    seen, area = set(), {}
    with ThreadPoolExecutor(3) as ex:
        for fs in ex.map(lambda a: nhd(a, 6), range(0, len(lon), 512)):
            for x in fs:
                a = {k.lower(): v for k, v in x["attributes"].items()}; key = a.get("permanent_identifier") or a.get("objectid")
                if key not in seen: seen.add(key); cross(x["geometry"]["paths"], "stream", a.get("gnis_name") or "unnamed", str(a.get("ftype")))
        for fs in ex.map(lambda a: nhd(a, 9), range(0, len(lon), 512)):
            for x in fs: a = {k.lower(): v for k, v in x["attributes"].items()}; area[a.get("permanent_identifier") or a.get("objectid")] = (a.get("ftype"), x["geometry"]["rings"])
    W_ = []          # how wide the water is where the line crosses it, for rivers wide enough to be drawn as an area
    for ft, rings in area.values():
        if ft != 460: continue
        g = Polygon(F.pts(rings[0])).buffer(0); g = shapely.difference(g, unary_union([Polygon(F.pts(r)).buffer(0) for r in rings[1:] if len(r) > 3])) if len(rings) > 1 and all(g.contains(Point(*F.pts(r[:1])[0])) for r in rings[1:]) else unary_union([Polygon(F.pts(r)).buffer(0) for r in rings if len(r) > 3]); h = g.intersection(ln)
        for s in getattr(h, "geoms", [h]):
            if s.length > 0: W_.append((float(np.interp(ln.project(shapely.centroid(s)), run, mile)), s.length * 5280))
    for r in rows:
        if r["what"] == "stream": w = [b for a, b in W_ if abs(a - r["mile"]) < .06 + b / 5280 / 2]; r["water_ft"] = round(max(w)) if w else None
    return sorted(rows, key=lambda r: r["mile"])
def start(b):
    """the join: a spot exactly on the first line, and the first line's direction there, pointing the way the branch leaves"""
    q, m = first_line(); F = Flat(b); p = F.pts(q); i = len(p) - 1 if b == "toledo" else None
    if b == "toledo": h = p[-1] - p[-2]; return p[-1], h / np.hypot(*h), float(m[-1])
    L1 = LineString(p); at = L1.project(Point(*F.xy(*json.load(open(D(f"fine_{b}.json")))["join"]))); a, c = (np.array(L1.interpolate(at + q_).coords[0]) for q_ in (.03, -.03)); h = c - a; return np.array(L1.interpolate(at).coords[0]), h / np.hypot(*h), float(np.interp(at, np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))], m))          # toward the south-west: straight on for a car from Columbus
def nudge(P, L, say=True):
    """moves the line a few feet sideways, in long soft bumps, wherever that spares a home or a building the tiles could not see. The weights are the search's (fine.py, buildings()); homes within 250 and 500 ft count .15 and .04; a park or lake counts against a move"""
    from fine import buildings
    bw, reach, _ = buildings(L, 6.0)
    T = shapely.STRtree(shapely.points(L.hx, L.hy)); stay = unary_union([g for *_, g in L.parks if g.distance(LineString(P)) < .2] + [g for *_, g in L.lakes if g.distance(LineString(P)) < .2]); shapely.prepare(stay); near_ = LineString(P).buffer(.2); shapely.prepare(near_); lanes_ = unary_union([g.buffer((220 if x[1] == "IR" else 75) / 5280) for x in L.roads if x[1] not in ("RA", "BK") for q in x[7] if len(q) > 1 for g in [LineString(L.F.pts(q))] if near_.intersects(g)]); shapely.prepare(lanes_)          # and it must not be pushed onto a road
    def cost(Q): ln = LineString(Q); i = T.query(ln, predicate="dwithin", distance=620 / 5280); d = shapely.distance(ln, shapely.points(L.hx[i], L.hy[i])) * 5280; h = L.home[i]; return (bw[i] * np.clip((reach[i] + 7 - d) / 7, 0, 1)).sum() + .15 * (d[h] <= 250).sum() + .04 * (d[h] <= 500).sum() + 40 * shapely.intersection(stay, ln).length + 150 * shapely.intersection(lanes_, ln).length
    done = set()
    for kind in (True, False):
        for _ in range(90):
            ln = LineString(P); i = T.query(ln, predicate="dwithin", distance=400 / 5280); dd = shapely.distance(ln, shapely.points(L.hx[i], L.hy[i])) * 5280; i = [k for k, q in zip(i, dd) if L.home[k] == kind and k not in done and q <= reach[k] + 5]
            if not i: break
            k = i[0]; done.add(k); run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s0 = ln.project(Point(L.hx[k], L.hy[k])); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; N = np.column_stack([-t[:, 1], t[:, 0]]); best = None
            for w in (.25, .4, .6, .8):
                w = min(w, s0 - .1)
                if w < .2: continue
                u = np.abs(run - s0) < w + .12; a0, a1 = np.flatnonzero(u)[[0, -1]]; was = cost(P[a0:a1 + 1]); r0 = radius_ft(P[a0:a1 + 1]).min(); bump = np.where(np.abs(run - s0) < w, np.cos(np.pi / 2 * np.clip((run - s0) / w, -1, 1)) ** 2, 0)
                for ft in np.r_[np.arange(6, 60, 9), np.arange(60, 301, 20)]:
                    for sg in (-1, 1):
                        Q = P[a0:a1 + 1] + N[a0:a1 + 1] * (sg * ft / 5280 * bump[a0:a1 + 1])[:, None]; r = radius_ft(Q).min()
                        if r < min(3000, r0 * .97): continue
                        g = cost(Q) - was + ft * .001
                        if best is None or g < best[0]: best = (g, a0, a1, Q, sg * ft, w)
            if best and best[0] < -.05: P = P.copy(); P[best[1]:best[2] + 1] = best[3]
    return P
def finish(b, src=None, wide=.16, L=None):
    F = Flat(b); J, h, jm = start(b); p = F.pts(json.load(open(D(src or f"fine_{b}.json")))["line"]); p[0] = J; Q = smooth(p, wide=wide, lead=h)
    if L is not None: Q = even(nudge(Q, L)); Q[0] = J
    lon, lat = F.ll(Q[:, 0], Q[:, 1]); return F, Q, lon, lat, np.r_[0, np.cumsum(true_miles(lon, lat))], jm, h
def tangent(b, reach=.5):
    """makes the first half mile leave in exactly the first line's direction: a push of a few feet that fades out, so there is no corner at the join. Changes the drawing of a finished line only"""
    F = Flat(b); J = json.load(open(D(f"line_{b}.json"))); P = F.pts(np.column_stack([J["lon"], J["lat"]])); _, h, _ = start(b); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = P[2] - P[0]; t = t / np.hypot(*t); w = np.where(s < reach, s * (1 - np.minimum(s, reach) / reach) ** 2, 0)[:, None]; Q = P + (h - t) * w; far = np.hypot(*(Q - P).T).max() * 5280; u = Q[2] - Q[0]; ang = lambda v: math.degrees(math.acos(min(1, float(v @ h) / np.hypot(*v)))); r = radius_ft(Q); lon, lat = F.ll(Q[:, 0], Q[:, 1]); J["lon"], J["lat"], J["radius_ft"] = [round(float(x), 6) for x in lon], [round(float(x), 6) for x in lat], [round(float(x)) for x in r]; json.dump(J, open(D(f"line_{b}.json"), "w"), separators=(",", ":")); print(f"{NAME[b]}: the join was {ang(t):.1f} degrees off the first line, now {ang(u):.1f}; moved by {far:.0f} ft at most; tightest curve in the first mile {r[s < 1].min():,.0f} ft")
def trim(b, spots):
    """takes the last few ground spots (0.05 mile each) off the end of a finished line, so that the port at the end sits on level ground"""
    J = json.load(open(D(f"line_{b}.json"))); e = J["ground_mile"][-1 - spots]; k = [m <= e + 1e-9 for m in J["mile"]]; at = lambda c: float(np.interp(e, J["mile"], J[c])); end = (at("lon"), at("lat"))
    for c in ("mile", "lon", "lat", "radius_ft"): J[c] = [x for x, u in zip(J[c], k) if u]
    if e - J["mile"][-1] > 1e-4: J["mile"].append(round(e, 4)); J["lon"].append(round(end[0], 6)); J["lat"].append(round(end[1], 6)); J["radius_ft"].append(J["radius_ft"][-1])
    J["ground_mile"], J["ground_ft"] = J["ground_mile"][:-spots], J["ground_ft"][:-spots]; X = [x for x in json.load(open(D(f"meets_{b}.json"))) if x["mile"] <= e]; json.dump(J, open(D(f"line_{b}.json"), "w"), separators=(",", ":")); json.dump(X, open(D(f"meets_{b}.json"), "w"), indent=0); print(NAME[b], "now ends at mile", round(e, 3), J["lon"][-1], J["lat"][-1], len(X), "crossings")
if __name__ == "__main__" and "trim" in sys.argv: trim(sys.argv[1], int(sys.argv[3])); raise SystemExit
if __name__ == "__main__" and "tangent" in sys.argv: tangent(sys.argv[1]); raise SystemExit
if __name__ == "__main__":
    b = sys.argv[1]; t0 = time.time(); L = Land(b); F, Q, lon, lat, d, jm, h = finish(b, L=L); r = radius_ft(Q); a = Q[8] - Q[0]; print(f"{NAME[b]}: {d[-1]:.2f} true miles; joins the first line at its mile {jm:.2f}, off by {np.hypot(*(Q[0] - start(b)[0])) * 5280:.1f} ft and {math.degrees(math.acos(min(1, float(a @ h) / np.hypot(*a)))):.1f} degrees; tightest curve {r.min():,.0f} ft at mile {d[r.argmin()]:.2f}, in the first 2 miles {r[d < 2].min():,.0f}, after that {r[d >= 2].min():,.0f} ft at mile {d[d >= 2][r[d >= 2].argmin()]:.1f}")
    ln = LineString(Q); shapely.prepare(ln); dd = shapely.distance(ln, shapely.points(L.hx, L.hy)) * 5280; print("  homes within 85, 250, 500 ft:", [int((dd[L.home] <= f).sum()) for f in (85, 250, 500)], "others within 85:", int((dd[~L.home] <= 85).sum()), f"{time.time() - t0:.0f} s", flush=True)
    if "look" in sys.argv: raise SystemExit
    gm = np.linspace(0, d[-1], int(round(d[-1] / .05)) + 1); g = ground(np.interp(gm, d, lon), np.interp(gm, d, lat)); print("ground heights", len(g), "missing", int(np.isnan(g).sum()), f"{time.time() - t0:.0f} s", flush=True); rows = meets(Q, d, L); print(len(rows), "crossings", f"{time.time() - t0:.0f} s", flush=True)
    for x, z in zip(rows, ground(np.array([x["lon"] for x in rows]), np.array([x["lat"] for x in rows]))): x["ground_ft"] = None if math.isnan(z) else round(float(z), 1)
    json.dump(dict(join_mile=round(jm, 3), mile=[round(float(x), 4) for x in d], lon=[round(float(x), 6) for x in lon], lat=[round(float(x), 6) for x in lat], radius_ft=[round(float(x)) for x in r], ground_mile=[round(float(x), 4) for x in gm], ground_ft=[None if math.isnan(x) else round(float(x), 1) for x in g]), open(D(f"line_{b}.json"), "w"), separators=(",", ":")); json.dump(rows, open(D(f"meets_{b}.json"), "w"), indent=0); print(f"{time.time() - t0:.0f} s; rivers drawn as an area:", [(x["mile"], x["name"], x["water_ft"]) for x in rows if x.get("water_ft")])
