"""Moves the first sketch (one mile east of I-71, straight through whatever is there) off towns, lakes, parks, airfields and houses, and onto kinder ground.

How: the strip from 2.2 miles west to 3 miles east of I-71 is cut into small tiles, 132 ft along and 26 ft across. Each tile gets a weight for what stands on it. The script takes the lightest path from end to end
that never bends tighter than about a mile, then finds the cheapest rail height along it (never steeper than 2%), then lets the path shift sideways against that height, and so on until nothing gets better.
Run: python3 work/route-own/align.py ab     then: python3 work/route-own/align.py c       Needs data/ground.npz, map_base.json, homes.npz, roads.json, streams.json (the two fetch scripts). About two minutes each. Writes data/align.json.
The weights pick the way; they are not the price (price_own.py does that). Good to a few hundred feet on paper. Nobody has walked it."""
import contextlib, io, sys, time
import shapely
from base import *
from hits import TOWNS, URBAN, LAKES, PARKS, AIR, SCENIC, B as hits_B
sys.path.insert(0, LE); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import costs as C, farmland as F
v = C.V[1]; ADD = C.all_in(1, v, False)                                                               # the line engineer's likely prices, and the add-ons on farmland work
N0, DN, NJ, DS, KM = -2.2, .005, 1041, .1, 10; NG = N0 + DN * np.arange(NJ); K = np.arange(-KM, KM + 1)     # sideways tiles; K: slope in steps of 0.05 mile sideways a mile along
# ---- weights, $ million (guesses: they say how far out of its way the line should go)
HOME_HIT, HOME_250, HOME_500, OTHER_HIT = 2.0, .15, .04, .4                                          # a home in the strip; within 250 ft; within 500 ft; a barn or shop in the strip
TOWN, BUILT, LAKE_W, SWAMP, PARK_W, AIR_W, LONG = 30, 4, 150, 116, 40, 25, 9.0                          # a mile inside each (a mile of bridge over a marsh costs about 116); LONG: a plain mile of line before earth and crossings
ROAD, SMALL, BIG, RAIL, STREAM, SCENIC_X, NEAR71, MILE_OFF, TOO_FAR, WRONG_SIDE = 4.0, 2.0, 6.0, 5.0, 2.5, 25, 1.0, .3, 3.0, 8.0                                       # a road, a road under 500 vehicles a day, a ramp or a four-lane road, a working railroad, a stream with a name (and a little for each tenth of a mile beside one), a scenic river; a mile inside I-71's fire zone; each mile away from "a mile east", each mile past a mile and a half, a mile on the west side after the gorge
FLY = C.all_in(C.flyover(v), v) / 1e6; CROSS71 = FLY / (.08 / (.5 * .025))                            # over I-71: spread over the tiles it takes at the steepest slant
gz = np.load(D("ground.npz")); GS, GN, GG = gz["s"], gz["n"], gz["ground_ft"]
def ground_at(s, n):
    i = np.clip((np.asarray(s) / .1), 0, len(GS) - 1.001); j = np.clip((np.asarray(n) - GN[0]) / (GN[1] - GN[0]), 0, len(GN) - 1.001); a, b = i.astype(int), j.astype(int); u, w = i - a, j - b
    return GG[a, b] * (1 - u) * (1 - w) + GG[a + 1, b] * u * (1 - w) + GG[a, b + 1] * (1 - u) * w + GG[a + 1, b + 1] * u * w
S71, N71 = sn(LON, LA); n71 = lambda s: np.interp(s, S71[np.argsort(S71)], N71[np.argsort(S71)])         # where the old route lies: I-71 itself outside the farmland
FM = np.array(json.load(open(os.path.join(LE, "data", "bypass_line.json")))["points"]); FS, FN = sn(FM[:, 1], FM[:, 2], 60, 143); o_ = np.argsort(FS); FS, FN = FS[o_], FN[o_]; nfarm = lambda s: np.interp(s, FS, FN)
_a = np.unwrap(np.arctan2(TY, TX)); _L = np.hypot(np.gradient(SX), np.gradient(SY)); KAPPA = np.convolve(np.pad(-np.gradient(_a) / _L, 5, mode='edge'), np.ones(11) / 11, 'valid')            # how hard the old route turns east: 1 over the radius in miles
def earth(h):
    """$ million for a tenth of a mile with the rail h ft above the ground: dig, fill, or a bridge on legs over 50 ft of bank"""
    d = np.abs(h); cy = (F.BED_FT * d + F.SLOPE * d * d) * 528 / 27; return np.minimum(np.where(h > 50, 528 * 40 * v["bridge"], cy * v["move_earth"]), np.where(h > 0, 528 * 40 * v["bridge"], 1e12)) * ADD / 1e6
class Piece:
    def __init__(self, a, b):
        self.a, self.b = a, b; self.S = np.round(np.arange(a, b + 1e-6, DS), 1); self.n = len(self.S) - 1; m = 4 * self.n; self.sf = a + (np.arange(m) + .5) * .025; A = np.zeros((m, NJ), np.float32); t0 = time.time()
        lon, lat = ll(self.sf[:, None], NG[None, :]); X, Y = (lon * KX).astype(np.float32), (lat * KY).astype(np.float32)
        def paint(g, w):
            x0, y0, x1, y1 = g.bounds; i, j = np.nonzero((X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1))
            if len(i): shapely.prepare(g); ok = shapely.contains_xy(g, X[i, j], Y[i, j]); A[i[ok], j[ok]] = np.maximum(A[i[ok], j[ok]], w * .025)
        for _, _, g in TOWNS: paint(g, TOWN)
        for _, g in URBAN: paint(g, BUILT)
        for _, ac, g in PARKS: paint(g, PARK_W)
        for _, ac, ft, g in LAKES: paint(g.buffer(.012), SWAMP if ft == 466 else LAKE_W)
        for _, use, p in AIR: paint(p.buffer(.55 if use == "PUB" else .2), AIR_W)
        for _, g in SCENIC: paint(g.buffer(.02), SCENIC_X / .05)
        z = np.load(D("homes.npz")); sb, nb = sn(z["lon"], z["lat"], max(0, a - .5), min(END, b + .5)); ok = (sb >= a) & (sb < b) & (abs(nb) < 3.2); self.hs, self.hn, self.hk = sb[ok], nb[ok], z["home"][ok]
        r = np.clip(((self.hs - a) / .025).astype(int), 0, m - 1); c = np.round((self.hn - N0) / DN).astype(int)
        for off in range(-19, 20):
            q = abs(off); w = np.where(self.hk, HOME_HIT if q <= 3 else HOME_250 if q <= 9 else HOME_500, OTHER_HIT if q <= 3 else 0); j = c + off; g = (j >= 0) & (j < NJ); np.add.at(A, (r[g], j[g]), w[g])
        RD = json.load(open(D("roads.json"))); Q, wts = [], []; self.roads = []
        lo0, la0 = ll(np.array([a - .3, b + .3]).clip(0, END), 0.0)
        for x in RD:
            if "IR00071" in (x[0] or "") or x[6] == "N": continue
            w = SMALL if x[1] in ("TR", "CR", "MR") and (x[5] or 0) < 500 else BIG if x[1] == "RA" or (x[4] or 0) >= 4 else ROAD
            for p in x[7]:
                p = np.array(p)
                if len(p) < 2: continue
                d = np.r_[0, np.cumsum(true_miles(p[:, 0], p[:, 1]))]; t = np.arange(0, d[-1], .0025); Q.append(np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])])); wts.append(np.full(len(t), w))
        for x in hits_B["rails"]:
            if not x["PRIMARY_OPERATOR"]: continue                                                      # an old bed with no trains is no reason to go round
            for p in x["paths"]:
                p = np.array(p)[:, :2]
                if len(p) > 1: d = np.r_[0, np.cumsum(true_miles(p[:, 0], p[:, 1]))]; t = np.arange(0, d[-1], .0025); Q.append(np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])])); wts.append(np.full(len(t), RAIL))
        for _, paths in json.load(open(D("streams.json"))):
            for p in paths:
                p = np.array(p)
                if len(p) > 1: d = np.r_[0, np.cumsum(true_miles(p[:, 0], p[:, 1]))]; t = np.arange(0, d[-1], .0025); Q.append(np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])])); wts.append(np.full(len(t), STREAM))
        Q, wts = np.vstack(Q), np.concatenate(wts); x_, y_ = Q[:, 0] * kx, Q[:, 1] * 69; near = np.zeros(len(Q), bool); I = np.flatnonzero((S >= a - .2) & (S <= b + .2))[::10]
        for k in range(0, len(Q), 40000): near[k:k + 40000] = np.hypot(x_[k:k + 40000, None] - SX[I], y_[k:k + 40000, None] - SY[I]).min(1) < 3.6
        rs, rn = sn(Q[near, 0], Q[near, 1], max(0, a - .3), min(END, b + .3)); ww = wts[near]; r = np.floor((rs - a) / .025).astype(int); c = np.round((rn - N0) / DN).astype(int); T = np.zeros_like(A)
        for off in (-1, 0, 1): j = c + off; g = (r >= 0) & (r < m) & (j >= 0) & (j < NJ); np.maximum.at(T, (r[g], j[g]), ww[g].astype(np.float32))
        U = np.zeros_like(A); wet = ww == STREAM
        for off in range(-4, 5): j = c + off; g = wet & (r >= 0) & (r < m) & (j >= 0) & (j < NJ); U[r[g], j[g]] = .1
        A += U
        A += T; off71 = np.abs(NG[None, :] - n71(self.sf)[:, None]); on_farm = ((self.sf > 68.6) & (self.sf < 134.3))[:, None]                     # the old route is farmland there, not I-71
        A += np.where((off71 <= .04) & ~on_farm, CROSS71, np.where((off71 <= .31) & ~on_farm, NEAR71 * .025, 0)).astype(np.float32); A += (.025 * (MILE_OFF * np.abs(NG - 1) + TOO_FAR * np.maximum(0, NG - 1.5))).astype(np.float32)[None, :]; A[np.interp(self.sf, S, KAPPA)[:, None] * np.maximum(NG, 0)[None, :] > .55] += 50      # where the old route turns east, a line far to the inside would turn too sharply
        A += np.where((NG[None, :] < n71(self.sf)[:, None]) & ~on_farm & (self.sf > 16)[:, None], WRONG_SIDE * .025, 0).astype(np.float32)                    # the first sketch runs east of I-71, so past the gorge we go back to that side soon
        self.A = A; lo, la = ll(self.S[:, None], NG[None, ::20]); k_ = 69.172 * np.cos(np.radians(la)); self.L = np.array([np.interp(NG, NG[::20], q) for q in np.hypot(np.diff(lo, axis=0) * k_[1:], np.diff(la, axis=0) * 69.03)])
        self.g = ground_at((self.S[:-1] + .05)[:, None], NG[None, :]); k = np.hanning(33); k /= k.sum(); gg = ground_at(np.clip(np.r_[self.S[0] - 1.6 + .1 * np.arange(16), self.S[:-1] + .05, self.S[-1] + .05 + .1 * np.arange(16)], 0, 227)[:, None], NG[None, :]); gg = np.where(np.isfinite(gg), gg, np.nan)
        for j in range(NJ):
            q = gg[:, j]; bad = np.isnan(q)
            if bad.any(): q[bad] = np.interp(np.flatnonzero(bad), np.flatnonzero(~bad), q[~bad])
        self.smooth = np.apply_along_axis(lambda q: np.convolve(q, k, "valid"), 0, gg)[: self.n]; self.proxy = earth(self.smooth - self.g); print(f"piece {a} to {b}: tiles ready in {time.time() - t0:.0f} s, {len(self.hs):,} buildings", flush=True)
    def path(self, start, end, E):
        """lightest path. start and end: lists of (step, tile, slope number or None for any, weight so far)"""
        INF = 1e9; V = np.full((NJ, len(K)), INF); back = np.zeros((self.n, NJ, len(K)), np.int8); begin = {}
        for i, j, k, w in start: begin.setdefault(i, []).append((j, k, w))
        stop = {}
        for i, j, k, w in end: stop.setdefault(i, []).append((j, k, w))
        best = (INF, None); idx = np.arange(NJ); kap = np.interp(self.S, S, KAPPA)
        for i in range(self.n + 1):
            for j, k, w in begin.get(i, []):
                for q in (range(len(K)) if k is None else (k + KM,)):
                    if w < V[j, q]:
                        V[j, q] = w
                        if i: back[i - 1, j, q] = 99
            for j, k, w in stop.get(i, []):
                q = int(V[j].argmin()) if k is None else max(0, k + KM - 1) + int(V[j, max(0, k + KM - 1):k + KM + 2].argmin()); t = V[j, q] + w
                if t < best[0]: best = (t, (i, j, q))
            if i == self.n: break
            new = np.full_like(V, INF); a4 = self.A[4 * i:4 * i + 4]; ke = kap[i] / np.maximum(.25, 1 - kap[i] * NG); BEND = {o: .04 * abs(o) + 40 * np.maximum(0, np.abs(ke - .5 * o) - .65) ** 2 for o in range(-2, 3)}      # total turn, old route's and ours, 1 / miles: free down to a radius of a mile and a half, then dearer and dearer
            for q, k in enumerate(K):
                lo, hi = max(0, q - 2), min(len(K), q + 3); cand = V[:, lo:hi] + np.column_stack([BEND[int(o)] for o in K[lo:hi] - k]); p = cand.argmin(1); w = cand[idx, p]
                c = sum(a4[m_][np.clip(idx + round((m_ + .5) / 4 * k), 0, NJ - 1)] for m_ in range(4)); mid = np.clip(idx + round(k / 2), 0, NJ - 1); t = w + c + E[i][mid] * self.L[i][mid] / .1 + LONG * self.L[i][mid] * math.sqrt(1 + (.05 * k * .1 / .1) ** 2)
                a_, b_ = (0, NJ - k) if k >= 0 else (-k, NJ); new[a_ + k:b_ + k, q] = t[a_:b_]; back[i, a_ + k:b_ + k, q] = (lo + p[a_:b_]) - q
            V = new
        i, j, q = best[1]; out = [(i, j)]
        while i > 0 and back[i - 1, j, q] != 99:
            pq = q + back[i - 1, j, q]; j -= K[q]; i -= 1; q = pq; out.append((i, j))
        out = out[::-1]; return best[0], np.array([self.S[i] for i, _ in out]), np.array([NG[j] for _, j in out])
    def rail(self, s, n, z0=None, z1=None):
        """the cheapest rail height along a path, every true tenth of a mile, never steeper than 2%: the sum in own_land.py, with set heights at the ends if given"""
        fs = np.arange(s[0], s[-1] + 1e-9, .02); fn = np.interp(fs, s, n); lo, la = ll(fs, fn); d = np.r_[0, np.cumsum(true_miles(lo, la))]; m = max(2, int(round(d[-1] / .1))); at = np.interp(np.linspace(0, d[-1], m + 1), d, fs); g = ground_at(at, np.interp(at, fs, fn)); z = height(g, z0, z1, d[-1] / m * 5280); return at, g, z, d[-1]
def height(g, z0=None, z1=None, step=528., grade=.0199):
    st = 1.5; J = np.arange(-100, 101) * st; k = np.hanning(33); k /= k.sum(); mid = np.round(np.convolve(np.pad(g, 16, mode="edge"), k, "valid") / st) * st; reach = grade * step; n = len(g)
    if z0 is not None: ramp = np.exp(-np.arange(n) / 12); mid = np.round((mid + (z0 - mid[0]) * ramp) / st) * st
    if z1 is not None: ramp = np.exp(-np.arange(n)[::-1] / 12); mid = np.round((mid + (z1 - mid[-1]) * ramp) / st) * st
    L = [earth(mid[i] + J - 2.5 - g[i]) for i in range(n)]; best = L[0].copy()
    if z0 is not None: best = np.where(np.abs(mid[0] + J - z0) <= 1.5, best, 1e9)
    come = []
    for i in range(1, n):
        dz = mid[i] - mid[i - 1]; lo, hi = math.ceil((dz - reach) / st), math.floor((dz + reach) / st); c_, w = np.full(len(J), 1e12), np.zeros(len(J), int)
        for o in range(lo, hi + 1):
            q = np.full(len(J), 1e12); s_ = slice(max(0, -o), min(len(J), len(J) - o)); q[s_] = best[max(0, o):len(J) + min(0, o)]; t = q < c_; c_[t] = q[t]; w[t] = o
        best = c_ + L[i]; come.append(w)
    if z1 is not None: best = np.where(np.abs(mid[-1] + J - z1) <= 1.5, best, 1e12)
    j = int(best.argmin()); z = [mid[-1] + J[j]]
    for i in range(n - 1, 0, -1): j += come[i - 1][j]; z.append(mid[i - 1] + J[j])
    return np.array(z[::-1])
tile = lambda n: int(round((n - N0) / DN))
def solve(P, start, end, z0=None, z1=None, rounds=6, say=""):
    """path, then height, then path again against that height, until it stops getting lighter"""
    t, s, n = P.path(start, end, P.proxy); best = None
    for r in range(rounds):
        at, g, z, miles = P.rail(s, n, z0, z1); e = float(earth(z - 2.5 - g)[1:].sum()); mids = P.S[:-1] + .05; zz = np.interp(mids, at, z); ok = (mids >= at[0]) & (mids <= at[-1]); far = np.abs(NG[None, :] - np.interp(mids, s, n)[:, None]) > .45
        E = np.where(ok[:, None], np.where(far, 1e6, earth(zz[:, None] - 2.5 - P.g)), P.proxy); total = P.weigh(s, n) + e
        if best is None or total < best[0] - .05: best = (total, s, n, at, g, z, miles, e)
        else: break
        t, s, n = P.path(start, end, E)
    print(f"  {say}: weight {best[0]:.0f}, {best[6]:.1f} miles, earth {best[7]:.0f}, rounds {r + 1}", flush=True); return best
def weigh(self, s, n):
    """the weight of a path without its earth"""
    i0 = int(round((s[0] - self.a) / DS)); t = 0
    for q in range(len(s) - 1):
        i = i0 + q; a, b = tile(n[q]), tile(n[q + 1]); k = b - a; mid = min(NJ - 1, a + round(k / 2)); t += sum(self.A[4 * i + m_, min(NJ - 1, max(0, a + round((m_ + .5) / 4 * k)))] for m_ in range(4)) + LONG * self.L[i][mid] * math.sqrt(1 + (.05 * k) ** 2)
    return float(t)
Piece.weigh = weigh
HI = np.array([float(r["height_m"]) / .3048 for r in R]); high71 = lambda s: float(np.interp(s, S, HI))   # height of I-71 (and of the farmland track) along the old route
FP = np.array([[float(r["route_mile"]), float(r["rail_ft"])] for r in csv.DictReader(open(os.path.join(LE, "data", "farmland_profile.csv")))]); farm_rail = lambda s: float(np.interp(s - 68.3, FP[:, 0], FP[:, 1]))
slope = lambda f, s, d=.2: int(np.clip(round((float(f(s + d)) - float(f(s - d))) / (2 * d) / .05), -KM, KM))
SIDE = .057                                                                                           # 300 ft from the middle of I-71 to the middle of our own river bridge, as the old plan drew it
def bridge(side): return lambda s: n71(s) + side * SIDE                                                # side -1: the north-west side, where the old plan has it; +1: the south-east side
def piece_a(P, side): f = bridge(side); q = np.arange(-.4, -.06, DN) if side < 0 else np.arange(.06, .4, DN); return solve(P, [(0, tile(x), None, 0) for x in q], [(P.n, tile(f(7.7)), slope(f, 7.7), 0)], None, high71(7.7), say=f"south end to the river bridge, all on the {'north-west' if side < 0 else 'south-east'} side")
def piece_b(P, side): f = bridge(side); return solve(P, [(0, tile(f(9.6)), slope(f, 9.6), 0)], [(i, tile(nfarm(s)), slope(nfarm, s), (74 - s) * 17.8) for i, s in enumerate(P.S) if s >= 68], high71(9.6), None, say=f"river bridge ({'north-west' if side < 0 else 'south-east'} side) to the farmland route")
def piece_c(P): return solve(P, [(i, tile(nfarm(s)), slope(nfarm, s), (s - 126) * 17.8) for i, s in enumerate(P.S) if s <= 134], [(P.n, tile(n71(213.4) + .045), k, 0) for k in (-1, 0)], None, None, say="farmland route to the middle of I-71")
pack = lambda t: dict(weight=round(t[0], 1), s=[round(float(x), 2) for x in t[1]], n=[round(float(x), 4) for x in t[2]], miles=round(t[6], 2), rail=[[round(float(a), 3), round(float(b), 1), round(float(c), 1)] for a, b, c in zip(t[3], t[4], t[5])])
if __name__ == "__main__":
    # the river bridge stays where the old plan drew it, on the north-west side, so the south end runs on that side too. "both" also tries the other side of I-71, to compare
    t0 = time.time(); part = sys.argv[1] if len(sys.argv) > 1 else "ab"; f = D("align.json"); out = json.load(open(f)) if os.path.exists(f) else {}; sides = (-1, 1) if part == "both" else (-1,)
    if part in ("ab", "both"):
        P = Piece(0.0, 7.7); out.setdefault("a", {}).update({str(q): pack(piece_a(P, q)) for q in sides}); P = Piece(9.6, 74.0); out.setdefault("b", {}).update({str(q): pack(piece_b(P, q)) for q in sides})
        for q in sides: print(f"  {'north-west' if q < 0 else 'south-east'} side: weights {out['a'][str(q)]['weight']} + {out['b'][str(q)]['weight']}")
    if part == "c": out["c"] = pack(piece_c(Piece(126.0, 213.4)))
    json.dump(out, open(f, "w"), separators=(",", ":")); print(f"{time.time() - t0:.0f} s")
