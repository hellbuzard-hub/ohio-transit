"""Where should the Dayton branch leave the first line, so that a car from Columbus runs straight on to it? Tries a join at every quarter mile near the Jeffersonville port, leaving along the first line's own direction. Also the other way round, for a car from the south. Coarse search only.
Run: python3 work/route-branches/join_test.py      Writes data/join_test.json"""
from coarse import *
FL, FM = first_line(); F = Flat("dayton"); P1 = F.pts(FL); hw = F.pts(HWY["US-35"]); lonW = -83.952; T = Tiles("dayton", float(F.xy(lonW, 0)[0]), float(F.xy(-83.44, 0)[0]), 39.55 * KY, 39.80 * KY, hw)
bat = Point(*F.xy(-83.5794, 39.6216)).buffer(.45); X, Y = np.meshgrid(T.xs, T.ys, indexing="ij"); T.A[shapely.contains_xy(bat, X, Y)] += 100 * DX / SUB          # the battery plant beside the port is newer than the building map: keep half a mile off its middle
T.march((np.flatnonzero((T.ys > 39.645 * KY) & (T.ys < 39.660 * KY)), 0))          # the far end: open ground by the junction of US-35, US-42 and US-68, south of Xenia

R = []
for m in np.arange(37, 48.01, .25):
    x, y = (np.interp(m, FM, P1[:, k]) for k in (0, 1)); a, b = (np.array([np.interp(m + q, FM, P1[:, k]) for k in (0, 1)]) for q in (-.15, .15)); sl = float((b - a)[1] / (b - a)[0]); i = int(round((x - T.x0) / DX)); j = int(round((y - T.y0) / DY)); q0 = int(round(sl * 10)) + KM; v = T.full[i][j]; q = max(0, q0 - 1) + int(v[max(0, q0 - 1):q0 + 2].argmin()); p = smooth_line(T.way(i, j, q)); R.append(dict(mile=float(m), slope=round(sl, 2), weight=round(float(v[q])), any_way=round(float(v.min())), path=p))
print("mile: weight leaving straight on from Columbus (weight if it may leave at any angle)"); print("  " + "; ".join(f"{r['mile']:.2f}: {r['weight']} ({r['any_way']})" for r in R)); ok = [r for r in R if r["weight"] < 5000]
for r in sorted(ok, key=lambda r: r["weight"])[:3] + [r for r in ok if abs(r["mile"] - 41.5) < .3]: tell(T, r["path"], f"mile {r['mile']}")
json.dump([dict(mile=r["mile"], weight=r["weight"], any_way=r["any_way"], line=[[round(float(a), 5), round(float(b), 5)] for a, b in zip(*F.ll(r["path"][::5, 0], r["path"][::5, 1]))]) for r in ok], open(D("join_test.json"), "w"), separators=(",", ":"))
