"""Packs the map for the web page into web/data/map.js. Run: python3 web/build_map.py

The first line comes from work/route-own, the two branches from work/route-branches: all three are laid on real land.
Towns and legs are numbered as in the traffic model's network file, each leg drawn from its first town to its second.
"""
import json, math, os, sys
from shapely.geometry import LineString, Point
from shapely.ops import substring
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
G = json.load(open(os.path.join(ROOT, "map", "geo.json"), encoding="utf-8"))
R = json.load(open(os.path.join(ROOT, "work", "line-engineer", "route.geojson"), encoding="utf-8"))["features"]
flat = lambda pts: [(x * math.cos(math.radians(40.2)), y) for x, y in pts]          # so lengths come out even
back = lambda line: [(round(x / math.cos(math.radians(40.2)), 4), round(y, 4)) for x, y in line.simplify(0.002).coords]
# the first line: its own land beside I-71, the farmland round Columbus and the last miles in the middle of I-71 (work/route-own/route_own.geojson, in order from the south end). It ends at Cleveland's yard; the 7.6 miles after it, to the Turnpike, are the first part of the branch to Toledo (work/lead/north_yard/split.py)
OWN = json.load(open(os.path.join(ROOT, "work", "route-own", "route_own.geojson"), encoding="utf-8"))["features"]
runs = sorted((f for f in OWN if f["geometry"]["type"] == "LineString"), key=lambda f: f["properties"]["miles_from_south_end"][0]); stop = {f["properties"]["name"]: f["properties"]["miles_from_south_end"] for f in OWN if f["properties"].get("layer") == "point"}
assert all(abs(x["properties"]["miles_from_south_end"][1] - y["properties"]["miles_from_south_end"][0]) < .11 and Point(x["geometry"]["coordinates"][-1]).distance(Point(y["geometry"]["coordinates"][0])) < .002 for x, y in zip(runs, runs[1:])), "the pieces of the first line don't join"
def first(m0, m1):
    """The first line between two miles from its south end."""
    out = []
    for f in runs:
        (a, b), line = f["properties"]["miles_from_south_end"], LineString(flat(f["geometry"]["coordinates"])); lo, hi = max(m0, a), min(m1, b)
        if hi > lo: out += list(substring(line, (lo - a) / (b - a) * line.length, (hi - a) / (b - a) * line.length).coords)
    return out
# I-71 itself inside the two cities, where the line stops short: drawn thin, not in the plan
old = sorted((f for f in R if f["properties"].get("layer") == "stretch" and f["properties"]["cross_section"] != "farmland"), key=lambda f: f["properties"]["from_i71_mile"])
def highway(m0, m1):
    out = []
    for f in old:
        a, b = f["properties"]["from_i71_mile"], f["properties"]["to_i71_mile"]; line = LineString(flat(f["geometry"]["coordinates"])); lo, hi = max(m0, a), min(m1, b)
        if hi > lo: out += list(substring(line, (lo - a) / (b - a) * line.length, (hi - a) / (b - a) * line.length).coords)
    return out
# the plan's towns and tracks, in the order of the traffic model's own file: the first line and the two branches (work/lead/legs/net.py writes it)
NET = [l.split() for l in open(os.environ.get("NET") or os.path.join(ROOT, "work", "lead", "legs", "nets", "plan_10000.net"), encoding="utf-8")]
NAMES = [" ".join(r[4:]) for r in NET if r[0] == "H"]; TRACK = [(int(r[1]), int(r[2]), float(r[3]), float(r[4])) for r in NET if r[0] == "L"]
sys.path.insert(0, os.path.join(ROOT, "work", "lead", "north_yard")); import split
PIKE, LAST = runs[-1]["properties"]["miles_from_south_end"][1], split.YARD_MILE; MILE = {"South end": 0.0, "Cincinnati": 0.0, "North end": LAST, "Cleveland": LAST}      # Cleveland and Cincinnati: their boxes come by truck to the port at the line's end
_m = 0.0; _on = NAMES.index("South end")
for a, b, own, link in TRACK:                                   # the stops along the first line, one after the other from the south
    if own and a == _on: _m += own; MILE[NAMES[b]] = _m; _on = b
    if NAMES[_on] == "North end": break
assert abs(_m - LAST) < .6, ("the first line's stops don't add up", _m, LAST)
MILE["North end"] = LAST
BRANCH = json.load(open(os.path.join(ROOT, "work", "route-branches", "route_branches.geojson"), encoding="utf-8"))["features"]
line_of = {f["properties"]["branch"]: f for f in BRANCH if f["geometry"]["type"] == "LineString"}; on_branch = {f["properties"]["name"]: (f["properties"]["branch"], f["properties"]["miles"]) for f in BRANCH if f["properties"].get("kind") == "stop"}; join = {f["properties"]["branch"]: f["properties"]["first_line_mile"] for f in BRANCH if f["properties"].get("kind") == "join"}
def branch(name, m0, m1):
    f = line_of[name]; line = LineString(flat(f["geometry"]["coordinates"])); k = line.length / f["properties"]["miles"]
    return list(substring(line, m0 * k, m1 * k).coords)
place = {}
for n, m in MILE.items(): place[n] = first(max(0, m - .02), min(LAST, m + .02))[0]
for n, (b, m) in on_branch.items(): place[n] = branch(b, max(0, m - .02), m)[-1]
legs = []
for a, b, own, link in TRACK:
    A, B = NAMES[a], NAMES[b]
    if link: pts, road = [place[A], place[B]], "truck"                                   # inside the two big cities a truck does the last miles
    elif A in MILE and B in MILE: pts, road = first(MILE[A], MILE[B]), "first"
    else:
        name, m1 = on_branch[B]; road = "branch"
        if A in on_branch: pts = branch(name, on_branch[A][1], m1)
        else:
            j = join[name]; pts = (first(j, MILE[A])[::-1] if j < MILE[A] - .05 else first(MILE[A], PIKE) if A == "North end" else []) + branch(name, 0, m1)      # the cars to Dayton share a few miles of the first line; those to Toledo start at Cleveland's yard
    legs.append({"a": a, "b": b, "mi": round(own, 2), "road": road, "pts": back(LineString(pts))})
HUB = {n: back(LineString([place[n], place[n]]))[0] for n in NAMES}
city = [back(LineString(p)) for p in (highway(0, 26.5), highway(231.4, 248.0))]        # not in the base plan
# the loop that was dropped on December 26, 2026, and the towns that wait: only for the small map that shows what changed. From the first drawing, map/geo.json
at_ = {h["name"]: (h["lon"], h["lat"]) for h in G["hubs"]}; bits = {k: LineString(flat(G["lines"][k]["points"])) for k in ("i75", "i70", "lordstown")}
piece = lambda k, a, b: back(substring(bits[k], *sorted(bits[k].project(Point(flat([at_[n]])[0])) for n in (a, b))))
was = [piece("i75", "Cincinnati", "Toledo"), piece("i70", "Columbus", "Dayton"), piece("lordstown", "Cleveland", "Lordstown")]
wait = [[n.split(",")[0], [round(v, 3) for v in at_[n]]] for n in ("Lima", "Findlay", "Sidney, Anna", "Springfield", "Middletown", "Lordstown")]
BUSY = {NAMES[int(r[k])] for r in NET if r[0] == "F" for k in (1, 2)}          # towns that send or get boxes; the other stops are only places where strings pass
out = {"outline": G["outline"], "hubs": [{"name": n, "at": HUB[n], **({} if n in BUSY else {"quiet": 1})} for n in NAMES], "legs": legs, "cityEnds": city, "was": was, "wait": wait}
path = os.path.join(ROOT, "web", "data", "map.js")
open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_map.py. Points are [longitude, latitude].\nwindow.OHIO=" + json.dumps(out, separators=(",", ":")) + ";\n")
print("wrote web/data/map.js", os.path.getsize(path) // 1000, "kB,", len(legs), "legs,", sum(len(l["pts"]) for l in legs), "points")
