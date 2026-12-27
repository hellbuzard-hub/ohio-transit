"""Stricter tests beside the 12 targets in check.py. They came out of the audit, and they do not change the score.

Run it after check.py: python3 spec/extra_checks.py        add --proofs to re-run every design result's own script too
"""
import csv, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from check import R, S, n, t, G, MPH, DONE   # the same numbers and formulas the score uses

rows = []
def test(name, good, got): rows.append((good, name, got))
_legs = lambda *f: json.load(open(os.path.join(ROOT, "work", "lead", "legs", *f), encoding="utf-8")); _OLD = _legs("power", "worn.json"); _O45 = _OLD["at_45_mph"]      # worn batteries past three dead strips, at 35 mph and at 45, with the traffic of the first line and its two branches
_DAY = {k: q for k, q in _legs("branch_day.json")["runs"].items() if k.startswith("10,000 a day, 3,900 cars, ") and "shut at" in k and "wet" not in k}; _RULE, _LESS = [q for k, q in _DAY.items() if "16.5%" in k], next(q for k, q in _DAY.items() if "9.9%" in k)      # the traffic days, every track shut in turn, the branches' too

def stop(mph, delay, grade=0.0, grip=None):
    v, a = mph * MPH, ((grip or n("brake_g")) - grade) * G
    return (v * v / (2 * a) + delay * v) / 0.3048

# the car
test("The motors alone can hold 30 mph up a 3% hill", R["motors_kw"] >= R["hill_kw_at_target"], f"needs {R['hill_kw_at_target']:.0f} kW, motors hold {R['motors_kw']:.0f}")
test("No rounding: the hill speed is really 30 mph", R["hill_mph"] >= t("hill_mph"), f"{R['hill_mph']:.1f} mph")
three = 0.75 * R["start_have_lb"]
test("Starts a full box on a 4% hill with one motor out", three >= R["start_need_lb"], f"needs {R['start_need_lb']:,.0f} lb, three motors pull {three:,.0f}")
slow = [(n("wet_mph"), 0.0), (42, .01), (39, .02), (S["wet_mph"]["low"], .03)]; worst = max(stop(v, 1.5, gr) for v, gr in slow)      # the wet rail rule; dry rail grips at 0.20 or more
dry = stop(n("cruise_mph"), 1.5, .03, .196)
test("Stops in 750 ft even with a slow brake (1.5 s), wet or dry", max(worst, dry) <= t("stop_ft"), f"{worst:,.0f} ft on wet rail, slowed to {n('wet_mph')} mph flat and {S['wet_mph']['low']} down 3%; {dry:,.0f} ft dry at 45 down 3%. At 45 on wet rail it needs {stop(45, 1.5):,.0f} flat, {stop(45, 1.5, .03):,.0f} down 3%")
test("Loaded center of gravity 90 in or lower", R["cg_in"] <= 90, f"{R['cg_in']:.1f} in (some freight cars are held to 90, not 98)")

# the line, against measured bridges on the route we would build: its own land beside I-71 since December 25, 2026, so only the last miles pass under old bridges (work/route-own)
f = os.path.join(ROOT, "work", "route-own", "bridges_own.csv")
if os.path.exists(f):
    every = list(csv.DictReader(open(f, encoding="utf-8"))); plan = [r for r in every if r["base_plan"] == "yes"]
    h = [float(r["height_ft"]) for r in plan if r["height_ft"]]; allh = [float(r["height_ft"]) for r in every if r["height_ft"]]
    need = R["over_ground_ft"] + 3 / 12 + t("bridge_spare_in") / 12      # 3 in for spring bounce and track error
    test("Fits under every measured bridge on the route", all(x >= need for x in h), f"needs {need:.2f} ft; lowest of {len(h)} is {min(h):.2f}. All I-71: {sum(x < need for x in allh)} of {len(allh)} too low")
    test("Every bridge on the route has been measured", len(h) == len(plan), f"all {len(plan)} have a height on record" if len(h) == len(plan) else f"{len(plan) - len(h)} of {len(plan)} have no height on record")
    dig = [float(r["dig_down_ft_for_21_ft"] or 0) for r in plan if r["height_ft"]]; law = sum(x + d < 21 + n("rail_to_ground_in") / 12 - .01 for x, d in zip(h, dig))
    test("Every bridge on the route gives Ohio's 21 ft above the rail", law == 0, (f"all {len(h)} do" if not law else f"{law} of {len(h)} do not") + f", with the track dug {min(dig):.1f} to {max(dig):.1f} ft deeper under them. Undug, " + (lambda k: "none does" if k == len(h) else f"{len(h) - k} do")(sum(x < 21 + n('rail_to_ground_in') / 12 for x in h)))

# what the wave 3 attacks turned up (work/break-*)
if "start_charge" in S:
    test("Cars leave port with 75% charge or more", n("start_charge") >= .75, f"{n('start_charge'):.0%}; from 60% worn batteries fall to {_OLD['worst_at_60']:.1%} with three power strips dead if everyone slows down past them, and {_O45['cars_under_floor_at_60']} cars go under our 10% floor if nobody does")
    test("A car with stuck brakes is off the line in 30 minutes", n("dead_car_by_hand_min") <= 30, f"{n('dead_car_by_hand_min')} minutes ({S['dead_car_by_hand_min']['high']} at worst) if the next string frees them through the lock; 52 by hand. About 1 dead car in 4 (guess)")
    if "on_time_track_shut" in S: test("95% on time even on the worst day, worst track shut 2 hours", S["on_time_track_shut"]["low"] >= .95, f"{S['on_time_track_shut']['low']:.1%} on the worst of {sum(q['days'] for q in _RULE):,} days at 10,000 a day, at six hours of the day, every track of the first line and the branches in turn, once {S['rush_moved']['value']:.1%} of boxes leave the rush; {_LESS['worst_day']:.1%} with 9.9%")
    test("9 in 10 boxes on time even with both tracks shut 14.5 hours", n("long_block_on_time") >= .9, f"{n('long_block_on_time'):.0%} within an hour of plan; a battery fire shut I-80 that long")
    # wave 4, the blind check: a city end without a port of its own needs a short truck leg, so the higher gate is the honest one
    test("The freight we can see today pays for I-71", n("freight_in_sight") >= n("break_even_i71_yards"), f"{n('freight_in_sight'):,} a day in sight, all guesses; {n('break_even_i71'):,} needed with a port at both doors, {n('break_even_i71_yards'):,} with swap yards")
    test("25% cheaper even if trucks run only a sixth of their miles empty", n("cheaper_pct_sixth_empty") >= 25, f"{n('cheaper_pct_sixth_empty')}%; the {DONE['cheaper_pct']['value']}% rests on a guess that short trips run a third empty")
    test("Worn batteries cross three dead strips on the coldest day", n("worst_battery_left") >= .05, f"{n('worst_battery_left'):.1%} left, because everyone slows to {n('dead_strip_mph')} mph past them; at 45 mph the worst car would fall to {_O45['worst_at_75']:.1%}")

# the owner's newest wish: Ohio's goods beat China's, an automated mill, factories that never stop (work/lead/china)
f = os.path.join(ROOT, "work", "lead", "china", "beat.json")
if "factories" in S and os.path.exists(f):
    C_ = lambda k: json.load(open(os.path.join(ROOT, "work", "lead", "china", k + ".json"), encoding="utf-8")); sys.path.insert(0, os.path.dirname(f)); from flows24 import MIX; B_, M_, K_, W_ = C_("beat")["goods"], C_("mill"), C_("chain"), C_("power")
    lead = lambda k: [B_[g][k]["cheaper"][1] for g in MIX]; T_ = [B_[g]["steps"]["and robots from Texas"] for g in MIX]; NOW_, W1_, OT_, LD_ = "robots we can buy today, with today's import taxes", K_["wins"], K_["others"], K_["lead"]; L_ = K_["line"]; pct2 = lambda q: f"{min(q):.0f} to {max(q):.0f}%"
    test("Ohio makes these goods for less than China, no import tax", all(q["chance"] >= .75 for q in T_), f"{len(MIX)} kinds, {pct2([q['cheaper'][1] for q in T_])} cheaper at a door in Ohio, {100 * min(q['chance'] for q in T_):.0f} to {100 * max(q['chance'] for q in T_):.0f} of 100 draws of our own guesses; an ordinary Ohio plant wins on {len(K_['win_plain'])}")
    CA_ = C_("canada"); test("They still do at the prices Canada really paid for American goods", CA_["still_pass"] == len(MIX), f"{CA_['still_pass']} of {len(MIX)}; the lead is {CA_['lead'][0]} to {CA_['lead'][1]}%. Canada paid {CA_['average']:.2f} times the Chinese price, we had guessed 1.25")
    test("They also win at the average American's door, no tax", LD_["door_still"][0] > 0, f"{LD_['door_still'][0]:+d} to {LD_['door_still'][1]:+d}%")
    test("They win with robots anyone can buy, with today's taxes", min(lead(NOW_)) > 0, f"{pct2(lead(NOW_))} cheaper at a door in Ohio while China stands still")
    test("They win for most Americans if China copies the robots", W1_["half_today"] == len(MIX), f"{W1_['half_today']} of {len(MIX)} do while today's import taxes stay")
    test("They still do if a court strikes down the newest tax", W1_["half_old"] == len(MIX), f"{W1_['half_old']} of {len(MIX)} with the taxes of 2018 and 2019, {W1_['half_none']} with none; {K_['tax_needed'][0]} to {K_['tax_needed'][1]}% is needed")
    test("They win for most Americans if Vietnam copies them too", OT_["answers_wins"] == len(MIX), f"{OT_['answers_wins']} of {len(MIX)}; {OT_['still_wins']} do while it stands still. It pays half of China's wages (guess)")
    test("The mill's other income covers everybody's pay", M_["Texas: chance side income covers the payroll"] >= .5, f"{M_['Texas: chance side income covers the payroll']:.0%} chance over the grid prices seen; {M_['Texas: the same at 2028' + chr(39) + 's grid price']:.0%} at the price set for 2028")
    test("Somebody in the plan uses the mill's steel", K_["mill"]["ours_share"] >= .5, f"our factories take {K_['mill']['ours_share']:.0%} of its 10 million tons")
    test("Worst hour, one reactor down: furnaces off and gas plants the chip makers already built close the gap", W_["gas"]["spare_blocks"] <= W_["gas"]["blocks"] and W_["short_peak_one_down_high"] <= M_["megawatts the furnaces can drop when asked"][0] + W_["gas"]["spare_mw"], f"{W_['short_peak_one_down']:,} megawatts short, {W_['short_peak_one_down_high']:,} if the smaller loads run at their high guess; the mill can switch off {M_['megawatts the furnaces can drop when asked'][0]:.0f} at least, and it takes {W_['gas']['spare_blocks']} of the {W_['gas']['blocks']} gas plants kept from the years before the reactors, which make {W_['gas']['spare_mw']:,}")
    if "whole_line_earns_musd" in S:
        A_, U_, BO = S["whole_line_earns_musd"], S["upkeep_whole_musd"], _legs("branches.json"); OW, EA = BO["the branches' own account"], BO["each alone"]      # since December 26, 2026 the whole line is the first line and two branches; the same tests as the loop had to pass
        test("The boxes we can count keep the whole line running", A_["value"] >= U_["value"], f"${A_['value']} million a year against ${U_['value']} million of upkeep, with every project built and shippers paying what a truck costs")
        test("The two branches pay their own upkeep", OW["left_musd"][1] >= 0 and S["branches_own_way_pct"]["value"] >= 50, f"${OW['left_musd'][1]} million a year left after ${OW['upkeep_musd'][1]} million of upkeep and the truck trips at Dayton and Toledo, in {S['branches_own_way_pct']['value']} of 100 draws. Toledo alone {EA['Turnpike']['chance']:.0%}, Dayton alone {EA['US-35']['chance']:.0%}. The loop they replace was ${-_legs('loop_was.json')['town by town']['own account']['left_musd'][1]} million a year short, counted the same way")
        test("25% cheaper with the boxes we can count", S["cheaper_pct_counted"]["value"] >= 25, f"{S['cheaper_pct_counted']['value']}% on the first line and two branches with swap yards, on those boxes' own trips; {S['cheaper_pct_first_line']['value']}% on the first line alone. The {DONE['cheaper_pct']['value']}% needs 10,000 boxes a day")
    test("The freight list pays Ohio's half at even odds or better", L_["chance_half"] >= .5, f"{L_['covers_half']:.0%} of it, chance {L_['chance_half']:.0%}, if Washington pays the other half and everything on the list is built")

# design results must come from a script that still prints them, not from typing. With --proofs the scripts run three at a time: they don't touch each other's files
def run_proof(script): return subprocess.run([sys.executable if script.endswith("py") else "node", script], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=600)
RUNS = {}
if "--proofs" in sys.argv:
    from concurrent.futures import ThreadPoolExecutor
    named_ = {m[0] for item in DONE.values() if isinstance(item, dict) and item.get("value") is not None for m in [re.search(r"work/[\w./-]+\.(?:py|js)", item.get("proof") or item.get("note", ""))] if m and os.path.exists(os.path.join(ROOT, m[0]))}
    pool = ThreadPoolExecutor(3); RUNS = {s: pool.submit(run_proof, s) for s in sorted(named_)}
for key, item in DONE.items():
    if not isinstance(item, dict) or item.get("value") is None: continue
    m = re.search(r"work/[\w./-]+\.(?:py|js)", item.get("proof") or item.get("note", ""))
    if not m or not os.path.exists(os.path.join(ROOT, m[0])): test(f"'{key}' has a script that proves it", False, "no script named, or it is missing"); continue
    if "--proofs" not in sys.argv: test(f"'{key}' has a script that proves it", True, m[0] + " (not run now)"); continue
    try:
        out = RUNS[m[0]].result()
        want = item["value"]; seen = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", out.stdout)]
        good = out.returncode in (0, 1) and (want is True or any(abs(x - float(want)) <= 0.005 * max(1, abs(float(want))) for x in seen))
        test(f"'{key}' = {want} is what its script prints", good, m[0])
    except Exception as e: test(f"'{key}' is what its script prints", False, f"{m[0]}: {type(e).__name__}")

if __name__ == "__main__":
    print("STRICTER TESTS (beside the 12 targets, not part of the score)")
    for good, name, got in rows: print(f"  {'PASS' if good else 'FAIL':5s} {name:58s} {got}")
    print(f"\n{sum(g for g, *_ in rows)} of {len(rows)} stricter tests met.")
