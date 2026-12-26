"""Old batteries on the new route: packs worn to 80% (96 kWh of 120), three power strips in a row dead all day, the coldest day on record, 10,000 boxes a day.
The same test as work/break-physics/fixes.py, on the new heights and for the three worst places. Run after no_engine.py: python3 work/lead/power_own/old_packs.py 9 (how many of the worst places; 3 if left out)      Writes results/old_packs.json."""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, traffic, power_sim as ps
def job(a):
    start, kwh, dead = a; c.P["start"] = start; x = traffic.day(10000, 1); r = ps.run(day=ps.COLDEST, cars=(x, traffic.drag_codes(x)), station_mw=10, grid_mw=50, kwh=kwh, dead_strips=dead); return a, r["lowest_level"], r["engine_starts"]
if __name__ == "__main__":
    t0 = time.time(); three = json.load(open(os.path.join(ps.OUT, "no_engine_120_row3.json"))); mids = ps.strips()[0]; worst = sorted((v["lowest_level"], k) for k, v in three.items() if "dead" in k)[:int(sys.argv[1]) if len(sys.argv) > 1 else 3]; rows = [tuple(range(int(k.split("strips ")[1].split(" to ")[0]) - 1, int(k.split(" to ")[1].split(" ")[0]))) for _, k in worst]; out = []
    with Pool(2) as pool:
        for (s, k, d), low, n in pool.imap(job, [(s, k, d) for d in rows for s, k in ((.6, 96.), (.75, 96.))], 1): out.append(dict(start=s, kwh=k, strips=[i + 1 for i in d], miles=[round(mids[i]) for i in d], lowest=round(float(low), 4), under_floor=int(n))); print(f"leave port at {s:.0%} or more, packs worn to {k:.0f} kWh, strips {d[0] + 1} to {d[-1] + 1} dead (miles {mids[d[0]]:.0f} to {mids[d[-1]]:.0f}): lowest {low:.1%}, {n} cars under 10%", flush=True)
    json.dump(dict(runs=out, worst_at_75=min(q["lowest"] for q in out if q["start"] == .75), worst_at_60=min(q["lowest"] for q in out if q["start"] == .6)), open(os.path.join(ps.OUT, "old_packs.json"), "w"), indent=1); print(f"{time.time() - t0:.0f} seconds")
