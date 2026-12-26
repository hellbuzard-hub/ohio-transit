"""Puts the power strips on the new route and measures how far each grid station is from it. The strips keep their mile; only the spot on the map changes.
Run: python3 work/lead/power_own/move_points.py      Reads work/route-own/route_own.geojson. Rewrites data/strips.csv (the 45 strips that place_best.py chose; the old route had 43) and data/grid.csv."""
import csv, json, math, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); rd = lambda *p: list(csv.DictReader(open(os.path.join(*p), encoding="utf-8")))
LINE = sorted((q for q in json.load(open(os.path.join(W, "route-own", "route_own.geojson"), encoding="utf-8"))["features"] if q["geometry"]["type"] == "LineString"), key=lambda q: q["properties"]["miles_from_south_end"][0])
KX, KY = math.cos(math.radians(40.2)) * 69.17, 69.05; flat = lambda p: (p[0] * KX, p[1] * KY)                          # miles
def spot(m):
    """the point m miles from the south end"""
    q = next(q for q in LINE if m <= q["properties"]["miles_from_south_end"][1] + .06); a, b = q["properties"]["miles_from_south_end"]; P = q["geometry"]["coordinates"]; F = [flat(p) for p in P]; d = [math.dist(u, v) for u, v in zip(F, F[1:])]; want = sum(d) * min(1, max(0, (m - a) / (b - a)))
    for i, x in enumerate(d):
        if want <= x or i == len(d) - 1: t = min(1, want / x); return [P[i][j] + t * (P[i + 1][j] - P[i][j]) for j in (0, 1)]
        want -= x
def off(p):
    """miles from a point to the line, as the crow flies"""
    x, y = flat(p); best = 9e9
    for q in LINE:
        F = [flat(u) for u in q["geometry"]["coordinates"]]
        for (x0, y0), (x1, y1) in zip(F, F[1:]):
            dx, dy = x1 - x0, y1 - y0; t = min(1, max(0, ((x - x0) * dx + (y - y0) * dy) / max(1e-12, dx * dx + dy * dy))); best = min(best, math.hypot(x - x0 - t * dx, y - y0 - t * dy))
    return best
S, G = rd(H, "data", "strips.csv"), rd(H, "..", "power_route", "data", "grid.csv"); assert len(S) == 45, "these are not the 45 strips of the own-land route"; was = sum(float(g["miles_from_i71"]) for g in G)
for s in S: lon, lat = spot(float(s["i71_mile_mid"])); s["lon"], s["lat"] = f"{lon:.5f}", f"{lat:.5f}"
for g in G: g["miles_from_i71"] = f"{off((float(g['lon']), float(g['lat']))):.2f}"
for name, rows_ in (("strips.csv", S), ("grid.csv", G)):
    with open(os.path.join(H, "data", name), "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, list(rows_[0])); w.writeheader(); w.writerows(rows_)
print("from the grid stations to the line, miles:", [g["miles_from_i71"] for g in G], f"{sum(float(g['miles_from_i71']) for g in G):.1f} in all, {was:.1f} on the old route")
