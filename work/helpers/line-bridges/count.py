"""Counts the bridges over I-71 by height from bridges.csv. Run from the project root: python3 work/helpers/line-bridges/count.py"""
import csv, os
rows = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridges.csv"), encoding="utf-8")))
main = [r for r in rows if "main lanes" in r["passes_over"]]
have = [r for r in main if r["lowest_height_ft"]]
h = lambda r: float(r["lowest_height_ft"])
mi = lambda r: float(r["i71_mile"])
ftin = lambda x: f"{int(x)} ft {round((x % 1) * 12)} in"
print(f"bridges over I-71's main lanes: {len(main)}; with a recorded height: {len(have)}; without: {len(main) - len(have)}")
need = {"box top on slab track, no spare room, 64 in floor": (7 + 64 + 114) / 12, "same with 6 in to spare": (7 + 64 + 114 + 6) / 12, "16 ft road rule": 16.0,
        "same car with a 46 in floor, 6 in to spare": (7 + 46 + 114 + 6) / 12, "Ohio's 21 ft above the rail, on slab track": 21 + 7 / 12, "23 ft national rail figure, above the rail, on slab track": 23 + 7 / 12}
for k, v in need.items():
    low = [r for r in have if h(r) < v]
    print(f"  under {ftin(v):>11} ({k}): {len(low):3d} bridges, {sum(r['open_country'] == 'yes' for r in low)} of them in open country")
print("lowest ten:")
for r in sorted(have, key=h)[:10]: print(f"  {h(r):5.2f} ft  mile {mi(r):6.1f}  {r['county']}  {r['on_top'].strip()}  ({r['kind']}, built {r['year_built']})")
low = [r for r in have if h(r) < need["same with 6 in to spare"]]
print("too low for today's car, by stretch of I-71:")
for a, b, n in ((0, 20, "Cincinnati"), (20, 95, "Cincinnati to Columbus"), (95, 125, "Columbus"), (125, 220, "Columbus to Medina"), (220, 250, "Cleveland")):
    s = [r for r in have if a <= mi(r) < b]; print(f"  miles {a}-{b} {n}: {sum(r in low for r in s)} of {len(s)}, lowest {min(map(h, s)):.2f} ft")
print("bridges too low, by height of the car's floor above the rail (slab track 7 in, box 114 in, 6 in to spare):")
for f in (64, 60, 56, 52, 50, 48, 46, 44, 42): print(f"  floor {f} in: needs {ftin((7 + f + 114 + 6) / 12):>11}, too low: {sum(h(r) < (7 + f + 114 + 6) / 12 for r in have):3d}")
