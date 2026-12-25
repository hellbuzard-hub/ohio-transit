#!/usr/bin/env python3
"""Which three dead strips in a row hurt most, with old packs (96 kWh) and a 75% start, on the coldest day? The lead tried one place.
Runs the lead's own simulation (work/lead/power_route), read only.
  dead3.py quick 35 1 2 3 ...   the hardest end-to-end cars only, first dead strip 1, 2, 3 ...
  dead3.py full 35 8 13         a whole day at 10,000 boxes. 35 is the speed cars hold near dead strips; 45 = they don't slow down.
  START=.85 in front changes the charge on leaving port."""
import os, sys, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "lead", "power_route"))
import common as c, traffic, power_sim as ps
mode, slow, first = sys.argv[1], float(sys.argv[2]), [int(a) for a in sys.argv[3:]]
START = float(os.environ.get("START", .75)); c.P["start"], c.P["slow_mph"] = START, slow; t0 = time.time(); full = mode == "full"
x = traffic.day(10000 if full else 40, 1); cars = (x, traffic.drag_codes(x)); ps.DT = 8. if full else 24.; res = []
for i in first:
    r = ps.run(day=ps.COLDEST, cars=cars, station_mw=10, grid_mw=50, kwh=96., dead_strips=(i - 1, i, i + 1))
    res.append((round(float(r["lowest_level"]), 4), f"strips {i}-{i+2}", int(r["engine_starts"])))
    if time.time() - t0 > 60: break
res.sort(); print(f"{mode}, leaving port at {START:.0%}, {slow:.0f} mph near dead strips: {len(res)} places, {time.time()-t0:.0f} s; (lowest battery, place, cars under 10%): {res[:6]}", flush=True)
