"""A road for trucks from the gate of every yard to the nearest public road, on the real land: the cheapest way over fields that keeps clear of houses, water, railroads, I-71 and our own track.
The public road it joins must still lead somewhere after our line has closed its small crossings, and it must be paved for two lanes or more. Private streets, ramps and trails don't count.
What each meter costs the search is a guess: a field 1, woods 1.6, a built-up lot 1.4, wet land 4; a brook 70 m extra, a creek 220, a railroad 400; joining a township or city street 120 m extra, a county road 40, a state route nothing. No closer than 25 m to any building.
Run from work/lead/world, after find_yards.py: python3 truck_roads.py      About a minute. Writes truck_roads.json and adds "truck" to web/data/land/index.js: [yard's number, the gate's place along the yard in m, the road it joins, length in m, points east and north in m]."""
import heapq, json, math, os, sys, time
import numpy as np, shapely
from shapely.geometry import LineString, Point
import build_world as B, port_way
sys.path.insert(0, os.path.join(B.W, "line-engineer")); import costs as C
CELL, REACH, OUT, EDGE, STRAIGHT = 8.0, 1800.0, 52.6, 42.5, 95.0          # grid, how far we look, the yard's middle from its track, its outer edge, how far the road runs straight out from the gate (both from the yard's middle)
GATES = (-165, -106, -36, 104)                                            # free spots along the yard's outer edge (web/real/stops.js): between the lamp masts, the parked frames and the staff's cars
FULL = {"US": "US", "SR": "State Route", "CR": "county road", "TR": "township road", "MR": "city street"}; JOIN = {"US": 0, "SR": 0, "CR": 40, "TR": 120, "MR": 120}
def load(which):
    (E, N, Z, G, M), X, DATA, name = B.route_of(which); J = lambda f: json.load(open(os.path.join(DATA, f))) if os.path.exists(os.path.join(DATA, f)) else []; NO = json.load(open(os.path.join(B.H, "data", "north.json"))) if which == "first" else dict(roads=[], streams=[], homes=[])
    line = lambda p: (lambda q: LineString(np.column_stack(B.tm(q[:, 0], q[:, 1]))))(np.array(p, float)[:, :2]); R, seen = [], set()
    for r in J("roads.json") + J("roads_farm.json") + NO["roads"]:
        for p in r[7]:
            k = (tuple(p[0]), tuple(p[-1]), len(p))
            if k not in seen and len(p) > 1: seen.add(k); R.append((r[0], r[1], str(r[2]), (r[3] or "").title(), float(r[4] or 2), r[5], line(p)))
    S = [(nm or "", line(p)) for nm, ps in J("streams.json") + J("streams_farm.json") + NO["streams"] for p in ps if len(p) > 1]; BM = J("map_base.json"); RL = [line(p) for r in (BM.get("rails", []) if BM else []) for p in r["paths"] if len(p) > 1]
    hz = np.load(os.path.join(DATA, "homes.npz")); lon, lat = np.r_[hz["lon"], [float(r[1]) for r in NO["homes"]]], np.r_[hz["lat"], [float(r[2]) for r in NO["homes"]]]; s = np.arange(len(E)) * B.STEP
    shut = [(float(np.interp(float(x["m"]), M, s))) for x in X if x["what"] == "road" and x["fix"] == "closed"]; return dict(E=E, N=N, Z=Z, s=s, M=M, G=G, roads=R, streams=S, rails=RL, homes=np.column_stack(B.tm(lon, lat)), shut=[(float(np.interp(m, s, E)), float(np.interp(m, s, N))) for m in shut], name=name)
def leads_on(D, c, zone):
    """the pieces of public road near the yard that still lead somewhere: joined, without I-71, to at least 15 km of road or to a state route, after our closed crossings are taken out"""
    P = [(i, r[6]) for i, r in enumerate(D["roads"]) if r[1] in JOIN and r[6].intersects(zone)]; cut = shapely.union_all([Point(q).buffer(14) for q in D["shut"] if zone.contains(Point(q))] or [Point(0, 0).buffer(.1)]); net = shapely.difference(shapely.union_all([g for _, g in P]), cut); seg = list(shapely.get_parts(net)); up = {}
    def root(a):
        while up.setdefault(a, a) != a: up[a] = up[up[a]]; a = up[a]
        return a
    key = lambda q: (round(q[0]), round(q[1])); [up.__setitem__(root(key(g.coords[0])), root(key(g.coords[-1]))) for g in seg]; big, long = set(), {}
    for g in seg: k = root(key(g.coords[0])); long[k] = long.get(k, 0) + g.length
    main = shapely.union_all([r[6] for i, r in enumerate(D["roads"]) if r[1] in ("US", "SR") and r[6].intersects(zone)] or [Point(0, 0)])
    for g in seg:
        if g.length > 5 and shapely.distance(g.interpolate(.5, normalized=True), main) < 1: big.add(root(key(g.coords[0])))
    return [g for g in seg if root(key(g.coords[0])) in big or long[root(key(g.coords[0]))] > 15000]
def corners(p, r):
    """a polyline with its corners rounded, r meters of straight given to each side of a corner"""
    o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        la, lc = np.hypot(*(a - b)), np.hypot(*(c - b)); k = min(r, la * .48, lc * .48); u, v = b + (a - b) / la * k, b + (c - b) / lc * k
        for t in np.linspace(0, 1, max(3, int(k / 5))): o.append(u * (1 - t) ** 2 + 2 * b * t * (1 - t) + v * t * t)
    o.append(p[-1]); return np.array(o)
def way(D, yard, i):
    nm, m, sd = yard[:3]; E, N, s, G = D["E"], D["N"], D["s"], D["G"]
    if len(yard) > 5: E, N, *_ = port_way.as_line(D["E"], D["N"], D["Z"], G, *port_way.way(D["E"], D["N"], D["Z"], G, port_way.grounds(B.H))[:2])
    e0, n0 = np.interp(m, s, E), np.interp(m, s, N); d = np.array([np.interp(m + 10, s, E) - np.interp(m - 10, s, E), np.interp(m + 10, s, N) - np.interp(m - 10, s, N)]); t = d / np.hypot(*d) * sd; o = np.array([t[1], -t[0]]); at = lambda x, z: np.array([e0, n0]) + t * x + o * (OUT + z)          # x along the yard, z away from the line, as in web/real/stops.js
    n = int(2 * REACH / CELL) + 1; c = at(0, 0); lo = c - REACH; ax = lo[0] + np.arange(n) * CELL; ay = lo[1] + np.arange(n) * CELL; XX, YY = np.meshgrid(ax, ay, indexing="ij"); cost = np.ones((n, n)); extra = np.zeros((n, n)); stop = np.zeros((n, n), bool); zone = Point(c).buffer(REACH * 1.02)
    cz = np.load(os.path.join(B.H, "data", f"cover_{D['name']}.npz")); lon, lat = B.inv(XX, YY); cov = np.zeros((n, n), int); left = np.ones((n, n), bool)
    for k in range(sum(q.startswith("a") for q in cz.files)):
        a, (x0, y0, x1, y1) = cz[f"a{k}"], cz[f"b{k}"]; w = left & (lon > x0) & (lon < x1) & (lat > y0) & (lat < y1)
        if w.any(): cov[w] = a[((y1 - lat[w]) / (y1 - y0) * a.shape[0]).astype(int).clip(0, a.shape[0] - 1), ((lon[w] - x0) / (x1 - x0) * a.shape[1]).astype(int).clip(0, a.shape[1] - 1)]; left[w] = False
    for codes, v in (((41, 42, 43, 52), 1.6), ((21, 22, 23, 24), 1.4), ((90, 95), 4.0)): cost[np.isin(cov, codes)] = v
    stop |= cov == 11
    def mark(g, step=CELL * .45):
        g = shapely.intersection(g, zone); out = []
        for q in shapely.get_parts(g): 
            if q.geom_type == "LineString" and q.length > 0: p = shapely.get_coordinates(shapely.line_interpolate_point(q, np.arange(0, q.length, step))); out.append(np.round((p - lo) / CELL).astype(int))
        ij = np.unique(np.concatenate(out), axis=0) if out else np.zeros((0, 2), int); return ij[(ij >= 0).all(1) & (ij < n).all(1)].T
    for nm_, g in D["streams"]:
        if g.intersects(zone): a, b = mark(g); extra[a, b] = np.maximum(extra[a, b], 220 if any(w in nm_ for w in ("River", "Creek")) else 70)
    for g in D["rails"]:
        if g.intersects(zone): a, b = mark(g); extra[a, b] = np.maximum(extra[a, b], 400)
    H = D["homes"][np.hypot(*(D["homes"] - c).T) < REACH * 1.5]
    for x, y in H:
        a0, a1 = [int(np.clip((v - lo[0]) / CELL, 0, n)) for v in (x - 75, x + 83)]; b0, b1 = [int(np.clip((v - lo[1]) / CELL, 0, n)) for v in (y - 75, y + 83)]; r = np.hypot(XX[a0:a1, b0:b1] - x, YY[a0:a1, b0:b1] - y); stop[a0:a1, b0:b1] |= r < 25; cost[a0:a1, b0:b1] += np.where(r < 45, 3.0, np.where(r < 75, 1.0, 0))
    k0, k1 = [int(np.clip(np.searchsorted(s, m + v), 0, len(s))) for v in (-2 * REACH, 2 * REACH)]; ways = [(LineString(np.column_stack([D["E"][k0:k1], D["N"][k0:k1]])), 40.0)] + ([(LineString(np.column_stack([E[k0:k1], N[k0:k1]])), 24.0)] if len(yard) > 5 else []) + [(r[6], 34.0 if r[1] == "IR" else 14.0) for r in D["roads"] if r[1] in ("IR", "RA", "WS", "RE") and r[6].intersects(zone)]; P = shapely.points(np.column_stack([XX.ravel(), YY.ravel()]))
    for g, w in ways: shapely.prepare(g); stop |= shapely.dwithin(P, g, w).reshape(n, n)
    u, v = (XX - e0) * t[0] + (YY - n0) * t[1], (XX - e0) * o[0] + (YY - n0) * o[1]; stop |= (np.abs(u) < 290) & (v > -30) & (v < OUT + STRAIGHT - 12)
    near = Point(c).buffer(5000); goal = {}; good = leads_on(D, c, near); tree = shapely.STRtree(good)
    for r in D["roads"]:
        if r[1] not in JOIN or r[0][0] == "P" or r[4] < 2 or not r[6].intersects(zone): continue
        mid = r[6].interpolate(.5, normalized=True); q = tree.query(mid, "dwithin", 1.0)
        if not len(q): continue
        for a, b in zip(*mark(r[6])): k = (int(a), int(b)); goal[k] = min(goal.get(k, (1e9, None)), (JOIN[r[1]], r), key=lambda z: z[0])
    best, far, heap = (1e18, None), {}, []; came = {}
    for gx in GATES: q = at(gx, STRAIGHT); k = tuple(int(z) for z in np.round((q - lo) / CELL)); stop[k] = False; far[k] = 0.0; came[k] = gx; heapq.heappush(heap, (0.0, k))
    while heap:
        f, k = heapq.heappop(heap)
        if f > far[k]: continue
        if f >= best[0]: break
        if k in goal and f + goal[k][0] < best[0]: best = (f + goal[k][0], k)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)):
            q = (k[0] + a, k[1] + b)
            if not (0 <= q[0] < n and 0 <= q[1] < n) or stop[q]: continue
            g = f + math.hypot(a, b) * CELL * cost[q] + (extra[q] if extra[q] > extra[k] else 0)
            if g < far.get(q, 1e18) - 1e-9: far[q] = g; came[q] = k; heapq.heappush(heap, (g, q))
    if best[1] is None: raise SystemExit(f"no way out of {nm}")
    path, k = [], best[1]
    while isinstance(k, tuple): path.append(lo + np.array(k) * CELL); k = came[k]
    gx, path, road = k, path[::-1], goal[best[1]][1]; body = [at(gx, STRAIGHT)] + path[1:]; bad = lambda g: any(stop[tuple(np.round((q - lo) / CELL).astype(int))] for q in shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(0, g.length, 4.0))))
    for tol in (14, 10, 7, 5, 3, 0): g = LineString(body).simplify(tol) if len(body) > 1 else None; 
    for tol in (14, 10, 7, 5, 3):
        g = LineString(body).simplify(tol)
        if not bad(g): break
    p = list(shapely.get_coordinates(g)); foot = shapely.get_coordinates(road[6].interpolate(road[6].project(Point(p[-2] if len(p) > 1 else p[-1]))))[0]; last = p[-2] if len(p) > 1 else p[-1]
    if np.hypot(*(foot - p[-1])) < 60: p[-1] = foot                                          # meets the public road square on, where that is close by
    else: p[-1] = shapely.get_coordinates(road[6].interpolate(road[6].project(Point(p[-1]))))[0]
    p = [at(gx, EDGE - 6)] + p; q = corners(np.array(p), 45.0); g = LineString(q); g = LineString(shapely.get_coordinates(shapely.ops.substring(g, 0, g.length - road[4] * 1.83 - .3))); h = B.np.load(os.path.join(B.H, "data", f"heights_{D['name']}.npz")); hat = {tuple(int(w) for w in z): k for k, z in enumerate(h["tiles"])}
    def ground(e, nn): a, b = int(e // 1000), int(nn // 1000); z = h["h"][hat[(a, b)]]; u, v = (e - a * 1000) / 50, (nn - b * 1000) / 50; x, y = min(19, int(u)), min(19, int(v)); f, w = u - x, v - y; return float((z[y, x] * (1 - f) + z[y, x + 1] * f) * (1 - w) + (z[y + 1, x] * (1 - f) + z[y + 1, x + 1] * f) * w)
    pt = shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(0, g.length, 30.0))); z = np.array([ground(*w) for w in pt]); wet = sum(g.crosses(q_) for _, q_ in D["streams"]); close = float(shapely.distance(g, shapely.points(H)).min()) if len(H) else 1e9; name = f"{FULL[road[1]]} {road[2]}" if road[1] in ("US", "SR") else f"{road[3] or 'no name'} ({FULL[road[1]]}{' ' + road[2] if road[1] == 'CR' else ''})"
    a, b = [tuple(round(float(w), 5) for w in B.inv(*g.coords[j])) for j in (0, -1)]; return dict(line=D["name"], yard=nm, i=i, gate=gx, joins=name, lanes=int(road[4]), cars_a_day=road[5], miles=round(g.length / 1609.344, 3), length_m=round(g.length), brooks=wet, nearest_building_ft=round(close / .3048), steepest_pct=round(float(np.abs(np.diff(z)).max() / 30 * 100), 1) if len(z) > 1 else 0, gate_at=a, ends_at=b, pts=[[round(float(v), 1) for v in w] for w in shapely.get_coordinates(g)])
if __name__ == "__main__":
    import shapely.ops; J = os.path.join(B.OUT, "index.js"); L = json.loads(open(J, encoding="utf-8").read()[len("window.LANDS = "):-2]); R = []; t0 = time.time()
    for which in ("first", "toledo", "dayton"):
        D = load(which); T = []
        for i, y in enumerate(L[which]["yards"]): r = way(D, y, i); R.append(r); T.append([i, r["gate"], r["joins"], r["length_m"], [v for p in r["pts"] for v in p]]); print(f"{r['yard'][:20]:20s} {r['miles']:.2f} mi to {r['joins']} ({r['lanes']} lanes, {r['cars_a_day']} cars a day), {r['brooks']} brooks, nearest building {r['nearest_building_ft']} ft, steepest {r['steepest_pct']}%, gate {r['gate']}, {len(r['pts'])} points   {time.time() - t0:.0f} s")
        L[which]["truck"] = T
    mi = sum(r["miles"] for r in R); fst = sum(r["miles"] for r in R if r["line"] == "first"); price = [round(v / 1e6, 1) for v in C.three(lambda v: C.all_in(mi * v["local_road"], v, False))]
    json.dump(dict(what="a truck road from every yard's gate to the nearest public road that still leads somewhere (truck_roads.py)", miles=round(mi, 2), miles_first_line=round(fst, 2), longest=max(R, key=lambda r: r["miles"])["yard"], price_musd=price, price_note="a new two-lane rural road, work/line-engineer/costs.py local_road, with its add-ons; land not counted apart", roads=R), open(os.path.join(B.H, "truck_roads.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
    open(J, "w", encoding="utf-8", newline="\n").write("window.LANDS = " + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + ";\n"); print(f"{len(R)} roads, {mi:.2f} miles, {fst:.2f} on the first line; price $M {price}; index.js {os.path.getsize(J) / 1000:.0f} kB")
