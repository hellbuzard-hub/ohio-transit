"""The question old_packs.py leaves open: worn packs (96 kWh of 120), three strips in a row dead, the coldest day in our weather data, 10,000 boxes a day, but nobody slows down past the dead strips.
Sets the slow speed to 45 mph, as work/blind-checker/dead3.py did on the old route. Same places as old_packs.py. Run: python3 work/lead/power_own/old_packs_45.py      Writes results/old_packs_45.json."""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, traffic, power_sim as ps
def job(a):
    start, kwh, dead = a; c.P["start"], c.P["slow_mph"] = start, 45.0; x = traffic.day(10000, 1); r = ps.run(day=ps.COLDEST, cars=(x, traffic.drag_codes(x)), station_mw=10, grid_mw=50, kwh=kwh, dead_strips=dead); return a, r["lowest_level"], r["engine_starts"]
if __name__ == "__main__":
    t0 = time.time(); was = json.load(open(os.path.join(ps.OUT, "old_packs.json")))["runs"]; rows = sorted({tuple(q["strips"]) for q in was}); mids = ps.strips()[0]; out = []
    with Pool(2) as pool:
        for (s, k, d), low, n in pool.imap(job, [(s, 96., tuple(i - 1 for i in r)) for r in rows for s in (.6, .75)], 1):
            slow = next(q for q in was if q["strips"] == [i + 1 for i in d] and q["start"] == s); out.append(dict(start=s, kwh=k, strips=[i + 1 for i in d], miles=[round(mids[i]) for i in d], lowest=round(float(low), 4), lowest_at_35=slow["lowest"], under_floor=int(n))); print(f"start {s:.0%}, strips {d[0] + 1} to {d[-1] + 1} dead: lowest {low:.1%} at 45 mph, {slow['lowest']:.1%} at 35; {n} cars under 10%", flush=True)
    json.dump(dict(runs=out, worst_at_75=min(q["lowest"] for q in out if q["start"] == .75), worst_at_60=min(q["lowest"] for q in out if q["start"] == .6), cars_under_floor_at_75=max(q["under_floor"] for q in out if q["start"] == .75), cars_under_floor_at_60=max(q["under_floor"] for q in out if q["start"] == .6)), open(os.path.join(ps.OUT, "old_packs_45.json"), "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")
