"""Can the cars live without an engine? Two dead strips in a row (or three, with ROW=3 in front), all day, on the coldest day, at 10,000 boxes a day.

Run: python3 work/lead/power_route/no_engine.py 120        Battery size in kWh. Add a number of pairs to test only the worst ones: no_engine.py 60 9
Writes results/no_engine_<kWh>.json. With no engine the car must never go under 10% battery (guess: what the computers, brakes and heat need for an hour or two).
"""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, traffic, power_sim as ps

ROW = int(os.environ.get("ROW", 2))
KWH = float(sys.argv[1]) if len(sys.argv) > 1 else 120.0
CARS = None


def begin():
    global CARS
    x = traffic.day(10000, 1); CARS = (x, traffic.drag_codes(x))


def job(a):
    name, k = a
    return name, ps.run(cars=CARS, station_mw=10, grid_mw=50, kwh=KWH, **k)


if __name__ == "__main__":
    t0 = time.time(); mids = ps.strips()[0]; pairs = [tuple(range(i, i + ROW)) for i in range(len(mids) - ROW + 1)]
    if len(sys.argv) > 2:                                        # only the pairs that hurt most: ranked by the single dead strips already run
        one = json.load(open(os.path.join(ps.OUT, "sim_all.json"))); hurt = lambda i: one[f"coldest day, strip {i + 1} (mile {mids[i]:.0f}) dead all day"]["lowest_level"]
        pairs = sorted(pairs, key=lambda p: sum(map(hurt, p)))[:int(sys.argv[2])]
    jobs = [("coldest day, all on", dict(day=ps.COLDEST))] + [(f"coldest day, strips {q[0] + 1} to {q[-1] + 1} (miles {mids[q[0]]:.0f} to {mids[q[-1]]:.0f}) dead all day", dict(day=ps.COLDEST, dead_strips=q)) for q in pairs]
    res = {}
    with Pool(3, begin) as pool:
        for name, r in pool.imap_unordered(job, jobs, 1): res[name] = r
    low = sorted(res.items(), key=lambda q: q[1]["lowest_level"])
    for n, r in low[:6]: print(ps.line(n, r)[:170])
    print(f"{KWH:.0f} kWh, no engine: {len(pairs)} times {ROW} strips in a row dead. Lowest battery {low[0][1]['lowest_level']:.0%} = {low[0][1]['lowest_level'] * KWH:.0f} kWh. All on: {res['coldest day, all on']['lowest_level']:.0%}. {time.time() - t0:.0f} seconds")
    json.dump({k: {x: r[x] for x in ("lowest_level", "engine_starts", "peak_mw", "mean_mw") if x in r} for k, r in sorted(res.items())}, open(os.path.join(ps.OUT, f"no_engine_{KWH:.0f}_row{ROW}.json"), "w"), indent=1)
