"""Auditor: re-runs the no-engine proof on the day it skipped. no_engine.py kills neighbor strips only on the coldest day (January 30, 2019).
The same folder's own 60 kWh runs say the hardest day is January 13, 2024 (31% lowest, against 33%). Same model, same cars, 120 kWh, read only.
Run: python3 work/auditor/audit2_power.py 1     (the number is how many of the worst pairs and threes to run on each day)"""
import json, os, sys, time
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); PR = os.path.join(H, "..", "lead", "power_route"); sys.path.insert(0, PR)
import common as c, traffic, power_sim as ps
K = int(sys.argv[1]) if len(sys.argv) > 1 else 1
def main():
    t0 = time.time(); x = traffic.day(10000, 1); cars = (x, traffic.drag_codes(x)); out = {}
    day = (x["t"] >= 0) & (x["t"] < 24) & ~x["probe"]
    print(f"cars on I-71 in the day {day.sum():,}, full {x['full'][day].mean():.0%}, car-miles {abs(x['b'] - x['a'])[day].sum():,.0f}; traffic engineer 10,000 x 135.1 x 1.082 x 0.53 = {10000 * 135.1 * 1.082 * .53:,.0f}  ({time.time() - t0:.0f} s)", flush=True)
    saved = {r: json.load(open(os.path.join(PR, "results", f"no_engine_120_row{r}.json"))) for r in (2, 3)}
    mids = ps.strips()[0]
    for r in (2, 3):
        worst = sorted((v["lowest_level"], k) for k, v in saved[r].items() if "strips" in k)[:K]
        for lv, name in worst:
            a = int(name.split("strips ")[1].split(" to")[0]) - 1; dead = tuple(range(a, a + r))
            for w, d in (("coldest", ps.COLDEST), ("hardest", ps.WINDIEST)):
                if w == "coldest" and r == 3: continue
                q = ps.run(day=d, cars=cars, station_mw=10, grid_mw=50, kwh=120, dead_strips=dead)
                out[f"{w}, strips {a+1} to {a+r}"] = q["lowest_level"]
                print(f"{w} day, strips {a + 1} to {a + r} dead: lowest {q['lowest_level']:.1%} (saved, coldest day: {lv:.1%}), under 10%: {q['engine_starts']} cars, busiest strip {max(q['strip_peak_mw'])} MW, busiest dead strip {max(q['strip_peak_mw'][i] for i in dead)} MW  ({time.time() - t0:.0f} s)", flush=True)
    json.dump(out, open(os.path.join(H, "audit2_power.json"), "w"), indent=1)
if __name__ == "__main__": main()
