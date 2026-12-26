"""How much of the first line lies so near I-71 that a battery fire on it would close the highway too, and which fire side tracks end that near.
The federal guide clears a third of a mile round a burning battery (1,640 ft, https://cameochemicals.noaa.gov/erg_guides/en/Guide_147.pdf). The ninth audit (work/auditor/read9_fire.py) found we had told only of the last 13 miles.
Flat-map distances from the drawn route (work/route-own/profile_own.csv) to the highway's centre line (work/power-engineer/data/i71_grade.csv), good to about 1%.
Run: python3 work/lead/route/fire_reach.py      Writes fire_reach.json."""
import csv, json, math, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); ZONE = 1640
line = list(csv.DictReader(open(os.path.join(W, "route-own", "profile_own.csv"), encoding="utf-8")))
road = [(float(r["lon"]), float(r["lat"])) for r in csv.DictReader(open(os.path.join(W, "power-engineer", "data", "i71_grade.csv"), encoding="utf-8"))]
xy = lambda lon, lat, lat0: (lon * 69.172 * 5280 * math.cos(math.radians(lat0)), lat * 69.0 * 5280)      # feet
def seg(p, a, b):
    ax, ay, bx, by, px, py = *a, *b, *p; dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / l2)); return math.hypot(px - ax - t * dx, py - ay - t * dy)
def near(lon, lat):
    p = xy(lon, lat, lat); best = 1e12
    for (l1, a1), (l2, a2) in zip(road, road[1:]):
        if min(abs(a1 - lat), abs(a2 - lat)) > .08 or min(abs(l1 - lon), abs(l2 - lon)) > .10: continue
        best = min(best, seg(p, xy(l1, a1, lat), xy(l2, a2, lat)))
    return best
miles, inside, own = {}, {}, []
for r in line:
    d, m, k = near(float(r["lon"]), float(r["lat"])), float(r["step_ft"] or 0) / 5280, r["part"]; miles[k] = miles.get(k, 0) + m; inside[k] = inside.get(k, 0) + (m if d < ZONE else 0)
    if k == "own land": own.append((d / 5280, m))
own.sort(); tot = sum(m for _, m in own)
def at(share):                                                                           # the distance that this share of the own-land miles lies nearer than
    run = 0
    for d, m in own:
        run += m
        if run >= share * tot: return round(d, 2)
theirs = json.load(open(os.path.join(W, "route-own", "numbers.json"), encoding="utf-8"))["fire_zone_beside_i71_mi"]["value"]; mine = sum(inside.values()); assert abs(mine - theirs) < .5, (mine, theirs)      # the route engineer's own count, made with other code
SP = json.load(open(os.path.join(W, "route-own", "data", "spurs.json"), encoding="utf-8"))["spurs"]; ends = [dict(mile=round(q["mile"], 1), kind=q["kind"], ft_from_i71=round(near(*q["end"]))) for q in SP]; close = sorted((q for q in ends if q["ft_from_i71"] < ZONE), key=lambda q: q["mile"])
R = dict(own_land_mi_from_i71=dict(a_quarter_nearer_than=at(.25), half_nearer_than=at(.5), three_quarters_nearer_than=at(.75), nine_tenths_nearer_than=at(.9)), zone_ft=ZONE, miles_within={k: round(v, 1) for k, v in inside.items()}, miles_within_all=round(mine, 1), route_engineer_counts=theirs, line_miles=round(sum(miles.values()), 1), share_of_the_line=round(theirs / sum(miles.values()), 3),
         side_tracks=len(SP), side_tracks_that_end_clear=len(SP) - len(close), side_tracks_that_end_too_near=close, own_land_too_near=[q for q in close if q["kind"] != "middle"])
json.dump(R, open(os.path.join(H, "fire_reach.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(json.dumps(R, indent=1))
