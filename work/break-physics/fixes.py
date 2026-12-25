"""Do the cheap fixes work? Run: python3 work/break-physics/fixes.py  (under a minute)"""
import os, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "lead", "power_route"))
import common as c, traffic, power_sim as ps
from curves import model, rm
def job(a):
    s, kwh, dead = a; c.P["start"] = s; x = traffic.day(10000, 1)
    r = ps.run(day=ps.COLDEST, cars=(x, traffic.drag_codes(x)), station_mw=10, grid_mw=50, kwh=kwh, dead_strips=dead); return a, r["lowest_level"], r["engine_starts"]
if __name__ == "__main__":
    for kx in (30000, 32000, 34000, 36000, 40000): print(f"mount {kx:,} lb/in: badly worn wheels sway from {min(model(b, hold_long=float(kx)).sway_speed(.4)[0] or 121 for b in rm.BOXES)} mph (needs over 55)")
    with Pool(2) as p:
        for (s, k, d), low, n in p.imap(job, [(s, k, (7, 8, 9)) for s, k in ((.6, 96.), (.75, 96.), (.85, 96.), (.6, 108.), (.75, 120.))], 1): print(f"leave port at {s:.0%} or more, {k:.0f} kWh left in the packs, 3 strips dead, -8.5 F: lowest {low:.1%}, {n} cars under 10%", flush=True)
