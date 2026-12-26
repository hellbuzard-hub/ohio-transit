"""Sums behind own_land_and_factories.md, parts 1, 3 and 4. Run: python3 own_land_sums.py   (needs numpy, about 2 seconds). Writes own_land_sums.json. The tax table is made by taxes.py.
It reads the lead's files (own_land.json, mill.json, beat.json, factories.json) and the line engineer's prices, and changes none of them."""
import contextlib, csv, io, json, os, sys
import numpy as np
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H)
J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8"))
rng = np.random.default_rng(7); N = 40000; tri = lambda a, b, c: rng.triangular(a, b, c, N); q = lambda z: [float(v) for v in np.percentile(z, (5, 50, 95))]
OUT = {}

# ---------- 1. land ----------
OL = J("lead", "worries", "own_land.json")["east, 2.0%"]; own, ac = OL["own_miles"], OL["acres"]; miles = own + 66.5            # 66.5 miles round Columbus were farmland already
strip = 120 * 5280 / 43560; per_mile = ac / own; OUT["acres_a_mile"] = per_mile
print(f"STRIP: 120 ft wide is {strip:.1f} acres a mile; with the hills the plan takes {ac:,} acres over {own} miles, {per_mile:.1f} a mile. Farmland in all: {miles:.0f} miles")
A = np.arange(20, 3001, 1.0); taken = per_mile * np.sqrt(A / 640); need = np.maximum(10, A / 10); r = taken / need; k = int(r.argmax())
print(f"  FARMLAND REVIEW (929.05: more than 10 acres or a tenth, whichever is greater): on a square farm crossed straight the strip comes closest at {A[k]:.0f} acres, {taken[k]:.1f} acres taken against {need[k]:.0f}: {r[k]:.0%} of the trigger; crossed corner to corner {r[k] * 2 ** .5:.0%}. On one long farm it takes {10 / per_mile:.2f} miles")
deep = (44 + 4 * OL["deepest_cut"]) * 5280 / 43560; print(f"  the deepest cut ({OL['deepest_cut']} ft, 44 ft bed, 2 to 1 sides) is {deep:.0f} acres a mile: 10 acres in {10 / deep:.2f} miles, so deep cuts do trigger it"); assert r.max() * 2 ** .5 < 1 < deep / per_mile
tr = {a: miles * 5280 / (a * 43560) ** .5 for a in (40, 80, 160)}; OUT["tracts"] = [tr[160], tr[80], tr[40]]
print(f"  OWNERS: tracts of 160 / 80 / 40 acres (guess) crossed in {miles:.0f} miles: " + " / ".join(f"{tr[a]:.0f}" for a in (160, 80, 40)))
sys.path.insert(0, os.path.join(W, "line-engineer"))
with contextlib.redirect_stdout(io.StringIO()): import costs as C
def farm_bridge(v): return C.all_in(120 * 16 * v["bridge"] + 24300 * v["move_earth"], v, highway=False)                         # 16 ft farm lane over the strip; bank: the plan's 56,000 cubic yards for a road, x .70 for the narrower top, x 5/8 for steeper ramps (guess)
fb = [farm_bridge(v) for v in C.V]; LAND = C.V[1]["land"]; OUT["farm_bridge_musd"] = [x / 1e6 for x in fb]
print(f"  FARM CROSSING: a farm bridge over the line costs ${fb[0] / 1e6:.1f} / {fb[1] / 1e6:.1f} / {fb[2] / 1e6:.1f} million all in, at the plan's own prices: as much as {fb[1] / LAND:.0f} acres at ${LAND:,}")
n = tri(tr[160], tr[80], tr[40]) * tri(.10, .20, .40); piece = tri(15, 35, 70); back = tri(.5, .7, .9)                          # share of tracts that need one, acres cut off, and the share of the price we get back from the neighbor: guesses
br = n * tri(*fb) / 1e6; buy = n * piece * LAND / 1e6; net = buy * (1 - back); OUT["farm_cross"] = dict(farms=q(n), bridges_musd=q(br), buy_musd=q(buy), net_musd=q(net)); f3 = lambda z: " / ".join(f"{v:.0f}" for v in q(z))
print(f"    farms that need one (guess): {f3(n)}; a bridge for each: ${f3(br)} million; buy the cut-off side instead: ${f3(buy)} million, ${f3(net)} million after resale")
# leave to build, with the same steps and guesses as permits.py
P = {x["id"]: x for x in csv.DictReader(open(os.path.join(H, "permits.csv"), encoding="utf-8"))}; NEWLAND = (1.5, 2.5, 4.5)      # years, guess: three times the farmland, but cases run side by side
def finish(ids, land=None):
    g = np.random.default_rng(1); f = {}
    for i, x in P.items():
        lo, mid, hi = (float(x[c]) for c in ("low_yr", "likely_yr", "high_yr")); lo, mid, hi = land if (land and i == "LAND") else (lo, mid, hi)
        f[i] = (f[x["after"]] if x["after"] else 0) + g.triangular(lo, mid, hi, 20000)
    m = np.maximum.reduce([f[i] for i in ids]); o = [float(P[i]["odds_pct_guess"]) / 100 for i in ids]; return [round(float(v), 1) for v in np.percentile(m, [10, 50, 90])], float(np.prod(o)), min(o)
ALL = ["LAW", "ORDC", "STB", "FHWA", "ODOT", "PUCO", "LAND", "OPSB", "WATER"]; OWN = [i for i in ALL if i not in ("FHWA", "ODOT")]
OUT["leave"] = dict(before=finish(ALL), own_part=finish(OWN, NEWLAND), whole_line=finish(ALL, NEWLAND))
for nm, z in OUT["leave"].items(): print(f"  LEAVE TO BUILD, {nm.replace('_', ' ')}: {z[0][0]} / {z[0][1]} / {z[0][2]} years; odds {z[1]:.1%} if every step is separate, {z[2]:.0%} at best (guesses)")
assert OUT["leave"]["before"][0] == [6.6, 7.8, 9.2], "should repeat permits.py"

# ---------- 3. steel at cost ----------
M, B, F = J("lead", "china", "mill.json"), J("lead", "china", "beat.json")["goods"], J("lead", "china", "factories.json")
cost = M["all of it, after the side income"]; gap = M["us_price"] - cost[1]; OUT["steel_gap"] = gap; st = {g: B[g]["steel_kg"] / 907.185 * gap / B[g]["value"] for g in ("Beds, tables and shelves", "Chairs and sofas", "Fitness and sports gear", "Small kitchen appliances")}
print(f"STEEL AT COST: ${cost[1]:.0f} a ton against ${M['us_price']} is ${gap:.0f} off; on {F['steel_tons'] / 1e6:.2f} million tons ${gap * F['steel_tons'] / 1e6:.0f} million a year. As a share of the goods' price at the port: " + ", ".join(f"{k} {v:.1%}" for k, v in st.items())); OUT["steel_share"] = st

# ---------- 4. the 3-2-2 shift and the day the pay week starts ----------
ON = [1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0]; DAY = ["Friday", "Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"]       # three on, two off, two on, three off, two on, two off; the block of three falls on Friday to Sunday so every second weekend is free
print("SHIFTS: 12 hours, 3-2-2: hours in the two pay weeks, overtime hours, extra pay"); OT = {}
for o, d in enumerate(DAY):
    w = [12 * sum(ON[(o + i) % 14] for i in range(7)), 12 * sum(ON[(o + 7 + i) % 14] for i in range(7))]; x = sum(max(0, h - 40) for h in w); OT[d] = (sorted(w), x, .5 * x / 84); print(f"  pay week starts {d:9s}: {w[0]} + {w[1]}, {x} overtime hours, {.5 * x / 84:.1%} more pay")
few, many = min(v[1] for v in OT.values()), max(v[1] for v in OT.values()); OUT["overtime"] = {d: v[1] for d, v in OT.items()}; assert (few, many) == (8, 20) and [d for d in OT if OT[d][1] == 20] == ["Friday", "Monday"]
wage = 48.92 * .70; OUT["bad_day_musd"] = .5 * (many - few) * 26 * wage * F["people"] / 1e6                                           # $48.92 an hour with benefits (BLS, beat.py); 70% of it pay (guess)
print(f"  the wrong day costs {.5 * (many - few):.0f} more hours of pay in two weeks for each person: about ${OUT['bad_day_musd']:.0f} million a year for {F['people']:,.0f} people (guess: 70% of $48.92 an hour is wages)")

if __name__ == "__main__": json.dump(OUT, open(os.path.join(H, "own_land_sums.json"), "w", encoding="utf-8", newline="\n"), indent=1, default=float)
