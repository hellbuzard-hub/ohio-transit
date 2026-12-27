"""What does each branch bring in, beside what it costs to keep up? The first line alone, with the branch to Toledo, with the branch to Dayton, and with both.
Every box on the list goes from its own town to its own town by the shortest track that is built, on the measured network (net.py). A box rides only if it leaves something over, after our cost and after a truck for the last stretch where a port stops short of town.
Same money model and the same 60,000 draws as work/lead/ramp/ramp.py; with both branches this must give ramp.py's own total, and with none the first line's. Prices and miles of the branches: plan.py. Run: python3 work/lead/legs/legs.py     Writes legs.json.
Before December 26, 2026 this script tried every mix of the loop's pieces, with guessed miles (163.5 for the two branches). The loop's own result is kept in loop_was.json.
Kept from the auditor's check (work/auditor/audit8_branches.py): measured road miles; no boxes to Newark, Coshocton, Dennison and Mingo Junction, whose track no bill of ours holds; Lorain's iron goes 32 miles by truck to Cleveland's yard until the branch passes the plant, and is loaded at Lorain from then on.
The first line ends at Cleveland's yard. The branch to Toledo brings the last 7.6 miles of I-71 with it, and with them the side track to the site in North Royalton (ROY1 and ROY2, total.py)."""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True; HL = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HL, "..", "settle6"))
with contextlib.redirect_stdout(io.StringIO()): from total import *
PL = g["PL"]; M1 = lambda z: float(np.median(z)); P3 = lambda z: [round(float(v) / 1e6) for v in np.percentile(z, (5, 50, 95))]; ix, PLAN, ways, road = NT.ix, NT.PLAN, NT.ways, NT.road
MILLS = ("The steel mill", MF, "Scrap yards at the ports", "Lake iron plant", "Steel users' park")                                          # the groups that shrink while the mill makes 3 of its 10 million tons (ramp.py)
ALL = F + NEWF + EXTRA; ON1 = [f for f in ALL if f.branch == 0]; IRON2 = [f for f in ALL if f.branch and "iron" in f.what and f not in LAID]; assert abs(sum(f.n[1] for f in IRON2) - sum(f.n[1] for f in IRON1)) < 1e-6      # ON1: both ends on the first line, the same whatever else is built. IRON1 and IRON2: Lorain's iron by truck to our north end, and filled at Lorain
SUNK = sum(v for k, v in PAID.items() if k in {f.group for f in ALL}); w3 = lambda grp, mill3: .3 if mill3 and grp in MILLS else 1; LEG = D["leg_yard"]
st_ = spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6; pow_ = spread(g["POW71"], False) * 1e6                          # power stations for 10,000 a day, the build planner's price for the old 695 miles; the first line's cables and strips
def upkeep(mi): return (D["track_upkeep"] + D["control_mile"]) * mi + D["power_upkeep"] * (pow_ * mi / PL.FIRST_MI + st_ * mi / PL.WAS_MI)      # a year: track, control room and 1.5% of the power system's price, by the mile, as in ramp.py
def once(pieces, stations=True): return (spread(PL.add(*[PL.ONCE[p] for p in pieces]), False) * 1e6 if pieces else 0 * st_) + (st_ * miles(pieces) / PL.WAS_MI if stations else 0)
miles = lambda pieces: sum(PL.MI[p] for p in pieces)
def run(pieces, mill3=False, keep=1.0, straight=99, fe=True, d=None, trip=None):
    """what rides and what it leaves in a year. trip(a, b): what the trucks at the ends of a trip cost, in place of the plan's rule (a swap-yard trip for each end in Dayton or Toledo). mill3: the mill at 3 of 10 million tons. keep: the share of the boxes to and from the branch towns that really shows up. straight: boxes off the first line ride only if our way is under this many times the road's miles. fe: Lorain's iron is loaded at Lorain. d: another table of miles"""
    d = ways(pieces) if d is None else d; tot, n, lm, rows = -SUNK, 0.0, [0.0, 0.0], []
    for f in ON1: k = w3(f.group, mill3); tot = tot + (k * f.n[1] * 300 * f.g if f.pays else 0); n += k * f.n[1]; lm[0] += k * f.n[1] * f.first; lm[1] += k * f.n[1] * f.road
    at_lorain, last = fe and "Turnpike" in pieces, "Turnpike" in pieces
    for f in ROY2 if last else ROY1: k = w3(f.group, mill3); tot = tot + (k * f.n[1] * 300 * f.g if f.pays else 0); n += k * f.n[1]; lm[0] += k * f.n[1] * (f.first + f.branch); lm[1] += k * f.n[1] * f.road
    if not last: tot = tot + ROY_TRACK
    for f in IRON2 if at_lorain else IRON1: k = w3(f.group, mill3) * (keep if at_lorain else 1); tot = tot + k * f.n[1] * 300 * f.g; n += k * f.n[1]; lm[0] += k * f.n[1] * (f.first + f.branch); lm[1] += k * f.n[1] * f.road
    if at_lorain and keep < 1:                                       # the iron that doesn't come to the branch's port still comes by truck to the north end
        for f in IRON1: k = w3(f.group, mill3) * (1 - keep); tot = tot + k * f.n[1] * 300 * f.g; n += k * f.n[1]; lm[0] += k * f.n[1] * f.first; lm[1] += k * f.n[1] * f.road
    for w in WANT:
        L_ = rides(w, d, straight) if trip is None else way(w, d, straight)
        if L_ is None: continue
        c0, l_, r_ = lin(w["kind"], w["long"]); z = c0 + L_ * l_ + w["road"] * r_ - (NT.trucks(w["a"], w["b"]) * LEG if trip is None else trip(w["a"], w["b"]))
        if trip is not None and M1(z) <= 0: continue                   # with other truck trips other boxes may be worth moving
        v = w["n"][1] * keep * w3(w["group"], mill3); tot = tot + v * 300 * z; n += v; lm[0] += v * L_; lm[1] += v * w["road"]; rows.append((w["a"], w["b"], v, L_, w["road"], w["group"]))
    if "Turnpike" in pieces: tot = tot - sum(v for k, v in PAID_BR.items() if fe or "iron" not in k)      # the side tracks at Lorain and Clyde
    return dict(boxes=n, earns=tot, miles=miles(pieces), line_mi=lm[0] / n, road_mi=lm[1] / n, rows=rows)
if __name__ == "__main__":
    BASE, BOTH = run(()), run(PLAN); a, b = M1(total(ALONE)), M1(sum(f.n[1] * 300 * f.g for f in ALL if f.pays) - SUNK - sum(PAID_BR.values())); assert abs(M1(BASE["earns"]) / a - 1) < .002 and abs(M1(BOTH["earns"]) / b - 1) < .004, (M1(BASE["earns"]), a, M1(BOTH["earns"]), b); R_ = []
    print(f"the first line alone: {BASE['boxes']:,.0f} boxes, ${a / 1e6:,.0f}M a year; with both branches {BOTH['boxes']:,.0f} boxes, ${b / 1e6:,.0f}M")
    for s in ((), ("Turnpike",), ("US-35",), PLAN):
        r = run(s); add = r["earns"] - BASE["earns"]; up = upkeep(r["miles"]) if s else 0 * add; end = lambda t: round(sum(v for x, y, v, *_ in r["rows"] if t in (x, y)), 1)
        R_.append(dict(pieces=list(s), name=" and ".join(NT.NAME[p] for p in s) or "the first line alone", miles=round(r["miles"], 1), boxes=round(r["boxes"]), joins_all_five=len(s) == 2, brings_in_musd=P3(add), upkeep_musd=P3(up), left_musd=P3(add - up), chance_it_pays_its_way=round(float((add >= up).mean()), 3) if s else None, price_musd=P3(once(s)), price_before_power_stations_musd=P3(once(s, False)),
                       boxes_with_an_end_in={t: end(t) for t in ("Elyria-Lorain", "Sandusky-Norwalk", "Clyde", "Toledo", "Dayton")}, truck_trips_musd_a_year={t: P3(end(t) * 300 * LEG) if end(t) else [0, 0, 0] for t in NT.LEG_TOWNS}))
    for q in R_: print(f"  {q['name']:52s} {q['miles']:6.1f} mi  {q['boxes']:5,} boxes  brings in {q['brings_in_musd'][1]:4d} ({q['brings_in_musd'][0]} to {q['brings_in_musd'][2]})  upkeep {q['upkeep_musd'][1]:4d}  left {q['left_musd'][1]:4d} ({q['left_musd'][0]} to {q['left_musd'][2]})  pays {q['chance_it_pays_its_way']}  price ${q['price_musd'][1]:,}M ({q['price_musd'][0]:,} to {q['price_musd'][2]:,}), {q['boxes_with_an_end_in']} truck trips {q['truck_trips_musd_a_year']}")
    json.dump(dict(what="the first line, and each branch beside it; before December 26, 2026 this file held every mix of the loop's pieces", miles={NT.NAME[k]: v for k, v in PL.MI.items()}, rows=R_), open(os.path.join(HL, "legs.json"), "w", encoding="utf-8", newline="\n"), indent=1)
