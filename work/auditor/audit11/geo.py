"""Audit 11: do the branches' miles, stops and distances hold together? From the coordinates only, my own sums.
Run: python -B work/auditor/audit11/geo.py      Prints and writes geo.json beside this file."""
import json, math, os, re
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8")); OUT = {}
def crow(a, b):
    la, lb = math.radians(a[1]), math.radians(b[1]); h = math.sin((lb - la) / 2) ** 2 + math.cos(la) * math.cos(lb) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2; return 2 * 3958.76 * math.asin(math.sqrt(h))
def to_line(p, line):
    """miles from a point to a drawn line, and the mile along it, on a flat map round the point"""
    kx, ky = 69.172 * math.cos(math.radians(p[1])), 69.0; best = (9e9, 0); at = 0
    for a, b in zip(line, line[1:]):
        ax, ay, bx, by = (a[0] - p[0]) * kx, (a[1] - p[1]) * ky, (b[0] - p[0]) * kx, (b[1] - p[1]) * ky; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy; t = 0 if L2 == 0 else max(0, min(1, -(ax * dx + ay * dy) / L2)); d = math.hypot(ax + t * dx, ay + t * dy); s = math.sqrt(L2)
        if d < best[0]: best = (d, at + t * s)
        at += s
    return best
own, br = J("route-own", "route_own.geojson")["features"], J("route-branches", "route_branches.geojson")["features"]
kinds = lambda fs: sorted({(f["geometry"]["type"], str(f["properties"].get("kind"))) for f in fs}); print("own:", kinds(own)); print("branches:", kinds(br))
def lines(fs):
    r = []
    for f in fs:
        g = f["geometry"]
        if g["type"] == "LineString": r.append((f["properties"], g["coordinates"]))
        if g["type"] == "MultiLineString": r += [(f["properties"], c) for c in g["coordinates"]]
    return r
Lo, Lb = lines(own), lines(br)
length = lambda c: sum(crow(a, b) for a, b in zip(c, c[1:]))
for nm, L in (("first line", Lo), ("branches", Lb)):
    for p, c in L: print(f"  {nm}: {length(c):7.2f} miles, {len(c)} points,", {k: v for k, v in p.items() if k in ("name", "branch", "kind", "miles")}, "from", [round(x, 4) for x in c[0]], "to", [round(x, 4) for x in c[-1]])
FIRST = [];
for p, c in Lo: FIRST += c if not FIRST else c[1:]
TOL, DAY = (next(c for p, c in Lb if p["branch"] == b) for b in ("Cleveland to Toledo", "Jeffersonville to Dayton")); OUT["miles from the drawing"] = [round(length(c), 2) for c in (FIRST, TOL, DAY)]; print("\ndrawn miles: first line, Toledo, Dayton", OUT["miles from the drawing"], "together", round(sum(OUT["miles from the drawing"]), 1))
print("Toledo branch end to end, crow:", round(crow(TOL[0], TOL[-1]), 1), " Dayton branch:", round(crow(DAY[0], DAY[-1]), 1))
# city hall or courthouse square, my own coordinates (guess to about a tenth of a mile)
TOWN = {"Toledo": (-83.5379, 41.6528), "Dayton": (-84.1917, 39.7589), "Cleveland": (-81.6944, 41.4993), "Cincinnati": (-84.5120, 39.1031), "Columbus": (-82.9988, 39.9612), "Xenia": (-83.9297, 39.6848), "Elyria": (-82.1077, 41.3684), "Lorain": (-82.1824, 41.4528), "Sandusky": (-82.7080, 41.4489), "Norwalk": (-82.6157, 41.2425), "Clyde": (-82.9752, 41.3042), "Fremont": (-83.1219, 41.3503), "Milan": (-82.6055, 41.2975), "Beavercreek": (-84.0633, 39.7092)}
stops = {(f["properties"]["branch"], f["properties"]["name"]): (f["geometry"]["coordinates"], f["properties"]["miles"]) for f in br if f["properties"].get("kind") == "stop"}
print("\nSTOPS on the branches: crow miles to the towns they are named after")
for (b, n), (c, m) in stops.items():
    near = sorted((round(crow(c, t), 1), k) for k, t in TOWN.items())[:3]; print(f"  {n:18s} mile {m:6.2f}  {near}")
end = {"Toledo": TOL[-1], "Dayton": DAY[-1], "Cleveland": FIRST[-1], "Cincinnati": FIRST[0]}; print("\nEND OF THE LINE to downtown, crow miles:", {k: round(crow(v, TOWN[k]), 1) for k, v in end.items()}); OUT["end to downtown, crow"] = {k: round(crow(v, TOWN[k]), 1) for k, v in end.items()}
print("the Dayton port to the middle of Xenia:", round(crow(DAY[-1], TOWN["Xenia"]), 1), "miles; it lies", "south" if DAY[-1][1] < TOWN["Xenia"][1] else "north", "of it")
# miles between places by the plan's line, and hours at 45 mph
P = {"North end": 227.3, "Jeffersonville": 41.6, "join": 38.38, "Columbus South": 80.4, "South end": 0, "Mansfield": 168.4}; t = 92.7
W_ = {"Cincinnati to Toledo": 11.9 + 227.3 + t, "Jeffersonville to Toledo": 227.3 - 41.6 + t, "Dayton to Toledo": 17.8 + 227.3 - 38.4 + t, "Dayton to Cincinnati": 17.8 + 38.4 + 11.9, "Dayton to Cleveland": 17.8 + 227.3 - 38.4 + 4.4, "Cleveland to Toledo": 4.4 + t, "Dayton to Columbus South": 17.8 + 80.4 - 38.4}
print("\nMILES BY THE LINE, my own adding, and hours at 45 mph"); [print(f"  {k:28s}{v:7.1f} mi {v / 45:5.1f} h") for k, v in W_.items()]; OUT["miles by the line"] = {k: round(v, 1) for k, v in W_.items()}
# ---- the 25 factories the page's map shows
txt = open(os.path.join(W, "..", "web", "data", "facts.js"), encoding="utf-8").read(); F = json.loads(txt[txt.find("{"):txt.rfind("}") + 1]); PL = F["layers"]["plants"]; print(f"\nTHE PAGE'S {len(PL)} FACTORIES: miles it says, and the miles to the track of today's plan (first line and two branches)"); rows = []
for q in PL:
    at = q.get("at") or q.get("c"); says = re.search(r"([\d.]+) miles? from the line", q["t"]); d = min((to_line(at, L)[0], n) for L, n in ((FIRST, "first line"), (TOL, "Toledo branch"), (DAY, "Dayton branch"))); rows.append((q["t"][:70], at, float(says.group(1)) if says else None, round(d[0], 1), d[1]))
for r in sorted(rows, key=lambda r: -(r[3] - (r[2] or 0))): print(f"  {r[0]:72s} says {r[2]}  is {r[3]:6.1f}  ({r[4]})")
bad = [r for r in rows if r[2] is not None and abs(r[3] - r[2]) > 1]; OUT["factories whose distance is off by more than a mile"] = len(bad); OUT["factories over 10 miles off"] = sum(r[3] > 10 for r in rows); print("  off by more than a mile:", len(bad), "of", len(rows), "; really over 10 miles from the track:", OUT["factories over 10 miles off"])
OUT["factories"] = [dict(text=r[0], page_says=r[2], really=r[3], nearest=r[4]) for r in rows]
WHIRL = (-82.9815, 41.3087); d, at = to_line(WHIRL, TOL); print("\nWhirlpool's Clyde plant: to the line", round(d, 1), "miles; to the Clyde port, crow", round(crow(WHIRL, stops["Cleveland to Toledo", "Clyde"][0]), 1), "; the plan's side track is 3 miles")
REP = (-82.1389, 41.4433); print("Republic Steel's Lorain mill (guess at its gate, 28th Street): to the line", round(to_line(REP, TOL)[0], 1), "miles; to the Elyria-Lorain port", round(crow(REP, stops["Cleveland to Toledo", "Elyria-Lorain"][0]), 1), "; the plan's side track is 10 miles")
json.dump(OUT, open(os.path.join(H, "geo.json"), "w", encoding="utf-8", newline="\n"), indent=1)
