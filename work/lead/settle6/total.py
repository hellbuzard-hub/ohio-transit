"""Does it add up to 5,000 a day, and does that pay for the first line? Every flow counted once, each in dollars (flows.py). Run: python3 work/lead/settle6/total.py     Writes total.json.
Changed after audit 3 (work/auditor/audit3.md), which found the first count too rosy ($402 million a year):
  1. Of today's freight that could ride, a quarter does (a tenth to 45%), the same guess the sea line's own sum uses. "ceiling" below still shows what it earns if all of it rides.
  2. Steel is set against open trailers and Ohio's 120,000 lb coil trucks, not box vans (flows.py).
  3. The mill's coil is counted without the scrap that rides back.
  4. Lorain's iron goes by truck to the north end of our line, 25 road miles, because 24 miles of early loop would cost more a year than the iron earns.
  6. The four makers of bulky goods are left out: 24 boxes a day don't pay for their own side track, over 8 miles at Mansfield.
  5. New: the side tracks to the new sites and the train yard's cranes and tracks are paid for out of what they earn. Nobody had charged them."""
from flows import *
G5 = J("work", "mega-5000", "mega5000.json"); AVG = (135.1, 121.7); I71 = N_["i71_share"]["value"]; ROADS5 = {(q["frm"], q["to"], q["what"][:12]): q["road_miles"] for q in G5["in_sight_flows"]}
MI5 = {(q["frm"], q["to"], q["what"][:12]): (q["first_line_miles"], q["loop_miles"]) for q in G5["in_sight_flows"]}
F = []
for q in rd("work", "factory-planner", "mega_flows.csv"):
    k = (q["from"], q["to"], q["what"][:12]); F.append(Flow("The steel mill" if q["project"] == "steel" else "The chip plants", f"{q['from']} to {q['to']}: {q['what']}", float(q["boxes_per_day"]), *MI5[k], ROADS5[k], "heavy" if q["project"] == "steel" else "ordinary", days=350))
for q in rd("work", "factory-planner", "demand.csv"):
    k = (q["from"], q["to"], q["what"][:12]); a, b = MI5[k]; F.append(Flow("Shippers we can name", f"{q['from']} to {q['to']}: {q['what']}", float(q["boxes_per_day"]), a, b, (a + b) / 1.11, "heavy" if "steel" in q["what"] or "soap" in q["what"] or "beer" in q["what"] else "ordinary"))
part = lambda g_, w, n, kind="ordinary", long=False: F.append(Flow(g_, w, n, AVG[0] * I71, AVG[0] * (1 - I71), AVG[1], kind, long))
SWITCH = (.10, .25, .45); TODAY = (340, 1240, 4200)                                               # share that changes over, guess: work/sea-line/sea.py
part("Freight that moves today", "average trip", [a * b for a, b in zip(TODAY, SWITCH)]); part("Amazon", "between cities, average trip", (150, 400, 850), long=True)
r5 = json.load(open(os.path.join(H, "road.json")))["Clyde"]
STEEL_IN = round(16e6 * 90 / 2000 / 300 / 29.2)            # the washers' steel, 90 lb each (guess, mega2.py): it is the mill's own coil, already counted there
part("Whirlpool, parts and goods", "parts without the steel, motors and other goods, average trip", 146 - STEEL_IN + 34 + 120, long=True); F.append(Flow("Whirlpool, washers", "to Columbus: Ohio's own buyers and the far West by train", G5["washers_with_two_ends"], 147.2, 60, r5["Columbus South"], "ordinary", True))
SITES = {f["properties"]["name"]: f["properties"] for f in J("work", "mega-5000", "sites.geojson")["features"]}; sp_ = lambda n: SITES[n]["spur_miles"] if n in SITES else 0
rng = np.random.default_rng(26); TRUCK_IN = rng.triangular(200, 265, 360, len(np.ravel(D["rate"])))  # $ a box of iron, Lorain to our north end: 25.3 road miles, about 1.9 hours a turn at $95 an hour, 24 tons a load, 29.2 a box, then $1.50 a ton to load the boxes. Guess
ROAD_LOR, FIRST_LOR = 176.2, 186.5; NEWF = []
for q in rd("work", "mega-5000", "flows.csv"):
    n3 = [q["boxes_low"], q["boxes_likely"], q["boxes_high"]]
    if q["project"] == "Lake iron plant": NEWF.append(Flow(q["project"], q["what"], n3, FIRST_LOR, 0, ROAD_LOR, "heavy", extra=TRUCK_IN)); continue
    sp = min(float(q["loop_miles"]), sp_(q["from"]) + sp_(q["to"])); NEWF.append(Flow(q["project"], q["what"], n3, float(q["first_line_miles"]), float(q["loop_miles"]) - sp, float(q["road_miles"]), q["weight_class"], q["box_ft"] == "53", float(q["city_ends"]), spur=sp))
# side tracks: work/line-engineer/costs.py's price a mile at 5% over 40 years, and half the main line's upkeep (guess, one track). Each site's track is charged to the project that needs it most
SPUR_OF = {"Commerce Park 71, Lodi": "Steel users' park", "5669 Greenwich Road, Seville": "Car plant and its parts makers", "North Nelson Avenue, Wilmington": "Car plant and its parts makers", "Tolliver Fields, Wilmington": "Food and drinks campus", "North Royalton 118 acres": "Import warehouses at both ends",
           "350 Center Street, Seville": "Scrap yards at the ports", "Mason Research Park North": "Import warehouses at both ends", "220 Tappan Drive North, Mansfield": "Four makers of bulky goods", "Mason Farm, Lebanon": "Scrap yards at the ports", "Kingsview Drive, Lebanon": "Four makers of bulky goods", "Rickenbacker South Industrial Rail Park": "Import warehouses at both ends", "Ontario Commerce Park, Mansfield": "Recycled paper mill", "58.64 acre site, Ashland": "Farm goods in the boxes going back"}
SM = N_["spur_musd_per_mile"]; A_MILE = spread([SM["low"], SM["value"], SM["high"]], False) * 1e6 * crf(D["rate"], 40) + D["track_upkeep"] / 2; PAID = {}
for n, g_ in SPUR_OF.items(): PAID[g_] = PAID.get(g_, 0) + sp_(n) * A_MILE
HUB = J("work", "ohio-ports", "ports.json")["hub"]["1000"]; YARD = [a - b for a, b in zip(HUB["cost"], HUB["stand_cost"])]; PAID["A second train yard at Rickenbacker"] = spread([min(YARD), YARD[1], max(YARD)], False) * 1e6 * crf(D["rate"], 40)   # cranes, tracks and ground; the stands are in every box's price already
half, half_t = G5["half_the_imports_adds"]; per = lambda t_: t_ / 29.2 / 300; MO = J("work", "factory-planner", "mega_out.json")
coilF = [f for f in F if f.group == "The steel mill" and "coil" in f.what and "scrap" not in f.what]; coil = sum(f.n[1] for f in coilF); have_scrap = sum(f.n[1] for f in F if f.group == "The steel mill" and "scrap" in f.what); like = lambda fs, i=1: sum(f.n[i] for f in fs); of = lambda g_: [f for f in NEWF if f.group == g_]
more_coil = coil * .70 / .40 - coil - like(of("Steel users' park")); iron = per(MO["steel_iron_mt"] * 1e6) - like(of("Lake iron plant")); scrap = per(MO["steel_scrap_mt"] * 1e6 * .30) - have_scrap - like(of("Scrap yards at the ports")); MF = "The mill at full size, all by box"
EXTRA = [Flow("A second train yard at Rickenbacker", "half of the sea boxes Ohio buys, off trains", half, half_t / half * 135, 0, half_t / half * 135 * .95)]
MILLX = [Flow(MF, f.what, like([f]) * more_coil / coil, f.first, f.loop, f.road, "heavy") for f in coilF] + [Flow(MF, "iron, trucked to the north end", iron, FIRST_LOR, 0, ROAD_LOR, "heavy", extra=TRUCK_IN)] + [Flow(MF, f.what, like([f]) * scrap / like(of("Scrap yards at the ports")), f.first, f.loop, f.road, "heavy", spur=f.spur) for f in of("Scrap yards at the ports")]
EXTRA += MILLX
LEFT_OUT = [f for f in NEWF if f.group == "Four makers of bulky goods"]; NEWF = [f for f in NEWF if f not in LEFT_OUT]
def total(fs, i=1):
    """Dollars a year for the first line, after the side tracks and the yard those projects need."""
    gs = {f.group for f in fs}; return sum(f.year(i) for f in fs if f.pays) - sum(v for k_, v in PAID.items() if k_ in gs)
if __name__ == "__main__":
    P = lambda z: [round(float(v), 4) for v in np.percentile(z, (5, 50, 95))]; OUT = {}; RISE = need71(rise=.02); HALF = need71(grant=.5); BOTH = need71(grant=.5, rise=.02); trips5 = lambda fs, i=1: sum(f.n[i] * f.first for f in fs) / 135.1
    groups = {}
    for f in F + NEWF + EXTRA: groups.setdefault(f.group, []).append(f)
    print(f"{'':40s} {'boxes':>6s} {'I-71 trips':>10s} {'$ a box':>8s} {'$M a year for I-71':>19s}")
    for g_, fs in groups.items():
        m = float(np.median(total(fs))) / 1e6; bad = sum(f.n[1] for f in fs if not f.pays); OUT[g_] = dict(boxes=round(like(fs)), trips=round(trips5(fs)), musd=round(m, 1), dearer_than_truck=round(bad)); print(f"{g_:40s} {like(fs):6.0f} {trips5(fs):10.0f} {m * 1e6 / max(1, trips5(fs)) / 300:8.0f} {m:19.1f}" + (f"   ({bad:.0f} a day dearer than a truck, left out of the money)" if bad >= 1 else ""))
    print(f"\nI-71 must earn ${np.median(NEED) / 1e6:,.0f}M a year; with prices and bond payments rising 2% together, ${np.median(RISE) / 1e6:,.0f}M in the first year")
    print(f"with Washington giving half: ${np.median(HALF) / 1e6:,.0f}M a year for Ohio's half and the upkeep; both together ${np.median(BOTH) / 1e6:,.0f}M"); base = left(*AVG); OUT["average boxes a day needed"] = {k: P(v / 300 / base) for k, v in (("all of it", NEED), ("prices rise", RISE), ("Washington gives half", HALF), ("both", BOTH))}; print("  average boxes a day needed:", {k: [round(x) for x in v] for k, v in OUT["average boxes a day needed"].items()})
    for nm, fs in (("in sight", F), ("and the new projects", F + NEWF), ("and the train yard", F + NEWF + EXTRA[:1]), ("and the mill at full size", F + NEWF + EXTRA)):
        z = total(fs); a, b = z / NEED, z / RISE; OUT["sum: " + nm] = dict(boxes=round(like(fs)), trips=round(trips5(fs)), covers=P(a), covers_if_prices_rise=P(b), chance=float((a >= 1).mean()), covers_ohios_half=P(z / HALF), chance_ohios_half=float((z >= HALF).mean()), covers_both=P(z / BOTH), chance_both=float((z >= BOTH).mean()), chance_if_prices_rise=float((b >= 1).mean()), musd=round(float(np.median(z)) / 1e6))
        print(f"{nm:28s} {like(fs):6.0f} boxes, {trips5(fs):5.0f} average trips on I-71: covers {np.median(a):.0%} ({np.percentile(a, 5):.0%} to {np.percentile(a, 95):.0%}), or {np.median(b):.0%} if prices and payments rise together; chance it covers all {(a >= 1).mean():.0%} / {(b >= 1).mean():.0%}. If Washington gives half: covers {np.median(z / HALF):.0%}, chance {(z >= HALF).mean():.0%}; with both {np.median(z / BOTH):.0%}, {(z >= BOTH).mean():.0%}")
    ALL_ = F + NEWF + EXTRA; ceil = [Flow(f.group, f.what, TODAY, f.first, f.loop, f.road, f.kind) if f.group == "Freight that moves today" else f for f in ALL_]; z = total(ceil)
    OUT["ceiling: all of today's freight switches"] = dict(boxes=round(like(ceil)), musd=round(float(np.median(z)) / 1e6), covers=P(z / NEED), covers_ohios_half=P(z / HALF), chance_ohios_half=float((z >= HALF).mean())); print(f"if every load that could ride did: {like(ceil):.0f} boxes, ${np.median(z) / 1e6:.0f}M a year, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half (chance {(z >= HALF).mean():.0%})")
    FREE = need71(grant=1.0); z = total(ALL_); share = 1 - (z - FREE) / (NEED - FREE); share2 = 1 - (z - FREE) / (RISE - FREE); OUT["share Washington must give"] = P(share); OUT["share Washington must give, payments rising with prices"] = P(share2); print(f"for the list to pay back the rest, Washington must give {np.median(share):.0%} ({np.percentile(share, 5):.0%} to {np.percentile(share, 95):.0%}); {np.median(share2):.0%} if bond payments rise with prices")
    BOTH_ENDS = .34; alone = [f for f in ALL_ if f.loop == 0 and f.group not in ("Freight that moves today", "Amazon", "Whirlpool, parts and goods")] + [Flow(f.group, f.what, [v * BOTH_ENDS for v in f.n], AVG[0], 0, AVG[1], f.kind, f.long) for f in F if f.group in ("Freight that moves today", "Amazon")]; z = total(alone)      # 34% of the old pattern has both ends on the first line: work/traffic-new
    OUT["first line alone, before the loop"] = dict(boxes=round(like(alone)), musd=round(float(np.median(z)) / 1e6), covers=P(z / NEED), covers_ohios_half=P(z / HALF)); print(f"the first line alone, before the loop opens: {like(alone):.0f} boxes, ${np.median(z) / 1e6:.0f}M a year, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half")
    lo = total(ALL_, 0); print(f"every count at its low guess: {like(ALL_, 0):.0f} boxes, covers {np.median(lo / NEED):.0%}"); OUT["all low"] = dict(boxes=round(like(ALL_, 0)), covers=P(lo / NEED)); m_ = float(np.median(total(LEFT_OUT))) / 1e6; print(f"left out: bulky goods, {like(LEFT_OUT):.0f} boxes, ${m_:.1f}M a year after their side track")
    lost, kept = 0, 0                                                                              # an ordinary truck does one end of every trip on the list, $261 a leg in the middle
    for f in ALL_:
        g_ = f.g - D["leg_plain"]; good = float(np.median(g_)) > 0; kept = kept + (f.n[1] * 300 * g_ * f.share if good else 0); lost += 0 if good or f not in NEWF else f.n[1]
    kept = kept - sum(PAID[k_] for k_ in PAID if k_ in {f.group for f in ALL_}); OUT["a truck does one end"] = dict(new_boxes_lost=round(lost), new_boxes=round(like(NEWF)), covers=P(kept / NEED), covers_ohios_half=P(kept / HALF)); print(f"if an ordinary truck does one end of each trip: {lost:.0f} of the {like(NEWF):.0f} new boxes cost more than a truck all the way, and the list covers {np.median(kept / NEED):.0%}, or {np.median(kept / HALF):.0%} of Ohio's half")
    up = need71() - spread(g["ONCE71"], False) * 1e6 * crf(D["rate"], 40); OUT["upkeep musd"] = round(float(np.median(up)) / 1e6); print(f"upkeep and power stations alone: ${np.median(up) / 1e6:,.0f}M a year")
    hi = sum(f.n[2] for f in F + NEWF); z = total(F + NEWF, 2) + total(EXTRA); print(f"every count at its high guess: {hi + like(EXTRA):.0f} boxes, covers {np.median(z / NEED):.0%}"); OUT["all high"] = dict(boxes=round(hi + like(EXTRA)), covers=P(z / NEED))
    MILL = ("The steel mill", "The mill at full size, all by box", "Scrap yards at the ports", "Lake iron plant", "Steel users' park"); fs = [f for f in F + NEWF + EXTRA if f.group not in MILL]; z = total(fs)
    OUT["without the mill"] = dict(boxes=round(like(fs)), covers=P(z / NEED), covers_ohios_half=P(z / HALF)); print(f"without the steel mill and what hangs on it: {like(fs):.0f} boxes, covers {np.median(z / NEED):.0%}, or {np.median(z / HALF):.0%} of Ohio's half")
    OUT["need_half_musd"] = round(float(np.median(HALF)) / 1e6); OUT["need_musd"] = round(float(np.median(NEED)) / 1e6); OUT["need_rise_musd"] = round(float(np.median(RISE)) / 1e6); json.dump(OUT, open(os.path.join(H, "total.json"), "w"), indent=1)
