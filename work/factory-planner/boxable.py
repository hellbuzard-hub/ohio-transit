"""Is there enough freight in Ohio for this line? What fits a box, how far it goes, and how much of it is near the line.

Run: python3 work/factory-planner/boxable.py        (no internet needed, about 15 seconds)

Data, all in work/factory-planner/data/:
  cfs2002_ohio_lines.txt   lines copied word for word from the 2002 federal Commodity Flow Survey for Ohio
                           https://www2.census.gov/programs-surveys/cfs/tables/2002/states/ec02tcf-oh.pdf
                           Old, but it is the newest one I could open. It counts shipments that start in Ohio.
  ohio_people_by_tract_2020.txt   where every Ohioan lives, by neighborhood, 2020 census
                           https://www2.census.gov/geo/docs/reference/cenpop2020/tract/CenPop2020_Mean_TR39.txt
Tons trucked inside Ohio in 2022: Ohio DOT, Maritime Plan Working Paper 5, Figure 12 (page numbered 15)
  https://dam.assets.ohio.gov/image/upload/pg_30-38/transportation.ohio.gov/statewide-planning/maritime/OMP-WP5.pdf
"""
import os
import re

from line import people, nearest

HERE = os.path.dirname(os.path.abspath(__file__))
TRUCKED_INSIDE_OHIO_2022 = 357_953_000      # tons, both ends in Ohio, by truck
DAYS = 300
# Share of each kind of goods that would go in a closed 40 ft box. My judgment, so a guess. Anything not listed counts as 0:
# stone, sand, gravel, ore, coal, grain, feed, live animals, logs, gasoline, fuel oil, basic chemicals, fertilizer, waste.
FIT = {"05": 1, "06": 1, "07": 1, "08": 1, "09": 1, "21": 1, "23": 1, "24": 1, "26": 1, "27": 1, "28": 1, "29": 1, "30": 1, "31": .25,
       "32": 1, "33": 1, "34": 1, "35": 1, "36": .5, "37": .25, "38": 1, "39": 1, "40": 1, "43": 1}
num = lambda s: int(s.replace(" ", "").replace(",", "")) if re.fullmatch(r"[\d ,]+", s) else None


def survey():
    goods, dist, inside, table, code, mode = [], {}, None, "", None, ""
    for l in open(os.path.join(HERE, "data", "cfs2002_ohio_lines.txt"), encoding="utf-8").read().split("\n"):
        if l.startswith("##"):
            table = l[9:10]
            continue
        head = re.match(r"^SCTG (\d\d(?:-\d\d)?), (.*)$", l)
        if head:
            code, name = head.groups()
            continue
        m = re.match(r"^(.+?) ((?:\d[\d ]*|S|-)) (\d*\.\d|S|-) ((?:\d[\d ]*|S|-)) (\d*\.\d|S|-) ((?:\d[\d ]*|S|-)) (\d*\.\d|S|-)(?: .*)?$", l)
        if not m:
            continue
        label, tons, ton_miles = m.group(1), num(m.group(4)), num(m.group(6))
        if table == "3":
            if label in ("Total", "Truck3"):
                mode = label
            dist[(mode, label)] = (tons, ton_miles)
        elif table == "6" and code:
            goods.append((code, name, tons, ton_miles))
            code = None
        elif table == "7" and label == "Ohio":
            inside = (tons, ton_miles)
    return goods, dist, inside


def near_share(miles, cache={}):
    """Share of Ohio's people who live within so many miles of the line."""
    if not cache:
        cache["d"] = [(nearest(lon, lat)[0], n) for lon, lat, n in people()]
    return sum(n for d, n in cache["d"] if d <= miles) / sum(n for _, n in cache["d"])


def market():
    """(low, likely, high) boxes a day that already move inside Ohio and could ride, and the parts of the sum."""
    goods, dist, inside = survey()
    all_t, all_tm = dist[("Truck3", "Truck3")]
    fit_t = sum(t * FIT.get(c, 0) for c, _, t, _ in goods if t) / all_t
    fit_tm = sum(tm * FIT.get(c, 0) for c, _, _, tm in goods if tm) / all_tm
    # Tons that stay in Ohio, less every ton that went under 50 miles. A floor: some of those short trips left the state.
    far = (inside[0] - dist[("Total", "Less than 50 miles")][0]) / inside[0]
    near = {m: near_share(m) for m in (3, 5, 8)}
    out = [TRUCKED_INSIDE_OHIO_2022 * f * b * near[n] ** 2 / t / DAYS for f, b, n, t in
           ((far, fit_t, 3, 22), (far * 1.15, (fit_t + fit_tm) / 2, 5, 18), (far * 1.4, fit_tm, 8, 15))]
    return out, dict(goods=goods, dist=dist, inside=inside, fit_t=fit_t, fit_tm=fit_tm, far=far, near=near, all_t=all_t)


if __name__ == "__main__":
    (lo, mid, hi), k = market()
    shown = sum(t for _, _, t, _ in k["goods"] if t)
    under = k["dist"][("Truck3", "Less than 50 miles")][0]
    print(f"PROOF the average ton that stays in Ohio goes {k['inside'][1] * 1e6 / (k['inside'][0] * 1e3):.0f} miles "
          f"({k['inside'][1]:,} million ton-miles over {k['inside'][0]:,} thousand tons, 2002, all ways of moving it)")
    print(f"PROOF {under / k['all_t']:.0%} of truck tons that start in Ohio go under 50 miles in a straight line (2002)")
    print(f"PROOF fits a box: {k['fit_t']:.0%} of truck tons, {k['fit_tm']:.0%} of truck ton-miles (2002; which goods fit is a guess). "
          f"The survey hid {(k['all_t'] - shown) / k['all_t']:.0%} of the tons, counted here as not fitting")
    print("  heaviest goods that do not fit: " + "; ".join(f"{n.split(',')[0].lower()} {t / 1000:.0f}" for c, n, t, _ in
          sorted((g for g in k["goods"] if g[2] and not FIT.get(g[0], 0)), key=lambda g: -g[2])[:7]) + " (million tons)")
    print("  heaviest goods that do fit: " + "; ".join(f"{n.split(',')[0].lower()} {t / 1000:.0f}" for c, n, t, _ in
          sorted((g for g in k["goods"] if g[2] and FIT.get(g[0], 0) == 1), key=lambda g: -g[2])[:7]) + " (million tons)")
    print("PROOF Ohioans who live near the line: " + ", ".join(f"{v:.0%} within {m} miles" for m, v in k["near"].items()) + " (2020 census)")
    print(f"  tons inside Ohio that go 50 miles or more: at least {k['far']:.0%}")
    print(f"PROOF freight that could ride today: about {mid:,.0f} boxes a day ({lo:,.0f} to {hi:,.0f}), a guess built on the numbers above")
    print(f"PROOF so 1,000 a day is {1000 / mid:.0%} of it, and the sheet's 6,000 a day is {6000 / mid:.1f} times it")
