"""The two branches as the plan's second step: their own account, what they do to the bill, the tax and the price of a box, the rule for digging them, the dates, and what happens if a guess is off.
Since December 26, 2026 the whole line is the first line and two branches: Cleveland to Toledo, 100.3 miles from Cleveland's yard: the last 7.6 miles of I-71, then 92.7 beside the Turnpike; and Jeffersonville to Dayton beside US-35 (17.8 miles of new track). The loop is history: every number of it here is copied from loop_was.json, none is worked out again.
Same 60,000 draws as every other money number. Run: python3 work/lead/legs/branches.py     Writes branches.json. Needs legs.py, ramp.py, tax/megalopolis.py, route/dates.py and branch_day.py.
The branches' price: plan.py. Their towns, miles and truck trips: net.py. A box with an end in Dayton or Toledo pays one truck trip there, because the ports stop 15.6 and 10.4 miles short of downtown.
Guesses: one track with passing places keeps 65% of the track's price and upkeep, 70% of the earthwork and 60% of the bridges'; a truck does 55 mph from door to door."""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True; HB = os.path.dirname(os.path.abspath(__file__))
for p in ("tax", "ramp", "settle6"): sys.path.insert(0, os.path.join(HB, "..", p))
sys.path.insert(0, HB)
with contextlib.redirect_stdout(io.StringIO()):
    import legs as G; import ramp as RP; import megalopolis as MT
np, PL, NT, PLAN = G.np, G.PL, G.NT, G.PLAN; m1 = lambda z: float(np.median(z)); J = lambda *p: json.load(open(os.path.join(HB, *p), encoding="utf-8")); WAS = J("loop_was.json"); GONE = "history: the loop was dropped on December 26, 2026"
P3 = lambda z, k=1e6, d=0: [round(float(v) / k, d) if d else round(float(v) / k) for v in np.percentile(z, (5, 50, 95))]; ch = lambda z: round(float((z >= 0).mean()), 3); R = {}
base, two = G.run(()), G.run(PLAN); UP1, UPW, up2 = RP.UP1, RP.UPW, G.upkeep(PL.NEW_MI); own = two["earns"] - base["earns"]; assert abs(m1(up2) - m1(UPW - UP1)) < 2e5, (m1(up2), m1(UPW - UP1)); legs_at = lambda q, t: sum(r[2] for r in q["rows"] if t in r[:2])
# ---- the branches' own account, together and one by one
R["the branches' own account"] = dict(miles=PL.NEW_MI, brings_in_musd=P3(own), upkeep_musd=P3(up2), left_musd=P3(own - up2), chance_it_pays_its_way=ch(own - up2), of_that_truck_trips_musd={t: P3(legs_at(two, t) * 300 * G.LEG, d=1) for t in NT.LEG_TOWNS})
R["the loop's own account, the same way"] = dict(WAS["town by town"]["own account"], history=GONE)
each = {n: G.run((n,)) for n in PLAN}; R["each alone"] = {}
for n, q in each.items(): z, u = q["earns"] - base["earns"], G.upkeep(q["miles"]); R["each alone"][n] = dict(miles=round(q["miles"], 1), brings_in_musd=P3(z), upkeep_musd=P3(u), left_musd=P3(z - u), chance=ch(z - u), price_musd=P3(G.once((n,))), truck_trips_musd={t: P3(legs_at(q, t) * 300 * G.LEG, d=1) for t in NT.LEG_TOWNS if legs_at(q, t)})
z = own - up2 - (each["Turnpike"]["earns"] - base["earns"] - G.upkeep(each["Turnpike"]["miles"])); R["what Dayton adds once the line reaches Toledo"] = dict(left_musd=P3(z), chance_it_helps=ch(z), price_musd=P3(G.once(("US-35",))))
line = lambda q, up: dict(boxes=round(q["boxes"]), earns_musd=P3(q["earns"]), upkeep_musd=P3(up), times_upkeep=round(m1(q["earns"] / up), 2), chance_pays_upkeep=round(float((q["earns"] >= up).mean()), 3), line_mi_a_box=round(q["line_mi"]), road_mi_a_box=round(q["road_mi"]))
t3, b3 = G.run(PLAN, mill3=True), G.run((), mill3=True); own3 = t3["earns"] - b3["earns"]; R["first line and branches"], R["first line and branches, the mill at 3 million tons"] = line(two, UPW), line(t3, UPW); R["first line and the whole loop"] = dict(WAS["town by town"]["first line and the whole loop"], history=GONE)
# ---- the bill, the tax, and what is never paid back
ONCE1 = G.spread(G.g["ONCE71"], False) * 1e6 + G.st_ * PL.FIRST_MI / PL.WAS_MI; add = G.once(PLAN); old_ = WAS["bill"]["first line and loop before cars and ports, $M"]
R["to build, before cars and ports, $M"] = dict(first_line=P3(ONCE1), branches=P3(add), both=P3(MT.PUB), the_public_part_on_the_sheet=P3(MT.PUB), first_line_and_loop=old_, saved_against_the_loop=old_[1] - P3(ONCE1 + add)[1], loop=GONE)          # both: with the tests and the side costs, as on the sheet
R["years of the tax"] = dict(branches=P3(MT.PUB / MT.NET, 1, 1), loop=[round(v, 1) for v in WAS["tax"]["years"]]); R["short of paying back every dollar, $M a year"] = dict(branches=RP.R["short of paying back, $M a year"]["whole_line"], loop=WAS["town by town"]["short of paying back every dollar, $M a year"])
# ---- what a box costs the shipper on the trips these boxes really make. A box goes farther on our line than by road, because it can't cut across; both miles are counted, and the truck trips at Dayton and Toledo
_, l_, _ = G.lin("ordinary", False); AV = G.AVG; trips = lambda q: sum(legs_at(q, t) for t in NT.LEG_TOWNS) / q["boxes"]
def box(q, up):
    more = -l_ * (q["line_mi"] - AV[0]) + trips(q) * G.LEG; t = RP.truck(q["road_mi"], RP.D)["own"]; out = {}
    for nm in ("yard", "port"): c = RP.BARE1[nm] + more + up / 300 / q["boxes"]; out[nm] = round(m1(c)); out["cheaper_" + nm] = [round(100 * float(v)) for v in np.percentile(1 - c / t, (5, 50, 95))]
    return dict(out, truck=round(m1(t)), upkeep_a_box=round(m1(up) / 300 / q["boxes"]), boxes=round(q["boxes"]), truck_trips_a_box=round(trips(q), 3))
R["a box"] = {"first line alone, its own average trip": box(base, UP1), "first line and branches, its own average trip": box(two, UPW), "first line and the whole loop, its own average trip": dict(WAS["town by town"]["a box, its own average trip"], history=GONE), "first line and branches, the plan's average trip": RP.R["a box"]["the list on the whole line"], "first line and the whole loop, the plan's average trip": dict(WAS["town by town"]["a box, the plan's average trip"], history=GONE)}
# ---- the rule for digging the branches, and the dates
R["rule"] = dict(the_branches_own_boxes_must_pay_musd=P3(up2), they_bring_with_the_mill_at_3_musd=P3(own3), they_bring_with_the_full_mill_musd=P3(own), share_of_their_list=round(m1(up2 / own), 2), share_of_their_list_with_the_mill_at_3=round(m1(up2 / own3), 2), needs_musd=P3(UPW), share_of_list=round(m1(UPW / two["earns"]), 2), share_with_the_mill_at_3=round(m1(UPW / t3["earns"]), 2), first_line_earns_then_musd=RP.R["first line alone, the mill at 3 million tons"]["earns_musd"])
D0 = J("..", "route", "dates.json")["dates"]; R["dates"] = dict(start=D0["branches start"], open=[round(v, 1) for v in D0["branches open, 10,000 a day possible"]], loop_open=[round(v, 1) for v in WAS["dates"]["loop opens, 10,000 a day possible"]], open_if_their_own_boxes_must_pay_first=RP.R["gates"]["branches_open_if_they_wait_for_the_full_mill"], if_nobody_waits_for_the_freight=[round(v, 1) for v in J("..", "route", "dates.json")["if_nobody_waits_for_the_freight"]["branches open"]], sign_by=round(J("..", "route", "dates.json")["if_nobody_waits_for_the_freight"]["branches start"][1], 1), full_mill=round(J("..", "route", "dates.json")["full_mill"][1], 1))          # open: the plan's own rule, signed boxes first (route/dates.py)
# ---- what if a guess is off
W = {}
def off(nm, z, u=up2, **more): W[nm] = dict(more, left_musd=P3(z - u), chance=ch(z - u))
for k in (.9, .8, .7): off(f"only {k:.0%} of the boxes to the other towns", G.run(PLAN, keep=k)["earns"] - G.run((), keep=k)["earns"])
off("the mill at 3 million tons", own3)
for nm, k in (("1.5", 1.5), ("2", 2)): q = G.run(PLAN, straight=k); off(f"no box goes more than {nm} times the road's miles", q["earns"] - base["earns"], boxes=round(two["boxes"] - q["boxes"]))
off("Lorain's iron stays on trucks to our north end", G.run(PLAN, fe=False)["earns"] - base["earns"])
LEG, PLAIN = G.LEG, RP.D["leg_plain"]; ends = lambda a, b, towns: sum(t in towns for t in (a, b))
for nm, fn in (("no truck trip at Toledo, only at Dayton", lambda a, b: ends(a, b, ("Dayton",)) * LEG), ("no truck trips at all", lambda a, b: 0 * LEG), ("the truck trips cost what an ordinary truck charges", lambda a, b: NT.trucks(a, b) * PLAIN), ("a truck trip at Cleveland and Cincinnati too", lambda a, b: (NT.trucks(a, b) + ends(a, b, ("Cleveland", "Cincinnati"))) * LEG)):
    q = G.run(PLAN, trip=fn); off(nm, q["earns"] - base["earns"], boxes=round(q["boxes"] - two["boxes"]))
# one track with passing places: the measured price, part by part (work/route-branches/numbers.json)
IT = J("..", "..", "route-branches", "numbers.json")["branches_cost_by_part_musd"]["value"]; KEEP = lambda k: .65 if k == "track" else .7 if k == "earthwork" else .6 if "culverts" in k else 1; assert sum(KEEP(k) < 1 for k in IT) == 3, list(IT); cut = 1 - sum(v * KEEP(k) for k, v in IT.items()) / sum(IT.values())
u1 = up2 - .35 * G.D["track_upkeep"] * sum(PL.OWN.values()); off("one track with passing places", own, u1, line_cheaper=round(cut, 2)); W["the whole loop with one track"] = dict(WAS["town by town"]["with one track and passing places"], history=GONE)
less = G.spread(PL.add(PL.t3("branch_toledo_cost_musd"), PL.t3("branch_dayton_cost_musd")), False) * 1e6 * cut; R["one track first"] = dict(saves_musd=P3(less), branches_then_musd=P3(add - less), line_cheaper=round(cut, 2), chance_it_pays_its_way=W["one track with passing places"]["chance"], left_musd=W["one track with passing places"]["left_musd"])
land = G.spread(PL.mul(PL.EXTRA, sum(PL.OWN.values())), False) * 1e6 * PL.OWN_LAND_EXTRAS; W["no land fights, drains, streams, noise or cut-off farmland"] = dict(price_musd=P3(add - land), saves_musd=P3(land)); R["if a guess is off"] = W
# ---- where the boxes go, and the long way round
d2 = G.ways(PLAN); trip = lambda a, b_: dict(ours=round(float(d2[G.ix[a], G.ix[b_]])), on_the_loop=WAS["miles by our line"].get(f"{a} to {b_}"), by_road=round(G.road(a, b_)), hours=round(float(d2[G.ix[a], G.ix[b_]]) / 45, 1), truck_hours=round(G.road(a, b_) / 55, 1)); R["the long way round"] = {f"{a} to {b_}": trip(a, b_) for a, b_ in (("Cincinnati", "Toledo"), ("Jeffersonville", "Toledo"), ("Dayton", "Toledo"), ("Dayton", "Cincinnati"), ("Dayton", "Cleveland"), ("Cleveland", "Toledo"))}
R["boxes the loop carries and the branches don't"] = dict(WAS["boxes a day the loop carried and the branches don't"], history=GONE); FE = sum(f.n[1] for f in G.IRON2); on = lambda ts: round(sum(r[2] for r in two["rows"] if set(ts) & set(r[:2])) + FE * ("Elyria-Lorain" in ts)); R["boxes a day on each branch"] = dict(Dayton=on(("Dayton",)), Toledo=on(("Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo")), by_town={t: on((t,)) for t in ("Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo", "Dayton")}, lorains_iron_alone=round(FE))
F_ = os.path.join(HB, "branch_day.json")
if os.path.exists(F_): R["how much it can carry"] = {k: dict(boxes=v.get("boxes"), ordinary=v["ordinary"], worst_track_shut=v["shut_average"], worst_day=v["worst_day"], days_under_95=v["days_under_95"], days=v["days"], both_tracks_14_5_h=(v.get("both_tracks_14_5_h") or {}).get("average")) for k, v in J("branch_day.json")["runs"].items() if "shut_average" in v}          # branch_day.py: the plan's own traffic program on the plan's network
json.dump(R, open(os.path.join(HB, "branches.json"), "w", encoding="utf-8", newline="\n"), indent=1)
if __name__ == "__main__":
    for k, v in R.items(): print(k); [print("   ", a, b) for a, b in (v.items() if isinstance(v, dict) else [("", v)])]
