"""Worn batteries with the plan's traffic: packs worn to 80% (96 kWh of 120), three power strips in a row dead all day, the coldest day on record, 10,000 boxes a day over the first line and its two branches.
This is the power engineer's own test (work/lead/power_own/old_packs.py and old_packs_45.py) with more cars at every strip, because the branches send 1.6 times the car-miles over the first line that it had beside the loop. His nine hardest places, and one more where two dead strips in a row hurt most in day_plan.py.
Run: python3 work/lead/legs/power/worn.py 50        seconds to work; say it again until nothing is left. Add 2 for two at a time. Needs plan.json here (day_plan.py). Every answer is kept in worn.jsonl; when nothing is left it writes worn.json."""
import json, os, re, sys, time
sys.dont_write_bytecode = True; HP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HP)
import day_plan as D
c, ps = D.c, D.ps; F_ = os.path.join(HP, "worn.jsonl"); W_ = os.path.join(D.OWN, "results"); J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
def rows():
    r = sorted({tuple(q["strips"]) for q in J(W_, "old_packs.json")["runs"]}); two = J(HP, "plan.json")["all"]["two strips in a row dead, 120 kWh"]["where"]; a = int(re.search(r"strips (\d+) and", two)[1]); n = len(ps.strips()[0]); return r + [t for t in ((a - 1, a, a + 1), (a, a + 1, a + 2)) if t[0] >= 1 and t[2] <= n and t not in r]
def job(a):
    s, mph, three = a; c.P["start"], c.P["slow_mph"] = s, float(mph); r = ps.run(day=ps.COLDEST, cars=D.CARS, station_mw=10, grid_mw=50, kwh=96., dead_strips=tuple(i - 1 for i in three)); return a, float(r["lowest_level"]), int(r["engine_starts"])
def have(): return {(q["start"], q["mph"], tuple(q["strips"])): q for q in map(json.loads, open(F_, encoding="utf-8"))} if os.path.exists(F_) else {}
if __name__ == "__main__":
    t0 = time.time(); secs = float(sys.argv[1]); done = have(); mids = ps.strips()[0]; todo = [(s, m, r) for m in (35, 45) for r in rows() for s in (.75, .6) if (s, m, r) not in done]
    if todo and secs > 0:
        from multiprocessing import Pool
        with open(F_, "a", encoding="utf-8", newline="\n") as f, Pool(2 if "2" in sys.argv[2:] else 1, D.begin, ("plan",)) as pool:
            while todo and time.time() - t0 < secs:
                part, todo = todo[:4], todo[4:]
                for (s, m, r), low, n in pool.imap(job, part, 1): f.write(json.dumps(dict(start=s, mph=m, strips=list(r), miles=[round(mids[i - 1]) for i in r], lowest=round(low, 4), under_floor=n)) + "\n"); f.flush()
    print(len(todo), "runs left")
    if not todo:
        q = list(have().values()); low = lambda m, s: min(v["lowest"] for v in q if v["mph"] == m and v["start"] == s); cars = lambda m, s: max(v["under_floor"] for v in q if v["mph"] == m and v["start"] == s); old, o45 = J(W_, "old_packs.json"), J(W_, "old_packs_45.json")
        R = dict(what="the worst battery of any car, three strips in a row dead, packs worn to 96 kWh, the coldest day, the plan's traffic", places=len({tuple(v["strips"]) for v in q}), worst_at_75=low(35, .75), worst_at_60=low(35, .6), cars_under_floor_at_75=cars(35, .75), cars_under_floor_at_60=cars(35, .6), at_45_mph=dict(worst_at_75=low(45, .75), worst_at_60=low(45, .6), cars_under_floor_at_75=cars(45, .75), cars_under_floor_at_60=cars(45, .6)), with_the_loop=dict(worst_at_75=old["worst_at_75"], worst_at_60=old["worst_at_60"], at_45_mph=dict(worst_at_75=o45["worst_at_75"], worst_at_60=o45["worst_at_60"])), runs=q)
        json.dump(R, open(os.path.join(HP, "worn.json"), "w", encoding="utf-8", newline="\n"), indent=1); print({k: v for k, v in R.items() if k != "runs"})
