"""How hard may cars pull when some of the string is dead? Tests one rule for every string make-up, on the lock engineer's string model.

Rule: the lead car knows every car's weight, so it holds the motors to where no lock carries more than STEADY lb once the pull has settled.
Pull settles at (weight of the dead cars / weight of the string) x all the motors' push. The jerk at the start comes on top, so it is stepped through time.
Run: python3 work/lead/tow.py      about half a minute
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("../lock-engineer", "../helpers/lock-loads"):
    sys.path.insert(0, os.path.join(HERE, p))
import lock as K     # noqa: E402
import loads as H    # noqa: E402   the helper's model: lock-engineer has a loads.py too, so this path must come first
if not hasattr(H, "simulate"):
    sys.exit("wrong loads.py")

STEADY, LIMIT = 22000.0, 37000.0        # lb: the rule's cap, and what a lock may see with its neck tilted at speed (work/lock-engineer/report.md)
H.K_LOCK, H.SLACK, H.T_RUN, H.DT = K.PACK_K / 2, 0.0, 9.0, 0.004
N, G, LBF, HILL = H.N, H.G, H.LBF, 0.03
PEAK = H.MOTOR_N / LBF


def cap(live, dead, w_live):
    """Most push one live car may use, lb: all it has, or less if the lock would carry too much."""
    wd, wl = dead * H.WEIGHT["F"], live * H.WEIGHT[w_live]
    return min(PEAK, STEADY * (wd + wl) / wd / live)


def tow(live, dead, w_live, share_lb, rear, state):
    ghosts = N - live - dead
    real = ("" if rear else "F" * dead) + w_live * live + ("F" * dead if rear else "")
    d = list(range(ghosts + live, N)) if rear else list(range(ghosts, ghosts + dead))
    l = [i for i in range(ghosts, N) if i not in d]
    q = H.Run("tow", f"{live}{w_live}+{dead}F", "F" * ghosts + real, mph=0, grade=HILL, state=state)
    q.x0["tr"][:] = 0.0
    q.x0["br"][:] = 0.0
    q.x0["br"][:ghosts] = 9e5                                   # cars that are not there stand still, unhooked, far ahead
    q.open0[:ghosts] = True
    q.gap[:ghosts] = 900.0                                      # m, far enough that a light, quick string never reaches them
    q.x0["br"][l] = H.SPRING_BRAKE * LBF
    sag = np.where(np.isin(np.arange(N), d), q.m * G * HILL, 0.0)
    pre = np.cumsum(sag[::-1])[::-1][1:] if rear else -np.cumsum(sag)[:-1]
    pre[:ghosts] = 0.0
    q.preload = pre
    q.ramp("tr", l, 1.0, 1.0, share_lb * LBF)
    q.ramp("br", l, 1.5, 0.5, 0.0)
    q.travel = 2 * K.TRAVEL
    return q


rows, runs = [], []
for dead in (1, 2, 3):
    for live in range(1, N - dead + 1):
        for w in "EF":
            c = cap(live, dead, w)
            i = len(runs)
            runs += [tow(live, dead, w, c, r, s) for r in (True, False) for s in (H.STRETCHED, H.BUNCHED)]
            rows.append((live, dead, w, c, i))
pull, push, _ = H.simulate(runs)
top = np.maximum(pull, push)
need = lambda live, dead, w: (live * H.WEIGHT[w] + dead * H.WEIGHT["F"]) * (HILL + H.ROLL)
worst, stuck, half_stuck = 0.0, [], []
print(f"One car can push {PEAK:,.0f} lb. Dead cars are full. Hill 3%. Rule: no more than {STEADY:,.0f} lb steady through any lock.")
print(f"{'live + dead':>14s} {'motors held to':>15s} {'hardest on a lock':>18s} {'push / need':>12s} {'half power / need':>18s}")
for live, dead, w, c, i in rows:
    t, ratio, half = top[i:i + 4].max(), live * c / need(live, dead, w), live * PEAK / 2 / need(live, dead, w)
    worst = max(worst, t)
    if ratio < 1.05:
        stuck.append(f"{live}{w}+{dead}F")
    if half < 1.05:
        half_stuck.append(f"{live}{w}+{dead}F")
    if live in (1, 2, 3, 4, 7, 9) or ratio < 1.05:
        print(f"{live:5d}{'e' if w == 'E' else 'f'} + {dead:d}full {c / PEAK:14.0%} {t:15,.0f} lb {ratio:11.2f} {half:17.2f}")
wet = [f"{l}{w}+{d}F" for l, d, w, c, _ in rows if l * min(c, 0.10 * H.WEIGHT[w]) < 1.02 * need(l, d, w)]
print(f"\nTOW RULE: hardest on any lock {worst:,.0f} lb, limit {LIMIT:,.0f}: {'PASS' if worst <= LIMIT else 'MISS'}")
print(f"Can't start up a 3% hill with this rule, dry: {', '.join(stuck) or 'none'}")
print(f"Can't start up a 3% hill if every tow is held to half power: {', '.join(half_stuck) or 'none'}")
print(f"Can't start on wet rail, grip 0.10 (guess), for want of grip: {', '.join(wet) or 'none'}")

# ---- an emergency stop with the brakes the car has now (work/car-engineer/brakes.py), not the first drawing's
sys.path.insert(0, os.path.join(HERE, "..", "car-engineer"))
import brakes as B   # noqa: E402
REAL = B.caliper_g(lb=100000) * 100000                              # lb at the rail, four spring brakes at full squeeze, whatever the load
old = H.SPRING_BRAKE
mixes = ["F" * 10, "E" * 10, "FFFFFEEEEE", "EEEEEFFFFF", "NNNNNFFFFF", "FFFFFNNNNN", "FEFEFEFEFE", H.one_in(0, "E", "F"), H.one_in(9, "E", "F"), H.one_in(0, "F", "E"), H.one_in(9, "F", "E")]
print(f"\nEMERGENCY STOP from 45 mph, ten cars. First drawing's brake {old:,.0f} lb a car, today's {REAL:,.0f} lb, the same on every car whatever its load:")
seen = {}
for grip, rail in ((0.10, "wet rail"), (0.20, "dry rail, usual"), (0.35, "dry rail, best grip")):
    for name, lb in (("first drawing's brake", old), ("today's brake", REAL)):
        H.SPRING_BRAKE = lb
        runs = [r for r in H.build("2", mixes, ((grip, rail),))]
        for r in runs:
            r.travel = 2 * K.TRAVEL
        p = H.peaks(runs, *H.run_all(runs))
        a = max(max(v["pull"][0], v["push"][0]) for k, v in p.items() if k.startswith("2a"))
        b = max(max(v["pull"][0], v["push"][0]) for k, v in p.items() if k.startswith("2b"))
        seen[rail, name] = a, b
        print(f"  {rail:22s} {name:24s} same force on every car: {a:8,.0f} lb   cut back to match each load: {b:8,.0f} lb")
H.SPRING_BRAKE = old
worst = max(v[0] for (r, k), v in seen.items() if k == "today's brake")
print(f"Limits: 50,000 lb in use, 46,488 lb of push before a bare car's wheel could climb on a tight S curve. Today's brake, unmatched: {worst:,.0f} lb: {'PASS' if worst <= 46488 else 'MISS, so the brakes must match each load'}")
