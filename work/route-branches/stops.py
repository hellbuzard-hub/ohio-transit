"""Picks where the stops sit: near the main road that serves each town, on flat open ground, with the fewest homes around, clear of parks and towns, and away from any climb over a big road or a railroad.
Run: python3 work/route-branches/stops.py [toledo dayton]      After line.py. Writes data/stops_<branch>.json"""
import sys
import price as PR
from geo import *
WANT = {"toledo": [("Elyria-Lorain", "US 20", 2.5), ("Sandusky-Norwalk", "US 250", 2.0), ("Clyde", "SR 510", 1.6)], "dayton": []}; END = {"toledo": "Toledo", "dayton": "Dayton"}
SERVES = {"Elyria-Lorain": "US-20, four lanes; the Lorain mill is about 10 miles north", "Sandusky-Norwalk": "US-250, four lanes, at Milan, between Sandusky and Norwalk", "Clyde": "State Route 510, about 3 miles north of the Whirlpool washer plant", "Toledo": "State Route 420, four lanes, about a mile south of the Turnpike and I-280", "Dayton": "US-42, about a mile south of US-35, south of Xenia"}
def pick(b):
    J, X = PR.load(b); mile, lon, lat = (np.array(J[k]) for k in ("mile", "lon", "lat")); L = Land(b); P = L.F.pts(np.column_stack([lon, lat])); gm, gf = np.array(J["ground_mile"]), np.array(J["ground_ft"], float); out = []; keep = unary_union([g for *_, g in L.parks if g.distance(LineString(P)) < 1] + [g for *_, g in L.towns if g.distance(LineString(P)) < 1]); shapely.prepare(keep); T = shapely.STRtree(shapely.points(L.hx[L.home], L.hy[L.home]))
    climbs = [r["mile"] for r in X if r["fix"] in ("line over", "flyover over I-71") and r["what"] in ("road", "railroad")]
    for name, road, reach in WANT[b]:
        at = [r["mile"] for r in X if r["what"] == "road" and road in r["name"]]; assert at, (name, road, [r["name"] for r in X if r["what"] == "road" and r["kind"] in ("US", "SR")]); m0 = at[0]; best = []
        for m in np.arange(m0 - reach, m0 + reach + .01, .05):
            x, y = (float(np.interp(m, mile, P[:, k])) for k in (0, 1)); n = len(T.query(Point(x, y), predicate="dwithin", distance=.3)); u = np.abs(gm - m) <= .35; rough = float(np.abs(gf[u] - np.polyval(np.polyfit(gm[u], gf[u], 1), gm[u])).max()); tilt = abs(np.polyfit(gm[u], gf[u], 1)[0]) / 52.8; near = min(abs(m - c) for c in climbs); inside = shapely.contains_xy(keep, x, y); best.append((n + 2 * max(0, rough - 4) + 40 * max(0, tilt - .8) + 60 * max(0, .75 - near) + (50 if inside else 0) + 3 * abs(m - m0), round(float(m), 2), n, round(rough, 1), round(tilt, 2), round(near, 2)))
        s = min(best); out.append((name, s[1])); print(f"  {name}: mile {s[1]}, {s[2]} homes within 0.3 mile, ground uneven by {s[3]} ft and tilted {s[4]}% there, {s[5]} mile from the nearest climb; the road is at mile {m0:.2f}")
    e = float(mile[-1]); out.append((END[b], round(e, 3))); rows = []
    for n, m in out: rows.append(dict(name=n, mile=m, lon=round(float(np.interp(m, mile, lon)), 6), lat=round(float(np.interp(m, mile, lat)), 6), serves=SERVES[n]))
    json.dump(rows, open(D(f"stops_{b}.json"), "w"), indent=0); return rows
if __name__ == "__main__":
    for b in (sys.argv[1:] or ["dayton", "toledo"]): print(NAME[b]); print("  ", [(r["name"], r["mile"], r["lon"], r["lat"]) for r in pick(b)])
