"""Where the 3,530 loading stands would have to be, town by town, and how much track and ground they take. Nobody had asked that: the 3D and the route show one yard of 14 stands at each stop.
From the plan's own simulated days at 10,000 boxes a day (branch_day.py, 24 ordinary days, no box moved out of the rush), the same runs the bill counts its stands from. A row is 8 stands on about 470 ft of siding (work/port-engineer).
Run: python3 work/lead/legs/stands.py     Under 2 seconds. Writes stands.json."""
import json, os, sys
sys.dont_write_bytecode = True; HS = os.path.dirname(os.path.abspath(__file__)); LOADJ = json.load(open(os.path.join(HS, "plan_load.json"), encoding="utf-8"))["10000"]; tot, days = {}, 0
DAYS_ = os.path.join(HS, "plan_days.jsonl")
if not os.path.exists(DAYS_): sys.exit("The simulated days are not here (they are not kept in the repository). Run python3 work/lead/legs/branch_day.py first; it takes some minutes.")
for l in open(DAYS_, encoding="utf-8"):
    q = json.loads(l); k = q["k"].split("|")
    if not k[0].startswith("plan_10000:") or "rush=1" not in k or f"fleet={LOADJ['working']}" not in k or "blockh" in q["k"] or "blocka" in q["k"] or "hubs" not in q["v"]: continue
    if not {f"seed={s}" for s in range(11, 35)} & set(k): continue
    days += 1
    for t, h in q["v"]["hubs"].items(): tot[t] = tot.get(t, 0) + h[0]
assert days, "no such days"; each = {t: v / days / .85 for t, v in tot.items() if v}; add = sum(each.values()); off = add / LOADJ["stands"] - 1                    # the day model lets a town's ports help each other; .85 as in branch_day.py
print(f"{days} days; the towns add to {add:.0f} stands, the bill counts {LOADJ['stands']} ({off:+.1%})"); assert abs(off) < .03, off
ROW_FT, WIDE_FT, ACRE_USD = 470, (150, 220, 300), (40e3, 120e3, 300e3)        # siding for a row of 8: the port engineer's. Ground across: track, aisle, stands, a 60 ft hall and a truck court (guess). Price of an acre at a city's edge (guess)
out = {t: dict(stands=int(round(v, -1)), rows=round(v / 8), siding_miles=round(v / 8 * ROW_FT / 5280, 1)) for t, v in sorted(each.items(), key=lambda q: -q[1])}; acres = [LOADJ["stands"] / 8 * ROW_FT * w / 43560 for w in WIDE_FT]
for t, o in out.items(): print(f"  {t:18s}{o['stands']:6d} stands {o['rows']:5d} rows {o['siding_miles']:6.1f} miles of siding")
print(f"  ground under all of them: {acres[1]:,.0f} acres ({acres[0]:,.0f} to {acres[2]:,.0f}), about ${acres[1] * ACRE_USD[1] / 1e6:,.0f} million (${acres[0] * ACRE_USD[0] / 1e6:,.0f} to ${acres[2] * ACRE_USD[2] / 1e6:,.0f}), all guesses. Not in the bill: at a plant it is the plant's own yard")
json.dump({"towns": out, "all": LOADJ["stands"], "acres": [int(round(a, -1)) for a in acres], "land_musd": [int(round(a * u / 1e6, -1)) for a, u in zip(acres, ACRE_USD)], "days": days}, open(os.path.join(HS, "stands.json"), "w", encoding="utf-8", newline="\n"), indent=1)
