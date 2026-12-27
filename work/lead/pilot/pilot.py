"""The owner's second PDF (December 25, 2026: "Ohio freight plan, revision brief") says: sell the freight service first, on hired trucks; give the line, the factories and the mill separate accounts; test a falling truck price; say what the 45% is taken on; pay for drivers' new jobs.
Its prices are examples. Here its ideas run on the plan's own numbers and the same 60,000 draws as everything else.
Run: python3 work/lead/pilot/pilot.py     Writes pilot.json. Needs ramp.py, beat.py and legs/branches.json.
Guesses here: the desk (staff, software, leased yards) costs $2,000 to $5,000 a day, most likely $3,000; a box is handled once more than by a direct truck for $15 to $50; with loads both ways trucks run a sixth of their miles empty, what all U.S. trucks managed in 2024; shippers want 5% off (the PDF's number); a training place costs $12,000 (the PDF's number)."""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True; HP = os.path.dirname(os.path.abspath(__file__))
for p in ("china", "ramp", "settle6"): sys.path.insert(0, os.path.join(HP, "..", p))
with contextlib.redirect_stdout(io.StringIO()): import ramp as RP
np, D, truck, left, ours, AVG, UP1 = RP.np, RP.D, RP.truck, RP.left, RP.ours, RP.AVG, RP.UP1; m1 = lambda z: float(np.median(z)); P3 = lambda z, d=0: [round(float(v), d) if d else round(float(v)) for v in np.percentile(z, (5, 50, 95))]; R = {}; rng = np.random.default_rng(71); N = len(UP1)
J = lambda *p: json.load(open(os.path.join(HP, "..", "..", "..", *p), encoding="utf-8")); M5 = J("work", "lead", "money5", "money5.json"); LIST = RP.R["whole line, everything built"]["boxes"]; SIGHT = int(round(J("work", "lead", "legs", "after.json")["freight in sight, all"]["beats_a_truck_too"], -1))          # LIST: the boxes we can count on the first line and its two branches
# ---- 1. sell the ride first, on hired trucks: one lane both ways, the plan's average trip
MI, OFF, DAYS = AVG[1], .05, 63                                                   # road miles; the shippers' cut; working days in 90
now = D["truck_empty"]; both = np.minimum(now, 1 / 6); dwell = D["truck_dwell"]; cost = lambda e: MI / (1 - e) * D["truck_mile"] + dwell; quote = cost(now); desk = rng.triangular(2000, 3000, 5000, N); hand = rng.triangular(15, 25, 50, N); each = quote * (1 - OFF) - cost(both) - hand
day = lambda n: n * each - desk; R["trial"] = dict(road_miles=round(MI), days=DAYS, quote=P3(quote), we_charge=P3(quote * (1 - OFF)), carrier_and_handling=P3(cost(both) + hand), left_a_load=P3(each), desk_a_day=P3(desk), a_day_at_80_loads=P3(day(80)), chance_80_loads_pay=round(float((day(80) >= 0).mean()), 2), ninety_days_at_80_loads_musd=P3(day(80) * DAYS / 1e6, 2), ninety_days_with_nobody_musd=P3(-desk * DAYS / 1e6, 2))
third, sixth = (np.abs(now - 1 / 3) < .03), (np.abs(now - 1 / 6) < .03); n_ = lambda k: int(np.ceil(m1(desk[k]) / m1(each[k]))) if m1(each[k]) > 0 else None
R["what the trial tells us"] = {nm: dict(left_a_load=round(m1(each[k])), loads_a_day_that_pay_for_the_desk=n_(k), cheaper_on_our_line=ch) for nm, k, ch in (("trucks run a third of their miles empty, our guess", third, round(M5["cheaper than a truck, swap yards, %"][1])), ("trucks run a sixth empty, the U.S. average", sixth, round(M5["empty 0.167"]["yard"])))}
# ---- 2. the price of a truck falls. Boxes a day that pay the upkeep, or everything, on the first line
T = truck(MI, D)["own"]; _s6 = RP.swarm(6000, D, "I-71"); ends = _s6["ends"]; port, yard = left(*AVG), left(*AVG, ends, cle=_s6["cle"]); NEED = RP.need71() if hasattr(RP, "need71") else None; TK = m1(T); fall = {}
def boxes(need, z): z = np.where(z > 0, z, np.nan); k = need / 300 / z; k = np.where(np.isnan(k), 1e9, k); v = m1(k); return None if v > 5e4 else int(round(v, -1))
S = J("spec", "numbers.json"); import re
BASE = dict(upkeep_ports=int(re.search(r"Upkeep alone needs ([\d,]+)", S["break_even_i71"]["note"])[1].replace(",", "")), upkeep_yards=S["dig_gate_tax"]["value"], all_ports=S["break_even_i71"]["value"], all_yards=S["break_even_i71_yards"]["value"])          # the sheet's own numbers with today's truck; the middle of a ratio and the ratio of two middles differ by up to 2%, so the others are scaled to these
zero = dict(upkeep_ports=boxes(UP1, port), upkeep_yards=boxes(UP1, yard), all_ports=boxes(NEED, port), all_yards=boxes(NEED, yard)); assert all(abs(zero[k] / BASE[k] - 1) < .025 for k in BASE), (zero, BASE)
for f in (0, .05, .10, .20, .30, .40): z_ = dict(upkeep_ports=boxes(UP1, port - f * T), upkeep_yards=boxes(UP1, yard - f * T), all_ports=boxes(NEED, port - f * T), all_yards=boxes(NEED, yard - f * T)); fall[f"{f:.0%}"] = dict(truck=round(TK * (1 - f)), **{k: None if v is None else int(round(v * BASE[k] / zero[k], -1)) for k, v in z_.items()})
R["the truck's price falls"] = fall; TR = truck(MI, D); R["driverless trucks cut a truck's cost by, %"] = dict(at_todays_fee=round(100 * (1 - m1(TR["robot_today"] / T))), once_common=round(100 * (1 - m1(TR["robot_later"] / T))))
# ---- 3. a year's account at 0 to 10,000 average boxes a day: hired trucks, the first line paid by the tax, the first line on a loan
upd = lambda n: n * 300; acc = {}
for n in (0, 92, BASE["upkeep_ports"], BASE["upkeep_yards"], SIGHT, LIST, 4520, 10000): acc[str(n)] = {"hired trucks": P3((upd(n) * each - (desk * 300 * max(1, n / 400) if n else 0)) / 1e6, 1), "first line, the tax pays to build it": P3((upd(n) * port - UP1) / 1e6, 1), "first line on a loan": P3((upd(n) * port - NEED) / 1e6, 1)}
R["a year, $ million, by boxes a day"] = acc; R["upkeep is paid at"] = dict(ports=BASE["upkeep_ports"], yards=BASE["upkeep_yards"])
R["for the page"] = dict(port_a_box=round(m1(port)), yard_a_box=round(m1(yard)), truck=round(TK), upkeep_musd=round(m1(UP1) / 1e6, 1), all_musd=round(m1(NEED) / 1e6), hired_a_box=round(m1(each)), desk_a_day=round(m1(desk)))
# ---- 4. does each part stand on its own?
part = {}; ALONE, total = RP.ALONE, RP.total; FAC = RP.flows24.GROUP; keep = lambda no: [f for f in ALONE if f.group not in no]; MILL = RP.MG
def tot(fs):
    """what they leave in a year, less the side tracks of the groups that are still there"""
    return sum(f.n[1] * 300 * f.g for f in fs if f.pays) - RP.paid(fs)
FULL = tot(ALONE); assert abs(m1(FULL) - m1(RP.A)) / m1(RP.A) < .01, (m1(FULL), m1(RP.A))
own_t = {id(f): np.median(truck(f.road, D)["own"]) * (RP.LOADS[f.kind] if not f.long else 1) for f in ALONE}; cut = lambda fs, x: sum(x * f.n[1] * 300 * own_t[id(f)] for f in fs if f.pays)
def case(no=(), x=0.0): fs = keep(no); z = tot(fs) - cut(fs, x); return dict(boxes=round(sum(f.n[1] for f in fs)), earns_musd=P3(z / 1e6), left_musd=P3((z - UP1) / 1e6), chance=round(float((z >= UP1).mean()), 2))
R["the first line without its neighbors"] = {"everything built": case(), "no automated factories": case((FAC,)), "no steel mill": case(MILL), "no factories and no mill": case((FAC, *MILL))}
R["shocks, the first line, the tax has paid to build it"] = {"trucks get 20% cheaper": case((), .2), "the biggest customer, the mill, never comes": case(MILL), "the taxes go, rivals copy, no factories": case((FAC,)), "all three": case((FAC, *MILL), .2), "all three, trucks 30% cheaper": case((FAC, *MILL), .3)}
def cheapest(no=()):
    """how much cheaper trucks can get before this freight no longer pays the first line's upkeep, %"""
    fs = keep(no); return P3(100 * (tot(fs) - UP1) / cut(fs, 1.0))
R["trucks can get this much cheaper before the first line loses money, %"] = {"everything built": cheapest(), "no factories and no mill": cheapest((FAC, *MILL))}
with contextlib.redirect_stdout(io.StringIO()): import beat as B
own_steel = {}
for g in RP.flows24.MIX: q = B.run(g); lose = 100 * q["steel_kg"] * m1(B.KG_US - B.KG_OURS) / q["china"][1]; own_steel[g] = dict(lead=round(q["steps"]["and robots from Texas"]["cheaper"][1], 1), buying_steel_on_the_market=round(q["steps"]["and robots from Texas"]["cheaper"][1] - lose, 1))
R["goods that buy their steel on the market"] = own_steel
# ---- 5. a bad day: both tracks shut for 14.5 hours from 8 in the morning. How many boxes still at their door would need a hired truck?
# the plan's network and its freight since December 26, 2026 (work/lead/legs/branch_day.py), 16.5% of the boxes out of the rush, at the spot that hurts most
NT = RP.NT; NET = [l.split() for l in open(os.path.join(HP, "..", "legs", "nets", "plan_10000.net"), encoding="utf-8")]; H = [" ".join(r[4:]) for r in NET if r[0] == "H"]; L = [(int(r[1]), int(r[2]), float(r[3]) + float(r[4])) for r in NET if r[0] == "L"]; n = len(H); d = np.full((n, n), 1e9); np.fill_diagonal(d, 0)
for a, b, m in L: d[a, b] = d[b, a] = min(d[a, b], m)
for k in range(n): d = np.minimum(d, d[:, k:k + 1] + d[k:k + 1, :])
SHAPE = np.array([.2, .2, .2, .2, .2, .6, 1.4, 2.2, 2.5, 2.1, 1.7, 1.5, 1.4, 1.5, 1.6, 1.6, 1.4, 1.0, .7, .5, .4, .3, .3, .3]); SHAPE = 1 + (SHAPE - 1) * .5; gone = (SHAPE[8:22].sum() + .5 * SHAPE[22]) / 24; a, b = H.index("Columbus North"), H.index("Mansfield"); NEAR = {"North end": "Cleveland", "South end": "Cincinnati", "Wilmington": "Jeffersonville", "Ashland": "Mansfield", "Lodi and Seville": "Mansfield"}; rd_ = lambda x, y: NT.road(NEAR.get(x, x), NEAR.get(y, y)); w = d[a, b]; use = hours = 0.0
for r in (r for r in NET if r[0] == "F"):
    i, j, v = int(r[1]), int(r[2]), float(r[3])
    if min(d[i, a] + w + d[b, j], d[i, b] + w + d[a, j]) <= d[i, j] + .01: use += v; hours += v * (2 * rd_(H[i], H[j]) / 50 + 1.5)                 # there and back by road at 50 mph, an hour and a half at the two doors (guess)
R["a 14.5 hour shutdown"] = dict(place="New Albany to Mansfield", boxes_a_day_through_there=round(use, -1), still_at_their_door=round(use * gone, -1), truck_hours_each=round(hours / use, 1), trucks_for_all=round(use * gone * hours / use / 14.5 / .85, -1), trucks_for_one_in_ten=round(.1 * use * gone * hours / use / 14.5 / .85, -1), late_that_day=round(10000 * (1 - J("work", "lead", "worries", "shut_own.json")["14.5"]["average"]), -1))
# ---- 6. what the 45% is taken on; two dollars a box for drivers
F3 = J("work", "lead", "fix3", "fixes.json"); like = M5["the whole line, ready for 10,000 a day"][3] / 1e3; lp = (F3["bill_45pct_over"] - like) / .45; R["45% over"] = dict(likely_busd=round(like, 3), line_and_power_busd=round(lp, 2), over_on_that_busd=round(F3["bill_45pct_over"], 1), over_on_everything_busd=round(like * 1.45, 1))
R["$2 a box for drivers"] = {str(n): dict(musd_a_year=round(n * 600 / 1e6, 1), places_at_12000=round(n * 600 / 12000)) for n in (LIST, 4520, 10000)}; R["$2 a box for drivers"]["boxes_we_count"] = LIST; R["$2 a box for drivers"]["share_of_the_box_price_pct"] = round(100 * 2 / RP.R["a box"]["10,000 a day on the whole line"]["yard"], 2); R["$2 a box for drivers"]["jobs_at_stake"] = S["driving_jobs_lost"]["value"]; R["$2 a box for drivers"]["years_to_train_them_all_at_10000"] = round(S["driving_jobs_lost"]["value"] / (10000 * 600 / 12000), 1)
json.dump(R, open(os.path.join(HP, "pilot.json"), "w", encoding="utf-8", newline="\n"), indent=1)
if __name__ == "__main__":
    for k, v in R.items(): print(k); [print("   ", a, b) for a, b in v.items()]
