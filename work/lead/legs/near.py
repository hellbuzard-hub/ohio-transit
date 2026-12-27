"""How far a place is from today's line: the first line and the two branches as drawn on real land. The eleventh audit found the page and chapter 11 still measuring to the line of the first plan, in the middle of I-71 and round the loop.
Straight-line miles, as the crow flies. Used by web/build_facts.py and the report. Run: python3 work/lead/legs/near.py     It prints the 25 factories and the 20 new sites, and writes nothing."""
import json, math, os
HF = os.path.dirname(os.path.abspath(__file__)); _J = lambda *p: json.load(open(os.path.join(HF, "..", "..", *p), encoding="utf-8")); M_LAT, M_LON = 69.05, 69.17          # miles in a degree of latitude, and of longitude at the equator, for Ohio
LINES = {}
for f in _J("route-own", "route_own.geojson")["features"]:
    if f["geometry"]["type"] == "LineString": LINES.setdefault("the first line", []).append([q[:2] for q in f["geometry"]["coordinates"]])
for f in _J("route-branches", "route_branches.geojson")["features"]:
    if f["geometry"]["type"] == "LineString": LINES.setdefault("the branch to Toledo" if "Toledo" in str(f["properties"].get("branch")) else "the branch to Dayton", []).append([q[:2] for q in f["geometry"]["coordinates"]])
assert set(LINES) == {"the first line", "the branch to Toledo", "the branch to Dayton"}, list(LINES)
def off(lon, lat):
    """miles to the nearest track, and which line that is"""
    kx = M_LON * math.cos(math.radians(lat)); best = (1e9, "")
    for nm, parts in LINES.items():
        for p in parts:
            for (a, b), (c, d) in zip(p, p[1:]):
                ax, ay, bx, by = (a - lon) * kx, (b - lat) * M_LAT, (c - lon) * kx, (d - lat) * M_LAT; dx, dy = bx - ax, by - ay; t = 0 if dx == dy == 0 else max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy))); best = min(best, (math.hypot(ax + t * dx, ay + t * dy), nm))
    return best
SITES = _J("factory-planner", "sites.geojson")["features"]; PLANTS = [(f["properties"], *off(*f["geometry"]["coordinates"][:2])) for f in SITES if f["properties"]["layer"] == "plant"]; NEW_SITES = [(f["properties"], *off(*f["geometry"]["coordinates"][:2])) for f in SITES if f["properties"]["layer"] != "plant"]
within = lambda rows, mi: sum(q[1] <= mi for q in rows)
if __name__ == "__main__":
    print({k: sum(len(p) for p in v) for k, v in LINES.items()}, "points"); [print(f"  {p['owner'][:26]:28s}{p['name'][:34]:36s} said {p['miles_off']:5}  now {d:6.1f}  {nm}") for p, d, nm in PLANTS]
    print(len(NEW_SITES), "new sites;", within(NEW_SITES, 1), "within a mile;", within(NEW_SITES, 2), "within two;", within(NEW_SITES, 5), "within five:", [round(q[1], 1) for q in NEW_SITES])
