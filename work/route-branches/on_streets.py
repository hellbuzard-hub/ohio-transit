"""Where does a branch run along a public road instead of across it? Lists every stretch over 250 ft long that stays within 60 ft of the middle of one road.
Run: python3 work/route-branches/on_streets.py [toledo dayton]       After line.py. No network."""
import sys
from geo import *
def along(b, L=None, near=60.0, least=250.0):
    L = L or Land(b); F = L.F; J = json.load(open(D(f"line_{b}.json"))); P = F.pts(np.column_stack([J["lon"], J["lat"]])); mile = np.array(J["mile"]); ln = LineString(P); shapely.prepare(ln); pts = shapely.points(P); G = {}
    for x in L.roads:
        if x[1] in ("BK",): continue
        for q in x[7]:
            if len(q) > 1:
                g = LineString(F.pts(q))
                if g.distance(ln) * 5280 < near: G.setdefault((x[1], x[2], x[3]), []).append(g)
    out = []
    for k, gs in G.items():
        u = shapely.distance(pts, unary_union(gs)) * 5280 <= near; e = np.flatnonzero(np.diff(np.r_[0, u.astype(int), 0]))
        for a, c in zip(e[::2], e[1::2]):
            ft = (mile[c - 1] - mile[a]) * 5280
            if ft >= least and not (k[0] in ("IR", "RA") and mile[a] < .5): out.append((round(float(mile[a]), 2), round(float(mile[c - 1]), 2), round(float(ft)), " ".join(str(z) for z in k if z)))
    return sorted(out)
if __name__ == "__main__":
    for b in sys.argv[1:] or ["toledo", "dayton"]: r = along(b); print(NAME[b], len(r), "stretches,", sum(q[2] for q in r), "ft"); [print("  ", q) for q in r]
