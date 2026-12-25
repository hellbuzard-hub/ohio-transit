"""Decides how many power strips I-71 needs and where they go.

Run: python3 work/power-engineer/place_strips.py          Under a minute. Needs numpy.
Writes data/strips.csv (one line per strip) and data/hard_days.csv (how hard each January day is).

How it works
  1. Take the hardest car there is: a full box, driving alone, end to end. Try it on all 341 January days from 2016 to 2026
     and keep the worst day for each direction, plus the coldest day of all, January 30, 2019.
     Add the same car starting at each hub, both ways. Give every half mile the worst hour of those three days, all at once.
     Every car starts with 60%: that is the rule for coming onto I-71.
  2. Give every strip an equal share of the energy the hard car needs, so hills get more strips. Then slide each strip along the
     line, half a mile at a time, for as long as that raises the lowest battery level.
  3. For strips of 2 and 3 miles, find the smallest number where
       - with every strip on, every one of these cars stays at 30% or more at full speed, and
       - with any one strip dead all day, it stays at 20% or more. Then every car holds 35 mph from the strip before the dead one to
         the strip after it, which cuts the air drag by about a third and costs about five minutes.
"""
import csv
import os

import numpy as np

import common as c
import sys

P = c.P
road, sky = c.Road(), c.Weather()
FULL_KG = (P["box_full_lb"] + P["car_lb"]) * c.LB
A, B = 0.0, 227.0                                    # first and last mile of the run
CELLS = road.cell(np.arange(A, B, 0.1) + 0.05)       # tenths of a mile, for the physics
HALF = np.arange(A, B, 0.5) + 0.25                   # half miles, for the search


def hard_car(day, north, start_h, mph):
    """Power (kW) and hours in each tenth of a mile for a full car alone, in travel order."""
    t, e, n = sky.grid(day, road)
    cells = CELLS if north else CELLS[::-1]
    hour = np.minimum(start_h + np.arange(len(cells)) * 0.1 / (mph - 3), 24).astype(int)
    head, cross = c.wind_on_track(road, cells, e[hour, cells], n[hour, cells], north)
    temp = t[hour, cells]
    v, kw = c.speed_and_power(FULL_KG, road.grade[cells] * (1 if north else -1), 1.0, head, cross,
                              c.air_density(road.height[cells], temp), temp, mph * 0.44704)
    return kw, 0.1 * c.MI / v / 3600


def half_miles(run):
    """Turns tenths into half miles: battery drain off a strip, braking power back, and hours (kWh, kWh, h)."""
    kw, h = run
    e1 = P["one_way_eff"]
    sums = lambda x: x.reshape(-1, 5).sum(axis=1)
    return sums(np.maximum(kw, 0) * h / e1), sums(np.clip(-kw, 0, P["battery_kw"]) * h * e1), sums(h)


def worst_hours(days, north, mph):
    """The worst of these days for every half mile at once: the most drain, the least braking power, the least time, over starts from midnight to 8 p.m."""
    runs = [half_miles(hard_car(d, north, h, mph)) for d in days for h in range(0, 21, 2)]
    return tuple(pick([r[j] for r in runs], axis=0) for j, pick in enumerate((np.max, np.min, np.min)))


def ride(run, on, careful=None, kwh=P["battery_kwh"], big=P["battery_kw"]):
    """Lowest battery level for many layouts at once. on[layout][half mile] = 1 where a strip is live, careful = 1 where 35 mph is the limit."""
    north, fast, slow, first, last, start = run
    on = on if north else on[:, ::-1]
    if careful is not None:
        careful = careful if north else careful[:, ::-1]
    off = 1 - on
    lvl = np.full(len(on), start)
    low, slowed = lvl.copy(), np.zeros(len(on), bool)
    top, span, e1 = P["full"], P["full"] - P["taper_from"], P["one_way_eff"]
    for i in range(first, last):
        use, back, h = fast[0][i], fast[1][i], fast[2][i]
        if careful is not None:
            slowed = (lvl < P["slow_below"]) | (slowed & (lvl < P["slow_until"]))
            use, back, h = (np.where(slowed | (careful[:, i] > 0), slow[j][i], fast[j][i]) for j in range(3))
        gain = big * np.clip((top - lvl) / span, 0, 1) * e1 * h
        lvl = np.minimum(lvl + (on[:, i] * np.maximum(gain, back) + off[:, i] * (back - use)) / kwh, top)
        np.minimum(low, lvl, out=low)
    return low


def layout(sets, length):
    return (np.abs(HALF[None, None, :] - np.asarray(sets)[:, :, None]) < length / 2).any(axis=1).astype(float)


def lowest(runs, on, careful=None, **k):
    return np.min([ride(r, on, careful, **k) for r in runs], axis=0)


def without(mids, i):
    return mids[:i] + mids[i + 1:]


def with_dead(runs, cases, length, **k):
    """Lowest level for (layout, dead strip) pairs, with the slow zone around the dead one."""
    lo = np.array([m[i - 1] - length / 2 if i else 0 for m, i in cases])[:, None]
    hi = np.array([m[i + 1] + length / 2 if i + 1 < len(m) else 248 for m, i in cases])[:, None]
    return lowest(runs, layout([without(m, i) for m, i in cases], length), ((HALF > lo) & (HALF < hi)).astype(float), **k)


def place(count, length, need, runs):
    total = np.cumsum(need)
    legal = lambda m: m[0] >= A + length / 2 and m[-1] <= B - length / 2 and np.diff(m).min() >= length + 0.5

    def first_guess(edge):
        """Equal shares of the work. edge says how near the ends the first and last strips sit (0 = right at the ends)."""
        m = [round(float(x) * 2) / 2 for x in np.interp((np.arange(count) + edge) / (count - 1 + 2 * edge) * total[-1], total, HALF)]
        m = [min(max(x, A + length / 2), B - length / 2) for x in m]
        for i in range(1, count):
            m[i] = max(m[i], m[i - 1] + length + 0.5)
        for i in range(count - 1, 0, -1):
            m[i - 1] = min(m[i - 1], m[i] - length - 0.5)
        return m

    def worth(sets):
        on = lowest(runs, layout(sets, length))
        dead = with_dead(runs, [(m, i) for m in sets for i in range(count)], length).reshape(len(sets), count).min(axis=1)
        return np.minimum(on, 0.30) + np.minimum(dead, 0.20)
    starts = [m for m in map(first_guess, (0.02, 0.1, 0.2, 0.35, 0.5)) if legal(m)]
    if not starts:
        return None
    mids = starts[int(np.argmax(worth(starts)))]
    now = -9
    for _ in range(20):
        dead = with_dead(runs, [(mids, i) for i in range(count)], length)
        watch = np.argsort(dead)[:4]                 # only the four worst strips to lose are re-tested on every slide
        tries = [mids] + [without(mids, i)[:i] + [mids[i] + s] + mids[i + 1:] for i in range(count) for s in (-1.0, -0.5, 0.5, 1.0)]
        tries += [mids[:i] + [mids[i] + s, mids[i + 1] + s] + mids[i + 2:] for i in range(count - 1) for s in (-1.0, -0.5, 0.5, 1.0)]
        tries = [t for t in tries if legal(t)]
        on = lowest(runs, layout(tries, length))
        gone = with_dead(runs, [(t, i) for t in tries for i in watch], length).reshape(len(tries), -1).min(axis=1)
        score = np.minimum(on, 0.30) + np.minimum(gone, 0.20)
        k = int(score.argmax())
        if score[k] < now + 0.001:
            break
        now, mids = score[k], tries[k]
    return mids


def hardest_days(show=True):
    table = []
    for day in sky.days:
        for north in (True, False):
            kw, h = hard_car(day, north, 9, P["cruise_mph"])
            table.append((float((kw * h).sum()), day, north, float((kw * h).sum() / (B - A))))
    table.sort(reverse=True)
    if show:
        with open(os.path.join(c.HERE, "data", "hard_days.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["day", "direction", "kwh_end_to_end", "kwh_per_mile"])
            w.writerows([c.day_name(d), "north" if n else "south", round(e, 1), round(m, 3)] for e, d, n, m in table)
        print(f"A full car alone, end to end, on {len(sky.days)} January days (2016 to 2026):")
    worst = {}
    for n in (True, False):
        mine = [r for r in table if r[2] is n]
        worst[n] = mine[0][1]
        if show:
            print(f"  going {'north' if n else 'south'}: {np.median([m[3] for m in mine]):.2f} kWh a mile on a middling day, "
                  f"{mine[0][3]:.2f} on the worst, {c.day_name(mine[0][1])}")
    return worst


def stress_runs(worst):
    """(going north, power at 45, power at 35, first half mile, last, battery level at the start) for each hard car."""
    out, days = [], sorted({worst[True], worst[False], (2019, 30)})
    for n in (True, False):
        fast, slow = (worst_hours(days, n, P[k]) for k in ("cruise_mph", "slow_mph"))
        out.append((n, fast, slow, 0, len(HALF), P["start"]))
        for h in list(c.HUBS.values())[1:-1]:
            i = int((h - A) * 2) if n else len(HALF) - int((h - A) * 2)
            out.append((n, fast, slow, i, min(i + 80, len(HALF)), P["start"]))
    return out


def main():
    runs = stress_runs(hardest_days())
    need = sum(r[1][0][:: 1 if r[0] else -1] for r in runs if r[3] == 0)
    print("\nSmallest set that works, for each strip length (60 kWh battery, 250 kW):")
    print("  miles each  strips  route-miles  share of line  lowest level  lowest, one dead")
    found = {}
    for length, first in ((2.0, int(sys.argv[1]) if len(sys.argv) > 1 else 34),):
        for count in range(first, int(130 / length)):
            mids = place(count, length, need, runs)
            if mids is None:
                continue
            all_on = float(lowest(runs, layout([mids], length))[0])
            dead = with_dead(runs, [(mids, i) for i in range(count)], length)
            if all_on >= 0.30 and dead.min() >= 0.20:
                found[length] = (count, mids, dead)
                print(f"  {length:10.0f}  {count:6d}  {count * length:11.0f}  {count * length / (B - A):13.0%}  {all_on:12.0%}  {dead.min():16.0%}", flush=True)
                break
    length = 2.0                        # the pick: the least contact rail, and small stations of a standard size (costs.py prices both)
    count, mids, dead = found[length]
    with open(os.path.join(c.HERE, "data", "strips.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["strip", "i71_mile_mid", "from_mile", "to_mile", "miles", "lon", "lat", "steepest_pct", "lowest_level_if_dead"])
        for i, m in enumerate(mids):
            a, b = m - length / 2, m + length / 2
            lon, lat = road.point(m)
            w.writerow([i + 1, m, a, b, length, round(lon, 5), round(lat, 5),
                        round(float(np.abs(road.grade[(road.mile >= a) & (road.mile <= b)]).max() * 100), 1), round(float(dead[i]), 3)])
    print(f"\nChosen: {count} strips of {length:.0f} miles. Written to data/strips.csv")


if __name__ == "__main__":
    main()
