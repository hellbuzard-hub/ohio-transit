"""Settles wave 4, the blind check: writes what the lead accepts into spec/numbers.json. Run: python3 work/lead/settle5.py [--dry]
Sums: work/lead/money5/money5.py (all money on one basis), work/blind-checker/report.md and trace.json. The rulings are in work/log.md."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); path = os.path.join(ROOT, "spec", "numbers.json")
J = lambda *p: json.load(open(os.path.join(ROOT, "work", *p), encoding="utf-8")); S = json.load(open(path, encoding="utf-8"))
M, F, B2 = J("lead", "money5", "money5.json"), J("lead", "fix3", "fixes.json"), J("lead", "mega2.json"); RT = J("lead", "route", "route.json"); X = "work/lead/money5/money5.py"
ten = lambda x: int(round(x, -1)); hun = lambda x: int(round(x, -2)); r0 = lambda x: int(round(x))
def put(owner, key, value, unit, note, low=None, high=None, status="design"):
    old = S.get(key, {}).get("value", "new"); new = {k: v for k, v in S.get(key, {}).items() if k not in ("low", "high")}
    new.update(value=value, unit=unit, status=status, owner=owner, note=note)
    if low is not None: new.update(low=low, high=high)
    if S.get(key) != new: print(f"  {key:28s} {str(old):>10s} -> {value}" + (f"  ({low} to {high})" if low is not None else "") + ("" if old != value else "   (note or range only)"))
    S[key] = new
def note(key, text): S[key]["note"] = text; print(f"  {key:28s} note only")
def money(key, name, unit, text, fmt=r0, owner="money-analyst"): a, b, c = M[name][:3]; put(owner, key, fmt(b), unit, text, fmt(a), fmt(c))

print("MONEY: every number is now the middle of the random draws, with the range that holds 9 draws in 10"); like = lambda name: M[name][3]
money("bill_10000_musd", "the whole line, ready for 10,000 a day", "$ million, whole line at 10,000 a day", f"even odds of more or less. With every price at its most likely guess: {like('the whole line, ready for 10,000 a day'):,.0f}. If line and power run 45% over that, the average of 58 rail jobs: ${F['bill_45pct_over']:.1f} billion; if they double, as the Dutch freight line did: ${F['bill_double']:.1f} billion. Interest while building is not in it; {X}", hun)
money("line_itself_musd", "  the line itself: track, bridges, cable, strips, fixes", "$ million, built once", "track, bridges, walls, cables and power strips for 695 miles, wave 3 fixes in; " + X, hun)
money("bought_in_batches_musd", "  cars, stands and power stations", "$ million, cars, ports and power stations", "bought as freight comes; " + X, hun)
money("public_part_musd", "public part: the bill less cars and ports", "$ million", "the bill less cars and ports, which the box price pays back; " + X, hun)
money("i71_built_musd", "I-71: track, power line and fixes, before cars and ports", "$ million", f"227 miles, ready for its first car, on its own land: {RT['own_miles']:.0f} miles about a mile east of I-71, {RT['farm_miles']:.0f} of farmland round Columbus, a {RT['river_bridge_miles']}-mile river bridge, and the last {RT['middle_miles']:.0f} before Cleveland in the middle of the highway. In the middle of I-71 all the way it was {hun(RT['built']['middle'][1]):,}. Holds $295 million for land fights, drains, streams and noise (ChatGPT, guess), 27 fire spurs and three flyovers; work/lead/route/route.py, " + X, hun)
money("ohio_half_musd_a_year", "Ohio's half, $ million a year for 30 years", "$ million a year for 30 years", f"if Washington pays half: ${M['  for each Ohioan, $ a year'][1]:.0f} a person a year ({M['  for each Ohioan, $ a year'][0]:.0f} to {M['  for each Ohioan, $ a year'][2]:.0f}); " + X)
money("public_usd_a_box", "public money in a box", "$ of public money a box at 10,000 a day", f"the line and its power at 5% over 40 years, spread over the boxes. It saves $162 a box with swap yards at city ends, {M['cover_yard']:.0%} of it, or $248 with a port at both doors, {M['cover_port']:.0%}; " + X)
money("swarm_cost_box_all_in", "ours, boxes pay for everything", "$ a box, boxes pay for everything, a port at both doors", "at 5% over 40 years, 10,000 boxes a day. It was 741 with the line in the middle of I-71; " + X)
money("save_usd_a_box", "saved a box, swap yards", "$ a box below a truck, swap yards at city ends", "$248 with a port at both doors; the same terms as cheaper_pct; " + X)
up = lambda tag: M[f"I-71, upkeep only once it is built, {tag}"][1]; A, Y = "a port at both doors", "swap yards at the city ends"
money("break_even_i71", f"I-71, all paid back, {A}", "boxes a day, all paid back, a port at both doors", f"at 5% over 40 years. Upkeep alone needs {ten(up(A)):,}. With every price at its most likely guess: {like(f"I-71, all paid back, {A}"):,.0f}. {100 * M[f'chance 5,000 pays, {A}']:.0f} chances in 100 that 5,000 is enough. {M['interest while it is being built, four years, a port at both doors'][1]:,.0f} with four years of interest while building; {M['both at once, a port at both doors'][1]:,.0f} if prices also rise 2% a year and the bond payment rises with them; {X}", ten)
money("break_even_i71_yards", f"I-71, all paid back, {Y}", "boxes a day, all paid back, swap yards at the city ends", f"at 5% over 40 years. Upkeep alone needs {ten(up(Y)):,}. At the most likely guesses: {like(f"I-71, all paid back, {Y}"):,.0f}. {M['both at once, swap yards'][1]:,.0f} with four years of building interest and prices rising 2% a year; {X}", ten)
money("break_even_whole_line", f"whole line, all paid back, {A}", "boxes a day, all paid back, a port at both doors", f"at 5% over 40 years; {ten(M[f'whole line, all paid back, {Y}'][1]):,} with swap yards; {X}", ten)
money("dig_gate_first_piece", "the first 94 miles, Jeffersonville to Intel, a port at both doors", "boxes a day signed", "Jeffersonville to Intel, 94 miles, 60-mile trips (guess), before any digging; the boxes then pay it all back at even odds; " + X, ten, "build-planner")
money("dig_gate_i71", f"I-71, all paid back, {Y}", "boxes a day signed", "all of the first line, with swap yards at city ends; " + X, ten, "build-planner")
e6, e25 = M["empty 0.167"], M["empty 0.250"]; h6 = M["by the hour 0.167"]
note("truck_cost_box", f"the trucker's own cost, December 2026 diesel. The biggest guess in the project: trucks run a third of their miles empty on trips this short (17 to 50%). US trucks ran 16.7% empty in 2024 (https://truckingresearch.org/2025/07/new-atri-report-shows-trucking-profitability-severly-squeezed-by-high-costs-low-rates/): then a truck costs ${e6['truck']:.0f} and we are {e6['yard']:.0f}% cheaper, not 31. Below 26% empty the 25% goal is missed. A second way, by the hour, with a sixth empty and 1.5 hours at each dock (guess), gives ${h6[0]:.0f} to ${h6[1]:.0f}. Ask Ohio truckers first; {X}")
put("money-analyst", "cheaper_pct_sixth_empty", r0(e6["yard"]), "% below a truck if trucks run only a sixth of their miles empty", f"swap yards at city ends; {e6['port']:.0f}% with a port at both doors; " + X)

print("FREIGHT on one calendar: 300 working days a year"); mega = B2["all_boxes"]; sight = ten(92 + 1240 + mega)          # run work/lead/mega2.py first
put("factory-planner", "freight_in_sight", sight, "boxes a day we can point to, all guesses", f"92 named, 1,240 moving on these roads today, {mega:,} from the mega projects if they are built and washers and Amazon ride in 53 ft boxes. The mill's 456 out and 99 in and the chips' 84 are now counted over our 300 days, not 350; work/lead/mega2.py", 1330, 3400)

print("POWER, BATTERY, LOCK"); T = J("blind-checker", "trace.json")
put("swarm-control", "dead_strip_mph", 35, "mph past dead power strips, from the strip before to the one after", "a rule, not a wish: with three strips dead in deep cold, worn batteries keep 10.4% at 35 mph and run flat at 45. A car under 35% full also holds 35 until it is back at half; work/lead/power_route/power_sim.py, checked in work/blind-checker/dead3.py")
put("power-engineer", "worst_battery_left", 0.104, "of full, the worst car on the worst day", "coldest day, worn batteries, 75% at the start, three strips in a row dead, 35 mph past them; at 45 mph 27 cars go flat; work/blind-checker/dead3.txt")
put("power-engineer", "power_avg_mw", 91, "MW, whole line at 10,000 a day, average day", f"48 on I-71. From the day-long run, 1.50 kWh a car-mile with hills and battery losses. The scoring script's simpler sum gives 82 and 44. Coldest day on I-71: 79 on average, 139 at the peak; work/blind-checker/trace.py", 75, 129)
put("lock-engineer", "bump_two_full_lb", 17928, "lb, peak, two full cars meeting at 1 mph", "21,552 when a full car joins nine; 12,063 at worst at the 0.6 mph we use. The scoring script's 6,598 spreads the push over both springs' whole stroke, which a stiff lock does not do; work/blind-checker/trace.py")
S["port_stands"]["note"] = "2 hours a stay, each town at its own busiest quarter hour, its ports helping each other out. If every port must cope alone: 4,200 to 5,000, $8 to $19 more a box. 5,350 at 15,000 a day; work/blind-checker/report.md"; print("  port_stands                  note only")
if "--dry" in sys.argv: sys.exit("dry run, nothing written")
line = lambda v: json.dumps(v, ensure_ascii=False); rows = []
for a, v in S.items(): rows.append(f'  "{a}": {{\n' + ",\n".join(f'    "{x}": {line(y)}' for x, y in v.items()) + "\n  }" if a in ("targets", "results") else f'  "{a}": {line(v)}')
open(path, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n"); json.load(open(path, encoding="utf-8"))
