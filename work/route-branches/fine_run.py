"""Runs fine.py for one branch with its own start and end. Run: python3 work/route-branches/fine_run.py toledo | dayton [again]      "again" starts from the last fine path instead of the rough one. Writes data/fine_<branch>.json"""
from fine import *
b = sys.argv[1]; F = Flat(b); FL, FM = first_line(); P1 = F.pts(FL); L1 = LineString(P1); hw = F.pts(HWY[{"toledo": "Turnpike", "dayton": "US-35"}[b]]); again = "again" in sys.argv; t0 = time.time()
rough = lambda line, join: (lambda p: np.column_stack([join[0] - p[:, 0], p[:, 1] - join[1]]))(F.pts(line))
def base_from(p, far):
    """rough path as v over even steps of u, from the join to a little past the far end"""
    p = p[np.argsort(p[:, 0])]; u = np.arange(0, far + .3, DU); return np.column_stack([u, np.interp(u, p[:, 0], p[:, 1])])
def mile_at(at): c = np.r_[0, np.cumsum(np.hypot(*np.diff(P1, axis=0).T))]; return float(np.interp(at, c, FM))          # true mile of the first line at a flat distance along it
def tangent(at):
    a, c = (np.array(L1.interpolate(at + q).coords[0]) for q in (-.05, .05)); return float(-(c - a)[1] / (c - a)[0])          # the first line's slope at the join, in v over u
if b == "dayton":
    # the first try left the first line right at the port and then lay beside it for 1.4 miles. So the branch may part from the first line anywhere in the four miles south-west of the port, along the first line's own direction; the miles they share are already built
    port = F.pts([(-83.56917, 39.61578)])[0]; at = L1.project(Point(port)); J = np.array(L1.interpolate(at).coords[0]); far = float(J[0] - F.xy(-83.965, 0)[0]); T_ = json.load(open(D("join_test.json"))); rough_ = F.pts(json.load(open(D(f"fine_{b}.json")))["line"] if again else next(q for q in T_ if q["mile"] == 39.25)["line"]); fl = P1[(P1[:, 0] <= J[0] + .01) & (P1[:, 0] > rough_[:, 0].max()) & (P1[:, 1] > J[1] - 4)]; src = np.vstack([fl, rough_]); base = base_from(np.column_stack([J[0] - src[:, 0], src[:, 1] - J[1]]), far); base[0, 1] = 0
    battery = Point(*F.xy(-83.5794, 39.6216)).buffer(.42); S = Strip(b, base, None, J, hw, no_go=[battery], half=1.3); st, WHERE = [], {}
    side = P1[(P1[:, 0] <= J[0] + .3) & (P1[:, 0] >= J[0] - 3.4) & (np.abs(P1[:, 1] - J[1]) < 4)]; side = side[np.argsort(side[:, 0])]
    for i in range(0, 62):
        x = J[0] - i * DU; y = float(np.interp(x, side[:, 0], side[:, 1])); q = L1.project(Point(x, y)); sl = tangent(q); k = int(round(sl / .05)); j = int(round((y - J[1]) / DV))
        if abs(k) <= KM: st.append((i, j, k, .5 * i * DU)); WHERE[i, j] = (q, mile_at(q))          # half a point a mile for the longer ride on the first line
    e = []; lo, hi = (int(round((J[0] - float(F.xy(x, 0)[0])) / DU)) for x in (-83.930, -83.952))
    for i in range(lo, min(hi, S.n) + 1): y0, y1 = (F.xy(0, y)[1] - J[1] for y in (39.6475, 39.6590)); e += [(i, j, None, 14.0 * (hi - i) * DU) for j in range(int(y0 / DV), int(y1 / DV), 4)]
    for m0 in ((41.5, 40.3, 39.3) if "all" in sys.argv else ()):          # what each way of leaving weighs: only the joins south-west of m0 allowed, then all
        r_ = S.solve([q for q in st if abs(WHERE[q[:2]][1] - m0) <= .15], e, say=f"leaving within 0.15 mile of mile {m0}")
    r = S.solve(st, e, say="Jeffersonville to Dayton, leaving wherever is best"); key = (int(round(r[1][0] / DU)), int(round(r[2][0] / DV))); q, jm = WHERE[key]; J_at = np.array(L1.interpolate(q).coords[0]); print("  leaves the first line at its mile", round(jm, 2))
else:
    from north_join import ways, lead_in, out_of
    # the first 16 miles start from the way out that north_join.py found with the river park shut; the rest from the last fine path, or from the rough one
    J = P1[-1]; h = P1[-1] - P1[-2]; h = h / np.hypot(*h); old = F.pts(json.load(open(D(f"fine_{b}.json")))["line"] if again or os.path.exists(D(f"fine_{b}.json")) else json.load(open(D(f"coarse_path_{b}.json")))[0]["line"]); nj = F.pts(json.load(open(D("north_join.json")))["river park and ball park shut"]["line"]); src = np.vstack([nj, old[old[:, 0] < nj[:, 0].min() - .3]]); far = float(J[0] - F.xy(-83.487, 0)[0]); base = base_from((lambda p: np.column_stack([J[0] - p[:, 0], p[:, 1] - J[1]]))(src), far); L_ = Land(b); band = LineString(src).buffer(1.6)
    PUBLIC = [(g, 300) for n, a, g in L_.parks if g.intersects(band) and n.startswith(("Mill Stream Run", "Rec Park #1"))]
    for rs in json.load(open(D("rivers_wide.json"))).values():          # water of a wide river: 290 a mile, which is a bridge 2.5 times as long as the water is wide at the price list's all-in price
        for r_ in rs: g = [Polygon(F.pts(q)).buffer(0) for q in r_ if len(q) > 3]; PUBLIC.append((unary_union([g[0].difference(unary_union(g[1:]))]) if len(g) > 1 and all(g[0].contains(q.representative_point()) for q in g[1:]) else unary_union(g), 290))
    S = Strip(b, base, None, J, hw, no_go=PUBLIC, half=1.0, wedge_free=20.0); BW, RE_, _ = buildings(L_); near = np.hypot(L_.hx - J[0], L_.hy - J[1]) < 2; st = ways(S, J, h, J[0] - L_.hx[near], L_.hy[near] - J[1], L_.home[near], BW[near], RE_[near], np.arange(.15, .56, .05), park=unary_union([g for g, w_ in PUBLIC if w_ == 300]), park_w=300)
    # shut: only the river gorge, a Cleveland Metropark, and Strongsville's Rec Park #1; other parks keep the first line's weight
    print(len(st), "ways out of the middle of I-71", flush=True); e = []; lo, hi = (int(round((J[0] - float(F.xy(x, 0)[0])) / DU)) for x in (-83.468, -83.484)); TPv = lambda u: float(np.interp(J[0] - u, hw[::-1, 0], hw[::-1, 1])) - J[1]
    for i in range(lo, min(hi, S.n) + 1): e += [(i, j, None, 14.0 * (hi - i) * DU) for j in range(int((TPv(i * DU) - .95) / DV), int((TPv(i * DU) - .22) / DV), 4)]
    r = S.solve([q[:4] for q in st], e, say="Cleveland to Toledo"); c = out_of(S, r, st)[4]; print("  out of the middle: straight on for", round(c[0], 2), "mile, then a curve of", round(c[1] * 5280), "ft radius through", round(math.degrees(c[2])), "degrees")
u, v = r[1], r[2]; lon, lat = F.ll(J[0] - u, J[1] + v); P = np.column_stack([J[0] - u, J[1] + v])
if b == "toledo": P = np.vstack([lead_in(J, h, *c), P])
if b == "dayton": P[0] = J_at
out = dict(join=[round(float(q), 6) for q in np.array(F.ll(*(J_at if b == "dayton" else J))).ravel()], weight=round(r[0], 1), way_out=list(c) if b == "toledo" else None, line=[[round(float(x), 6), round(float(y), 6)] for x, y in zip(*F.ll(P[:, 0], P[:, 1]))]); json.dump(out, open(D(os.environ.get("OUT", f"fine_{b}.json")), "w"), separators=(",", ":"))
ln = LineString(P); shapely.prepare(ln); L = S.L; d = shapely.distance(ln, shapely.points(L.hx, L.hy)) * 5280; c_ = lambda k, ft: int((d[k] <= ft).sum()); print("  homes within 85, 250, 500 ft:", [c_(L.home, f) for f in (85, 250, 500)], "others within 85:", c_(~L.home, 85), "| miles", round(ln.length, 2), "| towns", [(n, round(g.intersection(ln).length, 2)) for n, _, g in L.towns if g.intersects(ln)], "| parks", [(n[:44], round(g.intersection(ln).length, 2)) for n, _, g in L.parks if g.intersects(ln)], "| lakes", [(n, round(g.intersection(ln).length, 2)) for n, _, _, g in L.lakes if g.intersects(ln)]); print(f"{time.time() - t0:.0f} s")
