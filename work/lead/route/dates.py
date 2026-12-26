"""The dates with the first line on its own land. Buying about 212 miles of farmland takes longer than 66.5, so we buy it in two lots: first the 94 miles from Jeffersonville to Intel, dug first, then the rest while that is being dug.
How long land buying takes, from two real jobs. Indiana bought 615 pieces for the first three parts of I-69 in about two and a half years: first ones in 2009, 209 by August 2010, money set aside up to June 2011 (https://www.ibj.com/articles/21561-southwest-indiana-farmers-in-i-69-s-path-upset-over-land-offers).
California made its first offers for 119 miles of rail line in spring 2013 and was still buying eleven years later (https://aol.com/more-california-high-speed-rail-123000366.html); it needed 2,294 pieces (https://en.wikipedia.org/wiki/Construction_of_California_High-Speed_Rail).
The law helper had guessed 1.5 / 2.5 / 4.5 years for all of it (work/law-and-permits/own_land_sums.py), before anybody had counted the pieces.
The formulas are the build planner's (work/build-planner/build.py, part 3). With the old leave they must give the old dates again. The pace of building stays: no more night work with a lane shut, but more earth to move (guess: the two cancel).
Run: python3 work/lead/route/dates.py    Writes dates.json."""
import csv, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8")); TODAY = 2026.98
OLD, LAW = J("build-planner", "results.json")["dates"], J("law-and-permits", "own_land_sums.json")["leave"]; I71, LOOP, ENDS, rate = J("..", "spec", "numbers.json")["i71_mi"]["value"], 443, 25, (30, 20, 12)
FIRST = 94; LOT1, LOT2 = (1.5, 2.5, 6), (2, 4, 10)                         # miles in the first lot, and years to buy each lot once Washington says yes (guesses, from the two jobs above)
P = {x["id"]: x for x in csv.DictReader(open(os.path.join(W, "law-and-permits", "permits.csv"), encoding="utf-8"))}; ALL = ("LAW", "ORDC", "STB", "FHWA", "ODOT", "PUCO", "LAND", "OPSB", "WATER")
def leave(land):
    """Years until everything needed to dig is in hand, 1 in 10, 1 in 2, 9 in 10: the law helper's own chain of steps, with this time for the land."""
    g = np.random.default_rng(1); f = {}
    for i, x in P.items(): f[i] = (f[x["after"]] if x["after"] else 0) + g.triangular(*(land if i == "LAND" else [float(x[c]) for c in ("low_yr", "likely_yr", "high_yr")]), 20000)
    return [float(v) for v in np.percentile(np.maximum.reduce([f[i] for i in ALL]), [10, 50, 90])]
assert [round(v, 1) for v in leave((1.5, 2.5, 4.5))] == LAW["whole_line"][0], "should repeat the law helper's own sum"
def dates(one, two=None):
    b3 = [TODAY + x for x in one]; free = OLD["nobody aboard"]; two = two or one
    o3 = [max(max(b + FIRST / (3 * r), TODAY + l2) + (I71 - FIRST) / (3 * r) + t, f) for b, l2, r, t, f in zip(b3, two, rate, (.5, .75, 1.5), free)]                 # the second lot must be ours before anyone digs there
    b4 = [max(a + g, o + .25) for a, o, g in zip(b3, o3, (1, 2, 4))]; o4 = [a + (LOOP + ENDS) / (4 * r) + t for a, r, t in zip(b4, rate, (.5, .75, 1.5))]
    return {**{k: OLD[k] for k in ("first test", "stage 1 ends", "nobody aboard")}, "I-71 starts": b3, "I-71 opens": o3, "loop starts": b4, "loop opens, 10,000 a day possible": o4}
was = dates(LAW["before"][0]); assert all(abs(a - b) < .01 for k in OLD for a, b in zip(was[k], OLD[k])), "the old leave no longer gives the build planner's dates"
A, B = leave(LOT1), leave(LOT2); new, whole = dates(A, B), dates(B)
R = dict(dates={k: [round(x, 2) for x in v] for k, v in new.items()}, was={k: [round(x, 2) for x in v] for k, v in OLD.items()}, leave_years=[round(v, 1) for v in A], all_land_years=[round(v, 1) for v in B], leave_years_before=LAW["before"][0], later=round(A[1] - LAW["before"][0][1], 1),
         first_lot_mi=FIRST, lots_years=[LOT1, LOT2], opens_if_all_land_first=[round(v, 2) for v in whole["I-71 opens"]])
json.dump(R, open(os.path.join(H, "dates.json"), "w", encoding="utf-8", newline="\n"), indent=1); [print(f"{k:34s}{v[1]:8.1f} ({v[0]:.1f} to {v[2]:.1f})   was {OLD[k][1]:.1f}") for k, v in new.items()]; print("if all the land had to be ours before the first shovel, it would open", R["opens_if_all_land_first"])
