"""Auditor, read9. How many miles of the first line lie within 1,640 ft (a third of a mile, the federal battery fire zone) of I-71?
Own code, plain Python, no shapely. The line: work/route-own/profile_own.csv (a point every tenth of a mile). The highway: work/power-engineer/data/i71_grade.csv (its own points every tenth of a mile).
Run: python3 work/auditor/read9_fire.py"""
import csv, math, json, os
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
line = list(csv.DictReader(open(os.path.join(W, "route-own", "profile_own.csv"), encoding="utf-8")))
road = [(float(r["lon"]), float(r["lat"])) for r in csv.DictReader(open(os.path.join(W, "power-engineer", "data", "i71_grade.csv"), encoding="utf-8"))]
def xy(lon, lat, lat0=40.2): return lon * 69.172 * 5280 * math.cos(math.radians(lat0)), lat * 69.0 * 5280      # feet, flat map; good to about 1% here
def seg(p, a, b):
    ax, ay, bx, by, px, py = *a, *b, *p; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); return math.hypot(px - ax - t * dx, py - ay - t * dy)
def near(lon, lat):
    lat0 = lat; p = xy(lon, lat, lat0); best = 1e12
    for (l1, a1), (l2, a2) in zip(road, road[1:]):
        if min(abs(a1 - lat), abs(a2 - lat)) > .08 or min(abs(l1 - lon), abs(l2 - lon)) > .10: continue
        best = min(best, seg(p, xy(l1, a1, lat0), xy(l2, a2, lat0)))
    return best
ZONE = 1640; miles, inzone, dist = {}, {}, {}
for r in line:
    d, m = near(float(r["lon"]), float(r["lat"])), float(r["step_ft"] or 0) / 5280; k = r["part"]
    miles[k] = miles.get(k, 0) + m; inzone[k] = inzone.get(k, 0) + (m if d < ZONE else 0); dist.setdefault(k, []).append((d, m))
print(f"{'part':28s}{'miles':>8s}{'within 1,640 ft of I-71':>26s}")
for k in miles: print(f"{k:28s}{miles[k]:8.1f}{inzone[k]:26.1f}")
print(f"{'all':28s}{sum(miles.values()):8.1f}{sum(inzone.values()):26.1f}")
own = sorted(q for k in dist if k == "own land" for q in dist[k]); tot = sum(m for _, m in own); cum = 0
for want in (.1, .25, .5, .75, .9):
    cum = 0
    for d, m in own:
        cum += m
        if cum >= want * tot: print(f"own land: {want:.0%} of the miles lie closer than {d / 5280:.2f} mile"); break
over = sum(m for d, m in own if .75 * 5280 <= d <= 1.25 * 5280); print(f"own land between 3/4 and 1 1/4 mile from I-71: {over:.0f} of {tot:.0f} miles")
c = json.load(open(os.path.join(W, "route-own", "data", "compare.json"), encoding="utf-8")); print("the route engineer's own count:", {k: v for k, v in c.items() if "fire" in k})
