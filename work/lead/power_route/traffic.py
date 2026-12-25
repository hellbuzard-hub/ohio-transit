"""One day of cars on I-71, made the same way as sim/swarm.c but with rush hours, empty cars and the catch-up bug fixed.

Used by power_sim.py. Run it alone to see the traffic: python3 work/power-engineer/traffic.py
  - 20 hubs, 21 legs, and the same pull between hubs as sim/swarm.c. Only the I-71 part of each trip is kept.
  - One car in five runs empty: 25% extra trips (spec/numbers.json, empty_run).
  - Rush hours: 7 to 9 and 15 to 17 run at 2.5 times the average hour, the figure spec/check.py uses. The rest of the day fits around them.
  - Strings: a car speeds up to 50 mph if it can catch the string ahead, whose front car holds 45. Up to 10 cars.
    Everybody drives alone for 1.6 miles before a hub and 2 miles after it, while gaps open and close (work/auditor/swarm_bug.md).
"""
import numpy as np

import common as c

HUB = ["Cleveland", "Elyria-Lorain", "Mansfield", "Columbus North", "Columbus South", "Jeffersonville", "Cincinnati", "Middletown", "Dayton",
       "Springfield", "Sidney-Anna", "Lima", "Findlay", "Toledo", "Sandusky-Norwalk", "Lordstown", "Newark", "Coshocton", "Dennison", "Mingo Junction"]
PULL = [2.1, .31, .14, 1.1, 1.1, .15, 2.1, .20, .81, .14, .18, .12, .10, .62, .14, .45, .18, .05, .09, .25]
LEG = [(0, 1, 24), (1, 14, 32), (14, 13, 55), (0, 2, 72), (2, 3, 55), (3, 4, 16), (4, 5, 38), (5, 6, 62), (6, 7, 33), (7, 8, 24), (8, 10, 38),
       (10, 11, 34), (11, 12, 33), (12, 13, 45), (4, 9, 44), (9, 8, 26), (0, 15, 55), (4, 16, 33), (16, 17, 36), (17, 18, 33), (18, 19, 45)]
ON_71 = {i: c.HUBS[n] for i, n in enumerate(HUB) if n in c.HUBS}
RUSH, HOURS = 2.5, (7, 8, 15, 16)
PROFILE = np.array([RUSH if h in HOURS else (24 - RUSH * len(HOURS)) / (24 - len(HOURS)) for h in range(24)])


def routes():
    """For each pair of hubs: how likely a box goes there, and the part of the way that runs on I-71."""
    n = len(HUB)
    d = np.full((n, n), 1e9); nxt = np.tile(np.arange(n), (n, 1))
    np.fill_diagonal(d, 0)
    for a, b, m in LEG:
        d[a, b] = d[b, a] = m
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i, k] + d[k, j] < d[i, j] - 1e-9:
                    d[i, j] = d[i, k] + d[k, j]; nxt[i, j] = nxt[i, k]
    pairs, weight = [], []
    for i in range(n):
        for j in range(n):
            if i == j or d[i, j] < 40:
                continue
            path = [i]
            while path[-1] != j:
                path.append(int(nxt[path[-1], j]))
            on = [k for k in range(len(path) - 1) if path[k] in ON_71 and path[k + 1] in ON_71]
            pairs.append((path[on[0]], path[on[-1] + 1], float(d[i, path[on[0]]]), path[on[0]] == i) if on else None)
            weight.append(PULL[i] * PULL[j] / d[i, j] ** .7)
    return pairs, np.array(weight) / sum(weight)


def day(boxes, seed, probes=True, days_before=1):
    """Every car that touches I-71. Times are hours after midnight; the day before is run in as well."""
    rng = np.random.default_rng(seed)
    pairs, w = routes()
    cars = []
    for back in range(days_before + 1):
        for full, count in ((True, boxes), (False, boxes // 4)):
            pick = rng.choice(len(pairs), rng.poisson(count), p=w)
            when = rng.choice(24, len(pick), p=PROFILE / 24) + rng.random(len(pick)) - 24 * back
            for k, t in zip(pick, when):
                if pairs[k] is None:
                    continue
                a, b, before, home = pairs[k]
                a, b = (a, b) if full else (b, a)                 # empty cars run the other way, back to the next load
                t += before / 45 if full else 0
                cars.append((t, ON_71[a], ON_71[b], full, home and full, False))
    if probes:                                                     # the hardest cars: full, alone, end to end, every half hour each way
        for t in np.arange(-24 * days_before, 24, 0.5):
            cars += [(t, 0.5, 226.5, True, False, True), (t, 226.5, 0.5, True, False, True)]
    cars.sort()
    f = lambda i, kind=float: np.array([x[i] for x in cars], kind)
    return {"t": f(0), "a": f(1), "b": f(2), "full": f(3, bool), "home": f(4, bool), "probe": f(5, bool)}


def drag_codes(cars, cells=2481):
    """For each car and tenth of a mile: its share of the air drag it would have alone, in %. Add 128 while it chases at 50 mph."""
    n = len(cars["t"])
    code = np.full((n, cells), 100, np.uint8)
    miles = sorted(c.HUBS.values())
    for lo, hi in zip(miles[:-1], miles[1:]):
        L = hi - lo
        for north in (True, False):
            use = [i for i in range(n) if not cars["probe"][i] and (cars["b"][i] > cars["a"][i]) == north
                   and min(cars["a"][i], cars["b"][i]) <= lo and max(cars["a"][i], cars["b"][i]) >= hi]
            begin = lo if north else hi
            at = [(cars["t"][i] + abs(begin - cars["a"][i]) / 45, i) for i in use]
            at.sort()

            def paint(i, x0, x1, val):
                x0, x1 = max(x0, 2.0), min(x1, L - 1.6)
                if x1 > x0:
                    s = slice(int(round((lo + x0) * 10)), int(round((lo + x1) * 10))) if north else slice(int(round((hi - x1) * 10)), int(round((hi - x0) * 10)))
                    code[i, s] = val

            def close(s):
                if len(s) > 1:
                    for j, (i, x) in enumerate(s):
                        behind = s[j + 1][1] if j + 1 < len(s) else L
                        if j == 0:
                            paint(i, behind, L, 80)
                        else:
                            paint(i, 0, x, 100 + 128)
                            paint(i, x, behind, 50)
                            paint(i, behind, L, 30)
            s, t0 = [], -99
            for t, i in at:
                x = (t - t0) * 45 * 50 / 5                         # miles until it reaches the string, measured from the front car
                if s and len(s) < 10 and x < L - 3.6:
                    s.append((i, max(x, s[-1][1] + 0.1)))
                else:
                    close(s); s, t0 = [(i, 0.0)], t
            close(s)
    return code


if __name__ == "__main__":
    cars = day(6000, 1)
    today = (cars["t"] >= 0) & ~cars["probe"]
    mi = np.abs(cars["b"] - cars["a"])
    code = drag_codes(cars)
    tot = drag = lock = 0
    for i in np.flatnonzero(today):
        lo, hi = sorted((cars["a"][i], cars["b"][i]))
        x = code[i, int(lo * 10):int(hi * 10)]
        tot += len(x); drag += (x & 127).sum() / 100; lock += ((x & 127) < 100).sum()
    print(f"{today.sum():,} cars use I-71 in the day, {cars['full'][today].mean():.0%} with a full box, {mi[today].mean():.0f} miles each on it")
    print(f"{mi[today].sum():,.0f} car-miles. Locked {lock / tot:.0%} of them. Air drag {drag / tot:.0%} of driving alone")
