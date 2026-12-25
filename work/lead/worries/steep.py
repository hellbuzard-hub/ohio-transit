"""How steep is each route? The report first said "2%" for own land beside I-71. That is true of the 145 miles on our own land, not of the last 13, which stay in the middle.
Run: python3 work/lead/worries/steep.py    Reads the measured heights (work/lead/power_route/data/i71_grade.csv, every tenth of a mile). Writes steep.json."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, ".."); W = os.path.join(L, "..")
rows = list(csv.DictReader(open(os.path.join(L, "power_route", "data", "i71_grade.csv")))); z = [float(r["height_m"]) * 3.28084 for r in rows]; mile = [float(r["mile"]) for r in rows]
s = [100 * (b - a) / 528 for a, b in zip(z, z[1:])] + [0.0]
LAST = 218 - 139.2 + 134.8                                                                       # I-71 mile 218 as a route mile, same rule as own_land.py
PART = {"river bridge": (7.7, 9.6), "farmland round Columbus": (68.3, 134.8), "last miles, in the middle": (LAST, 999)}
def look(a, b):
    q = [(abs(x), m) for x, m in zip(s, mile) if a <= m < b]; top = max(q); return dict(miles=round(len(q) / 10, 1), steepest=round(top[0], 2), at_route_mile=top[1], miles_over_2=round(sum(x > 2 for x, _ in q) / 10, 1))
whole = look(0, 999); keep = {k: look(*v) for k, v in PART.items()}; own = json.load(open(os.path.join(H, "own_land.json")))["east, 2.0%"]
spots = json.load(open(os.path.join(W, "traffic-new", "traffic_new.json"), encoding="utf-8")).get("rule")
R = {"in the middle of I-71": whole, "own land beside it": dict(steepest=max([own["steepest"][0]] + [k["steepest"] for k in keep.values()]), miles_over_2=round(sum(k["miles_over_2"] for k in keep.values()), 1), on_our_own_land=max(own["steepest"])), "parts that stay as they are": keep}
json.dump(R, open(os.path.join(H, "steep.json"), "w"), indent=1); print(json.dumps(R, indent=1)); print("30 mph spots:", json.dumps(spots)[:900])
