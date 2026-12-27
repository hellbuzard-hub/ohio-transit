"""What every flow of boxes earns for the first line, in dollars, against what the line must earn. One flow at a time.
Box counts alone mislead: a full box of heavy goods takes the place of more than one truckload, because our car carries 29.2 tons, and a long trip saves more than a short one.
What a truck carries (changed after audit 3; before, everything heavy was put in a box van):
  heavy  drinks, soap, soybeans in a closed van: 22 tons (sim/costs.py), so a box replaces 1.33 truckloads
  open   scrap, iron, bars and tubes on an open trailer: 24 tons at 80,000 lb (guess, 48,000 lb of load), 1.22 truckloads
  coil   Ohio lets a coil truck weigh 120,000 lb (Ohio Administrative Code 5501:2-1-01). That rig carries about 39 tons and costs about a fifth more a mile (guess): 0.9 truckloads. Half of coil trucks run that way (guess): 1.06
total.py uses these for the whole list. Run alone, this prints the new projects one by one. It writes nothing. Run: python3 work/lead/settle6/flows.py"""
import csv, json, sys
from model import *
ROOT = os.path.dirname(W); rd = lambda *p: list(csv.DictReader(open(os.path.join(ROOT, *p), encoding="utf-8"))); J = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
N_ = J("spec", "numbers.json"); TRUCK_TONS, SWARM_TONS = 22, (N_["box_full_lb"]["value"] - N_["box_empty_lb"]["value"]) / 2000      # sim/costs.py line 52
HEAVY, OPEN = SWARM_TONS / TRUCK_TONS, SWARM_TONS / 24; COIL = (OPEN + .9) / 2; LOADS = {"heavy": HEAVY, "open": OPEN, "coil": COIL, "ordinary": 1.0, "light": 1 / 1.42}
def kind_of(what, kind):
    """Which truck would carry it: coil on a coil trailer, other metal on an open trailer, the rest in a van."""
    w = what.lower()
    if kind != "heavy": return kind
    return "coil" if "coil" in w and "scrap" not in w else "open" if any(k in w for k in ("scrap", "iron", "steel", "tube")) else "heavy"
      # truckloads one 40 ft box replaces; a 53 ft box replaces one whole truckload of light goods
NEED = need71()                                                                                    # dollars a year
memo = {}
def earns(line, road, kind="ordinary", long=False, legs=0):
    """Dollars one box leaves for the line."""
    k = (round(line, 1), round(road, 1), kind, long, legs)
    if k not in memo: memo[k] = truck(road, D)["own"] * (1.0 if long else LOADS[kind]) - ours(line, D, long) - legs * D["leg_yard"]
    return memo[k]
class Flow:
    def __init__(s, group, what, n, first, branch, road, kind="ordinary", long=False, legs=0, days=300, extra=0, spur=0):
        """first, branch: miles on the first line and on a branch (before December 26, 2026: on the loop). legs: truck trips a box at the ends. spur: miles of side track to the site, paid for by the project, so its miles don't take a share. extra: dollars a box for anything else on the way."""
        kind = kind_of(what, kind); s.spur = spur; s.group, s.what, s.n, s.first, s.branch, s.road, s.kind, s.long, s.legs = group, what, [float(v) * days / 300 for v in (n if hasattr(n, "__len__") else (n, n, n))], first, branch, road, kind, long, legs
        s.g = earns(first + branch + spur, road, kind, long, legs) - extra; s.share = (first + spur) / (first + branch + spur); s.pays = float(np.median(s.g)) > 0
    def year(s, i=1): return s.n[i] * 300 * s.g * s.share                                            # the first line gets its share of the miles
def total(fs, i=1): return sum(f.year(i) for f in fs if f.pays)
if __name__ == "__main__":
    print(f"a heavy box replaces {HEAVY:.2f} truckloads; I-71 must earn ${np.median(NEED) / 1e6:,.0f}M a year")
    for f, l, r_, k, lg in ((135.1, 0, 121.7, "ordinary", False), (135.1, 0, 121.7, "heavy", False), (188.4, 33.3, 176.2, "heavy", False), (149.6, 0, 141.9, "ordinary", False), (225.7, 0, 210.5, "ordinary", True)): print(f"  {f + l:5.0f} line miles, {r_:4.0f} by road, {k:8s}{' 53 ft' if lg else ''}: a box leaves ${np.median(earns(f + l, r_, k, lg)):,.0f}")
    new = [Flow(q["project"], q["what"], [q["boxes_low"], q["boxes_likely"], q["boxes_high"]], float(q["first_line_miles"]), float(q["loop_miles"]), float(q["road_miles"]), q["weight_class"], q["box_ft"] == "53", float(q["city_ends"])) for q in rd("work", "mega-5000", "flows.csv")]
    print("\nTHE NEW PROJECTS: boxes a day; $ a box leaves; $ million a year for the first line (low, likely, high counts)")
    G = {}
    for f in new: G.setdefault(f.group, []).append(f)
    for g_, fs in sorted(G.items(), key=lambda z: -float(np.median(total(z[1])))): print(f"  {g_:38s} {sum(f.n[1] for f in fs):5.0f}   ${np.median(total(fs)) / 1e6 * 1e6 / max(1, sum(f.n[1] for f in fs) * 300):6,.0f}   " + "  ".join(f"{np.median(total(fs, i)) / 1e6:5.0f}" for i in range(3)))
    print(f"  all new: {sum(f.n[1] for f in new):.0f} boxes a day, ${np.median(total(new)) / 1e6:.0f}M a year, {np.median(total(new) / NEED):.0%} of what I-71 must earn; at the high counts {np.median(total(new, 2) / NEED):.0%}")
