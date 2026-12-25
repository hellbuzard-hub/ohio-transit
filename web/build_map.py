"""Packs the map for the web page into web/data/map.js. Run: python3 web/build_map.py

I-71 comes from the line engineer's route. The other lines are the first drawing's, in map/geo.json.
Legs are numbered as in sim/swarm.c, each drawn from its first town to its second.
"""
import json, math, os
from shapely.geometry import LineString, Point
from shapely.ops import substring
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
G = json.load(open(os.path.join(ROOT, "map", "geo.json"), encoding="utf-8"))
R = json.load(open(os.path.join(ROOT, "work", "line-engineer", "route.geojson"), encoding="utf-8"))["features"]
same = {"New Albany": "Columbus North", "Columbus": "Columbus South", "Sidney, Anna": "Sidney-Anna", "Sandusky, Norwalk": "Sandusky-Norwalk", "Lorain, Elyria": "Elyria-Lorain"}
HUB = {same.get(h["name"], h["name"]): (h["lon"], h["lat"]) for h in G["hubs"]}
HUB["Coshocton"] = (-81.86, 40.27)

flat = lambda pts: [(x * math.cos(math.radians(40.2)), y) for x, y in pts]          # so lengths come out even
back = lambda line: [(round(x / math.cos(math.radians(40.2)), 4), round(y, 4)) for x, y in line.simplify(0.002).coords]
parts = sorted((f for f in R if f["properties"].get("layer") == "stretch"), key=lambda f: (f["properties"]["from_i71_mile"], f["properties"]["to_i71_mile"]))
farm = next(f for f in parts if f["properties"]["cross_section"] == "farmland")
road = [f for f in parts if f is not farm and not 94.8 <= f["properties"]["from_i71_mile"] < 139.2]

def along(f, m0, m1):
    """The piece of one stretch between two mile markers."""
    p, line = f["properties"], LineString(flat(f["geometry"]["coordinates"]))
    a, b = p["from_i71_mile"], p["to_i71_mile"]
    lo, hi = max(m0, a), min(m1, b)
    return list(substring(line, (lo - a) / (b - a) * line.length, (hi - a) / (b - a) * line.length).coords) if hi > lo else []
def highway(m0, m1): return [q for f in road for q in along(f, m0, m1)]
fl = LineString(flat(farm["geometry"]["coordinates"]))
if Point(flat([road[0]["geometry"]["coordinates"][0]])[0]).distance(Point(fl.coords[0])) > Point(flat([road[0]["geometry"]["coordinates"][0]])[0]).distance(Point(fl.coords[-1])): fl = LineString(list(fl.coords)[::-1])
farmland = lambda a, b: list(substring(fl, a / 66.5 * fl.length, b / 66.5 * fl.length).coords)

# south to north, then turned round to match swarm.c, which runs Cleveland to Cincinnati
i71 = {(5, 6): highway(14.6, 67.0), (4, 5): highway(67.0, 94.8) + farmland(0, 11.5), (3, 4): farmland(11.5, 46.3), (2, 3): farmland(46.3, 66.5) + highway(139.2, 173.0), (0, 2): highway(173.0, 235.8)}
NAMES = ["Cleveland", "Elyria-Lorain", "Mansfield", "Columbus North", "Columbus South", "Jeffersonville", "Cincinnati", "Middletown", "Dayton", "Springfield", "Sidney-Anna", "Lima", "Findlay", "Toledo", "Sandusky-Norwalk", "Lordstown", "Newark", "Coshocton", "Dennison", "Mingo Junction"]
LEGS = [(0, 1, 24, "turnpike"), (1, 14, 32, "turnpike"), (14, 13, 55, "turnpike"), (0, 2, 72, "i71"), (2, 3, 55, "i71"), (3, 4, 16, "i71"), (4, 5, 38, "i71"), (5, 6, 62, "i71"), (6, 7, 33, "i75"), (7, 8, 24, "i75"), (8, 10, 38, "i75"), (10, 11, 34, "i75"), (11, 12, 33, "i75"), (12, 13, 45, "i75"), (4, 9, 44, "i70"), (9, 8, 26, "i70"), (0, 15, 55, "lordstown"), (4, 16, 33, "panhandle"), (16, 17, 36, "panhandle"), (17, 18, 33, "panhandle"), (18, 19, 45, "panhandle")]
ends = {"Cleveland": i71[(0, 2)][-1], "Cincinnati": i71[(5, 6)][0], "Columbus South": i71[(3, 4)][0], "Columbus North": i71[(3, 4)][-1], "Mansfield": i71[(0, 2)][0], "Jeffersonville": i71[(4, 5)][0]}
for name, q in ends.items(): HUB[name] = back(LineString([q, q]))[0]
legs = []
for a, b, mi, where in LEGS:
    if where == "i71": pts = i71[(a, b)][::-1]
    else:
        line = LineString(flat(G["lines"][where]["points"])); pa, pb = (line.project(Point(flat([HUB[NAMES[k]]])[0])) for k in (a, b))
        pts = list(substring(line, pa, pb).coords)
        pts[0], pts[-1] = flat([HUB[NAMES[a]]])[0], flat([HUB[NAMES[b]]])[0]
    legs.append({"a": a, "b": b, "mi": mi, "road": where, "pts": back(LineString(pts))})
city = [back(LineString(p)) for p in (highway(0, 26.5), highway(231.4, 248.0))]        # not in the base plan
out = {"outline": G["outline"], "hubs": [{"name": n, "at": HUB[n]} for n in NAMES], "legs": legs, "cityEnds": city}
path = os.path.join(ROOT, "web", "data", "map.js")
open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_map.py. Points are [longitude, latitude].\nwindow.OHIO=" + json.dumps(out, separators=(",", ":")) + ";\n")
print("wrote web/data/map.js", os.path.getsize(path) // 1000, "kB,", len(legs), "legs,", sum(len(l["pts"]) for l in legs), "points")
