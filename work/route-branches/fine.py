"""The careful search round the rough path: tiles 132 ft long and 13 ft wide, half a mile and more to each side. The weights, the rail height rule (never steeper than 2%) and the back-and-forth between path and height are the first line's (work/route-own/align.py).
What is new here: a path may curve down to about 1,760 ft where houses leave no other way (a car needs 1,350 ft at 45 mph), it pays for every curve under a mile, and it starts along the first line's own direction.
Run: python3 work/route-branches/fine.py toledo | dayton       After coarse_run.py and fetch_ground.py. Writes data/fine_<branch>.json. Weights pick the way; they are not the price."""
import sys, time
from geo import *
from coarse import earth, HOME_HIT, HOME_250, HOME_500, OTHER_HIT, TOWN, BUILT, LAKE_W, SWAMP, PARK_W, AIR_W, LONG, ROAD, SMALL, BIG, RAIL, STREAM, SCENIC_X, NEAR_HW, MILE_OFF, TOO_FAR, FLY, smooth_line
from fetch_ground import Ground
HOME_HIT = float(os.environ.get("HOMEW", 6))          # a home in the strip weighs 6 here, not the 2 of the first line: it spared 7 more homes on the Toledo branch for a fifth of a mile
DU, SUB, DV, KM, OM = .05, 2, .0025, 24, 3; KS = np.arange(-KM, KM + 1); SL = np.sqrt(1 + (KS * .05) ** 2); FD = DU / SUB          # u: miles west of the join; v: miles north. Slope in steps of 0.05 mile north a mile west
SHIFT = KS * DU * .05 / DV; assert np.allclose(SHIFT, KS)                                              # one step of slope is one tile sideways a step
PUBLIC_KIND = ("Education", "Assembly", "Government", "Healthcare", "Health")
def buildings(L, hit=None):
    """what running into each building weighs, and how close is too close, ft from its middle. The map gives a building's middle and its floor area only, so a big one is taken as a square.
    A home weighs HOME_HIT, a block of flats more by its size. A barn or shed .4; a shop or works 1.5 for each 10,000 sq ft (about $150 a sq ft, guess); a school, church, hospital or public building of any size worth the name 60, which shuts the way"""
    sq = np.maximum(L.sq, 300).astype(float); half = .5 * np.sqrt(sq); pub = np.isin(np.char.title(L.kind.astype(str)), PUBLIC_KIND) & (sq > 1500); w = np.where(L.home, (hit or HOME_HIT) * np.maximum(1, sq / 5000), np.where(pub, 60.0, .4 + 1.5 * sq / 10000)); return w, np.maximum(95 if hit is None else 85, 62 + half), pub
def height(g, step, z0=None, z1=None, grade=.0199):
    """cheapest rail height over evenly spaced spots, never steeper than 2%; work/route-own/align.py, height()"""
    st = .75; J = np.arange(-160, 161) * st; w = int(round(1.6 * 5280 / step)); k = np.hanning(2 * w + 3)[1:-1]; k /= k.sum(); mid = np.convolve(np.pad(g, w, mode="edge"), k, "valid"); n = len(g); q = np.arange(n) * step / 5280 / 1.2
    if z0 is not None: mid = mid + (z0 - mid[0]) * np.exp(-q)
    if z1 is not None: mid = mid + (z1 - mid[-1]) * np.exp(-q[::-1])
    mid = np.round(mid / st) * st; reach = grade * step; L = [earth(mid[i] + J - 2.5 - g[i]) * step / 5280 for i in range(n)]; best = L[0].copy(); come = []
    if z0 is not None: best = np.where(np.abs(mid[0] + J - z0) <= st, best, 1e9)
    for i in range(1, n):
        dz = mid[i] - mid[i - 1]; lo, hi = math.ceil((dz - reach) / st), math.floor((dz + reach) / st); c_, wv = np.full(len(J), 1e12), np.zeros(len(J), int)
        for o in range(lo, hi + 1): p = np.full(len(J), 1e12); s_ = slice(max(0, -o), min(len(J), len(J) - o)); p[s_] = best[max(0, o):len(J) + min(0, o)]; t = p < c_; c_[t] = p[t]; wv[t] = o
        best = c_ + L[i]; come.append(wv)
    if z1 is not None: best = np.where(np.abs(mid[-1] + J - z1) <= st, best, 1e12)
    j = int(best.argmin()); z = [mid[-1] + J[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J[j])
    return np.array(z[::-1]), float(best.min())
class Strip:
    def __init__(self, b, base, wide, join, hw, no_go=(), towns_off=(), half=.7, wedge_free=0.0):
        """base: the rough path as points (u, v); wide: tiles each side; join: flat miles of the join"""
        t0 = time.time(); self.b, self.join = b, np.array(join); L = self.L = Land(b); self.n = int(base[-1, 0] / DU); m = self.n * SUB; self.us = (np.arange(m) + .5) * FD; self.un = np.arange(self.n + 1) * DU; vb = np.interp(self.un, base[:, 0], base[:, 1]); self.off = np.round((vb - half) / DV).astype(int); self.nv = nv = int(round(2 * half / DV)) + 1; self.G = Ground()
        o2 = np.repeat(self.off[:-1], SUB); self.V0 = o2; U = np.repeat(self.us[:, None], nv, 1); V = (o2[:, None] + np.arange(nv)[None, :]) * DV; X, Y = self.join[0] - U, self.join[1] + V; sc = np.abs(np.gradient(np.interp(self.us, base[:, 0], base[:, 1]), self.us)); stretch = np.sqrt(1 + np.minimum(sc, 1.2) ** 2); A, P = np.zeros((m, nv), np.float32), np.zeros((m, nv), np.float32)
        def paint(g, w):
            x0, y0, x1, y1 = g.bounds; r = np.flatnonzero((X[:, 0] >= x0) & (X[:, 0] <= x1) & (Y[:, -1] >= y0) & (Y[:, 0] <= y1))
            if len(r): shapely.prepare(g); a, c = r[0], r[-1] + 1; u = shapely.contains_xy(g, X[a:c], Y[a:c]); A[a:c][u] = np.maximum(A[a:c][u], w)
        AR = unary_union([Polygon(L.F.pts(q)).buffer(.02) for q in json.load(open(D("areas.json"))).values()]).buffer(-.15); shapely.prepare(AR); A[~shapely.contains_xy(AR, X, Y)] = 400          # land nobody has fetched must not look empty and free
        for nm, _, g in L.towns:
            if nm not in towns_off: paint(g, TOWN)
        for _, g in L.urban: paint(g, BUILT)
        for _, ac, g in L.parks: paint(g, PARK_W)
        for _, ac, ft, g in L.lakes: paint(g.buffer(.012), SWAMP if ft == 466 else LAKE_W)
        for _, use, p in L.air: paint(p.buffer(.55 if use == "PUB" else .2), AIR_W)
        for _, g in L.scenic: paint(g.buffer(.02), SCENIC_X / .05)
        for g in no_go: paint(*(g if isinstance(g, tuple) else (g, 300)))          # what must be kept clear, with its own weight a mile
        hu, hv = self.join[0] - L.hx, L.hy - self.join[1]; r = np.floor(hu / FD).astype(int); u = (r >= 0) & (r < m); r, hv, hk = r[u], hv[u], L.home[u]; c = np.round(hv / DV).astype(int) - o2[r]; span = int(500 * 1.6 / 5280 / DV) + 1
        bw, reach, _ = buildings(L); bw, reach = bw[u], reach[u]; long_ = np.clip((reach / 5280 / FD).astype(int), 0, 3)
        for up in range(0, 4):          # a big building fills more than one row of tiles: the rows beside its middle count too, at half its weight each way
            for sg in ((0,) if up == 0 else (-1, 1)):
                k = (long_ >= up) & (~hk | (bw > HOME_HIT * 1.5)) & (reach > 150) if up else np.zeros(len(r), bool)
                if up and k.any():
                    rr = r[k] + sg * up; vv = hv[k]; ok = (rr >= 0) & (rr < m); rr, vv, ww, re_ = rr[ok], vv[ok], bw[k][ok] * .5, np.sqrt(np.maximum(0, reach[k][ok] ** 2 - (up * FD * 5280) ** 2)); cc = np.round(vv / DV).astype(int) - o2[rr]
                    for off in range(-span, span + 1): d = abs(off) * DV * 5280 / stretch[rr]; j = cc + off; g = (j >= 0) & (j < nv) & (d <= re_); np.add.at(P, (rr[g], j[g]), ww[g].astype(np.float32))
        for off in range(-span, span + 1): d = abs(off) * DV * 5280 / stretch[r]; w = np.where(hk, np.where(d <= reach, bw, np.where(d <= 250, HOME_250, np.where(d <= 500, HOME_500, 0))), np.where(d <= reach, bw, 0)); j = c + off; g = (j >= 0) & (j < nv) & (w > 0); np.add.at(P, (r[g], j[g]), w[g].astype(np.float32))
        C = np.zeros((m, nv), np.float32); u = hk & (c >= 0) & (c < nv); np.add.at(C, (r[u], c[u]), 1)
        for ax, w in ((0, 4), (1, 38)): q = np.cumsum(np.pad(C, [(w + 1, w) if k == ax else (0, 0) for k in (0, 1)]), axis=ax); C = q[2 * w + 1:] - q[:-2 * w - 1] if ax == 0 else q[:, 2 * w + 1:] - q[:, :-2 * w - 1]
        A = np.maximum(A, TOWN * np.clip((C - 8) / 8, 0, 1)); T = np.zeros((m, nv), np.float32); Q = []
        def way(p, w):
            p = L.F.pts([q[:2] for q in p]); p = np.column_stack([self.join[0] - p[:, 0], p[:, 1] - self.join[1]])
            if len(p) > 1 and p[:, 0].max() > -.1 and p[:, 0].min() < self.un[-1] + .1: d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1] + .004, .004); Q.append(np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]), np.full(len(t), w)]))
        for x in L.roads:
            if x[6] == "N": continue
            w = FLY if x[1] == "IR" and (x[4] or 0) >= 4 else SMALL if x[1] in ("TR", "CR", "MR") and (x[5] or 0) < 500 else BIG if x[1] == "RA" or (x[4] or 0) >= 4 else ROAD; [way(p, w) for p in x[7]]
        Z = []          # running along a road instead of across it: a town street 120 a mile within 79 ft of its middle (its homes would lose their way out), another road 40, an interstate 300 within 220 ft (its own land). Guess; crossing one adds 1 to 3
        for x in L.roads:
            w, wd = (300.0, 17) if x[1] == "IR" else (0.0, 0) if x[1] in ("RA", "BK") else (120.0, 6) if x[1] == "MR" else (40.0, 6)
            if w: k0 = len(Q); [way(p, w) for p in x[7]]; Z += [np.column_stack([q, np.full(len(q), wd)]) for q in Q[k0:]]; del Q[k0:]
        for x in L.rails:
            if x["PRIMARY_OPERATOR"]: [way(p, RAIL) for p in x["paths"]]
        for _, ps in L.streams: [way(p, STREAM) for p in ps]
        Q = np.vstack(Q); r = np.floor(Q[:, 0] / FD).astype(int); g = (r >= 0) & (r < m); r, Q = r[g], Q[g]; c = np.round(Q[:, 1] / DV).astype(int) - o2[r]
        for off in range(-5, 6): j = c + off; g = (j >= 0) & (j < nv); np.maximum.at(T, (r[g], j[g]), Q[g, 2].astype(np.float32))
        Z = np.vstack(Z); r = np.floor(Z[:, 0] / FD).astype(int); g = (r >= 0) & (r < m); r, Z = r[g], Z[g]; c = np.round(Z[:, 1] / DV).astype(int) - o2[r]
        for off in range(-17, 18): j = c + off; g = (j >= 0) & (j < nv) & (abs(off) <= Z[:, 3]); np.maximum.at(A, (r[g], j[g]), Z[g, 2].astype(np.float32))
        P += T; hl = LineString(hw); shapely.prepare(hl); d = shapely.distance(hl, shapely.points(X[::4, ::20], Y[::4, ::20])); d = np.repeat(np.repeat(d, 4, 0), 20, 1)[:m, :nv]; d = np.pad(d, [(0, m - d.shape[0]), (0, nv - d.shape[1])], mode="edge")
        A += (np.where(U < wedge_free, 0, MILE_OFF * np.maximum(0, d - 1) + TOO_FAR * np.maximum(0, d - 3)) + np.where(d < .31, NEAR_HW, 0)).astype(np.float32); self.A, self.P = A * FD, P
        um = self.un[:-1] + DU / 2; vm = (self.off[:-1][:, None] + np.arange(nv)[None, :]) * DV; lon, lat = L.F.ll(self.join[0] - np.repeat(um[:, None], nv, 1), self.join[1] + vm); self.g = self.G.at(lon, lat); print(f"{b}: strip ready, {m} by {nv}, ground blank {np.isnan(self.g).mean():.1%}, {time.time() - t0:.0f} s", flush=True); self.g = np.where(np.isnan(self.g), np.nanmedian(self.g), self.g)
        w = 32; k = np.hanning(2 * w + 3)[1:-1]; k /= k.sum(); cen = self.g[np.arange(self.n), nv // 2]; sm = np.convolve(np.pad(cen, w, mode="edge"), k, "valid"); self.proxy = earth(sm[:, None] - self.g) * DU
    def path(self, start, end, E):
        """lightest path; start and end: lists of (step, tile counted from v = 0, slope number or None, weight)"""
        nv = self.nv; V = np.full((nv, len(KS)), 1e9, np.float32); idx = np.arange(nv); back = np.zeros((self.n, nv, len(KS)), np.int8); begin, stop = {}, {}
        for i, j, k, w in start: begin.setdefault(i, []).append((j - self.off[i], k, w))
        for i, j, k, w in end: stop.setdefault(i, []).append((j - self.off[i], k, w))
        best = (1e9, None); B = {o: np.array([.02 * abs(o) + (25 * max(0, abs(o) / (1 + (k * .05) ** 2) ** 1.5 - 1) ** 2 * DU) * 2 for k in KS]) for o in range(-OM, OM + 1)}          # o steps of slope in 0.05 mile is a curve of 1/o mile on the flat: free down to a mile, 5 for half a mile of 2,640 ft curve, then dearer
        for i in range(self.n + 1):
            for j, k, w in begin.get(i, []):
                if 0 <= j < nv:
                    for q in (range(len(KS)) if k is None else (k + KM,)):
                        if w < V[j, q]: V[j, q] = w; (i and back[i - 1].__setitem__((j, q), 99))
            for j, k, w in stop.get(i, []):
                if 0 <= j < nv:
                    q = int(V[j].argmin()) if k is None else k + KM; t = V[j, q] + w
                    if t < best[0]: best = (float(t), (i, j, q))
            if i == self.n: break
            new = np.full_like(V, 1e9); a, p, sh = self.A[SUB * i:SUB * i + SUB], self.P[SUB * i:SUB * i + SUB], self.off[i + 1] - self.off[i]
            for q, k in enumerate(KS):
                lo, hi = max(0, q - OM), min(len(KS), q + OM + 1); c = V[:, lo:hi] + np.array([B[int(o)][q] for o in KS[lo:hi] - k], np.float32); w = c.argmin(1); t = c[idx, w] + LONG * DU * SL[q]
                for m_ in range(SUB): j = np.clip(idx + round((m_ + .5) / SUB * k), 0, nv - 1); t = t + a[m_, j] * SL[q] + p[m_, j]
                t = t + E[i][np.clip(idx + round(k / 2), 0, nv - 1)] * SL[q]; s_ = k - sh; a_, b_ = max(0, -s_), min(nv, nv - s_); new[a_ + s_:b_ + s_, q] = t[a_:b_]; back[i, a_ + s_:b_ + s_, q] = (lo + w[a_:b_]) - q
            V = new
        i, j, q = best[1]; out = [(i, j + self.off[i])]
        while i > 0 and back[i - 1, j, q] != 99: pq = q + back[i - 1, j, q]; j = j - KS[q] + (self.off[i] - self.off[i - 1]); i -= 1; q = pq; out.append((i, j + self.off[i]))
        out = np.array(out[::-1]); return best[0], out[:, 0] * DU, out[:, 1] * DV
    def solve(self, start, end, z0=None, z1=None, rounds=5, say=""):
        t0 = time.time(); w, u, v = self.path(start, end, self.proxy); best = None
        for r in range(rounds):
            um = u[:-1] + DU / 2; vm = (v[1:] + v[:-1]) / 2; lon, lat = self.L.F.ll(self.join[0] - um, self.join[1] + vm); step = float(np.hypot(np.diff(u), np.diff(v)).mean()) * 5280; g = self.G.at(lon, lat); g = np.where(np.isnan(g), np.nanmedian(g), g); z, e = height(g, step, z0, z1); i0 = int(round(u[0] / DU)); E = self.proxy.copy(); E[i0:i0 + len(z)] = earth(z[:, None] - 2.5 - self.g[i0:i0 + len(z)]) * DU
            total = self.weigh(u, v) + e
            if best is None or total < best[0] - .05: best = (total, u, v, g, z, e)
            else: break
            w, u, v = self.path(start, end, E)
        print(f"  {say}: weight {best[0]:.0f}, of it earth {best[5]:.0f}; {np.hypot(np.diff(best[1]), np.diff(best[2])).sum():.2f} miles, {r + 1} rounds, {time.time() - t0:.0f} s", flush=True); return best
    def weigh(self, u, v):
        i0 = int(round(u[0] / DU)); j = np.round(v / DV).astype(int); t = 0.0
        for q in range(len(u) - 1):
            i = i0 + q; k = j[q + 1] - j[q]; s = math.sqrt(1 + (k * .05) ** 2); a = j[q] - self.off[i]
            for m_ in range(SUB): c = min(self.nv - 1, max(0, a + round((m_ + .5) / SUB * k))); t += self.A[SUB * i + m_, c] * s + self.P[SUB * i + m_, c]
            t += LONG * DU * s
        return float(t)
