"""Shared map sums: where a point falls along I-71, and whether it is inside Ohio."""
import csv, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
MI_PER_DEG = 69.055                      # miles in one degree of latitude
COS = math.cos(math.radians(40.2))       # Ohio's middle latitude; flat-map error under 1% across the state


def xy(lon, lat):
    return lon * MI_PER_DEG * COS, lat * MI_PER_DEG


def miles(lon1, lat1, lon2, lat2):
    """Great-circle miles between two points."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(a))


def load_i71():
    """Ohio DOT mile markers on I-71, mile 0 at the Ohio River. Made by fetch_mileposts.py."""
    with open(os.path.join(HERE, "i71_mileposts.csv"), encoding="utf-8") as h:
        return [(float(r["mile"]),) + xy(float(r["lon"]), float(r["lat"])) for r in csv.DictReader(h)]


def nearest_on_i71(line, lon, lat):
    """Returns (mile marker, miles off the highway), measuring to the line drawn through the mile markers."""
    px, py = xy(lon, lat)
    best = (1e9, None)
    for (m1, x1, y1), (m2, x2, y2) in zip(line, line[1:]):
        dx, dy = x2 - x1, y2 - y1
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
        if d < best[0]:
            best = (d, m1 + t * (m2 - m1))
    return best[1], best[0]


def ohio_outline():
    """The project's own outline of Ohio, from map/geo.json."""
    with open(os.path.join(ROOT, "map", "geo.json"), encoding="utf-8") as h:
        return json.load(h)["outline"]


def inside(poly, lon, lat):
    """Ray-casting test: is the point inside the outline?"""
    hit = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit
