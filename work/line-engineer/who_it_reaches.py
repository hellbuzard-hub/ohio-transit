"""How far the base plan is from the factory planner's plants and sites, and what it would cost to reach the first three plants.

Run: python3 work/line-engineer/who_it_reaches.py       Needs shapely, route.geojson (make_route.py) and work/factory-planner/sites.geojson (read only).
Distances are straight lines, so a real spur is longer.
"""
import json
import math
import os

from shapely.geometry import LineString, Point

import corridor as c
import costs

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, "..", "factory-planner", "sites.geojson")
MI_LAT = 69.05                                                           # miles in a degree of latitude at 40 north
flat = lambda p: (p[0] * MI_LAT * math.cos(math.radians(40)), p[1] * MI_LAT)


def lines(base_only=True):
    F = json.load(open(os.path.join(HERE, "route.geojson"), encoding="utf-8"))["features"]
    return [(f["properties"], LineString([flat(p) for p in f["geometry"]["coordinates"]])) for f in F if f["geometry"]["type"] == "LineString" and (f["properties"]["base_plan"] or not base_only)]


def nearest(xy, L):
    p = Point(flat(xy))
    props, g = min(L, key=lambda t: t[1].distance(p))
    return g.distance(p), props


if __name__ == "__main__":
    L = lines()
    S = json.load(open(SITES, encoding="utf-8"))["features"]
    plants = [f for f in S if f["properties"]["layer"] == "plant"]
    sites = [f for f in S if f["properties"]["layer"] == "new site"]
    print("Day-one plants, straight-line miles to the base plan:")
    for f in plants:
        if f["properties"]["day_one"]:
            d, q = nearest(f["geometry"]["coordinates"], L)
            print(f"  {f['properties']['owner']}, {f['properties']['name']}: {d:.1f} miles from the {q['cross_section']} stretch at I-71 miles {q['from_i71_mile']} to {q['to_i71_mile']}")
    near = [f["properties"]["name"] for f in plants if nearest(f["geometry"]["coordinates"], L)[0] <= 5]
    print(f"Plants on his list within 5 miles of the base plan: {len(near)} of {len(plants)}: {', '.join(near) or 'none'}")
    ok = [(nearest(f["geometry"]["coordinates"], L)[0], f["properties"]) for f in sites]
    print(f"New sites within 1 mile of the base plan: {sum(d <= 1 for d, _ in ok)} of {len(ok)}; within 3 miles: {sum(d <= 3 for d, _ in ok)}")
    miss = [f"{p['name']} (mile {p['i71_mile']}, {d:.1f} miles)" for d, p in sorted(ok, key=lambda t: t[0]) if d > 3]
    print("  farther than 3 miles:", "; ".join(miss) or "none")
    V = costs.V
    tight = next(s for s in c.STRETCHES if s[0] == 231.4)
    up = [costs.stretch_cost(tight, v) + costs.all_in((247 - 234.3) * 5280 * v["raised"] * v["rise_2010"], v) for v in V]
    print(f"To reach the Cleveland mill along I-71: {247 - 231.4:.1f} miles more, {247 - 234.3:.1f} of them raised: ${up[0] / 1e9:.1f} / {up[1] / 1e9:.1f} / {up[2] / 1e9:.1f} billion")
    print(f"To reach it by truck from the north end: about {247 - 231.4:.0f} miles down I-71")
