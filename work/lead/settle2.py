"""Settles wave 2: writes the changes the lead accepts into spec/numbers.json. Run: python3 work/lead/settle2.py [--dry]

Each value is read from the file whose script works it out, so nothing is retyped. The rulings are in work/log.md.
"""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); path = os.path.join(ROOT, "spec", "numbers.json")
J = lambda *p: json.load(open(os.path.join(ROOT, "work", *p), encoding="utf-8"))
S = json.load(open(path, encoding="utf-8"))
SC, TR, MO = J("swarm-control", "numbers.json"), J("traffic-engineer", "numbers.json"), J("money-analyst", "numbers.json")
L = J("lead", "ten", "load.json")["10000"]; PW = J("lead", "power_route", "numbers.json"); CAR = J("lead", "car2", "car2.json"); LK = J("lock-engineer", "numbers.json")

def put(owner, key, value, unit, note, low=None, high=None, where=None):
    box = S if where is None else S[where]; old = box.get(key, {}).get("value", "new")
    new = {k: v for k, v in box.get(key, {}).items() if k not in ("low", "high")}
    new.update(value=value, unit=unit, status="design", owner=owner, note=note)
    if low is not None: new.update(low=low, high=high)
    box[key] = new
    if old != value: print(f"  {(where + '.' if where else '') + key:32s} {str(old):>10s} -> {value}")

print("CAR, no engine: work/lead/car2/build.py")
put("car-engineer", "car_lb", CAR["car_lb"], "lb", "empty. No engine: a second battery in its place; work/lead/car2/build.py. About 18% guessed", CAR["low"], CAR["high"])
put("car-engineer", "car_cg_in", CAR["cg_in"], "in above rail", "car alone; work/lead/car2/build.py, range is a guess", 23, 26)
put("car-engineer", "alternator_kw", 0, "kW", "no engine. Only the first 65 test cars, on track with no power strips, carry one, in the second battery's slot")
put("car-engineer", "battery_kwh", 120, "kWh", "two 60 kWh fast-charge packs with a fire wall between. One pack fell flat with two neighbor strips dead: work/lead/power_route/no_engine.py")
put("car-engineer", "battery_kw", 250, "kW", "what a strip puts into one car, and what one pack can give. Both packs together give 500, enough for 45 mph up 3%")
print("RUNNING, swarm control's rules: work/lead/ten/load.json")
put("traffic-engineer", "boxes_per_day", 10000, "boxes", "design point, the user's call on December 25. Tested at 15,000"); S["boxes_per_day"]["status"] = "target"
put("traffic-engineer", "swarm_drag", L["drag"], "of solo drag", "average at 10,000 boxes a day, locking only in port", .563, .656)
put("traffic-engineer", "avg_trip_mi", L["line_mi"], "mi", "on our line; demand spread by city size (guess)", TR["avg_trip_mi"]["low"], TR["avg_trip_mi"]["high"])
put("traffic-engineer", "end_link_mi", L["link_mi"], "mi", "past the line's ends, average over all boxes", TR["end_link_mi"]["low"], TR["end_link_mi"]["high"])
put("traffic-engineer", "truck_trip_mi", L["road_mi"], "road mi", "what a truck drives for the same trip", TR["truck_trip_mi"]["low"], TR["truck_trip_mi"]["high"])
put("traffic-engineer", "empty_run", L["empty"], "extra miles run empty", "rests on a guess that big cities take in 20% more than they send", TR["empty_run"]["low"], TR["empty_run"]["high"])
put("traffic-engineer", "i71_share", L["i71"], "of box-miles", "settled miles")
put("traffic-engineer", "cars_owned", L["owned"], "cars", "3,900 working and 10% in the shop (guess). 2,333 at 6,000 a day, 7,333 at 15,000")
put("port-engineer", "port_stands", L["stands"], "stands", "2 hours a stay, each town at its own busiest quarter hour. 5,350 at 15,000 a day")
put("port-engineer", "port_machines", round(L["stands"] / 8), "machines", "one pair of carts for each 8 stands")
put("swarm-control", "join_mph", SC["join_mph"]["value"], "mph", "the last feet, against a parked car, in a port or side track. Never on the move", SC["join_mph"]["low"], SC["join_mph"]["high"])
put("swarm-control", "switch_gap_s", SC["switch_gap_s"]["value"], "s", "between strings at 45 mph: room to stop behind a wall with one failure of its own. 71 down a 3% hill", 26.5, 71)
put("swarm-control", "string_cars", S["string_cars"]["value"], "cars", "longest locked string; 5.4 on average at 10,000 a day")
put("swarm-control", "plan_brake_g", SC["plan_brake_g"]["value"], "g", "the braking the safety computer counts on")
put("swarm-control", "creep_push_lb", SC["creep_push_lb"]["value"], "lb, all four motors together", "a resistor holds the motors to this for the last 60 ft. Without it the hardest hit is 8.5 mph")
put("swarm-control", "minutes_per_stop", SC["minutes_per_stop"]["value"], "min", "lost when a string stops to drop and pick up", SC["minutes_per_stop"]["low"], SC["minutes_per_stop"]["high"])
print("POWER at 10,000 a day: work/lead/power_route/run_all.py")
put("power-engineer", "grid_connections", PW["grid_connections"], "on I-71, 50 MW each", "any one can fail. 43 strips of 2 miles, 10 MW stations; 97 failure runs pass")
for k, n in (("ordinary_musd", "ordinary buried cable all the way"), ("mix_musd", "the pick: ordinary cable, one superconducting mile, empty pipe for more"), ("superconducting_musd", "superconducting all the way")):
    put("power-engineer", "power_line_" + k, PW[k]["value"], "$ million", n + ", 227 miles, 10,000 a day; work/lead/power_route/costs.py", PW[k]["low"], PW[k]["high"])
print("RESULTS")
put("lock-engineer", "lock_s", S["results"]["lock_s"]["value"], S["results"]["lock_s"]["unit"], "slowest of 21 cases at 1 mph, with a frozen hook. 2.69 s at the 0.6 mph we now use (work/lead/lock06.py, lock_jam.py); 3.56 s at 0.25 mph; work/lock-engineer/join.py", where="results")
put("power-engineer", "i71_engines_off", True, "true when a January day at 10,000 boxes runs with engines off", "there is no engine. 42 pairs and the 9 worst threes of neighbor strips dead on the coldest day, lowest battery 21% and 9%; work/lead/power_route/no_engine.py", where="results")
put("swarm-control", "worst_hit_mph", SC["worst_hit_mph"]["value"], "hardest hit in 10,000 simulated joins, splits and merges with failures", "one failure in each; high is the worst corner by hand; work/swarm-control/swarm_sim.py", SC["worst_hit_mph"]["low"], SC["worst_hit_mph"]["high"], where="results")
c = MO["cheaper_pct_swap_yard_ends"]        # the lead's ruling: door to door means counting the last truck leg into the cities the base plan stops short of
put("money-analyst", "cheaper_pct", c["value"], "% below a truck, door to door, when the public pays for line and power", "boxes repay cars and ports, city ends by swap yard, averaged over all trips, 10,000 a day. 49 with a port at both doors, -1 with one ordinary truck leg on every box, -38 if the boxes pay for the line; work/money-analyst/check_money.py", c["low"], c["high"], where="results")
print("MONEY: work/money-analyst/costs.py")
for k, u in (("truck_cost_box", "$ a box"), ("swarm_cost_box", "$ a box, public pays line and power, a port at both doors"), ("swarm_cost_box_all_in", "$ a box, boxes pay for everything"), ("break_even_i71", "boxes a day, all paid back"),
             ("break_even_whole_line", "boxes a day, all paid back"), ("bill_10000_musd", "$ million, whole line at 10,000 a day"), ("borrow_rate", "a year")):
    put("money-analyst", k, MO[k]["value"], u, str(MO[k].get("why", ""))[:200], MO[k]["low"], MO[k]["high"])
if "--dry" in sys.argv: sys.exit("dry run, nothing written")
line = lambda v: json.dumps(v, ensure_ascii=False); rows = []
for k, v in S.items(): rows.append(f'  "{k}": {{\n' + ",\n".join(f'    "{a}": {line(b)}' for a, b in v.items()) + "\n  }" if k in ("targets", "results") else f'  "{k}": {line(v)}')
open(path, "w", encoding="utf-8", newline="\n").write("{\n" + ",\n".join(rows) + "\n}\n"); json.load(open(path, encoding="utf-8"))
