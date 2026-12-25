"""The line, as the traffic model sees it: hub names, legs, line miles, and how far any point sits from the route.

Used by make_demand.py and make_sites.py. Nothing here changes any file.
Hub names and legs are read from sim/swarm.c, so they always match the traffic model.
The route itself is Ohio DOT's mile markers (data/mileposts.csv: I-71, I-75, I-70, and the Turnpike as I-80)
and the state-owned railroad (data/state_line.json). See fetch_lines.py for the source.
"""
import csv
import heapq
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
C = open(os.path.join(ROOT, "sim", "swarm.c"), encoding="utf-8").read()
HUBS = re.findall(r'"([^"]+)"', re.search(r"HUB\[HUBS\] = \{(.*?)\};", C, re.S).group(1))
LEGS = [(HUBS[int(a)], HUBS[int(b)], float(m)) for a, b, m in
        re.findall(r"\{(\d+), (\d+), ([\d.]+)\}", re.search(r"LEG\[LEGS\] = \{(.*?)\};", C, re.S).group(1))]


def line_miles(a, b):
    """Shortest miles on the line between two hubs."""
    near, heap = {a: 0.0}, [(0.0, a)]
    while heap:
        d, h = heapq.heappop(heap)
        if h == b:
            return d
        for x, y, m in LEGS:
            for p, q in ((x, y), (y, x)):
                if p == h and d + m < near.get(q, 1e9):
                    near[q] = d + m
                    heapq.heappush(heap, (d + m, q))
    raise ValueError(f"no route from {a} to {b}")


ROADS = {}
for r in csv.DictReader(open(os.path.join(HERE, "data", "mileposts.csv"), encoding="utf-8")):
    if r["road"].startswith("I-"):
        ROADS.setdefault(r["road"], []).append((float(r["mile"]), float(r["lon"]), float(r["lat"])))
for v in ROADS.values():
    v.sort()
# Where the line uses each road, in that road's own mile markers. Outside these miles there is no line.
# I-71: from the Ohio River (0) to downtown Cleveland (247). That is my ask: the map drawn today stops at 14 and 236.
USED = {"I-71": (0, 247.5), "I-75": (10, 197), "I-80": (64, 218), "I-70": (33, 105)}
NAME = {"I-71": "I-71", "I-75": "I-75", "I-80": "Ohio Turnpike", "I-70": "I-70"}
_state = json.load(open(os.path.join(HERE, "data", "state_line.json"), encoding="utf-8"))
_state = _state["lines"] if isinstance(_state, dict) and "lines" in _state else _state
STATE = [[(float(p[0]), float(p[1])) for p in (s["points"] if isinstance(s, dict) else s)] for s in _state]


def _off(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy + 1e-12)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy), t


def nearest(lon, lat, only=None):
    """(miles off, 'I-71', mile marker or None) for the closest part of the route. only = one road, such as "I-71"."""
    kx, ky = 69.172 * math.cos(math.radians(lat)), 69.0
    px, py, best = lon * kx, lat * ky, (1e9, "", None)
    for road, pts in ROADS.items():
        if only and road != only:
            continue
        lo, hi = USED[road]
        for (m0, x0, y0), (m1, x1, y1) in zip(pts, pts[1:]):
            if m0 < lo or m1 > hi + 0.5 or m1 - m0 > 3:
                continue
            d, t = _off(px, py, x0 * kx, y0 * ky, x1 * kx, y1 * ky)
            if d < best[0]:
                best = (d, NAME[road], round(m0 + t * (m1 - m0), 1))
    for s in ([] if only else STATE):
        for (x0, y0), (x1, y1) in zip(s, s[1:]):
            d, _ = _off(px, py, x0 * kx, y0 * ky, x1 * kx, y1 * ky)
            if d < best[0]:
                best = (d, "state-owned railroad", None)
    return round(best[0], 1), best[1], best[2]


def marker(road, mile):
    """[longitude, latitude] of a mile marker."""
    return min(ROADS[road], key=lambda p: abs(p[0] - mile))[1:]


def people():
    """[(longitude, latitude, people)] for every neighborhood in Ohio, 2020 census. See boxable.py for the link."""
    with open(os.path.join(HERE, "data", "ohio_people_by_tract_2020.txt"), encoding="utf-8-sig") as h:
        return [(float(r["LONGITUDE"]), float(r["LATITUDE"]), int(r["POPULATION"])) for r in csv.DictReader(h)]


def people_within(lon, lat, miles):
    k = math.cos(math.radians(lat))
    return sum(n for x, y, n in people() if math.hypot((x - lon) * 69.172 * k, (y - lat) * 69.0) <= miles)
