"""Settles audit 2 and the last repairs: writes what the lead accepts into spec/numbers.json. Run: python3 work/lead/settle4.py [--dry]
Sums: work/lead/fix3/fixes.py (corrected), work/auditor/audit2.md, work/car-engineer/long53/report.md, work/lock-engineer/numbers.json. The rulings are in work/log.md."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); path = os.path.join(ROOT, "spec", "numbers.json")
J = lambda *p: json.load(open(os.path.join(ROOT, "work", *p), encoding="utf-8")); S = json.load(open(path, encoding="utf-8"))
F, BP = J("lead", "fix3", "fixes.json"), J("build-planner", "numbers.json"); M, D = F["money"], F["full_support"]
C = M["cheaper"]["(a+) and city ends by truck, swap yards"]; r0 = lambda x: round(x); ten = lambda x: int(round(x, -1)); X = "work/lead/fix3/fixes.py"
def put(owner, key, value, unit, note, low=None, high=None, where=None):
    box = S if where is None else S[where]; old = box.get(key, {}).get("value", "new"); new = {k: v for k, v in box.get(key, {}).items() if k not in ("low", "high")}
    new.update(value=value, unit=unit, status="design", owner=owner, note=note)
    if low is not None: new.update(low=low, high=high)
    if box.get(key) != new: print(f"  {(where + '.' if where else '') + key:32s} {str(old):>10s} -> {value}" + ("" if old != value else "   (note or range only)"))
    box[key] = new
def note(key, text): S[key]["note"] = text; print(f"  {key:32s} note only")
print("MONEY, corrected after audit 2"); B = M["bill"]
put("money-analyst", "swarm_cost_box", r0(M["ap"][1]), "$ a box, public pays line and power, a port at both doors", "middle and 5% to 95%; " + X, r0(M["ap"][0]), r0(M["ap"][2]))
put("money-analyst", "swarm_cost_box_all_in", r0(M["b"][1]), "$ a box, boxes pay for everything", "middle and 5% to 95%; " + X, r0(M["b"][0]), r0(M["b"][2]))
put("money-analyst", "break_even_i71", r0(M["be71"][0]), "boxes a day, all paid back, a port at both doors", f"at 5% over 40 years; about {ten(M['gate_yards']):,} with swap yards at city ends. Upkeep alone needs {M['be71_upkeep']:.0f}; " + X, r0(M["be71"][1]), r0(M["be71"][2]))
put("money-analyst", "break_even_whole_line", r0(M["bew"][0]), "boxes a day, all paid back, a port at both doors", "at 5% over 40 years; " + X, r0(M["bew"][1]), r0(M["bew"][2]))
put("money-analyst", "bill_10000_musd", r0(B[0] * 1000), "$ million, whole line at 10,000 a day", f"high end: line and power double, as the Dutch freight line did. If they run 45% over, the average of 58 rail jobs, it is ${F['bill_45pct_over']:.1f} billion; " + X, r0(B[1] * 1000), int(round(F["bill_double"] * 1000, -2)))
put("money-analyst", "public_part_musd", r0(M["public"][0] * 1000), "$ million", "the bill less cars and ports, which the box price pays back; " + X, r0(M["public"][1] * 1000), r0(M["public"][2] * 1000))
put("money-analyst", "ohio_half_musd_a_year", r0(M["half_year_musd"]), "$ million a year for 30 years", f"if Washington pays half: ${M['half_each']:.0f} a person a year; " + X)
put("money-analyst", "public_usd_a_box", r0(F["public_usd_a_box"]), "$ of public money a box at 10,000 a day", f"the public part at 5% over 40 years, spread over the boxes. It saves ${M['save_yard']:.0f} a box with swap yards at city ends, {F['cover_yard']:.0%} of it, or ${M['save_port']:.0f} with a port at both doors, {F['cover_port']:.0%}; " + X)
put("money-analyst", "save_usd_a_box", r0(M["save_yard"]), "$ a box below a truck, swap yards at city ends", f"${M['save_port']:.0f} with a port at both doors; the same terms as cheaper_pct; " + X)
put("money-analyst", "cheaper_pct", C[1], "% below a truck, door to door, when the public pays for line and power", f"boxes repay cars and ports, city ends by swap yard, 10,000 a day. {M['cheaper']['(a+) ports paid back too'][1]} with a port at both doors, none with one ordinary truck leg. The money attack brings it to 0 without swap yards and with emptier trucks than we think; " + X, 0, C[2], "results")
a, b, w = BP["built_once_musd"], BP["added_for_10000_musd"], F["fix_whole_musd"]; s = F["sensors_musd"]
put("money-analyst", "line_itself_musd", r0(a["value"] + w[1]), "$ million, built once", "track, bridges, walls, cables and power strips for 695 miles, wave 3 fixes in; " + X, r0(a["low"] + w[0]), r0(a["high"] + w[2]))
put("money-analyst", "bought_in_batches_musd", r0(b["value"] + s[1]), "$ million, cars, ports and power stations", "bought as freight comes; " + X, r0(b["low"] + s[0]), r0(b["high"] + s[2]))
put("build-planner", "dig_gate_first_piece", ten(M["gate_first"]), "boxes a day signed", "Jeffersonville to Intel, 94 miles, 60-mile trips (guess), before any digging. Was 2,200 for all of I-71; work/break-money/report.md, fixes priced in; " + X, 2250, ten(M["gate_first"]))
put("build-planner", "dig_gate_i71", ten(M["gate_yards"]), "boxes a day signed", "all of I-71, with swap yards at city ends; work/break-money/report.md, fixes priced in; " + X)
put("factory-planner", "freight_in_sight", 3000, "boxes a day we can point to, all guesses", "92 named, 1,240 moving on these roads today, 1,670 from the mega projects if they are built and washers and Amazon ride in 53 ft boxes. All in 40 ft boxes it is about 3,300; work/auditor/audit2.md", 1330, 3320)
put("build-planner", "i71_opens", 2039, "year", f"with everyone behind it: 2034 if every agency is at its fastest guess at once, about {D['I-71, 1 in 10']:.0f} in the law engineer's 1-in-10 fast case. More crews at once is a guess; " + X, 2034, 2044)
put("build-planner", "ready_10000", 2046, "year", f"with everyone behind it: the track by {D['loop track']:.0f} and all 4,333 cars by {D['whole line']:.0f}, at 750 cars a year. A car plant making {D['cars a year to match the track']:,.0f} a year would match the track; " + X, r0(D["whole line"]), 2055)
note("new_line_mi", "227 on I-71 and 443 on the loop, the first drawing's. City ends add 25: the bill prices 695")
note("strip_generators", "43 on I-71, about 132 for the whole line, all priced. Keeps parked cars warm in a blackout. Aged packs wait only 1.9 hours; Ohio was dark 4 to 8 in 2003; work/break-physics/report.md")
print("THE LONGER CAR, for 53 ft boxes: work/car-engineer/long53/report.md"); X = "work/car-engineer/long53/report.md"
put("car-engineer", "long_car_length_ft", 56.67, "ft over the locks", "a sister car for 53 ft boxes, 28 ft between axles; " + X)
put("car-engineer", "long_car_wind_mph", 55, "mph gusts, then an empty box slows to 30 mph", "over 65 it stops; " + X)
put("car-engineer", "long_car_curve_ft", 660, "ft radius, tightest it can join on", "rides through 400 ft once locked; " + X)
put("port-engineer", "long_stand_cost", 507687, "$ a stand for a 53 ft box", "8% more than a 40 ft one, stands 70 ft apart. Open question: no maker found that lets a full 53 ft box be lifted by its bottom end corners; " + X, 278789, 820981)
put("lock-engineer", "lock_height_full_in", 31.9, "in above rail, lock middle under a full box", "the lock engineer had been given 32.2; " + X)
print("THE LOCK, repaired: work/lock-engineer/report.md, checked with prove_lock.py, lock_clash.py, lock06.py and tow.py"); K = J("lock-engineer", "numbers.json"); CAR = J("lead", "car2", "car2.json")
put("lock-engineer", "lock_strength_lb", 50000, "lb", "in use. Nothing stays bent below 112,400, with the neck tilted 8.5 degrees; breaks on purpose at 149,625 to 165,375. work/lock-engineer/strength.py")
put("lock-engineer", "lock_lb_per_end", K["lock_lb_per_end"]["value"], "lb, one lock", "two a car. Counted from the shapes; the range is a guess; work/lock-engineer/lock.py", 475, 600)
put("lock-engineer", "lock_tilt_deg", K["lock_tilt_deg"]["value"], "degrees the neck tilts up or down, with 12 of side swing", "it was about 3.5 before the repair. First touch at 10; work/lock-engineer/clash.py")
put("lock-engineer", "lock_height_reach_in", K["lock_height_reach_in"]["value"], "in of height difference two locks can meet at", "needs 7.8 with a full box loaded 60/40. Takes 724 lb of steady push if the neck's support spring is 100 lb an inch, a guess; work/lock-engineer/height.py")
put("lock-engineer", "lock_push_limit_tilted_lb", K["lock_push_limit_tilted_lb"]["value"], "lb through a bare car's lock with its neck tilted 8.5 degrees at speed", "more could lift a light wheel in a dip; work/lock-engineer/sums.py")
put("swarm-control", "tow_lock_steady_lb", 22000, "lb, the most steady pull or push any lock may carry while part of a string is dead", "the lead car works out the motor cap from the weights. Hardest jolt 31,205 lb over 48 string make-ups. A flat half-power rule would strand one full car towing another on a 3% hill; work/lead/tow.py")
put("car-engineer", "emergency_brake_match", 1, "yes: each car cuts its spring brakes back to match its load", "27,599 lb through the worst lock. With full force on every car it is 45,466, still under 50,000; work/lead/tow.py")
put("lock-engineer", "lock_s", 2.74, "s to lock at 1 mph or less", "slowest of 21 cases at 1 mph, with a frozen hook; work/lock-engineer/join.py. 2.64 s at the 0.6 mph we use (work/lead/lock06.py), 3.56 s at 0.25 mph. A 300 ft S curve with no straight in it never locks. A big height gap and a frozen hook at once could pass 3 s: not tested", where="results")
put("car-engineer", "car_lb", CAR["car_lb"], "lb", "empty, with the repaired locks. No engine: a second battery in its place; work/lead/car2/build.py. About 18% guessed", 29909, 35262)
put("car-engineer", "wheel_load_lb", 24671, "lb on one wheel", "full box, even; high is 60% of the load at one end. The P-33 wheel takes 32,875; work/lead/car2/checks.txt", 24671, 28031)
put("lock-engineer", "lock_bends_lb", 112400, "lb, pull or push below which nothing in a lock stays bent", "neck tilted 8.5 degrees; breaks on purpose at 149,625 to 165,375; work/lock-engineer/strength.py")
put("car-engineer", "long_car_lb", 33215 + CAR["car_lb"] - 31445, "lb, empty", "same motors, batteries and lock, a deeper frame; work/car-engineer/long53/report.md, plus the repaired locks", 31555 + CAR["car_lb"] - 31445, 37201 + CAR["car_lb"] - 31445)
if "--dry" in sys.argv: sys.exit("dry run, nothing written")
line = lambda v: json.dumps(v, ensure_ascii=False); rows = []
for a, v in S.items(): rows.append(f'  "{a}": {{\n' + ",\n".join(f'    "{x}": {line(y)}' for x, y in v.items()) + "\n  }" if a in ("targets", "results") else f'  "{a}": {line(v)}')
open(path, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n"); json.load(open(path, encoding="utf-8"))
