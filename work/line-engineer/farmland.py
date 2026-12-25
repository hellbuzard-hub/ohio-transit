"""Designs the farmland stretch round Columbus: a grade line, the earth to move, and what happens at every road, railroad and stream it meets.

Run: python3 work/line-engineer/farmland.py       Needs numpy, data/bypass_line.json, bypass_crossings.csv (bypass.py) and bypass_ground.csv (fetch_ground.py).
Writes: farmland_crossings.csv (one row per crossing, with the fix) and data/farmland_profile.csv. Good to about half a mile sideways.

Rule for roads (my design): the line never meets a road at its own level.
  line over   busy four-lane roads (I-70, US 23, US 33, State Route 161) and railroads: the line climbs over
  road over   every other public road that stays open: a new road bridge, 23 ft 4 in clear above the rail, which is more than Ohio law asks (21 ft)
  closed      a small road (under 500 vehicles a day by the state's count) with another crossing left open within 0.7 mile: joined to it by a side road
"""
import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda n: os.path.join(HERE, "data", n)
MAX_GRADE = 0.02                                       # my design; the car can hold 30 mph on 3%, so 2% leaves room
CLEAR_FT, BEAM_FT = 23 + 4 / 12, 5                     # clear height over the rail; depth of a road bridge's beams and deck (guess)
OVER_ROAD_FT = 17 + 5 + 2                              # rail height over a road the line crosses: 17 ft clear, 5 ft of beams, 2 ft of deck and rail
OVER_RAIL_FT = 23 + 4 / 12 + 5 + 2
BED_FT, SLOPE = 44, 2                                  # top width of the bank for two tracks 20 ft apart with shoulders; side slope 2 across for 1 up

G = np.array([[float(r["route_mile"]), float(r["ground_ft"])] for r in csv.DictReader(open(D("bypass_ground.csv")))])
MILES = G[:, 0]
X = list(csv.DictReader(open(D("bypass_crossings.csv"), encoding="utf-8")))
TOTAL = json.load(open(D("bypass_line.json")))["miles"]


def crossings():
    rows = []
    for r in X:
        m, name = float(r["route_mile"]), " ".join(w for w in r["name"].split() if w != "None") or "old railroad bed, no owner on record"
        cars = float(r["vehicles_a_day"]) if r["vehicles_a_day"] else None
        lanes = int(float(r["lanes"])) if r["lanes"] else 2
        if r["what"] == "road" and r["type"] == "IR" and "71" in name:
            continue                                     # the two ends, priced as flyovers out of the middle
        rows.append({"route_mile": m, "what": r["what"], "name": name, "lanes": lanes if r["what"] == "road" else "", "vehicles_a_day": "" if cars is None else int(cars), "fix": "", "kind": r["type"]})
    roads = [r for r in rows if r["what"] == "road"]
    for r in rows:
        if r["what"] == "railroad":
            r["fix"] = "line over"
        elif r["what"] == "stream":
            named = r["name"] not in ("unnamed",)
            r["fix"] = "bridge" if named else "culvert"
        elif r["lanes"] >= 4 and (r["kind"] == "IR" or r["name"].startswith(("US 23", "US 33", "SR 161"))):
            r["fix"] = "line over"
        else:
            r["fix"] = "road over"
    for r in sorted(roads, key=lambda r: r["vehicles_a_day"] if r["vehicles_a_day"] != "" else 499):
        cars = 499 if r["vehicles_a_day"] == "" else r["vehicles_a_day"]
        if r["fix"] == "road over" and r["kind"] in ("TR", "CR", "MR") and cars < 500:
            if any(o is not r and o["fix"] != "closed" and abs(o["route_mile"] - r["route_mile"]) <= 0.7 for o in roads):
                r["fix"] = "closed"
    return rows


def grade_line(rows):
    """Smooth the ground over about half a mile, lift it over roads and railroads the line crosses, and keep every slope within MAX_GRADE."""
    step = 528.0
    k = np.exp(-0.5 * (np.arange(-15, 16) / 2.5) ** 2)
    k /= k.sum()
    pad = np.pad(G[:, 1], 15, mode="edge")
    line = np.convolve(pad, k, "valid") + 2.5              # rail about 2 to 3 ft above the fields, so it drains
    at = lambda m: int(np.argmin(abs(MILES - m)))
    need = np.full(len(MILES), -1e9)
    for r in rows:
        if r["fix"] == "line over":
            need[at(r["route_mile"])] = G[at(r["route_mile"]), 1] + (OVER_RAIL_FT if r["what"] == "railroad" else OVER_ROAD_FT)
        if r["what"] == "stream" and r["fix"] == "bridge":
            need[at(r["route_mile"])] = max(need[at(r["route_mile"])], G[at(r["route_mile"]), 1] + 10)
    line = np.maximum(line, need)
    for _ in range(400):                                  # raise the low neighbor until no step is steeper than allowed
        up = np.maximum(line, np.maximum(np.r_[line[1:], -1e9], np.r_[-1e9, line[:-1]]) - MAX_GRADE * step)
        if np.allclose(up, line):
            break
        line = up
    return line


VIADUCT_OVER_FT = 28                                   # a bank taller than this is built as a bridge on legs instead


def earth(line):
    """Cubic yards to dig, cubic yards to fill, height of the bank at each point, feet of long bridge."""
    h = line - 2.5 - G[:, 1]                              # bank (+) or cut (-) at the bed
    area = lambda d: BED_FT * d + SLOPE * d * d
    tall = h > VIADUCT_OVER_FT
    bank = np.where(tall, 0, np.maximum(h, 0))
    return float(area(np.maximum(-h, 0)).sum() * 528 / 27), float(area(bank).sum() * 528 / 27), h, float(tall.sum() * 528)


if __name__ == "__main__":
    rows = crossings()
    line = grade_line(rows)
    cut, fill, h, viaduct = earth(line)
    with open(os.path.join(HERE, "farmland_crossings.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["route_mile", "what", "name", "lanes", "vehicles_a_day", "fix"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    with open(D("farmland_profile.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["route_mile", "ground_ft", "rail_ft"])
        w.writerows([[f"{a:.1f}", f"{b:.1f}", f"{c:.1f}"] for a, b, c in zip(MILES, G[:, 1], line)])
    n = {}
    for r in rows:
        n[(r["what"], r["fix"])] = n.get((r["what"], r["fix"]), 0) + 1
    print(f"{TOTAL:.1f} miles; " + ", ".join(f"{k[0]} {k[1]}: {v}" for k, v in sorted(n.items())))
    print("line over:", "; ".join(f"{r['route_mile']} {r['name'][:26]}" for r in rows if r["fix"] == "line over"))
    print(f"dig {cut / 1e6:.2f} million cubic yards, fill {fill / 1e6:.2f} million: {(cut + fill) / TOTAL / 1000:.0f} thousand a mile; deepest cut {-h.min():.0f} ft, highest point over the ground {h.max():.0f} ft")
    tall = [f"{m:.1f} ({v:.0f} ft)" for m, v in zip(MILES, h) if v > VIADUCT_OVER_FT]
    print(f"long bridges where the bank would pass {VIADUCT_OVER_FT} ft: {viaduct:,.0f} ft in all, at route miles", ", ".join(tall))
    print(f"steepest slope {100 * abs(np.diff(line)).max() / 528:.2f}%; share of the way within 5 ft of the ground {np.mean(abs(h) < 5):.0%}")
