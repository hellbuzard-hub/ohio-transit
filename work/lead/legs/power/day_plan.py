"""Do the first line's power strips, substations and cables still hold when it feeds two branches?
With the branches the first line carries far more of the 10,000 boxes than it did beside the loop, so the power engineer's own test (work/lead/power_own/run_all.py: a January day, every strip, grid connection and cable cut in turn) is run again with the plan's traffic. His road, weather, cars, strips and program are only read.
Which cars: every box of work/lead/legs/nets/plan_10000.net that uses the first line, from the town where it comes on to the town where it leaves; his rush hours (2.5 times the average from 7 to 9 and 15 to 17), his strings, his test cars, and his quarter more trips with empty cars, which is harder than our own 4%.
Run: python3 work/lead/legs/power/day_plan.py 50 now        seconds to work, and which design: "now" is his (10 MW a strip station, 10 connections of 50 MW), "plan" has more grid connections (find_points.py). One day at a time; say it again until nothing is left. Add 2 for two days at a time.
Every answer is kept in runs.jsonl. When nothing is left it writes <design>.json."""
import json, os, sys, time
sys.dont_write_bytecode = True; HP = os.path.dirname(os.path.abspath(__file__)); OWN = os.path.join(HP, "..", "..", "power_own"); sys.path[:0] = [OWN, os.path.join(HP, "..")]
import numpy as np, common as c, traffic, power_sim as ps, net as X
EMPTY = .25                                                                   # empty trips on top, as in his test
NET = [l.split() for l in open(os.path.join(HP, "..", "nets", "plan_10000.net"), encoding="utf-8")]; TOWN = [" ".join(r[4:]) for r in NET if r[0] == "H"]; FLOW = [(TOWN[int(r[1])], TOWN[int(r[2])], float(r[3])) for r in NET if r[0] == "F"]
END = lambda t: "Cleveland" if t in ("Cleveland", "North end") or (t not in X.FIRST_TOWNS and t != "Dayton") else "Cincinnati" if t in ("Cincinnati", "South end") else "Jeffersonville" if t == "Dayton" else t      # where a box to or from this town comes on or leaves
_d = X.ways()
def pairs():
    out, w = [], []
    for a, b, v in FLOW:
        x, y = END(a), END(b); w.append(v); before = 0.0 if a in X.FIRST_TOWNS else float(_d[X.ix[a], X.ix["Jeffersonville" if a == "Dayton" else "North end"]])
        out.append((c.HUBS[x], c.HUBS[y], before, a in X.FIRST_TOWNS) if x != y else None)
    return out, np.array(w) / sum(w)
def day(boxes=10000, seed=1, days_before=1):
    """traffic.day with the plan's trips"""
    rng = np.random.default_rng(seed); P_, w = pairs(); cars = []
    for back in range(days_before + 1):
        for full, count in ((True, boxes), (False, int(boxes * EMPTY))):
            pick = rng.choice(len(P_), rng.poisson(count), p=w); when = rng.choice(24, len(pick), p=traffic.PROFILE / 24) + rng.random(len(pick)) - 24 * back
            for k, t in zip(pick, when):
                if P_[k] is None: continue
                a, b, before, home = P_[k]; a, b = (a, b) if full else (b, a); t += before / 45 if full else 0; cars.append((t, a, b, full, home and full, False))
    for t in np.arange(-24 * days_before, 24, 0.5): cars += [(t, 0.5, 226.5, True, False, True), (t, 226.5, 0.5, True, False, True)]
    cars.sort(); f = lambda i, kind=float: np.array([x[i] for x in cars], kind)
    return {"t": f(0), "a": f(1), "b": f(2), "full": f(3, bool), "home": f(4, bool), "probe": f(5, bool)}
DESIGN = {"now": dict(station_mw=10.0, grid_mw=50.0), "plan": dict(station_mw=10.0, grid_mw=50.0)}
PT = os.path.join(HP, "points.json"); MORE = [q["route_mile"] for q in json.load(open(PT, encoding="utf-8"))["added"]] if os.path.exists(PT) else []      # the stronger design has more grid connections, at real substations (find_points.py)
def conns(design): g_ = [float(x["i71_mile"]) for x in c.rows("grid.csv")]; return np.array(sorted(g_ + (MORE if design == "plan" else [])))
CARS = None
def begin(design):
    global CARS
    ps.grid = lambda: conns(design); x = day(); CARS = (x, traffic.drag_codes(x))
def job(a):
    design, name, k = a; r, loads, feed = ps.run(keep_loads=True, cars=CARS, **(DESIGN[design] | k)); r["feeder_amps"], r["volts_lost_pct"], r["feeder_loss_mw"] = ps.feeder(loads, feed, "two"); return design, name, r
def cases(design):
    """Everything on for four days; every grid connection out and every cable cut on the coldest day; and the strips that hurt most when they die, picked with his own 45 single runs: 12 alone, and 9 pairs side by side with the 120 kWh battery of a car with no engine."""
    mids, g_ = ps.strips()[0], conns(design); H, C = ps.WINDIEST, ps.COLDEST; dark = (7.9, 7.9 + 1 / 6); N = range(len(g_)); one = json.load(open(os.path.join(OWN, "results", "sim_all.json"), encoding="utf-8")); hurt = [one[f"coldest day, strip {i + 1} (mile {m:.0f}) dead all day"]["lowest_level"] for i, m in enumerate(mids)]
    J = [(f"{c.day_name(d)}, {w}, all on", dict(day=d)) for d, w in ((ps.ORDINARY, "middling day"), (C, "coldest day"), (H, "hardest day"))] + [("a mild day, for the yearly sums, all on", dict(day=ps.MILD))]
    J += [(f"coldest day, grid connection at mile {g_[i]:.0f} out", dict(day=C, dead_grid=(i,), dark=dark)) for i in N] + [(f"coldest day, one cable cut at mile {g_[i]:.0f}, all day", dict(day=C, cut=i)) for i in N[:-1]]
    J += [(f"coldest day, strip {i + 1} (mile {mids[i]:.0f}) dead all day", dict(day=C, dead_strips=(i,))) for i in sorted(range(len(mids)), key=lambda i: hurt[i])[:12]]
    J += [("coldest day, all on, battery of 120 kWh", dict(day=C, kwh=120.0))] + [(f"coldest day, strips {i + 1} and {i + 2} (miles {mids[i]:.0f} and {mids[i + 1]:.0f}) dead all day, battery of 120 kWh", dict(day=C, dead_strips=(i, i + 1), kwh=120.0)) for i in sorted(range(len(mids) - 1), key=lambda i: hurt[i] + hurt[i + 1])[:9]]
    return J
F_ = os.path.join(HP, "runs.jsonl")
def have(design):
    q = {}
    if os.path.exists(F_):
        for l in open(F_, encoding="utf-8"):
            r = json.loads(l)
            if r["design"] == design and r["with"] == [DESIGN[design], list(conns(design))]: q[r["name"]] = r["r"]
    return q
def report(design, done):
    kinds = (("everything on", lambda k: k.endswith("all on")), ("one grid connection out", lambda k: "grid connection" in k), ("one cable cut", lambda k: "cable cut" in k), ("one strip dead", lambda k: "strip " in k), ("two strips in a row dead, 120 kWh", lambda k: "strips " in k), ("everything on, 120 kWh", lambda k: k.endswith("all on, battery of 120 kWh")))
    out = {}
    for nm, t in kinds:
        rs = {k: r for k, r in done.items() if t(k)}
        if rs: low = min(rs, key=lambda k: rs[k]["lowest_level"]); out[nm] = dict(runs=len(rs), lowest_battery=rs[low]["lowest_level"], where=low, engine_starts=sum(r["engine_starts"] for r in rs.values()), most_amps=max(r["feeder_amps"] for r in rs.values()), most_volts_lost_pct=max(r["volts_lost_pct"] for r in rs.values()), busiest_strip_mw=max(max(r["strip_peak_mw"]) for r in rs.values()), busiest_connection_mw=max(max(r["grid_peak_mw"]) for r in rs.values()), most_mw=max(r["peak_mw"] for r in rs.values()), most_mean_mw=max(r["mean_mw"] for r in rs.values()))
    return out
if __name__ == "__main__":
    t0 = time.time(); secs = float(sys.argv[1]); design = sys.argv[2]; two = "2" in sys.argv[3:]; done = have(design); todo = [(design, n, k) for n, k in cases(design) if n not in done]
    if todo and secs > 0:
        with open(F_, "a", encoding="utf-8", newline="\n") as f:
            def keep(a): d, n, r = a; done[n] = r; f.write(json.dumps(dict(design=d, name=n, r=r, **{"with": [DESIGN[design], list(conns(design))]})) + "\n"); f.flush()
            if two:
                from multiprocessing import Pool
                with Pool(2, begin, (design,)) as pool:
                    while todo and time.time() - t0 < secs: part, todo = todo[:4], todo[4:]; [keep(q) for q in pool.imap(job, part, 1)]
            else:
                begin(design)
                while todo and time.time() - t0 < secs: keep(job(todo.pop(0)))
    out = report(design, done); [print(f"{k:36s} {json.dumps(v)}") for k, v in out.items()]; print(f"{len(todo)} runs left")
    if not todo: json.dump(dict(design=dict(DESIGN[design], strips=len(ps.strips()[0]), connections=[round(float(v), 1) for v in conns(design)], cable_amps_allowed=ps.AC_AMPS), traffic=dict(boxes_a_day=10000, empty_trips_on_top=EMPTY), all=out, january=[done[k] and {a: done[k][a] for a in ("day", "mean_mw", "peak_mw", "kwh_per_mile", "car_miles", "lowest_level")} for k in done if k.startswith("January") or k.startswith("a mild")]), open(os.path.join(HP, design + ".json"), "w", encoding="utf-8", newline="\n"), indent=1)
