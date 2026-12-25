"""Break the car with no engine: worn batteries, ice on the strips, a blackout. Run: python3 work/break-physics/batteries.py  (2 to 4 minutes)
Uses the lead's own power model (work/lead/power_route), only with other inputs."""
import os, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); PR = os.path.join(H, "..", "lead", "power_route"); sys.path.insert(0, PR)
import numpy as np, common as c, traffic, power_sim as ps
def job(a):
    name, k = a; x = traffic.day(10000, 1); CD = traffic.drag_codes(x)
    return name, ps.run(cars=(x, CD), station_mw=10, grid_mw=50, **k)
M = ps.strips()[0]; ROW3 = [(7, 8, 9), (5, 6, 7)]; ROW2 = [(5, 6)]
def ice(a, n): return tuple(range(a, a + n))
J = [("coldest, all on, new", dict(day=ps.COLDEST, kwh=120.)), ("coldest, all on, aged 80%", dict(day=ps.COLDEST, kwh=96.)),
     ("coldest, 2 dead, aged", dict(day=ps.COLDEST, kwh=96., dead_strips=ROW2[0])), ("coldest, 3 dead, new", dict(day=ps.COLDEST, kwh=120., dead_strips=ROW3[0])),
     ("coldest, 3 dead, aged", dict(day=ps.COLDEST, kwh=96., dead_strips=ROW3[0])), ("coldest, 3 dead, one battery lost", dict(day=ps.COLDEST, kwh=60., dead_strips=ROW3[0]))]
n60 = int(round(60 / np.diff(M).mean()))
J += [(f"middling Jan day, {n} strips iced ({M[7]:.0f} to {M[7 + n - 1]:.0f})", dict(day=ps.ORDINARY, kwh=120., dead_strips=ice(7, n))) for n in (4, 5, 6, 8, n60)]
if __name__ == "__main__":
    with Pool(2) as p:
        for name, r in p.imap(job, J, 1):
            flag = "RUNS FLAT" if r["lowest_level"] <= 0 else "under 10%" if r["lowest_level"] < .10 else "ok"
            print(f"  {name:48s} lowest {r['lowest_level']:6.1%}  cars under 10%: {r['engine_starts']:5d} of {r['cars']}  {flag}", flush=True)
