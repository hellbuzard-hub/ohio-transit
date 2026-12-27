"""A plain map of any place on either branch, with hills shaded, to look at by eye. Run: python3 work/route-branches/look.py toledo|dayton <west lon> <east lon> <south lat> <north lat> <pixels a mile> <out.png> [lines.json ...]"""
import sys
from geo import *
def shade(Q, b, F, x0, x1, y0, y1):
    f = D(f"coarse_{b}.npz"); z = np.load(f); zx, zy, G = z["lon"] * F.kx, z["lat"] * KY, z["ground_ft"]; h, w = Q.a.shape[:2]; X = Q.x0 + (np.arange(w) + .5) / Q.s; Y = Q.y1 - (np.arange(h) + .5) / Q.s; j = np.clip(np.interp(X, zx, np.arange(len(zx))), 0, len(zx) - 1.001); i = np.clip(np.interp(-Y, -zy, np.arange(len(zy))), 0, len(zy) - 1.001); a, c = i.astype(int), j.astype(int); u, v = (i - a)[:, None], (j - c)[None, :]
    g = G[a][:, c] * (1 - u) * (1 - v) + G[a + 1][:, c] * u * (1 - v) + G[a][:, c + 1] * (1 - u) * v + G[a + 1][:, c + 1] * u * v; gy, gx = np.gradient(g, 5280 / Q.s); s = np.clip(1 + 3.5 * (-gx + gy) * .7, .55, 1.0); Q.a = (Q.a * s[..., None]).astype(np.uint8); return g
def draw(b, lon0, lon1, lat0, lat1, s, out, extra=(), dot=1, L=None, hill=True):
    L = L or Land(b); F = L.F; (x0, y0), (x1, y1) = F.xy(lon0, lat0), F.xy(lon1, lat1); Q = Picture(float(x0), float(x1), float(y0), float(y1), s); near = lambda g: g.intersects(shapely.box(x0, y0, x1, y1))
    for _, g in L.urban: near(g) and Q.area(g, (250, 240, 222))
    for _, _, g in L.towns: near(g) and Q.area(g, (244, 220, 204))
    for _, _, g in L.parks: near(g) and Q.area(g, (170, 222, 165))
    for _, _, _, g in L.lakes: near(g) and Q.area(g, (110, 165, 230))
    if hill: shade(Q, b, F, x0, x1, y0, y1)
    for n, ps in L.streams: [Q.line(F.pts([p[:2] for p in q]), (60, 120, 220), 0) for q in ps if len(q) > 1]
    for x in L.roads: c = {"IR": (20, 20, 20), "US": (90, 90, 90), "SR": (110, 110, 110), "RA": (60, 60, 60)}.get(x[1], (165, 165, 165)); [Q.line(F.pts(p), c, 1 if x[1] == "IR" else 0) for p in x[7] if len(p) > 1]
    for r in L.rails: [Q.line(F.pts([p[:2] for p in q]), (140, 60, 170) if r["PRIMARY_OPERATOR"] else (205, 170, 215), 0) for q in r["paths"] if len(q) > 1]
    Q.dots(L.hx[L.home], L.hy[L.home], (220, 60, 50), dot); u = ~L.home; Q.dots(L.hx[u], L.hy[u], (70, 60, 90), dot); u = u & (L.sq > 60000); Q.dots(L.hx[u], L.hy[u], (90, 40, 160), dot + 1); q, _ = first_line(); Q.line(F.pts(q), (0, 0, 0), 1)
    for p, c in zip(extra, ((230, 0, 0), (0, 60, 255), (0, 150, 90), (150, 0, 200), (255, 140, 0), (0, 160, 200))): Q.line(p, c, 1)
    Q.save(out); print(out, Q.a.shape); return Q, L
if __name__ == "__main__":
    b = sys.argv[1]; F = Flat(b); ex = []
    for f in sys.argv[8:]: r = json.load(open(f)); ex += [F.pts(q["line"]) for q in (r if isinstance(r, list) else [r])]
    draw(b, *map(float, sys.argv[2:6]), float(sys.argv[6]), sys.argv[7], ex)
