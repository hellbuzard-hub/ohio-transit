"""Stricter tests beside the 12 targets in check.py. They came out of the audit, and they do not change the score.

Run it after check.py: python3 spec/extra_checks.py        add --proofs to re-run every design result's own script too
"""
import csv, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from check import R, S, n, t, G, MPH, DONE   # the same numbers and formulas the score uses

rows = []
def test(name, good, got): rows.append((good, name, got))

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

# the line, against measured bridges on the route we would build (work/line-engineer)
f = os.path.join(ROOT, "work", "line-engineer", "bridges_over_route.csv")
if os.path.exists(f):
    every = list(csv.DictReader(open(f, encoding="utf-8"))); plan = [r for r in every if r["base_plan"] == "yes"]
    h = [float(r["height_ft"]) for r in plan if r["height_ft"]]; allh = [float(r["height_ft"]) for r in every if r["height_ft"]]
    need = R["over_ground_ft"] + 3 / 12 + t("bridge_spare_in") / 12      # 3 in for spring bounce and track error
    test("Fits under every measured bridge on the route", all(x >= need for x in h), f"needs {need:.2f} ft; lowest of {len(h)} is {min(h):.2f}. All I-71: {sum(x < need for x in allh)} of {len(allh)} too low")
    test("Every bridge on the route has been measured", len(h) == len(plan), f"{len(plan) - len(h)} of {len(plan)} has no height on record")
    law = sum(x < 21 + n("rail_to_ground_in") / 12 for x in h)
    test("Every bridge on the route gives Ohio's 21 ft above the rail", law == 0, f"{law} of {len(h)} do not; whether the law reaches old bridges is open")

# what the wave 3 attacks turned up (work/break-*)
if "start_charge" in S:
    test("Cars leave port with 75% charge or more", n("start_charge") >= .75, f"{n('start_charge'):.0%}; at 60% aged packs ran flat with three power strips dead")
    test("A car with stuck brakes is off the line in 30 minutes", n("dead_car_by_hand_min") <= 30, f"{n('dead_car_by_hand_min')} minutes ({S['dead_car_by_hand_min']['high']} at worst) if the next string frees them through the lock; 52 by hand. About 1 dead car in 4 (guess)")
    if "on_time_track_shut" in S: test("95% on time even on the worst day, worst track shut 2 hours", S["on_time_track_shut"]["low"] >= .95, f"{S['on_time_track_shut']['low']:.1%} on the worst of 384 days at 10,000 a day, on the real hills, once {S['rush_moved']['value']:.1%} of boxes leave the rush; 94.6% without that")
    test("9 in 10 boxes on time even with both tracks shut 14.5 hours", n("long_block_on_time") >= .9, f"{n('long_block_on_time'):.0%} within an hour of plan; a battery fire shut I-80 that long")
    # wave 4, the blind check: a city end without a port of its own needs a short truck leg, so the higher gate is the honest one
    test("The freight we can see today pays for I-71", n("freight_in_sight") >= n("break_even_i71_yards"), f"{n('freight_in_sight'):,} a day in sight, all guesses; {n('break_even_i71'):,} needed with a port at both doors, {n('break_even_i71_yards'):,} with swap yards")
    test("25% cheaper even if trucks run only a sixth of their miles empty", n("cheaper_pct_sixth_empty") >= 25, f"{n('cheaper_pct_sixth_empty')}%; the 31% rests on a guess that short trips run a third empty")
    test("Worn batteries cross three dead strips on the coldest day", n("worst_battery_left") >= .05, f"{n('worst_battery_left'):.1%} left, because everyone slows to {n('dead_strip_mph')} mph past them; at 45 mph the worst cars go flat")

# design results must come from a script that still prints them, not from typing
for key, item in DONE.items():
    if not isinstance(item, dict) or item.get("value") is None: continue
    m = re.search(r"work/[\w./-]+\.(?:py|js)", item.get("proof") or item.get("note", ""))
    if not m or not os.path.exists(os.path.join(ROOT, m[0])): test(f"'{key}' has a script that proves it", False, "no script named, or it is missing"); continue
    if "--proofs" not in sys.argv: test(f"'{key}' has a script that proves it", True, m[0] + " (not run now)"); continue
    try:
        out = subprocess.run([sys.executable if m[0].endswith("py") else "node", m[0]], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=600)
        want = item["value"]; seen = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", out.stdout)]
        good = out.returncode in (0, 1) and (want is True or any(abs(x - float(want)) <= 0.005 * max(1, abs(float(want))) for x in seen))
        test(f"'{key}' = {want} is what its script prints", good, m[0])
    except Exception as e: test(f"'{key}' is what its script prints", False, f"{m[0]}: {type(e).__name__}")

if __name__ == "__main__":
    print("STRICTER TESTS (beside the 12 targets, not part of the score)")
    for good, name, got in rows: print(f"  {'PASS' if good else 'FAIL':5s} {name:58s} {got}")
    print(f"\n{sum(g for g, *_ in rows)} of {len(rows)} stricter tests met.")
