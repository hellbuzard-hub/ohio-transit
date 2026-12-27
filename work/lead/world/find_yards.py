"""Where a port yard fits: for every stop, the best 760 m beside the track within a mile and a half (flat, straight, no road or stream to cross, fewest buildings), and on which side.
Run from work/lead/world: python3 find_yards.py first|toledo|dayton      Adds "yards" to web/data/land/index.js: [name, meters along the line, side (1 right, -1 left), buildings in the way, slope %, and "port" if the stop lies on the port's own way beside the line]."""
import json, os, sys
import numpy as np, shapely
from shapely.geometry import LineString
import build_world as B, port_way
# The north end's stop, Cleveland, has a way of its own out of the middle of I-71. Its place is set in port_way.py (found by work/lead/north_yard/find.py)
# Rickenbacker's stop goes west of the line, across from the cart yard. The south end keeps its spot: 0.3% flatter ground a mile further south would need a 21 ft bank under the whole stop
PIN = json.loads(os.environ.get("PIN", '{"Rickenbacker": [null, -1], "South end": [6960, -1]}')); PORT = port_way.SPOT; PIN[PORT["name"]] = [PORT["yard"], PORT["side"]]          # PIN='{"Rickenbacker": [130676, -1]}' tries one spot only, [null, -1] one side only
LEN, DEEP, REACH = 760, 78, 2400; WIDER = {"South end": 6400, "North end": 6400, "Mansfield": 5200}
STOPS = {"first": [("South end", 0.35), ("Clinton County park", 25.6), ("Jeffersonville", 41.6), ("Rickenbacker", 80.4), ("New Albany", 114.9), ("Morrow County park", 145.1), ("Mansfield", 168.4), ("Medina County park", 188.7), ("North end", 219.74)],
         "toledo": [("Elyria-Lorain", 19.35), ("Sandusky-Norwalk", 44.52), ("Clyde", 62.85), ("Toledo", 92.4)], "dayton": [("Dayton", 17.5)]}          # work/route-branches/route_branches.geojson
def main(which):
    (E, N, Z, G, M), X, DATA, name = B.first() if which == "first" else B.branch(which); s = np.arange(len(E)) * B.STEP; T = LineString(np.column_stack([E, N])); hz = np.load(os.path.join(DATA, "homes.npz")); he, hn = B.tm(hz["lon"], hz["lat"]); near = shapely.dwithin(T, shapely.points(he, hn), 200); he, hn = he[near], hn[near]; hs = shapely.line_locate_point(T, shapely.points(he, hn))
    HT = np.load(os.path.join(B.H, "data", f"heights_{name}.npz")); at = {tuple(t): k for k, t in enumerate(HT["tiles"])}; h = HT["h"]
    def ground(e, n):
        i, j = np.floor(e / 1000).astype(int), np.floor(n / 1000).astype(int); k = np.array([at.get((int(a), int(b)), -1) for a, b in zip(i, j)]); r = np.round((n - j * 1000) / 50).astype(int).clip(0, 20); c = np.round((e - i * 1000) / 50).astype(int).clip(0, 20); return np.where(k >= 0, h[k, r, c], np.nan)
    te, tn = np.gradient(E, s), np.gradient(N, s); head = np.unwrap(np.arctan2(te, tn)); xs = np.array([float(np.interp(x["m"], M, s)) for x in X]); out = []; J = os.path.join(B.OUT, "index.js"); L = json.loads(open(J, encoding="utf-8").read()[len("window.LANDS = "):-2])
    for nm, mi in STOPS[which]:
        c0 = float(np.interp(mi, M, s)); best = None; R_ = WIDER.get(nm, REACH); own = which == "first" and nm == PORT["name"]
        if own: E, N, Z, G = port_way.as_line(E, N, Z, G, *port_way.way(E, N, Z, G, port_way.grounds(B.H))[:2]); te, tn = np.gradient(E, s), np.gradient(N, s); l = np.hypot(te, tn); te, tn = te / l, tn / l; head = np.unwrap(np.arctan2(te, tn)); NO = np.array([[float(r[1]), float(r[2])] for r in json.load(open(os.path.join(B.H, "data", "north.json")))["homes"]]); he, hn = B.tm(NO[:, 0], NO[:, 1]); k0 = int(PORT["yard"] / B.STEP) - 25; T = LineString(np.column_stack([E[k0:k0 + 45], N[k0:k0 + 45]])); near = shapely.dwithin(T, shapely.points(he, hn), 200); he, hn = he[near], hn[near]; hs = shapely.line_locate_point(T, shapely.points(he, hn)) + k0 * B.STEP
        for c in [float(PORT["yard"])] if own else np.arange(max(LEN / 2 + 20, c0 - R_), min((float(np.interp(213.4, M, s)) if which == "first" else s[-1]) - LEN / 2 - 140, c0 + R_) + 1, 40):          # not inside I-71
            q = (s >= c - LEN / 2) & (s <= c + LEN / 2); hit = [X[i] for i in np.where(np.abs(xs - c) < LEN / 2 + 90)[0]]; road = sum(x["what"] == "road" and x["fix"] != "closed" for x in hit); other = len(hit) - road; turn = abs(head[q].max() - head[q].min()); rise = Z[q].max() - Z[q].min()
            for sd in (1, -1):
                if nm in PIN and (PIN[nm][0] and abs(c - PIN[nm][0]) > 20.5 or sd != PIN[nm][1]): continue
                hq = np.abs(hs - c) < LEN / 2; ex, nx = np.interp(hs[hq], s, E), np.interp(hs[hq], s, N); off = ((he[hq] - ex) * np.interp(hs[hq], s, tn) - (hn[hq] - nx) * np.interp(hs[hq], s, te)) * sd; houses = int(((off > -20) & (off < DEEP + 15)).sum()); z = [np.nanmean(np.abs(ground(E[q] + tn[q] * sd * d, N[q] - te[q] * sd * d) - Z[q] + .66)) for d in (15, 45, 75)]; far = abs(c - c0) / 1600
                sc = road * 9 + other * 3 + houses * 4 + turn * 45 + rise * 3 + np.nanmean(z) * 1.4 + far * .8 - (sd > 0) * .3
                if os.environ.get("SHOW") == nm: print(f"   {c:.0f} {sd:+d} score {sc:.1f}: roads {road}, others {other}, houses {houses}, rises {rise / LEN * 100:.2f}%, ground {np.nanmean(z):.1f} m off, bends {turn * 57.3:.1f}")
                if best is None or sc < best[0]: best = (sc, c, sd, houses, rise / LEN * 100, road, other, np.nanmean(z), turn * 57.3)
        out.append([nm, round(best[1]), best[2], best[3], round(best[4], 2), *(["port"] if own else [])]); print(f"{nm:22} mile {np.interp(best[1], s, M):6.1f} (stop {mi}), {'right' if best[2] > 0 else 'left'} side: {best[3]} buildings, {best[5]} open roads, {best[6]} other crossings, track rises {best[4]:.2f}%, ground {best[7]:.1f} m off, bends {best[8]:.1f} degrees")
    if PIN and os.environ.get("DRY"): return
    L[name]["yards"] = out; open(J, "w", encoding="utf-8", newline="\n").write("window.LANDS = " + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + ";\n")
main(sys.argv[1])
