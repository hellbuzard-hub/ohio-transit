"""How steep is the first line? Measured on the drawn route, by part. Run: python3 work/lead/worries/steep.py
Reads the final heights (work/route-own/profile_own.csv, every tenth of a mile) and, to compare, the old route in the middle of I-71 (work/lead/power_route/data/i71_grade.csv). Writes steep.json."""
import csv, json, os
from itertools import groupby
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, ".."); W = os.path.join(L, ".."); rd = lambda *p: list(csv.DictReader(open(os.path.join(*p), encoding="utf-8")))
def look(R):
    q = [(abs(float(r["grade_pct"])), float(r["mile"])) for r in R]; top = max(q); return dict(miles=round(len(q) / 10, 1), steepest=round(top[0], 2), at_route_mile=top[1], miles_over_2=round(sum(x > 2 for x, _ in q) / 10, 1))
def climb(R): z = [float(r["height_m"]) / .3048 for r in R]; return dict(up_going_north_ft=round(sum(max(0, b - a) for a, b in zip(z, z[1:]))), down_ft=round(sum(max(0, a - b) for a, b in zip(z, z[1:]))))
OLD = rd(L, "power_route", "data", "i71_grade.csv"); z = [float(r["height_m"]) / .3048 for r in OLD]
for r, a, b in zip(OLD, z, z[1:] + z[-1:]): r["grade_pct"] = 100 * (b - a) / 528
NEW = rd(W, "route-own", "profile_own.csv"); parts = {}
for k, g in groupby(NEW, key=lambda r: r["part"]): parts.setdefault(k, []).extend(g)
R = {"in the middle of I-71": look(OLD) | climb(OLD), "the drawn route": look(NEW) | climb(NEW), "parts": {k: look(g) for k, g in parts.items()}}
json.dump(R, open(os.path.join(H, "steep.json"), "w"), indent=1); print(json.dumps(R, indent=1))
