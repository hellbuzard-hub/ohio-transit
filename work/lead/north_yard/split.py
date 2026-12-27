"""The drawn first line, cut at Cleveland's yard, true mile 219.74. Since December 26, 2026 the first line ends there; the last 7.6 miles, in the middle of I-71 up to the Turnpike, are built with the branch to Toledo (shorter.py, tail.py).
Every map of ours reads the route through here, so all of them show the same thing. The route itself, work/route-own/route_own.geojson, stays as the line engineer drew it.
  features()  its features, with the piece that holds the yard cut in two. The pieces after the yard say base_plan False and branch "Cleveland to Toledo". The end of the line is moved to the yard
  tail()      the track from the yard to the Turnpike, as one list of points
Run: python3 work/lead/north_yard/split.py     It prints a check and writes nothing."""
import json, math, os
HS = os.path.dirname(os.path.abspath(__file__)); _j = lambda *p: json.load(open(os.path.join(HS, "..", "..", *p), encoding="utf-8")); _Y = next(q for q in _j("lead", "north_yard", "yards_check.json") if q["yard"] == "North end")
YARD_MILE, YARD_AT = _Y["true_mile"], _Y["lon_lat"]; BRANCH, NAME = "Cleveland to Toledo", "Cleveland's yard, in Medina County (Cleveland)"
far = lambda p, q: math.hypot((p[0] - q[0]) * math.cos(math.radians(41.2)), p[1] - q[1]) * 69.05
def _cut(pts, k):
    """two parts of a line, at the share k of its length"""
    d = [far(a, b) for a, b in zip(pts, pts[1:])]; want, i = k * sum(d), 0
    while want > d[i]: want -= d[i]; i += 1
    f = want / d[i]; p = [pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1])]; return pts[:i + 1] + [p], [p] + pts[i + 1:]
def features():
    out = []
    for f in _j("route-own", "route_own.geojson")["features"]:
        p, g = f["properties"], f["geometry"]; m = p.get("miles_from_south_end")
        if g["type"] == "Point" and str(p.get("name")).startswith("North end"): f = dict(f, properties=dict(p, name=NAME, miles_from_south_end=YARD_MILE), geometry=dict(g, coordinates=list(YARD_AT)))
        if g["type"] != "LineString" or m[1] <= YARD_MILE: out.append(f); continue
        late = lambda q, a, b, **more: dict(f, properties=dict(p, base_plan=False, branch=BRANCH, miles_from_south_end=[a, b], **more), geometry=dict(g, coordinates=q))
        if m[0] >= YARD_MILE: out.append(late(g["coordinates"], *m)); continue
        k = (YARD_MILE - m[0]) / (m[1] - m[0]); a, b = _cut(g["coordinates"], k); post = round(p["from_i71_mile"] + k * (p["to_i71_mile"] - p["from_i71_mile"]), 2)      # the highway's own mile marker at the yard
        out += [dict(f, properties=dict(p, miles_from_south_end=[m[0], YARD_MILE], to_i71_mile=post, miles=round(YARD_MILE - m[0], 2)), geometry=dict(g, coordinates=a)), late(b, YARD_MILE, m[1], from_i71_mile=post, miles=round(m[1] - YARD_MILE, 2))]
    return out
def middle():
    """miles in the middle of I-71: the first line's, up to the yard, and the branch's after it"""
    q = [f["properties"] for f in features() if str(f["properties"].get("cross_section")).endswith("middle")]; n = lambda late: round(sum(p["miles_from_south_end"][1] - p["miles_from_south_end"][0] for p in q if (p.get("branch") == BRANCH) == late), 1); return n(False), n(True)
def tail():
    q = sorted((f for f in features() if f["properties"].get("branch") == BRANCH), key=lambda f: f["properties"]["miles_from_south_end"][0]); return q[0]["geometry"]["coordinates"] + [p for f in q[1:] for p in f["geometry"]["coordinates"][1:]]
if __name__ == "__main__":
    t = tail(); print(f"the last miles: {len(t)} points, {sum(far(a, b) for a, b in zip(t, t[1:])):.2f} miles, from {[round(v, 5) for v in t[0]]} to {t[-1]}; the yard stands at {YARD_AT}, {far(t[0], YARD_AT) * 5280:.0f} ft from the cut. In the middle of I-71: {middle()[0]} miles before the yard, {middle()[1]} after it")
