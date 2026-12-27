"""Does it add up to 5,000 a day, and does that pay for the first line? Every flow counted once, each in dollars (flows.py). Run: python3 work/lead/settle6/total.py     Writes total.json.
Changed after audit 3 (work/auditor/audit3.md), which found the first count too rosy ($402 million a year):
  1. Of today's freight that could ride, a quarter does (a tenth to 45%), the same guess the sea line's own sum uses. "ceiling" below still shows what it earns if all of it rides.
  2. Steel is set against open trailers and Ohio's 120,000 lb coil trucks, not box vans (flows.py).
  3. The mill's coil is counted without the scrap that rides back.
  4. While only the first line is there, Lorain's iron goes by truck to its north end, 25 road miles. The branch to Toledo passes 9 miles from the plant, so from then on the boxes are filled at Lorain, for 10 miles of side track and an exit.
  6. The four makers of bulky goods are left out: 24 boxes a day don't pay for their own side track, over 8 miles at Mansfield.
  5. New: the side tracks to the new sites and the train yard's cranes and tracks are paid for out of what they earn. Nobody had charged them.
Changed on December 26, 2026, when two branches took the loop's place. Every box that needs track beyond the first line goes from its own town to its own town on the measured network (work/lead/legs/net.py). Three kinds stay on trucks:
  boxes to or from a town without our track: Lima, Findlay, Sidney, Springfield, Middletown, Lordstown, and the four on the state's own line, which no bill of ours holds;
  boxes that would leave nothing over, because our way is long or a truck has to finish the trip;
  boxes that start and end under 40 miles apart (the traffic model's rule).
Changed again that day: the first line ends at Cleveland's yard, and the last 7.6 miles of I-71 come with the branch to Toledo. Two things on the list feel it while only the first line is there: Lorain's iron goes 32 road miles by truck, not 25, and the boxes of the site in North Royalton change to a truck at the yard (ROY1).
The ports at Dayton and Toledo stop 15.6 and 10.4 miles short of downtown. A box with an end there pays a truck for the last stretch, at the price of a short swap-yard trip (work/inventor/report.md)."""
from flows import *
sys.path.insert(0, os.path.join(H, "..", "legs")); import net as NT
G5 = J("work", "mega-5000", "mega5000.json"); AVG = (135.1, 121.7); ROADS5 = {(q["frm"], q["to"], q["what"][:12]): q["road_miles"] for q in G5["in_sight_flows"]}
MI5 = {(q["frm"], q["to"], q["what"][:12]): (q["first_line_miles"], q["loop_miles"]) for q in G5["in_sight_flows"]}
F, WANT, STAY = [], [], {}                                                                         # WANT: boxes that need track beyond the first line, town to town. STAY: how many of each group's stay on trucks
def three(n): return [float(v) for v in (n if hasattr(n, "__len__") else (n, n, n))]
def want(group, what, a, b, n, road, kind="ordinary", long=False, days=300, general=False): WANT.append(dict(group=group, what=what, a=a, b=b, n=[v * days / 300 for v in three(n)], road=road, kind=kind_of(what, kind), long=long, general=general))
for q in rd("work", "factory-planner", "mega_flows.csv"):
    k = (q["from"], q["to"], q["what"][:12]); g5, w5, k5 = "The steel mill" if q["project"] == "steel" else "The chip plants", f"{q['from']} to {q['to']}: {q['what']}", "heavy" if q["project"] == "steel" else "ordinary"
    if MI5[k][1]: want(g5, w5, q["from"], q["to"], float(q["boxes_per_day"]), ROADS5[k], k5, days=350)
    else: F.append(Flow(g5, w5, float(q["boxes_per_day"]), MI5[k][0], 0, ROADS5[k], k5, days=350))
for q in rd("work", "factory-planner", "demand.csv"):
    k = (q["from"], q["to"], q["what"][:12]); a, b = MI5[k]; g5, w5, k5 = "Shippers we can name", f"{q['from']} to {q['to']}: {q['what']}", "heavy" if "steel" in q["what"] or "soap" in q["what"] or "beer" in q["what"] else "ordinary"
    if b: want(g5, w5, q["from"], q["to"], float(q["boxes_per_day"]), NT.road(q["from"], q["to"]), k5)
    else: F.append(Flow(g5, w5, float(q["boxes_per_day"]), a, 0, a / 1.11, k5))
BOTH_ENDS = .34                                                                                    # the share of the traffic model's pattern with both ends on the first line: work/traffic-new
def everywhere(group, what, n, long=False, home=None):
    """n boxes a day spread over the towns as the traffic model spreads them (net.py). The ones with both ends on the first line are one flow, on the average trip, as before"""
    n = three(n)
    if home is None: F.append(Flow(group, "both ends on the first line, average trip", [v * BOTH_ENDS for v in n], AVG[0], 0, AVG[1], "ordinary", long))
    for (a, b), w in NT.pattern(home).items():
        if not {a, b} <= NT.FIRST_TOWNS: want(group, what, a, b, [v * w for v in n], None if {a, b} & NT.NOBILL else NT.road(a, b), "ordinary", long, general=True)
SWITCH = (.10, .25, .45); TODAY = (340, 1240, 4200)                                               # share that changes over, guess: work/sea-line/sea.py
everywhere("Freight that moves today", "between towns", [a * b for a, b in zip(TODAY, SWITCH)]); everywhere("Amazon", "between cities", (150, 400, 850), True)
r5 = json.load(open(os.path.join(H, "road.json")))["Clyde"]
STEEL_IN = round(16e6 * 90 / 2000 / 300 / 29.2)            # the washers' steel, 90 lb each (guess, mega2.py): it is the mill's own coil, already counted there
everywhere("Whirlpool, parts and goods", "parts without the steel, motors and other goods", 146 - STEEL_IN + 34 + 120, True, "Clyde"); want("Whirlpool, washers", "to Columbus: Ohio's own buyers and the far West by train", "Clyde", "Columbus South", G5["washers_with_two_ends"], r5["Columbus South"], "ordinary", True)
SITES = {f["properties"]["name"]: f["properties"] for f in J("work", "mega-5000", "sites.geojson")["features"]}; sp_ = lambda n: SITES[n]["spur_miles"] if n in SITES else 0
rng = np.random.default_rng(26); TRUCK_IN = rng.triangular(220, 294, 400, len(np.ravel(D["rate"])))  # $ a box of iron, Lorain to Cleveland's yard: 31.8 road miles (router.project-osrm.org), about 2.16 hours a turn at $95 an hour, 24 tons a load, 29.2 a box, then $1.50 a ton to load the boxes. Guess. To the Turnpike it was 25.3 miles, 1.9 hours, $265
ROAD_LOR, FIRST_LOR = 176.2, round(186.5 - NT.TAIL_MI, 1); ROY, ROY1, ROY2 = "North Royalton 118 acres", [], []      # ROY: the one site of ours on the last 7.6 miles, with 170 boxes a day. ROY1: until those miles are built, its boxes change to a truck at Cleveland's yard, 10.4 road miles away (router.project-osrm.org), at the price of a swap-yard trip. ROY2: after that, over its own side track
NEWF, IRON1 = [], []                                            # IRON1: Lorain's iron by truck to our north end, while only the first line is there
def iron_(group, what, n): IRON1.append(Flow(group, what, n, FIRST_LOR, 0, ROAD_LOR, "heavy", extra=TRUCK_IN)); return Flow(group, what, n, NT.on_first("Elyria-Lorain", "Jeffersonville"), NT.STEPS[0][2] + NT.SIDE_LORAIN, ROAD_LOR, "heavy", extra=1.50 * 29.2)      # and filled at Lorain once the branch is there
for q in rd("work", "mega-5000", "flows.csv"):
    n3 = [q["boxes_low"], q["boxes_likely"], q["boxes_high"]]
    if q["project"] == "Lake iron plant": NEWF.append(iron_(q["project"], q["what"], n3)); continue
    sp = min(float(q["loop_miles"]), sp_(q["from"]) + sp_(q["to"]))
    if float(q["loop_miles"]) - sp > .5: assert q["project"] == "Data center gear", q; want(q["project"], q["what"], "Lordstown", "Columbus North", n3, float(q["road_miles"]), q["weight_class"], q["box_ft"] == "53"); continue
    if ROY in (q["from"], q["to"]) and q["project"] != "Four makers of bulky goods":
        a_ = lambda branch, legs, spur: Flow(q["project"], q["what"], n3, round(float(q["first_line_miles"]) - NT.TAIL_MI, 1), branch, float(q["road_miles"]), q["weight_class"], q["box_ft"] == "53", float(q["city_ends"]) + legs, spur=spur)
        ROY1.append(a_(0, 1, sp - sp_(ROY))); ROY2.append(a_(NT.TAIL_MI, 0, sp)); NEWF.append(ROY2[-1]); continue
    NEWF.append(Flow(q["project"], q["what"], n3, float(q["first_line_miles"]), 0, float(q["road_miles"]), q["weight_class"], q["box_ft"] == "53", float(q["city_ends"]), spur=sp))
# side tracks: work/line-engineer/costs.py's price a mile at 5% over 40 years, and half the main line's upkeep (guess, one track). Each site's track is charged to the project that needs it most
SPUR_OF = {"Commerce Park 71, Lodi": "Steel users' park", "5669 Greenwich Road, Seville": "Car plant and its parts makers", "North Nelson Avenue, Wilmington": "Car plant and its parts makers", "Tolliver Fields, Wilmington": "Food and drinks campus", "North Royalton 118 acres": "Import warehouses at both ends",
           "350 Center Street, Seville": "Scrap yards at the ports", "Mason Research Park North": "Import warehouses at both ends", "220 Tappan Drive North, Mansfield": "Four makers of bulky goods", "Mason Farm, Lebanon": "Scrap yards at the ports", "Kingsview Drive, Lebanon": "Four makers of bulky goods", "Rickenbacker South Industrial Rail Park": "Import warehouses at both ends", "Ontario Commerce Park, Mansfield": "Recycled paper mill", "58.64 acre site, Ashland": "Farm goods in the boxes going back"}
SM = N_["spur_musd_per_mile"]; A_MILE = spread([SM["low"], SM["value"], SM["high"]], False) * 1e6 * crf(D["rate"], 40) + D["track_upkeep"] / 2; PAID = {}
for n, g_ in SPUR_OF.items(): PAID[g_] = PAID.get(g_, 0) + sp_(n) * A_MILE
HUB = J("work", "ohio-ports", "ports.json")["hub"]["1000"]; YARD = [a - b for a, b in zip(HUB["cost"], HUB["stand_cost"])]; PAID["A second train yard at Rickenbacker"] = spread([min(YARD), YARD[1], max(YARD)], False) * 1e6 * crf(D["rate"], 40)   # cranes, tracks and ground; the stands are in every box's price already
half, half_t = G5["half_the_imports_adds"]; per = lambda t_: t_ / 29.2 / 300; MO = J("work", "factory-planner", "mega_out.json")
coilF = [f for f in F if f.group == "The steel mill" and "coil" in f.what and "scrap" not in f.what]; coilW = [w for w in WANT if w["group"] == "The steel mill" and "scrap" not in w["what"]]; coil = sum(f.n[1] for f in coilF) + sum(w["n"][1] for w in coilW); have_scrap = sum(f.n[1] for f in F if f.group == "The steel mill" and "scrap" in f.what) + sum(w["n"][1] for w in WANT if w["group"] == "The steel mill" and "scrap" in w["what"]); like = lambda fs, i=1: sum(f.n[i] for f in fs); of = lambda g_: [f for f in NEWF if f.group == g_]
more_coil = coil * .70 / .40 - coil - like(of("Steel users' park")); iron = per(MO["steel_iron_mt"] * 1e6) - like(of("Lake iron plant")); scrap = per(MO["steel_scrap_mt"] * 1e6 * .30) - have_scrap - like(of("Scrap yards at the ports")); MF = "The mill at full size, all by box"
EXTRA = [Flow("A second train yard at Rickenbacker", "half of the sea boxes Ohio buys, off trains", half, half_t / half * 135, 0, half_t / half * 135 * .95)]
MILLX = [Flow(MF, f.what, like([f]) * more_coil / coil, f.first, 0, f.road, "heavy") for f in coilF] + [iron_(MF, "iron from Lorain", iron)] + [Flow(MF, f.what, like([f]) * scrap / like(of("Scrap yards at the ports")), f.first, 0, f.road, "heavy", spur=f.spur) for f in of("Scrap yards at the ports")]
for w in coilW: want(MF, w["what"], w["a"], w["b"], w["n"][1] * more_coil / coil, w["road"], "heavy")
# ---- the boxes in WANT, laid on the track that is built
LIN = {}
def lin(kind, long):
    """what a box leaves is a straight line in our miles and road miles: a fixed part, so much a line mile, so much a road mile"""
    if (kind, long) not in LIN: z = earns(100, 100, kind, long); l_ = (earns(200, 100, kind, long) - z) / 100; r_ = (earns(100, 200, kind, long) - z) / 100; c0 = z - 100 * l_ - 100 * r_; assert np.allclose(earns(250, 180, kind, long), c0 + 250 * l_ + 180 * r_, rtol=1e-6), "not a straight line"; LIN[kind, long] = (c0, l_, r_)
    return LIN[kind, long]
_OK = {}
def pays(L, w):
    k = (round(L, 2), round(w["road"], 2), w["kind"], w["long"], NT.trucks(w["a"], w["b"]))
    if k not in _OK: c0, l_, r_ = lin(w["kind"], w["long"]); _OK[k] = float(np.median(c0 + L * l_ + w["road"] * r_ - k[4] * D["leg_yard"])) > 0
    return _OK[k]
def way(w, d, straight=99):
    """our miles for these boxes on the track d; None if there is no track. straight: only if our way is under this many times the road's miles"""
    L = d[NT.ix[w["a"]], NT.ix[w["b"]]] + (NT.SIDE_CLYDE if "Clyde" in (w["a"], w["b"]) else 0)
    return L if L < 1e8 and not {w["a"], w["b"]} & NT.NOBILL and L <= straight * w["road"] else None
def rides(w, d, straight=99):
    """the same; None too if a truck does it for less"""
    L = way(w, d, straight); return L if L is not None and pays(L, w) else None
def place(a, b): on = [x for x, t in (("Toledo", {"Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo"}), ("Dayton", {"Dayton"})) if {a, b} & t]; return "from one branch to the other" if len(on) == 2 else f"with an end on the branch to {on[0]}"
def lay(rows, d=NT.ways(), stay=None):
    """the boxes that ride, as flows; stay counts the others by group. General freight is added up by the branch it uses; named loads stay on their own"""
    G_, out = {}, []
    for w in rows:
        L = rides(w, d); n = np.array(w["n"])
        if L is None:
            if stay is not None: stay[w["group"]] = stay.get(w["group"], 0) + float(n[1])
            continue
        k = (w["group"], place(w["a"], w["b"]) if w["general"] else w["what"], w["kind"], w["long"]); q = G_.setdefault(k, [np.zeros(3), np.zeros(4)]); q[0] += n; q[1] += n[1] * np.array([NT.on_first(w["a"], w["b"]), L, w["road"], NT.trucks(w["a"], w["b"])])
    for (g_, what, kind, long), (n, s_) in G_.items(): first, L, road, legs = s_ / n[1]; out.append(Flow(g_, what, n, round(first, 1), round(L, 1) - round(first, 1), round(road, 1), kind, long, round(legs, 4)))
    return out
LAID = lay(WANT, stay=STAY); F += [f for f in LAID if f.group not in (MF, "Data center gear")]; NEWF += [f for f in LAID if f.group == "Data center gear"]; MILLX += [f for f in LAID if f.group == MF]
EXTRA += MILLX; EXTRA0 = list(EXTRA)                                                              # the list as it stood before December 25, 2026
sys.path.insert(0, os.path.join(H, "..", "china")); import flows24                               # 24 automated factories in four parks right beside the track (work/lead/china/): the owner's wish of December 25, 2026
FAC = [f for f in flows24.freight(Flow) if f.pays]; YARD_BOX = spread([min(YARD), YARD[1], max(YARD)], False) * 1e6 * crf(D["rate"], 40) / 1000
EXIT = spread([5.5, 6.8, 11.6], False) * 1e6 * (crf(D["rate"], 40) + .01)      # a new exit from the main line on farmland, $ million (the traffic engineer's count of the line engineer's prices, work/traffic-own/results.json); 1% a year to keep it (guess)
def fac_paid(fs, parks): return parks * 1.0 * A_MILE + min(parks, 3) * EXIT + YARD_BOX * sum(f.n[1] for f in fs if "trains" in f.what and f.pays)       # what the factories' freight costs the line on top: a mile of side track in each park, a new exit for three of the four (the fourth sits at the mill's own stop), and their share of a bigger train yard at Rickenbacker, priced like the second one (the auditor's point)
PAID[flows24.GROUP] = fac_paid(FAC, len(flows24.PARKS)); EXTRA += FAC      # Boxes a truck moves for less stay on trucks and are not counted
LEFT_OUT = [f for f in NEWF if f.group == "Four makers of bulky goods"]; NEWF = [f for f in NEWF if f not in LEFT_OUT]
# ALONE: what rides while only the first line is there
ALONE = [f for f in F + NEWF + EXTRA if f.branch == 0] + IRON1 + ROY1; ROY_TRACK = sp_(ROY) * A_MILE; ROY_GAIN = sum(f.n[1] * 300 * f.g for f in ROY2 if f.pays) - sum(f.n[1] * 300 * f.g for f in ROY1 if f.pays) - ROY_TRACK; assert round(sum(f.n[1] for f in ROY1)) == 170      # ROY_TRACK: a year of its side track, not built before the last miles are. ROY_GAIN: what that site brings more once they are
PAID_BR = {"Lorain's iron: 10 miles of side track and an exit": NT.SIDE_LORAIN * A_MILE + EXIT, "Whirlpool: 3 miles of side track": NT.SIDE_CLYDE * A_MILE}      # side costs that belong to the branch to Toledo; the port exits themselves are in the branch's price
def total(fs, i=1):
    """Dollars a year for the first line: its share of the miles, after the side tracks and the yard those projects need."""
    gs = {f.group for f in fs}; return sum(f.year(i) for f in fs if f.pays) - sum(v for k_, v in PAID.items() if k_ in gs) + (ROY_TRACK if any(f in ROY1 for f in fs) else 0)
if __name__ == "__main__":
    P = lambda z: [round(float(v), 4) for v in np.percentile(z, (5, 50, 95))]; OUT = {}; RISE = need71(rise=.02); HALF = need71(grant=.5); BOTH = need71(grant=.5, rise=.02); trips5 = lambda fs, i=1: sum(f.n[i] * f.first for f in fs) / 135.1
    groups = {}
    for f in F + NEWF + EXTRA: groups.setdefault(f.group, []).append(f)
    print(f"{'':40s} {'boxes':>6s} {'I-71 trips':>10s} {'$ a box':>8s} {'$M a year for I-71':>19s}")
    for g_, fs in groups.items():
        m = float(np.median(total(fs))) / 1e6; bad = sum(f.n[1] for f in fs if not f.pays); OUT[g_] = dict(boxes=round(like(fs)), trips=round(trips5(fs)), musd=round(m, 1), dearer_than_truck=round(bad)); print(f"{g_:40s} {like(fs):6.0f} {trips5(fs):10.0f} {m * 1e6 / max(1, trips5(fs)) / 300:8.0f} {m:19.1f}" + (f"   ({bad:.0f} a day dearer than a truck, left out of the money)" if bad >= 1 else ""))
    print(f"\nI-71 must earn ${np.median(NEED) / 1e6:,.0f}M a year; with prices and bond payments rising 2% together, ${np.median(RISE) / 1e6:,.0f}M in the first year")
    print(f"with Washington giving half: ${np.median(HALF) / 1e6:,.0f}M a year for Ohio's half and the upkeep; both together ${np.median(BOTH) / 1e6:,.0f}M"); base = left(*AVG); OUT["average boxes a day needed"] = {k: P(v / 300 / base) for k, v in (("all of it", NEED), ("prices rise", RISE), ("Washington gives half", HALF), ("both", BOTH))}; print("  average boxes a day needed:", {k: [round(x) for x in v] for k, v in OUT["average boxes a day needed"].items()})
    for nm, fs in (("in sight", F), ("and the new projects", F + NEWF), ("and the train yard", F + NEWF + EXTRA[:1]), ("and the mill at full size", F + NEWF + EXTRA0), ("and the automated factories", F + NEWF + EXTRA)):
        z = total(fs); a, b = z / NEED, z / RISE; OUT["sum: " + nm] = dict(boxes=round(like(fs)), trips=round(trips5(fs)), covers=P(a), covers_if_prices_rise=P(b), chance=float((a >= 1).mean()), covers_ohios_half=P(z / HALF), chance_ohios_half=float((z >= HALF).mean()), covers_both=P(z / BOTH), chance_both=float((z >= BOTH).mean()), chance_if_prices_rise=float((b >= 1).mean()), musd=round(float(np.median(z)) / 1e6))
        print(f"{nm:28s} {like(fs):6.0f} boxes, {trips5(fs):5.0f} average trips on I-71: covers {np.median(a):.0%} ({np.percentile(a, 5):.0%} to {np.percentile(a, 95):.0%}), or {np.median(b):.0%} if prices and payments rise together; chance it covers all {(a >= 1).mean():.0%} / {(b >= 1).mean():.0%}. If Washington gives half: covers {np.median(z / HALF):.0%}, chance {(z >= HALF).mean():.0%}; with both {np.median(z / BOTH):.0%}, {(z >= BOTH).mean():.0%}")
    ALL_ = F + NEWF + EXTRA; ceil = [Flow(f.group, f.what, [v / x for v, x in zip(f.n, SWITCH)], f.first, f.branch, f.road, f.kind, legs=f.legs) if f.group == "Freight that moves today" else f for f in ALL_]; z = total(ceil)
    OUT["ceiling: all of today's freight switches"] = dict(boxes=round(like(ceil)), musd=round(float(np.median(z)) / 1e6), covers=P(z / NEED), covers_ohios_half=P(z / HALF), chance_ohios_half=float((z >= HALF).mean())); print(f"if every load that could ride did: {like(ceil):.0f} boxes, ${np.median(z) / 1e6:.0f}M a year, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half (chance {(z >= HALF).mean():.0%})")
    FREE = need71(grant=1.0); z = total(ALL_); share = 1 - (z - FREE) / (NEED - FREE); share2 = 1 - (z - FREE) / (RISE - FREE); OUT["share Washington must give"] = P(share); OUT["share Washington must give, payments rising with prices"] = P(share2); print(f"for the list to pay back the rest, Washington must give {np.median(share):.0%} ({np.percentile(share, 5):.0%} to {np.percentile(share, 95):.0%}); {np.median(share2):.0%} if bond payments rise with prices")
    z = total(ALONE); OUT["first line alone, before the branches"] = dict(boxes=round(like(ALONE)), musd=round(float(np.median(z)) / 1e6), covers=P(z / NEED), covers_ohios_half=P(z / HALF)); print(f"the first line alone, before the branches open: {like(ALONE):.0f} boxes, ${np.median(z) / 1e6:.0f}M a year, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half")
    OUT["stay on trucks, boxes a day"] = {k_: round(v, 1) for k_, v in STAY.items()}; print("on the list but on trucks, for want of track or because our way costs more:", OUT["stay on trucks, boxes a day"]); named = sum(f.n[1] for f in F if f.group == "Shippers we can name"); OUT["named shippers' boxes with our track at both ends"] = round(named, 1)
    lo = total(ALL_, 0); print(f"every count at its low guess: {like(ALL_, 0):.0f} boxes, covers {np.median(lo / NEED):.0%}"); OUT["all low"] = dict(boxes=round(like(ALL_, 0)), covers=P(lo / NEED)); m_ = float(np.median(total(LEFT_OUT))) / 1e6; print(f"left out: bulky goods, {like(LEFT_OUT):.0f} boxes, ${m_:.1f}M a year after their side track")
    lost, kept = 0, 0                                                                              # an ordinary truck does one end of every trip on the list, $261 a leg in the middle
    for f in ALL_:
        g_ = f.g - D["leg_plain"]; good = float(np.median(g_)) > 0; kept = kept + (f.n[1] * 300 * g_ * f.share if good else 0); lost += 0 if good or f not in NEWF else f.n[1]
    kept = kept - sum(PAID[k_] for k_ in PAID if k_ in {f.group for f in ALL_}); OUT["a truck does one end"] = dict(new_boxes_lost=round(lost), new_boxes=round(like(NEWF)), covers=P(kept / NEED), covers_ohios_half=P(kept / HALF)); print(f"if an ordinary truck does one end of each trip: {lost:.0f} of the {like(NEWF):.0f} new boxes cost more than a truck all the way, and the list covers {np.median(kept / NEED):.0%}, or {np.median(kept / HALF):.0%} of Ohio's half")
    up = need71() - spread(g["ONCE71"], False) * 1e6 * crf(D["rate"], 40); OUT["upkeep musd"] = round(float(np.median(up)) / 1e6); print(f"upkeep and power stations alone: ${np.median(up) / 1e6:,.0f}M a year")
    hi = sum(f.n[2] for f in F + NEWF); z = total(F + NEWF, 2) + total(EXTRA); print(f"every count at its high guess: {hi + like(EXTRA):.0f} boxes, covers {np.median(z / NEED):.0%}"); OUT["all high"] = dict(boxes=round(hi + like(EXTRA)), covers=P(z / NEED))
    z = total(F + NEWF + EXTRA[:1] + FAC); OUT["the mill at 40% by box, factories in"] = dict(boxes=round(like(F + NEWF + EXTRA[:1] + FAC)), covers=P(z / NEED), covers_ohios_half=P(z / HALF)); print("steel at 40% by box, factories in:", OUT["the mill at 40% by box, factories in"])
    OUT["without the automated factories"] = OUT["sum: and the mill at full size"]; MILL = ("The steel mill", "The mill at full size, all by box", "Scrap yards at the ports", "Lake iron plant", "Steel users' park"); fs = [f for f in F + NEWF + EXTRA if f.group not in MILL]; z = total(fs)
    OUT["without the mill"] = dict(boxes=round(like(fs)), covers=P(z / NEED), covers_ohios_half=P(z / HALF)); print(f"without the steel mill and what hangs on it: {like(fs):.0f} boxes, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half")
    OUT["need_half_musd"] = round(float(np.median(HALF)) / 1e6); OUT["need_musd"] = round(float(np.median(NEED)) / 1e6); OUT["need_rise_musd"] = round(float(np.median(RISE)) / 1e6); OUT["lake iron by truck"] = dict(road_miles=J("work", "lead", "north_yard", "road_miles.json")["Lorain's iron to the yard"], usd_a_box=[round(float(x)) for x in np.percentile(TRUCK_IN, [5, 50, 95])]); json.dump(OUT, open(os.path.join(H, "total.json"), "w"), indent=1)
