"""Settles wave 3: writes the changes the lead accepts into spec/numbers.json. Run: python3 work/lead/settle3.py [--dry]
Sums: work/lead/fix3/fixes.py and the four break-* folders. The rulings are in work/log.md."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); path = os.path.join(ROOT, "spec", "numbers.json")
J = lambda *p: json.load(open(os.path.join(ROOT, "work", *p), encoding="utf-8")); S = json.load(open(path, encoding="utf-8"))
F, BP, BM, BS, BR = J("lead", "fix3", "fixes.json"), J("break-physics", "numbers.json"), J("break-money", "numbers.json"), J("break-safety", "numbers.json"), J("break-railroad", "numbers.json")
M, C = F["money"], F["money"]["cheaper"]["(a+) and city ends by truck, swap yards"]; r0 = lambda x: round(x)
def put(owner, key, value, unit, note, low=None, high=None, where=None):
    box = S if where is None else S[where]; old = box.get(key, {}).get("value", "new"); new = {k: v for k, v in box.get(key, {}).items() if k not in ("low", "high")}
    new.update(value=value, unit=unit, status="design", owner=owner, note=note)
    if low is not None: new.update(low=low, high=high)
    box[key] = new
    if old != value: print(f"  {(where + '.' if where else '') + key:32s} {str(old):>10s} -> {value}")
print("PHYSICS"); X = "work/break-physics/report.md"
put("swarm-control", "start_charge", .75, "of full, least, to leave port", "0.85 in deep cold. At 0.60 the worst car ran flat with aged packs and three strips dead; at 0.75 it keeps 10.4%; " + X)
put("car-engineer", "axle_mount_lb_in", 40000, "lb per inch, stiffness of the axle mount", "never under 34,000: a softer one sways below 55 mph on worn wheels. No self-steering mount; " + X, 34000, 40000)
put("line-engineer", "sharpest_main_curve_ft", 2144, "ft radius", "farmland; 3,800 on I-71. Side push 0.76 to 0.92 of the wheel's load on dry rail, limit 1.0; " + X)
put("port-engineer", "port_curve_grip", .3, "grip at the rail's side, greased", "grease every curve under 1,000 ft, guard rail, class 2 track or better. Dry it is 0.98 against a limit of 1.0; " + X)
put("swarm-control", "iced_strips_stop", 4, "iced strips in a row", "then no new cars leave port. Six in a row is survived, eight runs cars flat; " + X)
put("line-engineer", "slab_dip_stop_in", 2, "in, dip at a bridge", "ramp slabs at each bridge; slow at 1 in, stop at 2. At 3 in a wheel lifts; " + X)
put("power-engineer", "strip_generators", 43, "100 kW each, one a strip", "keeps parked cars warm in a blackout. Aged packs wait only 1.9 hours; Ohio was dark 4 to 8 in 2003; " + X)
print("SAFETY"); X = "work/break-safety/report.md"
put("swarm-control", "car_fires_a_year", 5, "fires a year at 10,000 a day", "rests on a guess; heat and smoke sensors on every car and a fire rule: stop clear of bridges, neighbors unlock and move 1/3 mile off, power off, highway warned; " + X, 1.7, 17)
put("swarm-control", "fire_zone_ft", 1640, "ft each way, both tracks and I-71", "federal guide 147, https://cameochemicals.noaa.gov/erg_guides/en/Guide_147.pdf")
put("law-and-permits", "lithium_as_freight", False, "", "no full boxes of lithium batteries until one has been burned in a test; " + X)
put("line-engineer", "wall_alarm_mi", 227, "miles", "scanner sees something on the track and the string loses its leave to go on. Farmland added; " + X)
put("traffic-engineer", "long_block_on_time", .717, "of boxes within an hour of plan", "14.5 hours with both tracks shut and no way round. The two-hour case is 0.97; work/break-safety/long_block.py")   # WRONG LABEL: that run shut one track, not both. settle6/sheet.py puts the right number on the sheet
print("RAILROAD"); X = "work/break-railroad/report.md"
put("swarm-control", "junction_wait_min", 1.0, "minutes, average, at 10,000 a day", "lock the path, not the whole junction. One string at a time would need Columbus South 202% of the day; high is the longest wait; work/break-railroad/junction.py", 1.0, 5)
put("car-engineer", "miles_per_failure", 300000, "car-miles between failures that stop a string, target", "guess, to be proven. Long Island's cars run 156,000 as a whole fleet, 280,000 for the M-7; " + X, 156000, 590000)
put("line-engineer", "rescue_track_every_mi", 10, "miles", f"${F['rescue_each_musd'][1]:.1f} million each in the highway; work/lead/fix3/fixes.py")
put("swarm-control", "dead_car_by_hand_min", r0(F["dead_car_min"][1]), "minutes until the track is clear", "stuck brakes, freed by hand, about 1 dead car in 4 (guess). Most dead cars ride home in their string, 5 minutes lost. The goal was 30", 44, r0(F["dead_car_min"][2]))
put("build-planner", "jobs_running", 1600, "jobs at 10,000 a day", "1,407 and about 190 rescue workers; 1,850 if the law wants each car looked over daily; " + X, 1407, 1850)
print("MONEY, with the fixes priced in: work/lead/fix3/fixes.py"); X = "work/lead/fix3/fixes.py"; B = M["bill"]
put("money-analyst", "swarm_cost_box", r0(M["ap"][1]), "$ a box, public pays line and power, a port at both doors", "middle and 5% to 95%; " + X, r0(M["ap"][0]), r0(M["ap"][2]))
put("money-analyst", "swarm_cost_box_all_in", r0(M["b"][1]), "$ a box, boxes pay for everything", "middle and 5% to 95%; " + X, r0(M["b"][0]), r0(M["b"][2]))
put("money-analyst", "break_even_i71", r0(M["be71"][0]), "boxes a day, all paid back", "at 5% over 40 years. Upkeep alone needs 583; " + X, r0(M["be71"][1]), r0(M["be71"][2]))
put("money-analyst", "break_even_whole_line", r0(M["bew"][0]), "boxes a day, all paid back", "at 5% over 40 years; " + X, r0(M["bew"][1]), r0(M["bew"][2]))
put("money-analyst", "bill_10000_musd", r0(B[0] * 1000), "$ million, whole line at 10,000 a day", "high end is double, as the Dutch freight line did. 45% over, the average of 58 rail jobs, is $36.8 billion; work/break-money/report.md", r0(B[1] * 1000), 46900)
put("money-analyst", "public_part_musd", r0(M["public"][0] * 1000), "$ million", "the bill less cars and ports, which the box price pays back; " + X, r0(M["public"][1] * 1000), r0(M["public"][2] * 1000))
put("money-analyst", "ohio_half_musd_a_year", r0(M["half_year_musd"]), "$ million a year for 30 years", f"if Washington pays half: ${M['half_each']:.0f} a person a year; " + X)
put("money-analyst", "public_usd_a_box", r0(F["public_usd_a_box"]), "$ of public money a box at 10,000 a day", f"the public part at 5% over 40 years, spread over the boxes. Savings cover {M['cover']}% of it; " + X)
put("money-analyst", "cheaper_pct", C[1], "% below a truck, door to door, when the public pays for line and power", f"boxes repay cars and ports, city ends by swap yard, 10,000 a day. {M['cheaper']['(a+) ports paid back too'][1]} with a port at both doors, none with one ordinary truck leg. The money attack brings it to 0 without swap yards and with emptier trucks than we think; " + X, 0, C[2], "results")
put("build-planner", "dig_gate_first_piece", 3450, "boxes a day signed", "Jeffersonville to Intel, 94 miles, before any digging. Was 2,200 for all of I-71; work/break-money/report.md", 2250, 3450)
put("build-planner", "dig_gate_i71", 6000, "boxes a day signed", "all of I-71, with swap yards at city ends; work/break-money/report.md")
put("factory-planner", "freight_in_sight", 3000, "boxes a day we can point to, all guesses", "92 named, 1,240 moving on these roads today, 1,670 from the mega projects if they are built; work/break-money/report.md")
put("factory-planner", "driving_jobs_lost", 6300, "truck driving jobs at stake at 10,000 a day", "about 1,260 come back on short city legs (guess) and 1,600 run the line, so about 3,500 fewer in driving and running. Say it first; work/break-money/report.md")
put("build-planner", "i71_opens", 2039, "year", "2034 if everyone is behind it and more crews work at once (guess); " + X, 2034, 2044)
put("build-planner", "ready_10000", 2046, "year", "2036 if everyone is behind it; " + X, 2036, 2055)
S["results"]["about"] = {**S["results"].get("about", {})} if isinstance(S["results"].get("about"), dict) else S["results"].get("about")
if "--dry" in sys.argv: sys.exit("dry run, nothing written")
line = lambda v: json.dumps(v, ensure_ascii=False); rows = []
for a, v in S.items(): rows.append(f'  "{a}": {{\n' + ",\n".join(f'    "{x}": {line(y)}' for x, y in v.items()) + "\n  }" if a in ("targets", "results") else f'  "{a}": {line(v)}')
open(path, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n"); json.load(open(path, encoding="utf-8"))
