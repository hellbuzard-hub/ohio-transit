"""The first line closes 51 small roads. Does that leave any home with no way out? The same test the branches got (work/route-branches/cut_off.py), run on the first line.
Run: python3 work/lead/cutoff/first_line.py       No network, about a minute. Writes first_line.json: the groups of homes cut off, and the fewest roads to keep open.
Data: roads from Ohio DOT's road inventory and buildings from USA Structures, as fetched by work/route-own/fetch_map.py; crossings from work/route-own/crossings_own.csv."""
import csv, json, os, sys, time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..", ".."); sys.path.insert(0, os.path.join(W, "route-branches")); import cut_off as C, geo
O = lambda n: os.path.join(W, "route-own", "data", n); t0 = time.time()
class Frame:
    kx = 69.172 * np.cos(np.radians(40.3)); xy = geo.Flat.xy; ll = geo.Flat.ll; pts = geo.Flat.pts
class Land:
    def __init__(self):
        self.F = Frame(); z = np.load(O("homes.npz")); self.hx, self.hy = self.F.xy(z["lon"], z["lat"]); self.home = z["home"]; seen, self.roads = set(), []
        for f in ("roads.json", "roads_farm.json"):
            for x in json.load(open(O(f))):
                k = (x[0], tuple(map(tuple, x[7][0][:2])) if x[7] else 0, sum(map(len, x[7])))
                if k not in seen: seen.add(k); self.roads.append(x)
C.D = lambda n: O("line.json") if n.startswith("line_") else os.path.join(H, n); C.NAME = {**C.NAME, "first": "First line"}
X = [dict(id=i, mile=float(r["miles_from_south_end"]), name=r["name"], what=r["what"], fix=r["fix"], lon=float(r["lon"]), lat=float(r["lat"])) for i, r in enumerate(csv.DictReader(open(os.path.join(W, "route-own", "crossings_own.csv"))))]
L = Land(); print(len(L.roads), "roads,", int(L.home.sum()), "homes read"); cut, keep = C.test("first", X, L); json.dump(dict(cut_off=cut, keep_open=keep, closed=sum(x["fix"] == "closed" for x in X)), open(os.path.join(H, "first_line.json"), "w"), indent=0); print(f"{time.time() - t0:.0f} s")
# what it costs to keep those roads open: a road bridge over the line instead of a side road, by the rule and the unit prices of work/route-own/price_own.py (function under) and work/line-engineer/costs.py
import contextlib, io
sys.path.insert(0, os.path.join(W, "line-engineer")); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import costs, farmland as FL
ROAD_H = FL.CLEAR_FT + FL.BEAM_FT + 2.5; rows = list(csv.DictReader(open(os.path.join(W, "route-own", "crossings_own.csv")))); add = []
for v, k in zip(costs.V, (.2, 1, 2)):
    s = 0.0
    for q in keep:
        dz = float(rows[q["id"]]["rail_above_ground_ft"] or 0); up = max(120, FL.BED_FT + 4 * max(0, -dz) + 30) * 36 * v["bridge"] + 56000 * max(0, (ROAD_H + dz - 2.5) / ROAD_H) ** 2.5 * v["move_earth"] + 1500 / 5280 * v["local_road"]; s += up - .25 * v["local_road"] * k
    add.append(round(s, 1) if s < 1000 else round(s / 1e6, 1))
R = json.load(open(os.path.join(H, "first_line.json"))); R.update(homes_saved=sum(q["homes"] for q in cut if q["homes"] >= 5), add_musd=add); json.dump(R, open(os.path.join(H, "first_line.json"), "w"), indent=0); print("keeping", len(keep), "roads open costs", add, "million dollars more (low, middle, high), for", R["homes_saved"], "homes")
