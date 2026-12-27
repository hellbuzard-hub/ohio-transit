"""Is there open ground for Cleveland's port near the end of the line? The film's land search allowed no yard while the track runs in the middle of I-71 (true miles 213.4 to 227.3).
Looks at every 760 x 78 m strip (the yard the film draws at each stop) that lies along the line, 45 to 700 m to either side, plus the first miles of the branch to Toledo. Counts the buildings in it, the slope, wet or built-up ground, roads and streams through it.
Run from work/lead/world: python3 ../north_yard/find.py      Data: buildings, roads and streams from the state's and the federal maps (fetch_north.py), land cover (NLCD), heights (3DEP). Nobody has walked it or asked an owner."""
import json, os, sys, contextlib, io
import numpy as np, shapely
from shapely.geometry import LineString, Polygon
sys.path.insert(0, os.path.abspath(".")); import build_world as B
LEN, DEEP = 760, 78
def park_land():
    """parks and protected land (parks.py), so no strip lies in one: the first pick, true mile 226.15, turned out to be a Cleveland Metroparks reservation"""
    ps = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "parks.json"), encoding="utf-8")); out = []
    for p in ps:
        for r in p["rings"]:
            a = np.array(r); e, n = B.tm(a[:, 0], a[:, 1])
            if len(a) > 3: out.append(shapely.make_valid(Polygon(np.column_stack([e, n]))))
    return out
def load(which):
    (E, N, Z, G, M), X, DATA, name = B.route_of(which); T = LineString(np.column_stack([E, N])); hz = np.load(os.path.join(DATA, "homes.npz")); lo, la, sq = hz["lon"], hz["lat"], hz["sqft"]
    if which == "first":
        NO = json.load(open(os.path.join(B.H, "data", "north.json"))); new = NO["homes"]; lo = np.r_[lo, [float(r[1]) for r in new]]; la = np.r_[la, [float(r[2]) for r in new]]; sq = np.r_[sq, [float(r[4] or 0) for r in new]]
    else: NO = dict(roads=[], streams=[])
    he, hn = B.tm(lo, la); keep = shapely.dwithin(T, shapely.points(he, hn), 1500); HT = np.load(os.path.join(B.H, "data", f"heights_{name}.npz")); at = {tuple(t): k for k, t in enumerate(HT["tiles"])}; h = HT["h"]
    def ground(e, n):
        i, j = np.floor(e / 1000).astype(int), np.floor(n / 1000).astype(int); k = np.array([at.get((int(a), int(b)), -1) for a, b in zip(i.ravel(), j.ravel())]).reshape(i.shape); r = np.round((n - j * 1000) / 50).astype(int).clip(0, 20); c = np.round((e - i * 1000) / 50).astype(int).clip(0, 20); return np.where(k >= 0, h[k, r, c], np.nan)
    cz = np.load(os.path.join(B.H, "data", f"cover_{name}.npz")); cover = [(cz[f"a{k}"], cz[f"b{k}"]) for k in range(sum(q.startswith("a") for q in cz.files))]
    def cov(e, n):
        lon, lat = B.inv(e, n); out = np.zeros(lon.shape, np.uint8); left = np.ones(lon.shape, bool)
        for a, (x0, y0, x1, y1) in cover:
            m = left & (lon > x0) & (lon < x1) & (lat > y0) & (lat < y1)
            if m.any(): out[m] = a[((y1 - lat[m]) / (y1 - y0) * a.shape[0]).astype(int).clip(0, a.shape[0] - 1), ((lon[m] - x0) / (x1 - x0) * a.shape[1]).astype(int).clip(0, a.shape[1] - 1)]; left[m] = False
        return out
    J = lambda f: json.load(open(os.path.join(DATA, f))) if os.path.exists(os.path.join(DATA, f)) else []
    ln = lambda p: LineString(np.column_stack(B.tm(np.array(p, float)[:, 0], np.array(p, float)[:, 1])))
    roads = [ln(p) for r in J("roads.json") + J("roads_farm.json") + NO["roads"] for p in r[7] if len(p) > 1]; streams = [ln(p) for nm, ps in J("streams.json") + J("streams_farm.json") + NO["streams"] for p in ps if len(p) > 1]; roads = [r for r in roads if r.distance(T) < 1500]; streams = [r for r in streams if r.distance(T) < 1500]
    return dict(E=E, N=N, Z=Z, M=M, T=T, he=he[keep], hn=hn[keep], sq=sq[keep], ground=ground, cov=cov, roads=shapely.STRtree(roads), rl=roads, streams=shapely.STRtree(streams), sl=streams, s=np.arange(len(E)) * B.STEP)
def search(which, m0, m1, near=45, far=700):
    D = load(which); PK = park_land(); PT = shapely.STRtree(PK); s, E, N, M = D["s"], D["E"], D["N"], D["M"]; te, tn = np.gradient(E, s), np.gradient(N, s); out = []; pts = shapely.points(D["he"], D["hn"]); tree = shapely.STRtree(pts)
    for mi in np.arange(m0, m1, .05):
        c = float(np.interp(mi, M, s)); e, n, a, b = (float(np.interp(c, s, v)) for v in (E, N, te, tn)); L = np.hypot(a, b); a, b = a / L, b / L
        for sd in (1, -1):
            for off in np.arange(near, far, 25):
                p = lambda u, w: (e + a * u + b * sd * w, n + b * u - a * sd * w); poly = Polygon([p(-LEN / 2, off), p(LEN / 2, off), p(LEN / 2, off + DEEP), p(-LEN / 2, off + DEEP)]); hit = tree.query(poly.buffer(12), "contains"); k = len(hit); big = float(D["sq"][hit].sum())
                if k > 3 or any(PK[i].intersects(poly) for i in PT.query(poly)): continue
                rd = sum(D["rl"][i].intersects(poly) for i in D["roads"].query(poly)); st = sum(D["sl"][i].intersects(poly) for i in D["streams"].query(poly))
                U, V = np.meshgrid(np.arange(-LEN / 2 + 20, LEN / 2, 40), np.arange(off + 10, off + DEEP, 20)); x, y = p(U, V); g = D["ground"](x, y); c_ = D["cov"](x, y); tilt = float(np.nanmax(g) - np.nanmin(g)); wet = float(np.isin(c_, (11, 90, 95)).mean()); built = float(np.isin(c_, (22, 23, 24)).mean()); open_ = float(np.isin(c_, (21, 31, 52, 71, 81, 82)).mean()); wood = float(np.isin(c_, (41, 42, 43)).mean())
                sc = k * 4 + rd * 6 + st * 4 + tilt * .5 + wet * 25 + built * 14 + wood * 3 + off / 120; lon, lat = B.inv(np.array(x.mean()), np.array(y.mean())); out.append((sc, round(float(mi), 2), sd, int(off), k, round(big), rd, st, round(tilt, 1), round(wet, 2), round(built, 2), round(wood, 2), round(open_, 2), round(float(lon), 5), round(float(lat), 5)))
    out.sort(); seen = []; print(f"{which}: {len(out)} strips looked at\n   score  mile  side  m off  buildings  sq ft  roads streams  tilt m  wet  built  woods  open   lon, lat")
    for r in out:
        if all(abs(r[1] - q[1]) > .4 or r[2] != q[2] for q in seen):
            seen.append(r); print("  ", f"{r[0]:5.1f}", *r[1:])
            if len(seen) >= 14: break
    return out
def crowd(which, m0, m1):
    """every strip up to 1,000 m off that is not in a park, takes two buildings or fewer, falls 14 m or less and has no road or stream through it, by how many buildings stand within 150 m of it (490 ft)"""
    D = load(which); PK = park_land(); PT = shapely.STRtree(PK); s, E, N, M = D["s"], D["E"], D["N"], D["M"]; te, tn = np.gradient(E, s), np.gradient(N, s); tree = shapely.STRtree(shapely.points(D["he"], D["hn"])); out = []
    for mi in np.arange(m0, m1, .05):
        c = float(np.interp(mi, M, s)); e, n, a, b = (float(np.interp(c, s, v)) for v in (E, N, te, tn)); L = np.hypot(a, b); a, b = a / L, b / L
        for sd in (1, -1):
            for off in (45, 70, 120, 135, 170, 220, 270, 320, 400, 500, 600, 700, 850, 1000):
                p = lambda u, w: (e + a * u + b * sd * w, n + b * u - a * sd * w); poly = Polygon([p(-LEN / 2, off), p(LEN / 2, off), p(LEN / 2, off + DEEP), p(-LEN / 2, off + DEEP)]); k = len(tree.query(poly.buffer(12), "contains"))
                if k > 2 or any(PK[i].intersects(poly) for i in PT.query(poly)) or any(D["rl"][i].intersects(poly) for i in D["roads"].query(poly)) or any(D["sl"][i].intersects(poly) for i in D["streams"].query(poly)): continue
                U, V = np.meshgrid(np.arange(-LEN / 2 + 20, LEN / 2, 40), np.arange(off + 10, off + DEEP, 20)); g = D["ground"](*p(U, V)); tilt = float(np.nanmax(g) - np.nanmin(g))
                if tilt <= 14: out.append(dict(mile=round(float(mi), 2), side="east" if sd == 1 else "west", off_m=off, buildings_taken=k, falls_m=round(tilt, 1), buildings_150m=len(tree.query(poly.buffer(150), "contains")), buildings_300m=len(tree.query(poly.buffer(300), "contains"))))
    return sorted(out, key=lambda q: (q["buildings_150m"], q["buildings_300m"]))
if __name__ == "__main__":
    if sys.argv[1:2] == ["crowd"]:          # python3 ../north_yard/find.py crowd 224 227.3
        m0, m1 = float(sys.argv[2]), float(sys.argv[3]); r = crowd("first", m0, m1); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"crowd_{m0:g}_{m1:g}.json"); json.dump(dict(strips=len(r), least_crowded=r[:5]), open(f, "w", encoding="utf-8"), indent=1); print(len(r), "strips outside parks;", r[:3]); sys.exit()
    if "toledo" not in sys.argv[1:]: search("first", 213.0, 227.2)
    if "first" not in sys.argv[1:]: search("toledo", 0.1, 8.0)
