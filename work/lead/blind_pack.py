"""Makes the blind checker's pack: inputs only, every worked-out answer left out. Run: python3 work/lead/blind_pack.py"""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, "..", ".."); OUT = os.path.join(ROOT, "work", "blind-checker")
S = json.load(open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8"))
KEEP = """box_full_lb box_empty_lb car_lb car_cg_in length_ft wheelbase_ft width_in box_floor_in box_height_in wheel_in motor_hp motor_peak_lbft gear engine_to_wheel battery_kwh battery_kw
bumper_stroke_in lock_strength_lb string_cars cruise_mph switch_gap_s brake_g rolling hill_allowance cda_m2 swarm_drag onboard_kw avg_trip_mi boxes_per_day empty_run i71_mi i71_share
rail_to_ground_in bridge_clear_ft feeder_volts cable_heat_w_per_m cooling_w_per_w berth_minutes join_mph minutes_per_stop line_cost_musd_per_mile port_stand_cost port_each end_link_mi truck_trip_mi
power_line_ordinary_musd power_line_mix_musd power_line_superconducting_musd borrow_rate start_charge rescue_track_every_mi""".split()
sheet = {k: {x: y for x, y in S[k].items() if x in ("value", "unit", "low", "high")} for k in KEEP}          # no notes: they give answers away
rows = list(csv.DictReader(open(os.path.join(ROOT, "work", "money-analyst", "sources.csv"), encoding="utf-8")))
stop = next(i for i, r in enumerate(rows) if r["number"] == "rate"); prices = [r for r in rows[:stop + 1] if r["number"] != "kwh_mile"]          # kwh_mile is question 11
more = {
 "line to build": "695 miles: 227 on I-71, 443 on the loop, 25 of city ends. The price per mile leaves out cable, power stations, cars and ports",
 "power system": "the mix price is for I-71 alone, 227 miles, everything from the grid to the strips. The loop has not been drawn: scale it and say how",
 "power strips on I-71": "43 strips, each 2 miles long, middles 3 to 7.5 miles apart (5.4 on average). While on a strip a car takes in up to 250 kW per battery pack; it has two packs of 60 kWh",
 "fixes added after the attacks": "$196 million on I-71, $594 million on the whole line; $2,000 more a car; 188 more jobs at $100,000 on the whole line",
 "test stages": "$106 million, then $156 million",
 "city ends": "the line stops at the edge of Cleveland and Cincinnati. On average a trip has 0.63 of a city leg by truck (a leg costs leg_yard with a swap yard, leg_plain without)",
 "stands": "a box sits about 2 hours at a stand (1 to 4). The busiest time is about 2.5 times the average hour, day and night taken together. Eight stands share a pair of carts",
 "shop": "10% of cars in the shop (guess). Strings leave a port about every 10 minutes. A car waits at each port as long as it takes to fill a string",
 "coldest day": "a car then needs about a quarter more energy a mile than on a mild day",
 "aged battery": "an old pack holds 80% of a new one",
 "working days": "300 a year for freight and money",
 "steel mill": "10 million tons a year, 711 MW on average, 15 million gallons of water a day; about 3 in 10 tons leave in containers (guess), the rest by train and truck",
 "chip plants": "1,751 MW on average, 22 million gallons of water a day",
 "reactors": "four of 1,117 MW each, near Cleveland, 232 miles of cable from the mill and chip plants",
 "washers": "16 million a year; 96 fit in a 40 ft box, 126 in a 53 ft box",
 "Columbus water": "the city cleans 179 million gallons of used water a day and has said 40 million could be used again",
 "dead car": "stuck brakes: 2 minutes to find it, 25 to drive there, 10 to free the brakes, then it is pushed at 20 mph to the next rescue track",
 "Ohioans": 11901242,
}
json.dump({"about": "Inputs only. Made by work/lead/blind_pack.py", "design": sheet, "prices": prices, "more": more}, open(os.path.join(OUT, "blind_inputs.json"), "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
Q = """# Questions for the blind check

Answer each with a number and a unit, and a low and high where it is uncertain. Show the sum in code. Use only `blind_inputs.json`, physics, and pages you open yourself.

**The car**
1. Loaded weight, lb.
2. Speed up a 3% hill with a full box, on both battery packs and on one, mph.
3. Stopping distance from 45 mph on wet rail: flat with 0.3 s of brake delay, and down 3% with 1.5 s, ft. In the second case, how slow must it go to stop in 750 ft?
4. Height of the loaded car's balance point, in above the rail (a full box's own balance point at half its height).
5. Side wind that tips a parked car with an empty box, mph.
6. Top of the box above the rail, and above the ground on slab track, ft. Room left under the lowest bridge on the route, in.
7. Pull needed to start a full car on a 4% hill, and the pull the motors give with four working and with three, lb.

**Strings and the lock**
8. Steady pull through the lock when seven full cars haul three dead full cars up 3%, lb.
9. Hardest push when two full cars meet at 1 mph and at 0.6 mph, each with its own 3 in spring, lb. Does it stay under the lock's strength?
10. Length of the longest string, ft. How many boxes a day can one track carry one way, if strings average 5.4 cars and keep the gap in switch_gap_s?

**Power**
11. Electricity taken from the strips per car-mile, alone and in a string, kWh. The average trip mixes full and empty boxes.
12. Average power for all cars on the whole line and on I-71 at 10,000 boxes a day, MW. Amps in the feeder if I-71's average power came through one place.
13. Miles of strip I-71 needs on a mild day and on the coldest day. Are 86 miles enough?
14. A car leaves port with start_charge in aged packs on the coldest day, and the next three strips are dead. What share of a full charge is left when it reaches the fourth?
15. Power to cool a superconducting cable of two pipes along 243 miles, MW.

**Traffic**
16. Cars Ohio must own at 10,000 boxes a day, and the time one trip takes, door to door. Say what you assumed for waiting.
17. Stands needed, statewide.
18. Minutes until the track is clear after a car dies with stuck brakes, on average and at worst.

**Money**
19. What a truck trip costs the trucker, $ a box.
20. Our cost a box when the public pays for the line and power, with a port at both doors: cars, energy, repairs, upkeep, ports.
21. Our cost a box if boxes pay for everything.
22. How much cheaper than the truck, door to door, with swap yards at the city ends, and with ordinary truck legs there, %.
23. Boxes a day that pay I-71 back over 40 years, and boxes a day that only cover its upkeep.
24. The whole bill at 10,000 a day, the public part of it (without cars and ports), and Ohio's half a year for each Ohioan over 30 years.
25. Public money for each box carried at 10,000 a day over 40 years, and the share of it the shipper's saving covers.

**The big projects**
26. Do the reactors cover the mill, the chip plants and the line with one of the four down? MW spare or short.
27. Is Columbus's reusable water enough for the mill and the chip plants? What pipe, in inches across, carries the total at 5 ft a second?
28. Containers a day out of the steel mill and out of the washer plant, 40 ft boxes.
"""
open(os.path.join(OUT, "questions.md"), "w", encoding="utf-8", newline="\n").write(Q)
N = """# Read this first: a note from the lead

This is the last check before the project is handed over. It replaces the early one from last night (in `early/`, on old numbers: don't open it).

**Stay blind.** Until your own answers are saved in `work/blind-checker/answers.json`, open only `blind_inputs.json`, `questions.md` and your own files here. Don't open `spec/numbers.json` (its notes give answers away), `spec/check.py`, `work/log.md`, `web/`, `sim/` or anyone's folder. CLAUDE.md is fine.

**Then compare.** With `answers.json` saved and not changed again, run `python3 spec/check.py` and `python3 spec/extra_checks.py`, and read `spec/numbers.json`, `work/lead/fix3/money.txt` and `work/lead/fix3/fixes.json`. For each of the 28 questions: your number, theirs, the gap. For every gap over 5%, find the cause by running the sum, and say who is right. If you were wrong, say so.

**Look hardest at** the money (19 to 25), the battery with three dead strips (14) and the number of cars (16). Nobody outside the lead has redone them from raw inputs.

**This laptop** has 8 GB of memory with about 1 GB free. One script at a time, each under 200 MB and about a minute. `python3` has numpy. Save as you go. Don't commit, don't start helpers, don't use the app's browser pane.

**Budget:** about 25 tool calls. Finish with `work/blind-checker/report.md`, two pages at most, plain English, answer first, with one table: question, yours, theirs, gap, who is right. Reply to me in twelve lines or less: how many agree within 5%, every real error you found, and what you could not check.
"""
open(os.path.join(OUT, "READ_FIRST.md"), "w", encoding="utf-8", newline="\n").write(N)
print("wrote", len(sheet), "design inputs,", len(prices), "prices,", len(more), "facts")
