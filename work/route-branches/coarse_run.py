"""Runs coarse.py's search and tells what each choice would weigh. Run: python3 work/route-branches/coarse_run.py toledo     (every place to leave the first line)
or: python3 work/route-branches/coarse_run.py dayton     (every place to stop on the way into Dayton)      Writes data/coarse_path_<branch>.json and look/coarse_<branch>.png"""
from coarse import *
which = sys.argv[1]; FL, FM = first_line(); F = Flat(which); P1 = F.pts(FL); os.makedirs(os.path.join(H, "look"), exist_ok=True); t0 = time.time(); ps, out = [], []
if which == "toledo":
    xE = float(F.xy(-83.535, 0)[0]); xN, yN = F.xy(-81.81165, 41.3146); x0, x1 = xE, float(F.xy(-81.775, 0)[0]); y0, y1 = 40.93 * KY, 41.62 * KY; hw = F.pts(HWY["Turnpike"])
    T = Tiles(which, x0, x1, y0, y1, hw); js = np.flatnonzero(np.abs(T.ys - np.interp(x0, hw[::-1, 0], hw[::-1, 1])) < 2.0); T.march((js, 0)); R = []; print(f"march done {time.time() - t0:.0f} s", flush=True)
    for m in np.arange(196, 214.01, .5):                                                                  # every half mile of the first line's own land south of the middle of I-71
        x, y = (np.interp(m, FM, P1[:, k]) for k in (0, 1)); i = int(round((x - x0) / DX)); j = int(round((y - y0) / DY))
        if 0 < i <= T.n: v = T.full[i][j, :KM + 3]; q = int(v.argmin()); R.append((float(m), i, j, q, float(v[q])))
    i = int(round((float(xN) - .5 - x0) / DX)); jn = np.flatnonzero((T.ys > yN + .05) & (T.ys < yN + 1.6)); j = int(jn[T.V[i][jn].argmin()]); R.append((227.3, i, j, int(T.K[i][j]), float(T.V[i][j])))
    print("mile of the first line where it leaves, weight ($ million, a guess that steers, not the price):"); print("  " + "; ".join(f"{r[0]:.1f}: {r[4]:.0f}" for r in R)); best = sorted(R[:-1], key=lambda r: r[4])[0]
    for r in [R[-1], best] + [r for r in R if r[0] in (213.5, 210.0, 205.0, 200.0) and r is not best]: p = smooth_line(T.way(*r[1:4])); ps.append(p); out.append(dict(leaves_at_mile=r[0], weight=round(r[4]), **tell(T, p, f"leaving at mile {r[0]}, weight {r[4]:.0f}:"), line=[[round(float(a), 5), round(float(b), 5)] for a, b in zip(*F.ll(p[::5, 0], p[::5, 1]))]))
    S_ = 14
else:
    x1 = float(F.xy(-83.55, 0)[0]); y0, y1 = 39.55 * KY, 39.80 * KY; hw = F.pts(HWY["US-35"]); full = Tiles(which, float(F.xy(-84.205, 0)[0]), x1, y0, y1, hw); S_ = 32; x0 = full.x0
    for lon in (-83.90, -83.955, -83.985, -84.01, -84.035, -84.06, -84.09, -84.12, -84.155, -84.19):
        T = full; k = int(round((float(F.xy(lon, 0)[0]) - full.x0) / DX)); keep = (full.A, full.P, full.n, full.x0); T.A, T.P, T.n, T.x0 = full.A[k * SUB:], full.P[k * SUB:], full.n - k, full.x0 + k * DX; js = np.flatnonzero(np.abs(T.ys - np.interp(T.x0, hw[::-1, 0], hw[::-1, 1])) < 2.2); T.march((js, 0)); x, y = (np.interp(41.6, FM, P1[:, q]) for q in (0, 1)); i = int(round((x - T.x0) / DX)); j = int(round((y - y0) / DY)); v = T.full[i][j]; q = int(v.argmin()); p = smooth_line(T.way(i, j, q)); ps.append(p)
        out.append(dict(stops_at_lon=lon, weight=round(float(v[q])), **tell(T, p, f"stopping at {lon}, weight {v[q]:.0f}:"), line=[[round(float(a), 5), round(float(b), 5)] for a, b in zip(*F.ll(p[::5, 0], p[::5, 1]))])); T.A, T.P, T.n, T.x0 = keep
json.dump(out, open(D(f"coarse_path_{which}.json"), "w"), separators=(",", ":")); L = full.L if which == "dayton" else T.L
def draw(name, X0, X1, Y0, Y1, s_, dot=0):
    Q = Picture(X0, X1, Y0, Y1, s_); [Q.area(g, (246, 232, 210)) for _, g in L.urban]; [Q.area(g, (238, 205, 185)) for _, _, g in L.towns]; [Q.area(g, (175, 220, 170)) for _, _, g in L.parks]; [Q.area(g, (120, 170, 225)) for _, _, _, g in L.lakes]
    for x in L.roads: c = {"IR": (40, 40, 40), "US": (130, 130, 130), "SR": (150, 150, 150)}.get(x[1], (214, 214, 214)); [Q.line(F.pts(p), c, 1 if x[1] == "IR" and s_ > 30 else 0) for p in x[7] if len(p) > 1 and (x[1] in ("IR", "US", "SR") or s_ > 30)]
    Q.dots(L.hx[L.home], L.hy[L.home], (225, 100, 90), dot); u = ~L.home & (L.sq > 60000); Q.dots(L.hx[u], L.hy[u], (90, 60, 140), 1); Q.line(P1, (0, 0, 0), 1); [Q.line(p, c, 1) for p, c in zip(ps, ((230, 0, 0), (0, 60, 255), (0, 150, 90), (150, 0, 200), (255, 140, 0), (0, 160, 200)))]; Q.save(os.path.join(H, "look", name)); print(name, Q.a.shape)
if which == "toledo": draw("coarse_toledo.png", x0 - 1, x1 + 1, y0, y1, S_); a, b = F.xy(-82.20, 41.24); c_, d_ = F.xy(-81.77, 41.40); draw("coarse_strongsville.png", float(a), float(c_), float(b), float(d_), 60, 1)
else: draw("coarse_dayton.png", x0 - .5, x1 + 1, y0, y1, S_)
print(f"{time.time() - t0:.0f} s")
