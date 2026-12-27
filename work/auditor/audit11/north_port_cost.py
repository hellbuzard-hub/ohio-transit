"""Audit 11: what the average box costs at 10,000 a day if Cleveland's port stands where the film puts it (mile 210.9), not where the sums put it (mile 227.0).
Truck time beyond the priced swap trip: guesses of mine, marked. The rest are the project's own inputs through my own sum (own_money.py). Run: python -B north_port_cost.py"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import own_money as M
H = os.path.dirname(os.path.abspath(__file__)); L = [l.split() for l in open(os.path.join(H, "..", "..", "lead", "legs", "nets", "plan_10000.net"), encoding="utf-8")]; T = [" ".join(r[4:]) for r in L if r[0] == "H"]
WEST = {"Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo"}; south = west = tot = 0
for r in L:
    if r[0] != "F": continue
    a, b, n = T[int(r[1])], T[int(r[2])], float(r[3]); tot += n
    if "Cleveland" in (a, b): o = b if a == "Cleveland" else a; west += n * (o in WEST); south += n * (o not in WEST)
d = 227.0 - 210.9; print(f"boxes a day with an end in Cleveland: {south + west:,.0f} of {tot:,.0f}; {west:,.0f} go on to the Toledo branch, {south:,.0f} south")
road, mph, hour, back = M.tri(1.0, 1.1, 1.25), M.tri(35, 50, 60), M.tri(80, 95, 110), M.tri(.2, .5, .8)              # road miles for each mile of line (guess), highway speed with traffic (guess); $ an hour and full returns as in work/inventor/ideas.py
extra = 2 * d * road / mph * hour / (1 + back); LB = 137.43; up = M.UP; mile = (M.ours(LB + 1, M.P10, up=up, boxes=10000) - M.ours(LB, M.P10, up=up, boxes=10000)); print(f"each Cleveland box: ${np.median(extra):.0f} more truck; a mile on our line is worth ${np.median(mile):.2f}")
new = M.yard + ((south + west) * extra - south * d * mile + west * d * mile) / tot; c0, c1 = 100 * (1 - M.yard / M.T), 100 * (1 - new / M.T)
print(f"average box at 10,000 a day: ${np.median(M.yard):.0f} becomes ${np.median(new):.0f}; cheaper than a truck {np.median(c0):.1f}% becomes {np.median(c1):.1f}%; chance of 25%: {np.mean(c0 >= 25):.0%} becomes {np.mean(c1 >= 25):.0%}")
json.dump(dict(cleveland_boxes=round(south + west), of=round(tot), west=round(west), extra_truck=M.p(extra).tolist() if hasattr(M.p(extra), "tolist") else [float(x) for x in M.p(extra)], box=[float(np.median(M.yard)), float(np.median(new))], cheaper=[float(np.median(c0)), float(np.median(c1))]), open(os.path.join(H, "north_port_cost.json"), "w", encoding="utf-8", newline="\n"), indent=1)
