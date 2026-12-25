"""A January day with the engines off on the chosen route: everything on, then every strip, grid connection and cable cut in turn, three at a time.

Run: python3 work/lead/power_route/run_all.py 10000 10 50      Boxes a day, MW a strip station, MW a grid connection. About ten minutes.
Writes results/sim_all.json and results/sim_all.txt.
Same test as work/power-engineer/power_sim.py --all. One saving: on the hardest day it cuts only the ten strips that hurt most on the coldest day.
"""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, traffic, power_sim as ps

CARS = None
BOXES, STATION, GRID = (float(v) for v in (sys.argv[1:4] + ["10000", "10", "50"][len(sys.argv) - 1:]))


def begin():
    global CARS
    x = traffic.day(int(BOXES), 1); CARS = (x, traffic.drag_codes(x))


def job(a):
    name, k = a
    r, loads, feed = ps.run(keep_loads=True, cars=CARS, **({"station_mw": STATION, "grid_mw": GRID} | k))
    r["feeder_amps"], r["volts_lost_pct"], r["feeder_loss_mw"] = ps.feeder(loads, feed, k.get("way", "two"))
    return name, r


if __name__ == "__main__":
    t0 = time.time(); mids, conns = ps.strips()[0], ps.grid(); dark = (7.9, 7.9 + 1 / 6); N = range(len(conns))
    H, C = ps.WINDIEST, ps.COLDEST
    grid = lambda w, d: [(f"{w} day, grid connection at mile {conns[i]:.0f} out", dict(day=d, dead_grid=(i,), dark=dark)) for i in N]
    strip = lambda w, d, which: [(f"{w} day, strip {i + 1} (mile {mids[i]:.0f}) dead all day", dict(day=d, dead_strips=(i,))) for i in which]
    cut = lambda w, d: [(f"{w} day, one cable cut at mile {conns[i]:.0f}, all day", dict(day=d, cut=i)) for i in N[:-1]]
    good = [(f"{c.day_name(d)}, {w}, all on", dict(day=d)) for d, w in ((ps.ORDINARY, "middling day"), (C, "coldest day"), (H, "hardest day"))]
    mild = [("a mild day, for the yearly sums, all on", dict(day=ps.MILD))]
    cold = [("superconducting line, coldest day, all on", dict(day=C, way="cold"))] + [(f"superconducting line, coldest day, mile {conns[i]:.0f} out", dict(day=C, dead_grid=(i,), way="cold")) for i in (4,)]
    res = {}
    with Pool(3, begin) as pool:
        for name, r in pool.imap(job, good + mild + grid("hardest", H) + cut("hardest", H) + strip("coldest", C, range(len(mids))), 1): res[name] = r; print(ps.line(name, r), flush=True)
        worst = sorted(range(len(mids)), key=lambda i: res[f"coldest day, strip {i + 1} (mile {mids[i]:.0f}) dead all day"]["lowest_level"])[:10]
        for name, r in pool.imap(job, grid("coldest", C) + cut("coldest", C) + strip("hardest", H, worst) + cold, 1): res[name] = r; print(ps.line(name, r), flush=True)
    out = []

    def verdict(what, test):
        rs = [r for k, r in res.items() if test(k)]
        ok = all(r["engine_starts"] == 0 and r["lowest_level"] > c.P["engine_starts_at"] for r in rs)
        out.append(f"PROOF  {what}: {ok}. {len(rs)} runs, lowest battery {min(r['lowest_level'] for r in rs):.0%}, {sum(r['engine_starts'] for r in rs)} engine starts"); return ok
    oks = [verdict("all day, three January days, everything on", lambda k: k.startswith("January")), verdict("any one grid connection out", lambda k: "day, grid" in k and "super" not in k),
           verdict("any one strip dead all day", lambda k: "dead all day" in k), verdict("any stretch of one cable cut all day", lambda k: "cable cut" in k), verdict("superconducting line, one connection out", lambda k: k.startswith("super"))]
    plain = [r for k, r in res.items() if not k.startswith("super")]
    out.append(f"       cables: {max(r['feeder_amps'] for r in plain)} A at most, {ps.AC_AMPS:.0f} allowed. {max(r['volts_lost_pct'] for r in plain)}% of the volts lost at worst")
    out.append(f"       busiest strip {max(max(r['strip_peak_mw']) for r in plain)} MW of {STATION:.0f}, busiest connection {max(max(r['grid_peak_mw']) for r in plain)} MW of {GRID:.0f}. All of it: {all(oks)}. {time.time() - t0:.0f} seconds")
    print("\n".join(out)); json.dump(res, open(os.path.join(ps.OUT, "sim_all.json"), "w"), indent=1); open(os.path.join(ps.OUT, "sim_all.txt"), "w").write("\n".join(ps.line(k, r) for k, r in res.items()) + "\n" + "\n".join(out) + "\n")
