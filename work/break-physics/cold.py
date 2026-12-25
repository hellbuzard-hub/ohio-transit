"""Minus 20 F, hungrier heaters, worn batteries, and a state-wide blackout. Run: python3 work/break-physics/cold.py  (about 2 minutes)"""
import os, sys
from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "lead", "power_route")); sys.path.insert(0, os.path.join(H, "..", "lead", "car2"))
import numpy as np, common as c, traffic, power_sim as ps, energy
def job(a):
    name, dc, kw, k = a; c.P["winter_kw"] = kw; g0 = ps.sky.grid
    ps.sky.grid = lambda d, r: (lambda q: (q[0] - dc, q[1], q[2]))(g0(d, r))
    x = traffic.day(10000, 1); r = ps.run(day=ps.COLDEST, cars=(x, traffic.drag_codes(x)), station_mw=10, grid_mw=50, **k)
    need = energy.worst_ahead(float(np.diff(ps.strips()[0]).max()))[0] if not k.get("dead_strips") else None
    ps.sky.grid = g0; return name, r["lowest_level"], r["engine_starts"], need, k["kwh"], kw
D = (22.5 + 28.9) - 22.5 - 22.5     # deg C colder than the simulated day, which bottoms at -22.5 C (-8.5 F), to reach -20 F (-28.9 C)
J = [(f"{t}, {n}{b}", dc, kw, dict(kwh=e, **z)) for t, dc, kw in (("-8.5 F, 2 kW heat", 0, 2.), ("-20 F, 2 kW heat", D, 2.), ("-20 F, 4 kW heat", D, 4.)) for n, z in (("all on", {}), ("2 dead", dict(dead_strips=(5, 6))), ("3 dead", dict(dead_strips=(7, 8, 9)))) for b, e in ((", new", 120.), (", aged 80%", 96.))]
if __name__ == "__main__":
    print(f"D = {D:.1f} C")
    with Pool(2) as p:
        for name, low, n, need, kwh, kw in p.imap(job, J, 1):
            s = f"  {name:38s} lowest {low:6.1%} = {low * kwh:5.1f} kWh, {n:4d} cars under 10%"
            if need: s += f" | BLACKOUT: {need:.0f} kWh to reach the next strip, then {max(0, (low * kwh - need - .05 * kwh) / (kw + .3)):.1f} hours before it goes cold"
            print(s, flush=True)
