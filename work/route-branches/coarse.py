"""The first search: the lightest way for a branch over all the land between the first line and its far end, and what it would weigh to leave the first line at each other place.
How: the land is cut into tiles 132 ft long (east-west) and 53 ft wide (north-south). Each gets the first line's own weights (work/route-own/align.py: a home in the strip 2.0, a mile inside a town 30, a park 40, a road 4 and so on, in $ million, guesses that say how far to go out of the way).
The script starts at the far end and works east; a path may turn no tighter than about half a mile and pays for anything under a mile and a half. Run: python3 work/route-branches/coarse.py toledo | dayton      Writes data/coarse_path_<branch>.json and look/coarse_<branch>.png"""
import sys, time
from geo import *
HOME_HIT, HOME_250, HOME_500, OTHER_HIT = 2.0, .15, .04, .4; TOWN, BUILT, LAKE_W, SWAMP, PARK_W, AIR_W, LONG = 30, 4, 150, 116, 40, 25, 9.0; ROAD, SMALL, BIG, RAIL, STREAM, SCENIC_X, NEAR_HW, MILE_OFF, TOO_FAR, FLY = 4.0, 2.0, 6.0, 5.0, 2.5, 25, 1.0, .3, 1.0, 26.4
DX, SUB, DY, KM = .1, 4, .01, 16; KS = np.arange(-KM, KM + 1); SL = np.sqrt(1 + (KS * .1) ** 2)          # slope: tenths of a mile north for each mile east
def earth(h):
    """$ million a mile, all in, with the rail h ft above the ground: the sum in align.py, bank or cut 44 ft wide with 2-to-1 sides, or a bridge on legs"""
    d = np.abs(h); cy = (44 * d + 2 * d * d) * 5280 / 27; return np.where(h > 0, np.minimum(cy * 12.5, 5280 * 40 * 340), np.minimum(cy * 12.5, 4e8)) * 1.05 * 1.54 / 1e6
class Tiles:
    def __init__(self, b, x0, x1, y0, y1, hw, skip_town=(), extra=None):
        t0 = time.time(); L = self.L = Land(b); self.x0, self.y0 = x0, y0; self.n = int(round((x1 - x0) / DX)); m = self.n * SUB; self.xs = x0 + (np.arange(m) + .5) * DX / SUB; self.ys = np.arange(y0, y1 + 1e-9, DY); nj = len(self.ys); A = np.zeros((m, nj), np.float32); P = np.zeros((m, nj), np.float32)          # A: per mile of track; P: once for each
        I = lambda x: np.floor((x - x0) / (DX / SUB)).astype(int); Jy = lambda y: np.round((y - y0) / DY).astype(int)
        def paint(g, w):
            gx0, gy0, gx1, gy1 = g.bounds; i0, i1, j0, j1 = max(0, I(gx0)), min(m, I(gx1) + 1), max(0, Jy(gy0)), min(nj, Jy(gy1) + 1)
            if i1 <= i0 or j1 <= j0: return
            shapely.prepare(g); X, Y = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1], indexing="ij"); u = shapely.contains_xy(g, X, Y); A[i0:i1, j0:j1] = np.where(u, np.maximum(A[i0:i1, j0:j1], w), A[i0:i1, j0:j1])
        for nm, _, g in L.towns:
            if nm not in skip_town: paint(g, TOWN)
        for _, g in L.urban: paint(g, BUILT)
        for _, ac, g in L.parks: paint(g, PARK_W)
        for _, ac, ft, g in L.lakes: paint(g.buffer(.012), SWAMP if ft == 466 else LAKE_W)
        for _, use, p in L.air: paint(p.buffer(.55 if use == "PUB" else .2), AIR_W)
        for _, g in L.scenic: paint(g.buffer(.02), SCENIC_X / .05)
        i, j = I(L.hx), Jy(L.hy); inn = (i >= 0) & (i < m); i, j, hk = i[inn], j[inn], L.home[inn]
        for off in range(-9, 10): ft = abs(off) * DY * 5280; w = np.where(hk, HOME_HIT if ft <= 90 else HOME_250 if ft <= 250 else HOME_500, OTHER_HIT if ft <= 90 else 0); q = j + off; g = (q >= 0) & (q < nj); np.add.at(P, (i[g], q[g]), w[g].astype(np.float32))
        C = np.zeros((m, nj), np.float32); u = hk & (j >= 0) & (j < nj); np.add.at(C, (i[u], j[u]), 1)                                              # a housing estate counts as a town: 8 homes and more within about 500 ft
        for ax, w in ((0, 4), (1, 9)): c = np.cumsum(np.pad(C, [(w + 1, w) if k == ax else (0, 0) for k in (0, 1)]), axis=ax); C = c[2 * w + 1:] - c[:-2 * w - 1] if ax == 0 else c[:, 2 * w + 1:] - c[:, :-2 * w - 1]
        self.crowd = C; A = np.maximum(A, TOWN * np.clip((C - 8) / 8, 0, 1)); T = np.zeros((m, nj), np.float32)
        def band(p, w):
            p = L.F.pts(p)
            if len(p) < 2: return None
            d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1] + .008, .008); return np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]), np.full(len(t), w, np.float32)
        Q = []
        for x in L.roads:
            if x[6] == "N": continue
            big = x[1] == "IR"; w = FLY if big and (x[4] or 0) >= 4 else SMALL if x[1] in ("TR", "CR", "MR") and (x[5] or 0) < 500 else BIG if x[1] == "RA" or (x[4] or 0) >= 4 else ROAD; Q += [band(p, w) for p in x[7]]
        for x in L.rails:
            if x["PRIMARY_OPERATOR"]: Q += [band([c[:2] for c in p], RAIL) for p in x["paths"]]
        for _, ps in L.streams: Q += [band(p, STREAM) for p in ps]
        Q = [q for q in Q if q is not None]; qx, qy, qw = (np.concatenate([q[k] for q in Q]) for k in (0, 1, 2)); i, j = I(qx), Jy(qy)
        for di in (-1, 0, 1):
            for dj in range(-2, 3): u, v = i + di, j + dj; g = (u >= 0) & (u < m) & (v >= 0) & (v < nj); np.maximum.at(T, (u[g], v[g]), qw[g] / .065)
        A += T; hl = LineString(hw); shapely.prepare(hl); gx, gy = np.meshgrid(self.xs[::4], self.ys[::10], indexing="ij"); d = shapely.distance(hl, shapely.points(gx, gy)); d = np.repeat(np.repeat(d, 4, 0), 10, 1)[:m, :nj]; d = np.pad(d, [(0, m - d.shape[0]), (0, nj - d.shape[1])], mode="edge"); self.dhw = d
        A += (MILE_OFF * np.maximum(0, d - 1) + TOO_FAR * np.maximum(0, d - 3) + np.where(d < .31, NEAR_HW, 0)).astype(np.float32)
        AR = unary_union([Polygon(L.F.pts(q)).buffer(.02) for q in json.load(open(D("areas.json"))).values()]).buffer(-.12); known = np.zeros((m, nj), bool); shapely.prepare(AR); known = shapely.contains_xy(AR, *np.meshgrid(self.xs, self.ys, indexing="ij")); A[~known] = 400          # no map was fetched there, so no path may go there
        z = np.load(D(f"coarse_{b}.npz")); zx, zy = z["lon"] * L.F.kx, z["lat"] * KY; G = z["ground_ft"]; ii, jj = np.clip(np.searchsorted(zx, self.xs), 0, len(zx) - 1), np.clip(len(zy) - 1 - np.searchsorted(zy[::-1], self.ys), 0, len(zy) - 1); g = G[jj][:, ii].T.astype(np.float32); w = 60; k = np.hanning(2 * w + 3)[1:-1]; k /= k.sum(); gg = np.pad(g, ((w, w), (0, 0)), mode="edge"); sm = np.zeros_like(g)
        for q in range(len(k)): sm += k[q] * gg[q:q + m]
        self.g = g; A += earth(sm - g).astype(np.float32); self.A, self.P = A * (DX / SUB), P; self.t = time.time() - t0
        if extra: extra(self)
        print(f"{b}: tiles ready in {time.time() - t0:.0f} s, {m} by {nj}", flush=True)
    def march(self, start):
        """from the west end eastward; start: (rows of tiles y, weight). Keeps the whole table of ways back"""
        nj = len(self.ys); V = np.full((nj, len(KS)), 1e9, np.float32); V[start[0], KM - 6:KM + 7] = 0; idx = np.arange(nj); self.back = np.zeros((self.n, nj, len(KS)), np.int8); self.V = np.zeros((self.n + 1, nj), np.float32); self.K = np.zeros((self.n + 1, nj), np.int8); self.V[0] = V.min(1); self.K[0] = V.argmin(1); self.full = {}
        bend = lambda o, s: .04 * abs(o) + 40 * max(0, abs(o) * 1.0 / (1 + s * s) ** 1.5 - .65) ** 2 * .7
        for i in range(self.n):
            new = np.full_like(V, 1e9); a, p = self.A[SUB * i:SUB * i + SUB], self.P[SUB * i:SUB * i + SUB]
            for q, k in enumerate(KS):
                lo, hi = max(0, q - 2), min(len(KS), q + 3); c = V[:, lo:hi] + np.array([bend(int(o), k * .1) for o in KS[lo:hi] - k], np.float32); w = c.argmin(1); c = c[idx, w]; t = np.zeros(nj, np.float32)
                for m_ in range(SUB): j = np.clip(idx + round((m_ + .5) / SUB * k), 0, nj - 1); t += a[m_, j] * SL[q] + p[m_, j]
                t += c + LONG * DX * SL[q]; a_, b_ = (0, nj - k) if k >= 0 else (-k, nj); new[a_ + k:b_ + k, q] = t[a_:b_]; self.back[i, a_ + k:b_ + k, q] = (lo + w[a_:b_]) - q
            V = new; self.V[i + 1] = V.min(1); self.K[i + 1] = V.argmin(1); self.full[i + 1] = V
        return self
    def way(self, i, j, q):
        out = [(self.x0 + i * DX, self.ys[j])]
        while i > 0: o = self.back[i - 1, j, q]; j -= KS[q]; i -= 1; q += o; out.append((self.x0 + i * DX, self.ys[j]))
        return np.array(out)
def smooth_line(p, wide=.5, step=.02):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, d[-1], int(d[-1] / step) + 1); q = np.column_stack([np.interp(t, d, p[:, i]) for i in (0, 1)]); r = int(wide / step); k = np.hanning(2 * r + 3)[1:-1]; k /= k.sum(); return np.column_stack([np.convolve(np.pad(q[:, i], r, mode="reflect", reflect_type="odd"), k, "valid") for i in (0, 1)])
def tell(T, p, say):
    """counts for a path: miles, homes within 85, 250 and 500 ft, other buildings, miles in towns and parks"""
    L = T.L; ln = LineString(p); shapely.prepare(ln); u = (np.abs(L.hx - (p[:, 0].min() + p[:, 0].max()) / 2) < np.ptp(p[:, 0]) / 2 + .2); d = shapely.distance(ln, shapely.points(L.hx[u], L.hy[u])) * 5280; h = L.home[u]; c = lambda k, ft: int((d[k] <= ft).sum()); town = [(n, round(g.intersection(ln).length, 1)) for n, _, g in L.towns if g.intersects(ln)]; park = [(n[:40], round(g.intersection(ln).length, 2)) for n, _, g in L.parks if g.intersects(ln)]
    r = dict(miles=round(ln.length, 1), homes_85=c(h, 85), homes_250=c(h, 250), homes_500=c(h, 500), others_85=c(~h, 85), towns=town, parks=park); print(" ", say, r, flush=True); return r
