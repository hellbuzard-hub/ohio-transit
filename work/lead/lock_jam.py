"""How often does an iced lock jam at walking pace? Small changes around ordinary icy cases, at 0.55 to 0.65 mph.
Run: python3 work/lead/lock_jam.py [seed] [how many]     About a minute for 48."""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lock-engineer"))
import join as J
seed, n = int(sys.argv[1]) if len(sys.argv) > 1 else 1, int(sys.argv[2]) if len(sys.argv) > 2 else 48
g = np.random.default_rng(seed); base = [c for c in J.CASES if c["name"].startswith(("On a 1,000", "Straight, ice", "Main line curve", "Siding, straight"))]
cases = [dict(base[i % len(base)], mph=float(g.uniform(.55, .65))) for i in range(n)]
for c in cases: c["off"] += float(g.uniform(-.4, .4)); c["turn"] += float(g.uniform(-.4, .4)); c["mu"] = float(g.uniform(.1, .3))
ok = lambda r: r["held"] & (r["pull"] > 49000)
t0 = time.time(); r = J.run(cases); good = ok(r); bad = np.flatnonzero(~good); took = (r["sure"] - r["touch"])[good]
print(f"seed {seed}: {int(good.sum())} of {n} lock first time, slowest {took.max():.2f} s; {len(bad)} jam ({time.time() - t0:.0f} s)")
if len(bad):
    fine = J.run([cases[i] for i in bad], dt=1e-4); f = ok(fine)
    print("  the same ones with half the time step:", [("locks" if f[k] else "jams") + f" ({cases[i]['name'][:16]}, {cases[i]['mph']:.2f} mph, sank {r['sunk'][i]:.1f} then {fine['sunk'][k]:.1f} in)" for k, i in enumerate(bad)])
    back = J.run([dict(cases[i], mph=.65) for i in bad]); print("  backed off and tried again at 0.65 mph:", ["locks" if x else "jams" for x in ok(back)])
