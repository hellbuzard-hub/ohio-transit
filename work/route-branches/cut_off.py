"""Would closing the small roads leave any home with no way out? Cuts every closed road at the line, keeps the others, and looks for streets that no longer reach the rest of the road map.
Run: python3 work/route-branches/cut_off.py       After line.py. No network. Writes data/cut_off.json, and data/keep_open.json: the fewest closed roads to open again so that no group of 5 homes or more is cut off. Smaller groups get the side road that the price of a closing already holds
Highways without side roads (interstates and ramps) do not count as a way out. A home belongs to the nearest street."""
import sys
from price import *
def test(b, X, L=None, say=True):
    L = L or Land(b); F = L.F; J = json.load(open(D(f"line_{b}.json"))); P = F.pts(np.column_stack([J["lon"], J["lat"]])); mile = np.array(J["mile"]); ln = LineString(P); shapely.prepare(ln); W = 1.6; shut = [Point(*F.xy(r["lon"], r["lat"])) for r in X if r["what"] == "road" and r["fix"] == "closed"]; spots = shapely.STRtree(shut) if shut else None
    roads = [(x, LineString(F.pts(q))) for x in L.roads if x[1] not in ("IR", "RA", "BK") for q in x[7] if len(q) > 1]; roads = [(x, g) for x, g in roads if g.distance(ln) < W]
    def parts(cut):
        out = []
        for x, g in roads:
            if cut and spots is not None and g.intersects(ln):
                near = [shut[i] for i in spots.query(g, predicate="dwithin", distance=.012)]
                for q in near: g = g.difference(q.buffer(.012))
            out += [h for h in getattr(g, "geoms", [g]) if h.length > 1e-4]
        return out
    def pockets(cut):
        G = parts(cut); T = shapely.STRtree(G); a, c = T.query(G, predicate="dwithin", distance=.004); p = list(range(len(G)))
        def top(i):
            while p[i] != i: p[i] = p[p[i]]; i = p[i]
            return i
        for i, j in zip(a, c):
            if i < j: p[top(i)] = top(j)
        lab = np.array([top(i) for i in range(len(G))]); far = shapely.distance(ln, np.array(G, dtype=object)) if False else np.array([max(Point(q).distance(ln) for q in (g.coords[0], g.coords[-1])) for g in G]); size = {}
        for k, l in enumerate(lab): size.setdefault(l, []).append(k)
        small = {l for l, ks in size.items() if max(far[k] for k in ks) < W - .15 and sum(G[k].length for k in ks) < 12}; return G, T, lab, small, size
    h = np.flatnonzero(L.home); h = h[shapely.dwithin(ln, shapely.points(L.hx[h], L.hy[h]), 1.2)]; pts = shapely.points(L.hx[h], L.hy[h]); res = {}
    for cut in (False, True): G, T, lab, small, size = pockets(cut); k = T.nearest(pts); res[cut] = (np.array([lab[i] in small for i in k]), k, G, lab, small, size)
    new = res[True][0] & ~res[False][0]; k, G, lab = res[True][1], res[True][2], res[True][3]; out = []
    for l in sorted({lab[i] for i in k[new]}): u = new & (lab[k] == l); m = [float(np.interp(ln.project(q), np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))], mile)) for q in pts[u]]; out.append(dict(homes=int(u.sum()), from_mile=round(min(m), 2), to_mile=round(max(m), 2), side="north" if float(np.mean([(Q.y - np.interp(Q.x, P[::-1, 0], P[::-1, 1])) for Q in pts[u]])) > 0 else "south", streets_miles=round(sum(G[i].length for i in res[True][5][l]), 2)))
    # the fewest crossings to open again: grow out from the streets that still reach the rest, always over the closed road that frees the most homes
    T, small, size = shapely.STRtree(G), res[True][4], res[True][5]; at_ = [{lab[i] for i in T.query(q, predicate="dwithin", distance=.02)} for q in shut]; n_ = {l: int((new & (lab[k] == l)).sum()) for l in small}; need = {l for l in small if n_.get(l, 0) >= 5}; free = {l for s_ in at_ for l in s_ if l not in small}; keep = []
    while need - free:
        c = [(sum(n_.get(l, 0) for l in s_ - free), i) for i, s_ in enumerate(at_) if i not in keep and s_ & free and s_ - free]
        if not c: break
        i = max(c)[1]; keep.append(i); free |= at_[i]
    for i in list(keep):          # drop any that turned out not to be needed
        f2, left = {l for s_ in at_ for l in s_ if l not in small}, [j for j in keep if j != i]
        for _ in left:
            for j in left:
                if at_[j] & f2: f2 |= at_[j]
        if need <= f2: keep = left
    closed = [r for r in X if r["what"] == "road" and r["fix"] == "closed"]; open_again = [dict(id=closed[i]["id"], mile=closed[i]["mile"], name=closed[i]["name"]) for i in sorted(keep)]
    if say: print(f"{NAME[b]}: {len(shut)} roads closed; homes left with no way out: {int(new.sum())}; before anything is closed the same test finds {int(res[False][0].sum())}"); [print("  ", q) for q in out]; print("   open again:", [(q["mile"], q["name"]) for q in open_again], "| still without a way out:", sorted(need - free))
    return out, open_again
if __name__ == "__main__":
    R, K = {}, {}
    for b in ["toledo", "dayton"]: J, X = load(b, as_first_line=True); R[b], K[b] = test(b, X)
    json.dump(R, open(D("cut_off.json"), "w"), indent=0); json.dump(K, open(D("keep_open.json"), "w"), indent=0)
