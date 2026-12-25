"""Moves the power engineer's sums onto the route the line engineer chose, and onto the settled car.

The power engineer laid the strips along I-71 from Cincinnati to Cleveland. The chosen line starts by Mason (I-71 mile 26.5), leaves I-71 at
mile 94.8, runs 66.5 miles through farmland past Rickenbacker and Intel, comes back at mile 139.2 and ends at mile 231.4: 227 miles in all.
This copies that engineer's scripts here, changes only what the route and the car change, and builds the new height, weather and grid files.

Run, from the project folder:
  python3 work/lead/power_route/setup.py                copies and changes the scripts, seconds
  python3 work/lead/power_route/place_strips.py         finds the fewest strips that work, a few minutes
  python3 work/lead/power_route/run_all.py              every strip, connection and cable cut in turn, 3 at a time
  python3 work/lead/power_route/finish.py               heat, prices, numbers.json and the map file
Miles in this folder are route miles: 0 by Mason, 227 by North Royalton.
"""
import csv, json, math, os, shutil
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", ".."); PE = os.path.join(ROOT, "work", "power-engineer"); LE = os.path.join(ROOT, "work", "line-engineer")
os.makedirs(os.path.join(HERE, "data"), exist_ok=True); os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
S = json.load(open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8"))
SOUTH, LEAVES, BACK, NORTH, FARM = 26.5, 94.8, 139.2, 231.4, 66.5
END = round(LEAVES - SOUTH + FARM + NORTH - BACK, 1)
route = lambda m: m - SOUTH if m <= LEAVES else LEAVES - SOUTH + (m - LEAVES) / (BACK - LEAVES) * FARM if m < BACK else LEAVES - SOUTH + FARM + m - BACK
CAR = 38000     # lb. The settled car is 31,616, at most 35,317. The strips are sized for the target's own limit, so the car may still grow


def patch(name, changes):
    s = open(os.path.join(PE, name), encoding="utf-8").read()
    for a, b in changes:
        assert s.count(a) >= 1, (name, a[:80])
        s = s.replace(a, b)
    open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n").write(s)


# heights: I-71 as the power engineer cleaned it, farmland as the line engineer graded it
old = list(csv.DictReader(open(os.path.join(PE, "data", "i71_grade.csv"))))
I = {k: np.array([float(r[k]) for r in old]) for k in ("mile", "lon", "lat", "height_m")}
farm = np.array([[float(r["route_mile"]), float(r["rail_ft"]) * 0.3048] for r in csv.DictReader(open(os.path.join(LE, "data", "farmland_profile.csv")))])
line = np.array(json.load(open(os.path.join(LE, "data", "bypass_line.json")))["points"])
x = np.round(np.arange(0, END + 0.05, 0.1), 1); lon, lat, z = (np.zeros(len(x)) for _ in range(3)); on_farm = (x > LEAVES - SOUTH) & (x < LEAVES - SOUTH + FARM)
mile = np.where(x <= LEAVES - SOUTH, x + SOUTH, x - (LEAVES - SOUTH) - FARM + BACK)
for out, key, col in ((lon, "lon", 1), (lat, "lat", 2)):
    out[~on_farm] = np.interp(mile[~on_farm], I["mile"], I[key]); out[on_farm] = np.interp(x[on_farm] - (LEAVES - SOUTH), line[:, 0], line[:, col])
z[~on_farm] = np.interp(mile[~on_farm], I["mile"], I["height_m"]); z[on_farm] = np.interp(x[on_farm] - (LEAVES - SOUTH), farm[:, 0], farm[:, 1])
seams = [round(float(z[i + 1] - z[i]), 1) for i in np.flatnonzero(np.diff(on_farm.astype(int)) != 0)]
STEP = 160.9344; g = np.clip(np.diff(np.convolve(np.pad(z, 1, mode="edge"), np.ones(3) / 3, "valid")) / STEP, -0.04, 0.04); height = np.r_[z[0], z[0] + np.cumsum(g * STEP)]
head = np.degrees(np.arctan2(np.gradient(lon) * math.cos(math.radians(40.2)), np.gradient(lat))) % 360
with open(os.path.join(HERE, "data", "i71_grade.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["mile", "lon", "lat", "height_m", "grade_pct", "heading_deg"])
    for i in range(len(x)): w.writerow([f"{x[i]:.1f}", f"{lon[i]:.6f}", f"{lat[i]:.6f}", f"{height[i]:.1f}", f"{100 * g[min(i, len(g) - 1)]:.2f}", f"{head[i]:.0f}"])

# weather: the same five spots, at their place along the route
with open(os.path.join(PE, "data", "weather_jan.csv")) as a, open(os.path.join(HERE, "data", "weather_jan.csv"), "w", newline="") as b:
    r = csv.DictReader(a); w = csv.DictWriter(b, r.fieldnames); w.writeheader()
    for q in r: q["i71_mile"] = round(route(float(q["i71_mile"])), 1); w.writerow(q)

# grid connections: big stations on the OpenStreetMap record near this route
osm = "https://www.openstreetmap.org/way/"
GRID = [(route(28.3), "unnamed 138 kV station near Mason", 138, "not shown on the map", 1.44, "32252610"), (20.4, "Clinton", 345, "not shown on the map", 7.43, "36923781"), (route(67.1), "Fayette (Jeffersonville)", "345/138", "AES Ohio", 0.23, "1434505579"),
        (75.7, "Harrison (near Rickenbacker)", 138, "American Electric Power", 0.68, "37022254"), (104.9, "Kirk (near Intel)", "345/138", "not shown on the map", 0.71, "104146297"), (116.3, "Green Chapel (Intel)", 138, "American Electric Power", 0.1, "1428181266"),
        (route(144.5), "unnamed 138 kV station, Morrow County", 138, "not shown on the map", 2.1, "334621730"), (route(174.7), "unnamed 138 kV station near Mansfield", 138, "not shown on the map", 2.2, "339129223"),
        (route(210.0), "Seville", "138/69", "FirstEnergy", 0.43, "287991890"), (route(230.8), "unnamed 138 kV station near Brunswick", 138, "FirstEnergy", 0.07, "393543026")]
raw = {str(e["id"]): (e.get("center") or e) for e in json.load(open(os.path.join(PE, "data", "substations_raw.json"), encoding="utf-8"))["elements"]}
with open(os.path.join(HERE, "data", "grid.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["i71_mile", "station", "kv", "utility", "miles_from_i71", "lon", "lat", "source"])
    for m, name, kv, who, off, i in GRID: w.writerow([round(m, 1), name, kv, who, off, round(raw[i]["lon"], 5), round(raw[i]["lat"], 5), osm + i])

hubs = {"Cincinnati": 0.5, "Jeffersonville": round(route(67.0), 1), "Columbus South": round(LEAVES - SOUTH + 11.5, 1), "Columbus North": round(LEAVES - SOUTH + 46.3, 1), "Mansfield": round(route(173.0), 1), "Cleveland": END - 0.5}
patch("common.py", [('"car_lb": 45680,', f'"car_lb": {CAR},'),
                    ('HUBS = {"Cincinnati": 3.0, "Jeffersonville": 65.0, "Columbus South": 103.0, "Columbus North": 119.0,\n        "Mansfield": 174.0, "Cleveland": 246.0}', f"HUBS = {hubs}")])
patch("place_strips.py", [("A, B = 2.0, 247.0 ", f"A, B = 0.0, {END} "), ("import common as c\n", "import common as c\nimport sys\n"),
                          ("for length, first in ((2.0, 46), (3.0, 33)):", "for length, first in ((2.0, int(sys.argv[1]) if len(sys.argv) > 1 else 34),):")])
patch("traffic.py", [("cars += [(t, 3.0, 246.0, True, False, True), (t, 246.0, 3.0, True, False, True)]", f"cars += [(t, 0.5, {END - 0.5}, True, False, True), (t, {END - 0.5}, 0.5, True, False, True)]")])
shutil.copy(os.path.join(PE, "power_sim.py"), HERE)
patch("cable.py", [("243", f"{END:.0f}")])
# prices were for 6 MW strip stations and 30 MW connections at 6,000 boxes a day. Bigger ones by the power engineer's own rule for coolers:
# cost grows with size to the 0.6 power, 0.8 for the high price (guess)
patch("costs.py", [("load = lambda f:", "BOXES, STATION_MW, GRID_MW = 10000, 10, 50               # what run_all.py tested\nbigger = lambda price, times: tuple(round(x * times ** e, 2) for x, e in zip(price, (0.6, 0.6, 0.8)))\nload = lambda f:"),
    ('("Grid connections, 30 MW each", len(GRID), "each", (8.49, 11.2, 18.3), f"low {FRA}, likely and high {YARD}")', '(f"Grid connections, {GRID_MW} MW each", len(GRID), "each", bigger((8.49, 11.2, 18.3), GRID_MW / 30), f"30 MW: low {FRA}, likely and high {YARD}. Made bigger by the six-tenths rule (guess)")'),
    ('(f"Strip stations: transformer, rectifiers, switches, 6 MW", N_STRIP, "each", (1.45, 4.2, 12.25), f"low {TWIN} (small, 2012), high {LA}, likely: guess, the middle")', '(f"Strip stations: transformer, rectifiers, switches, {STATION_MW} MW", N_STRIP, "each", bigger((1.45, 4.2, 12.25), STATION_MW / 6), f"6 MW: low {TWIN} (small, 2012), high {LA}, likely: guess, the middle. Made bigger by the six-tenths rule (guess)")'),
    ('("Rectifiers at the grid connections, 30 MW each", len(GRID), "each", (6, 15, 30),', '(f"Rectifiers at the grid connections, {GRID_MW} MW each", len(GRID), "each", (0.2 * GRID_MW, 0.5 * GRID_MW, 1.0 * GRID_MW),'),
    ('N_STRIP, "each", (0.7, 2.1, 6.1), "guess: half a strip station")', 'N_STRIP, "each", bigger((0.7, 2.1, 6.1), STATION_MW / 6), "guess: half a strip station")'),
    ("boxes = 6000 * DAYS", "boxes = BOXES * DAYS"), ("a year at 6,000 boxes a day", "a year at {BOXES:,} boxes a day"), ("round(6000 * y / save, -2)", "round(BOXES * y / save, -2)"), ("{6000 * y / save:,.0f}", "{BOXES * y / save:,.0f}"),
    ("6,000 boxes a day in January", "10,000 boxes a day in January"),
    ("MILES, STRIPS = 243,", f"MILES, STRIPS = {END:.0f},"), ('os.path.join(c.HERE, "..", "..", "spec")', 'os.path.join(c.HERE, "..", "..", "..", "spec")')])
print(f"route: {END} miles, {len(x)} points. Height steps where the two files meet: {seams} m")
print(f"steepest: {abs(g).max():.1%}, on farmland {abs(g[on_farm[:-1]]).max():.1%}. Climbs {np.clip(np.diff(height), 0, None).sum():.0f} m going north, {np.clip(-np.diff(height), 0, None).sum():.0f} m going south")
print("hubs, route miles:", hubs); print("grid connections:", [round(q[0], 1) for q in GRID])
print("settled car", S["car_lb"]["value"], "lb; sized for", CAR)
