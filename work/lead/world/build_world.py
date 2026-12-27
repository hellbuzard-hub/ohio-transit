"""Packs the real land beside the line for the realistic 3D world: track, ground, woods and fields, buildings, roads, streams, railroads, crossings and stops. One file for every 10 miles, so a phone loads only what the cart is near.
Run: python3 work/lead/world/build_world.py first [from piece] | toledo | dayton       then: python3 work/lead/world/build_world.py index
Writes web/data/land/<line>-<piece>.js and web/data/land/index.js. Needs fetch_cover.py, fetch_heights.py and the data folders of work/route-own (first line) and work/route-branches (the branches).
Everything is in meters: e east, n north of a fixed point in the middle of Ohio (a transverse Mercator map, true to 1 part in 2,000), h above the sea."""
import base64, csv, json, math, os, re, sys, time
import numpy as np, shapely
from shapely.geometry import LineString
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); OUT = os.path.join(W, "..", "web", "data", "land"); os.makedirs(OUT, exist_ok=True)
LON0, LAT0, RE, RN = -82.9, 40.3, 6.38709e6, 6.36169e6; FT = .3048; MILE = 1609.344
WIDE, TILE, STEP, PIECE = 1600.0, 1000.0, 40.0, 16000.0                                   # land to each side, tile, track point spacing, meters of track in one file
def tm(lon, lat):
    f, l = np.radians(lat), np.radians(np.asarray(lon) - LON0); b = np.cos(f) * np.sin(l); return RE * np.arctanh(b), RN * (np.arctan2(np.tan(f), np.cos(l)) - math.radians(LAT0))
def inv(e, n):
    x, d = np.asarray(e) / RE, np.asarray(n) / RN + math.radians(LAT0); return LON0 + np.degrees(np.arctan2(np.sinh(x), np.cos(d))), np.degrees(np.arcsin(np.sin(d) / np.cosh(x)))
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
CODE = {0: 11, 11: 1, 12: 1, 21: 2, 22: 3, 23: 4, 24: 5, 31: 6, 41: 7, 42: 8, 43: 9, 52: 10, 71: 11, 81: 12, 82: 13, 90: 14, 95: 15}
def smooth(v, sig, step):
    k = int(4 * sig / step); w = np.exp(-.5 * (np.arange(-k, k + 1) * step / sig) ** 2); w /= w.sum(); p = np.r_[2 * v[0] - v[k:0:-1], v, 2 * v[-1] - v[-2:-k - 2:-1]]; return np.convolve(p, w, "valid")
def track(lon, lat, mile, pm, ph, pg):
    """evenly spaced points on a smooth line, the track's height and the ground's, and our mile marks"""
    e, n = tm(lon, lat); d = np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]; keep = np.r_[True, np.diff(d) > .5]; e, n, d, mile = e[keep], n[keep], d[keep], np.asarray(mile)[keep]; q = np.arange(0, d[-1], 10.0); e, n = smooth(np.interp(q, d, e), 55, 10), smooth(np.interp(q, d, n), 55, 10); mm = np.interp(q, d, mile)
    d = np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]; t = np.arange(0, d[-1], STEP); mm = np.interp(t, d, mm); return np.interp(t, d, e), np.interp(t, d, n), smooth(np.interp(mm, pm, ph), 90, STEP), np.interp(mm, pm, pg), mm
def first():
    RO = os.path.join(W, "route-own")
    J = json.load(open(os.path.join(RO, "data", "line.json"))); P = list(csv.DictReader(open(os.path.join(RO, "profile_own.csv")))); col = lambda k: np.array([float(r[k]) for r in P])
    X = [dict(m=float(r["miles_from_south_end"]), what=r["what"], name=r["name"], lanes=r["lanes"], fix=r["fix"], up=float(r["rail_above_ground_ft"] or 0) * FT, ang=float(r["angle_degrees"] or 90)) for r in csv.DictReader(open(os.path.join(RO, "crossings_own.csv")))]
    # profile_own.csv counts miles on the plan's fixed 227-mile scale, up to 1.4 miles off the real length; its longitude and latitude are true, so each height goes where it was measured
    e, n = tm(J["lon"], J["lat"]); L = shapely.LineString(np.column_stack([e, n])); d = np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]; pe, pn = tm(col("lon"), col("lat")); q = shapely.points(np.column_stack([pe, pn])); assert shapely.distance(L, q).max() < 5; pm = np.interp(shapely.line_locate_point(L, q), d, J["mile"]); assert (np.diff(pm) > 0).all()
    return track(J["lon"], J["lat"], J["mile"], pm, col("height_ft") * FT, col("ground_ft") * FT), X, os.path.join(RO, "data"), "first"
def branch(name):
    RB = os.path.join(W, "route-branches"); G = json.load(open(os.path.join(RB, "route_branches.geojson"), encoding="utf-8"))["features"]; f = next(f for f in G if f["geometry"]["type"] == "LineString" and name in f["properties"]["name"].lower()); C = np.array(f["geometry"]["coordinates"], float)
    P = [r for r in csv.DictReader(open(os.path.join(RB, "profile_branches.csv"), encoding="utf-8")) if name in r["branch"].lower()]; col = lambda k: np.array([float(r[k]) for r in P]); e, n = tm(C[:, 0], C[:, 1]); d = np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(n)))]; mile = d / d[-1] * float(f["properties"]["miles"])
    X = [dict(m=float(r["mile"]), what=r["what"], name=r["name"], lanes=r.get("lanes", ""), fix=r["fix"], up=float(r.get("rail_above_ground_ft") or 0) * FT, ang=float(r.get("angle_degrees") or 90)) for r in csv.DictReader(open(os.path.join(RB, "crossings_branches.csv"), encoding="utf-8")) if name in r["branch"].lower()]
    return track(C[:, 0], C[:, 1], mile, col("mile"), col("track_ft") * FT, col("ground_ft") * FT), X, os.path.join(RB, "data"), name
def shore():
    """no track, only a base line along the lake at Perry (fetch_shore.py). The site is cut down to 1.6 m above the lake"""
    D = os.path.join(H, "data", "shore"); J = json.load(open(os.path.join(D, "line.json"))); n = len(J["lon"]); mile = np.arange(n) * 40 / MILE; z = np.full(n, J["lake_m"] + 1.6); return track(np.array(J["lon"]), np.array(J["lat"]), mile, mile, z, z), [], D, "shore"
def route_of(which): return first() if which == "first" else shore() if which == "shore" else branch(which)
def tiles_of(T):
    """the 1 km squares within about a mile of the line, and how far along the line each one is"""
    x0, y0, x1, y1 = T.bounds; ii, jj = np.meshgrid(np.arange(int(x0 // TILE) - 2, int(x1 // TILE) + 3), np.arange(int(y0 // TILE) - 2, int(y1 // TILE) + 3), indexing="ij"); cen = shapely.points((ii + .5) * TILE, (jj + .5) * TILE); ok = shapely.dwithin(T, cen, WIDE + 450); return ii[ok], jj[ok], shapely.line_locate_point(T, cen[ok])
def line_of(which): (E, N, *_), *_ = route_of(which); return LineString(np.column_stack([E, N]))
def main(which, start=0):
    t0 = time.time(); (E, N, Z, G, M), X, DATA, name = route_of(which); T = LineString(np.column_stack([E, N])); parts = math.ceil((len(E) - 1) * STEP / PIECE); per = int(PIECE / STEP); cz = np.load(os.path.join(H, "data", f"cover_{name}.npz"))
    J = lambda f: json.load(open(os.path.join(DATA, f))) if os.path.exists(os.path.join(DATA, f)) else []
    NO = json.load(open(os.path.join(H, "data", "north.json"))) if name == "first" and os.path.exists(os.path.join(H, "data", "north.json")) else dict(roads=[], streams=[], homes=[])       # the last miles, inside I-71 (fetch_north.py)
    hz = np.load(os.path.join(DATA, "homes.npz")); hz = {k: hz[k] for k in hz.files}; had = set(hz["id"].tolist()) if "id" in hz else set(); new = [r for r in NO["homes"] if r[0] not in had]
    if new: hz = dict(lon=np.r_[hz["lon"], [float(r[1]) for r in new]], lat=np.r_[hz["lat"], [float(r[2]) for r in new]], home=np.r_[hz["home"], [str(r[3] or "").lower().startswith("res") for r in new]], sqft=np.r_[hz["sqft"], [float(r[4] or 0) for r in new]], kind=np.r_[hz["kind"], [str(r[3] or "") for r in new]])
    he, hn = tm(hz["lon"], hz["lat"]); near = shapely.dwithin(T, shapely.points(he, hn), WIDE); he, hn, home, sq, kind = he[near], hn[near], hz["home"][near], hz["sqft"][near], hz["kind"][near]; hm = shapely.line_locate_point(T, shapely.points(he, hn))
    zone = T.buffer(WIDE, quad_segs=6); shapely.prepare(zone)
    def clip(paths):
        out = []
        for c, p in paths:
            q = np.array(p, float)[:, :2]
            if len(q) < 2: continue
            g = LineString(np.column_stack(tm(q[:, 0], q[:, 1])))
            if not zone.intersects(g): continue
            g = shapely.simplify(shapely.intersection(zone, g), 1.5)
            for h in getattr(g, "geoms", [g]):
                if h.geom_type == "LineString" and h.length > 15: out.append((c, np.array(h.coords), T.project(h.interpolate(.5, normalized=True))))
        return out
    seen, R = set(), []
    for r in J("roads.json") + J("roads_farm.json") + NO["roads"]:
        kc = {"IR": 0, "US": 1, "SR": 2}.get(r[1], 3); lanes = int(max(1, min(12, float(r[4] or 2))))
        for p in r[7]:
            key = (tuple(p[0]), tuple(p[-1]), len(p))
            if key not in seen: seen.add(key); R.append(((kc, lanes, 128 if r[6] == "N" else 0), p))                       # 128: the lanes that run against the way the map draws them
    R = clip(R); seen, SS = set(), []
    for nm, ps in J("streams.json") + J("streams_farm.json") + NO["streams"]:
        for p in ps:
            key = (tuple(p[0][:2]), len(p))
            if key not in seen: seen.add(key); SS.append((1 if re.search("River|Creek", nm or "") else 0, p))
    SS = clip(SS); BM = J("map_base.json"); RL = clip([(0, p) for r in BM.get("rails", []) for p in r["paths"]]) if BM else []
    cover = [(cz[f"a{k}"], cz[f"b{k}"]) for k in range(sum(q.startswith("a") for q in cz.files))]
    def covered(lon, lat):
        out = np.zeros(lon.shape, np.uint8); left = np.ones(lon.shape, bool)
        for a, (x0, y0, x1, y1) in cover:
            m = left & (lon > x0) & (lon < x1) & (lat > y0) & (lat < y1)
            if m.any(): out[m] = a[((y1 - lat[m]) / (y1 - y0) * a.shape[0]).astype(int).clip(0, a.shape[0] - 1), ((lon[m] - x0) / (x1 - x0) * a.shape[1]).astype(int).clip(0, a.shape[1] - 1)]; left[m] = False
        return out
    lut = np.zeros(256, np.uint8); [lut.__setitem__(k, v) for k, v in CODE.items()]; size = 0
    ti, tj, tm_ = tiles_of(T); hz_ = np.load(os.path.join(H, "data", f"heights_{name}.npz")); hat = {tuple(t): n_ for n_, t in enumerate(hz_["tiles"])}; HT = hz_["h"]; assert not np.isnan(HT).any(), "run fetch_heights.py again"; PORT = None
    if which == "first": import port_way; PORT = port_way.way(E, N, Z, G, port_way.grounds(H)); q = tm(np.array([-81.6944]), np.array([41.4993])); v = np.arange(len(PORT[1][0])) * STEP + PORT[0] * STEP; m = port_way.SPOT["yard"]; PORT[2]["square_mi"] = round(math.hypot(q[0][0] - np.interp(m, v, PORT[1][0]), q[1][0] - np.interp(m, v, PORT[1][1])) / 1609.344, 1)          # the Cleveland port's own way out of the middle of I-71, and how far the port is from Public Square in a straight line
    for k in range(start, parts):
        a, b = k * per, min(len(E), (k + 1) * per + 1); o = [round(float(E[a:b].mean())), round(float(N[a:b].mean()))]; inp = lambda m: (m >= a * STEP) & (m < (b - 1) * STEP if b < len(E) else m >= a * STEP); s = inp(tm_); I, Jt = ti[s], tj[s]; z = np.stack([HT[hat[(int(x), int(y))]] for x, y in zip(I, Jt)]).astype(float)
        ce = (I[:, None, None] * TILE + (np.arange(20) * 50 + 25.0)[None, None, :]).repeat(20, 1); cn = (Jt[:, None, None] * TILE + (np.arange(20) * 50 + 25.0)[None, :, None]).repeat(20, 2); c = lut[covered(*inv(ce, cn))].reshape(len(I), 400)
        lo = np.floor(z.min((1, 2))); sc = np.maximum(.2, np.ceil((z.max((1, 2)) - lo) / 255 * 20) / 20); q = np.round((z - lo[:, None, None]) / sc[:, None, None]).clip(0, 255).astype(np.uint8); hb = inp(hm); tx, ty = np.floor(he[hb] / TILE).astype(int), np.floor(hn[hb] / TILE).astype(int); at = {(int(x), int(y)): n_ for n_, (x, y) in enumerate(zip(I, Jt))}; rec = []
        for x, y, u, v, hs, w, kd in zip(tx, ty, he[hb], hn[hb], home[hb], sq[hb], kind[hb]):
            n_ = at.get((int(x), int(y)))
            if n_ is not None: rec.append((n_ & 255, n_ >> 8, int((u - x * TILE) / 4), int((v - y * TILE) / 4), (0 if hs else 1 if str(kd)[:3] in ("Agr", "Uti", "Non", "Unc") else 2) * 64 + int(np.clip(4 * math.log2(max(60.0, float(w)) / 100), 0, 63))))
        def pack(L): L = [q for q in L if inp(np.array(q[2]))]; pts = [np.round(q[1] - o).astype(np.int16) for q in L]; return dict(c=[q[0] if isinstance(q[0], int) else q[0][0] * 16 + q[0][1] + q[0][2] for q in L], n=[len(p) for p in pts], p=b64(np.concatenate(pts)) if pts else "")
        xs = [[round(float(np.interp(r["m"], M, np.arange(len(M)) * STEP))), r["what"], r["fix"], re.sub(r"\s+", " ", r["name"] or "").title()[:34], int(float(r["lanes"] or 0)), round(r["ang"]), round(r["up"], 1)] for r in X if M[a] <= r["m"] < M[b - 1] + (1 if b == len(E) else 0)]
        D = dict(line=name, k=k, m0=a * STEP, step=STEP, o=o, miles=[round(float(M[a]), 3), round(float(M[b - 1]), 3)], t=b64(np.round(np.column_stack([E[a:b] - o[0], N[a:b] - o[1], Z[a:b]]) * 100).astype(np.int32)), g=b64(np.round(G[a:b] * 10).astype(np.int16)), tiles=b64(np.column_stack([I, Jt]).astype(np.int16)), base=[int(v) for v in lo], sc=[round(float(v), 2) for v in sc], h=b64(q), cov=b64(c[:, ::2] | (c[:, 1::2] << 4)), b=b64(np.array(rec, np.uint8).reshape(-1, 5)), roads=pack(R), streams=pack(SS), rails=pack(RL), x=xs)
        if PORT and PORT[2]["a"] < (b - 1) * STEP and PORT[2]["z"] > a * STEP: V = PORT[1]; D["way"] = dict(m0=int(PORT[0] * STEP), t=b64(np.round(np.column_stack([V[0] - o[0], V[1] - o[1], V[2]]) * 100).astype(np.int32)), port=PORT[2])
        f = os.path.join(OUT, f"{name}-{k:02d}.js"); open(f, "w", encoding="utf-8", newline="\n").write("LAND.put(" + json.dumps(D, separators=(",", ":"), ensure_ascii=False) + ");\n"); size += os.path.getsize(f)
        if time.time() - t0 > 100 and k + 1 < parts: print(f"{name}: written to piece {k} of {parts}; go on with: {name} {k + 1}"); return
    print(f"{name}: {(len(E) - 1) * STEP / 1000:.1f} km, {parts} pieces, {size / 1e3:.0f} kB; {len(ti)} tiles, {len(he):,} buildings, {len(R)} roads, {len(SS)} streams, {len(RL)} railroads, {len(X)} crossings; {time.time() - t0:.0f} s")
def index():
    """the lines, their stops and side tracks, and the towns to name on the way"""
    L = {}; O = json.load(open(os.path.join(W, "route-own", "route_own.geojson"), encoding="utf-8"))["features"]
    fs = sorted(f for f in os.listdir(OUT) if re.fullmatch(r"\w+-\d\d\.js", f))
    for f in fs:
        n = f.split("-")[0]; D = json.loads(open(os.path.join(OUT, f), encoding="utf-8").read()[9:-3]); q = L.setdefault(n, dict(pieces=0, m=0, miles=0)); q["pieces"] += 1; q["m"] = round(D["m0"] + (len(base64.b64decode(D["t"])) // 12 - 1) * STEP); q["miles"] = D["miles"][1]
        if "way" in D: q["port"] = {k: D["way"]["port"][k] for k in ("a", "z", "square_mi")}          # the stretch where the port's own way lies beside the line (port_way.py)
    L["first"]["stops"] = [[f["properties"]["name"], f["properties"]["miles_from_south_end"]] for f in O if f["geometry"]["type"] == "Point"]
    if "shore" in L: J = json.load(open(os.path.join(H, "data", "shore", "line.json"))); (s, d) = J["shore"]; L["shore"].update(bare=1, sea=[s[0], s[1], d[0], d[1], J["lake_m"]])        # no track here; water to the left of this line
    p = os.path.join(W, "route-branches", "route_branches.geojson")
    if os.path.exists(p):
        for f in json.load(open(p, encoding="utf-8"))["features"]:
            if f["geometry"]["type"] == "Point":
                for n in L:
                    if n in str(f["properties"].get("branch", "")).lower(): L[n].setdefault("stops", []).append([f["properties"]["name"], f["properties"].get("miles", f["properties"].get("mile"))])
    open(os.path.join(OUT, "index.js"), "w", encoding="utf-8", newline="\n").write("window.LANDS = " + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(json.dumps({k: {**v, "stops": len(v.get("stops", []))} for k, v in L.items()}))
if __name__ == "__main__": index() if sys.argv[1] == "index" else main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
