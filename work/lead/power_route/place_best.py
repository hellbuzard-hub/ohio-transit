"""Finds the fewest 2-mile strips that hold on the hardest AND the coldest January day, with any one strip dead. Three counts at a time.
Run: python3 work/lead/power_route/place_best.py 43 48      Prints a line for each count. Writes data/strips.csv for the first that keeps 20% all on and 18% with one dead."""
import csv, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, place_strips as p
COLD, KEEP_ON, KEEP_DEAD, L = (2019, 30), 0.20, 0.18, 2.0


def one(count):
    runs = p.stress_runs(p.hardest_days(False)) + p.stress_runs({True: COLD, False: COLD})
    need = sum(r[1][0][:: 1 if r[0] else -1] for r in runs if r[3] == 0); mids = p.place(count, L, need, runs)
    if mids is None: return count, None, 0, [0]
    return count, mids, float(p.lowest(runs, p.layout([mids], L))[0]), [float(v) for v in p.with_dead(runs, [(mids, i) for i in range(count)], L)]


if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3]); best = None
    with Pool(3) as pool:
        for count, mids, on, dead in pool.imap(one, range(a, b + 1)):
            print(f"{count} strips: lowest battery {on:.0%} with all on, {min(dead):.0%} with one dead", flush=True)
            if best is None and mids and on >= KEEP_ON and min(dead) >= KEEP_DEAD: best = count, mids, dead
    if best:
        with open(os.path.join(c.HERE, "data", "strips.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["strip", "i71_mile_mid", "from_mile", "to_mile", "miles", "lon", "lat", "steepest_pct", "lowest_level_if_dead"])
            for i, m in enumerate(best[1]):
                lon, lat = p.road.point(m); g = abs(p.road.grade[(p.road.mile >= m - L / 2) & (p.road.mile <= m + L / 2)]).max() * 100
                w.writerow([i + 1, m, m - L / 2, m + L / 2, L, round(lon, 5), round(lat, 5), round(float(g), 1), round(best[2][i], 3)])
        print("chosen:", best[0])
