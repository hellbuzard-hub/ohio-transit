"""Settles wave 1: writes the changes the lead accepts into spec/numbers.json. Run: python3 work/lead/settle1.py

Each new value is read from the engineer's own numbers.json, so nothing is retyped. The lead's rulings are in work/log.md.
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
path = os.path.join(ROOT, "spec", "numbers.json")
S = json.load(open(path, encoding="utf-8"))
asks = {a: json.load(open(os.path.join(ROOT, "work", a, "numbers.json"), encoding="utf-8")) for a in
        ("car-engineer", "lock-engineer", "line-engineer", "power-engineer", "port-engineer", "factory-planner")}

def take(owner, key, unit, note, name=None, value=None, where=None):
    """Copy one engineer's number into the sheet, with its low and high and where the sum is."""
    ask = asks[owner][name or key]
    new = {"value": ask["value"] if value is None else value, "unit": unit, "status": "design", "owner": owner, "note": note}
    for end in ("low", "high"):
        if ask.get(end) is not None: new[end] = ask[end]
    box = S if where is None else S[where]
    old = box.get(key, {}).get("value", "new")
    box[key] = {**box.get(key, {}), **new}
    if old != new["value"]: print(f"  {(where + '.' if where else '') + key:32s} {str(old):>10s} -> {new['value']}")

W = "work/{}/".format
C, K, L, P, D, F = "car-engineer", "lock-engineer", "line-engineer", "power-engineer", "port-engineer", "factory-planner"
print("CAR")
# The car engineer carried first-cut weights for two parts the others then finished: the battery (1,300 lb) and the lock (450 lb an end).
more = (asks[P]["battery_lb"]["value"] - 1300) + 2 * (asks[K]["lock_lb_per_end"]["value"] - 450)
for end in ("value", "low", "high"): asks[C]["car_lb"][end] = round(asks[C]["car_lb"][end] + more)
print(f"  battery and lock at their final weights add {more:,.0f} lb")
take(C, "car_lb", "lb", "empty, with locks, battery, pickup and track brakes: 30,841 counted in work/car-engineer/weigh.py, plus the final battery and locks. About 18% guessed")
take(C, "car_cg_in", "in above rail", "car alone; work/car-engineer/weigh.py, range is a guess")
take(C, "wheelbase_ft", "ft", "axle to axle")
take(C, "width_in", "in", "the motors now sit inside the wheels, so nothing is wider than the box")
take(C, "box_floor_in", "in above rail", "new wheels, empty box; about 42 is the lowest that works. Slide ports match it")
take(C, "wheel_in", "in", "the ordinary 33 in freight wheel, 56.5 in gauge")
take(C, "motor_hp", "hp each, continuous", "Cascadia SS-250-115 servo motor at climbing speed; work/car-engineer/motors.py")
take(C, "motor_peak_lbft", "lb-ft each", "same motor")
take(C, "gear", "to 1", "two steps")
take(C, "alternator_kw", "kW", "a 142 hp engine is the tallest that fits under a 46 in floor")
take(C, "battery_kwh", "kWh", "sized by the power engineer, carried by the car engineer")
take(C, "battery_kw", "kW", "in and out")
take(C, "brake_g_with_track_brakes", "g", "wheel brakes plus four magnetic track brakes on wet rail. Rests on a guessed grip of 0.07: test it first")
take(C, "wheel_load_lb", "lb on one wheel", "full box; the P-33 wheel takes 32,875")
print("LOCK")
take(K, "bumper_stroke_in", "in", "the lock's own ring spring; the two side bumpers are gone")
take(K, "lock_strength_lb", "lb", "in use. Nothing stays bent below 114,700; breaks on purpose at 149,625 to 165,375. work/lock-engineer/strength.py")
take(K, "join_mph", "mph", "0.5 to 1.0; use 1.0 in snow")
take(K, "join_side_reach_in", "in", "how far out of line two locks can meet. A 300 ft S curve needs 50 ft of straight in the middle")
print("LINE")
take(L, "rail_to_ground_in", "in", "slab track in the middle of I-71; stone track, 26 in, on the farmland")
take(L, "bridge_clear_ft", "ft", "the lowest measured bridge on the base plan, mile 151.92. One of 110 has no height on record: SR 314, mile 155.06")
take(L, "i71_mi", "mi", "160.5 along I-71 and 66.5 on farmland round Columbus, from I-71 mile 26.5 to 231.4. The city ends are not built")
take(L, "new_line_mi", "mi", "only the I-71 part was redone; the other 443 miles are the first drawing's")
take(L, "line_cost_musd_per_mile", "$ million a mile", "two tracks, without cable, substations, cars or ports; work/line-engineer/costs.py")
take(L, "i71_line_cost_musd", "$ million", "227 miles, four flyovers, four port exits")
for k, u in (("port_exit_middle_musd", "$ million each"), ("port_exit_farmland_musd", "$ million each"), ("spur_musd_per_mile", "$ million a mile"), ("road_bridge_musd", "$ million each")):
    take(L, k, u, "work/line-engineer/costs.py")
print("PORT")
take(D, "berth_minutes", "min", "a car is held 1.2 min to drop a box, 4.0 to drop one and take one, plus a minute to pull in and out")
take(D, "port_stands", "stands", "places for boxes to wait while people fill or empty them, about 2 hours each (guess), at 2.5 times the average hour")
take(D, "port_machines", "machines", "one pair of carts for each 8 stands")
take(D, "port_stand_cost", "$ each", "one stand with its share of machine, slab, siding and doors; many prices are guesses")
take(D, "port_each", "$ a slide", "every stand in Ohio paid back over 20 to 30 years")
print("POWER")
for k, u in (("grid_connections", "on I-71"), ("cable_heat_w_per_m", "W/m per pipe"), ("cooling_w_per_w", "W of power per W of heat"), ("feeder_volts", "V DC")):
    if k in asks[P]: take(P, k, u, asks[P][k].get("why", S[k].get("note", ""))[:200])
print("RESULTS")
take(K, "lock_s", "s to lock at 1 mph or less", "slowest of 21 cases at 1 mph, with a frozen hook; work/lock-engineer/join.py. A 300 ft S curve with no straight never locks", where="results")
take(D, "port_min", "min per box, on or off", "slowest ordinary case: 20 below, ice, dented box, late sensor; work/port-engineer/timing.py", where="results")
take(F, "named_boxes", "boxes a day from named shippers", "four shippers, every amount a guess, 0 proven; work/factory-planner/make_demand.py", where="results")
if "i71_engines_off" in asks[P]:
    take(P, "i71_engines_off", "true when a January day at 6,000 boxes runs with engines off", asks[P]["i71_engines_off"].get("why", "")[:200] + "; work/power-engineer/power_sim.py", where="results")
S["results"]["cheaper_pct"]["note"] = "below a truck, running cost only, swarm on electricity, from the starting model sim/costs.py (19 on diesel). Leaves out the line. The money analyst rebuilds it in wave 2"
def line(v): return json.dumps(v, ensure_ascii=False)
rows = []
for k, v in S.items():     # one number to a line, as the sheet always was
    if k in ("targets", "results"): rows.append(f'  "{k}": {{\n' + ",\n".join(f'    "{a}": {line(b)}' for a, b in v.items()) + "\n  }")
    else: rows.append(f'  "{k}": {line(v)}')
open(path, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n")
