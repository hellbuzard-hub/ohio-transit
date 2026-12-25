"""Works out the key results from spec/numbers.json and tests them against the targets.

Run it after every change: python3 spec/check.py
A FAIL is a job still to do. NOT DESIGNED means nobody has produced a number yet.
Needs nothing but Python 3.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "numbers.json")))
T, DONE = S["targets"], S["results"]
n = lambda k: S[k]["value"]
t = lambda k: T[k]["value"]
G, LB, MPH, HP = 9.81, 0.45359237, 0.44704, 0.7457


def force(lb, v, grade=0.0, extra=0.0, drag=1.0):
    """Newtons needed at v m/s."""
    return lb * LB * G * (n("rolling") + extra + grade) + 0.5 * 1.2 * n("cda_m2") * drag * v * v


def top_speed(kw, lb, grade):
    """mph held up a steady grade with kw at the wheels."""
    lo, hi = 0.1, 45.0
    for _ in range(80):
        v = (lo + hi) / 2
        lo, hi = (v, hi) if force(lb, v, grade) * v < kw * 1000 else (lo, v)
    return v / MPH


def tip_wind(weight_lb, cd=1.35):
    """Side wind, mph, that lifts the windward wheels on straight track."""
    a_box, a_car = 40 * n("box_height_in") / 12, n("length_ft") * 3.5
    z = (a_box * (n("box_floor_in") + n("box_height_in") / 2) + a_car * 42) / (a_box + a_car) / 12
    return math.sqrt(weight_lb * (59.5 / 2 / 12) / (0.00256 * cd * (a_box + a_car) * z))


R = {}
full = R["full_lb"] = n("box_full_lb") + n("car_lb")
v = n("cruise_mph") * MPH
eng, bat = (n("alternator_kw") - n("onboard_kw")) * n("engine_to_wheel"), n("battery_kw") * 0.92
R["hill_engine_mph"] = top_speed(eng, full, 0.03)
R["hill_mph"] = top_speed(eng + bat, full, 0.03)
R["hill_kw_at_target"] = force(full, t("hill_mph") * MPH, 0.03) * t("hill_mph") * MPH / 1000
R["motors_kw"] = 4 * n("motor_hp") * HP
R["start_need_lb"] = full * (n("rolling") + 0.04) + full * LB * 0.05 / 4.448
R["start_have_lb"] = 4 * n("motor_peak_lbft") * n("gear") / (n("wheel_in") / 24)
R["stop_ft"] = (v * v / (2 * n("brake_g") * G) + 0.3 * v) / 0.3048
R["stop_down_ft"] = (v * v / (2 * (n("brake_g") - 0.03) * G) + 0.3 * v) / 0.3048
R["cg_in"] = (n("box_full_lb") * (n("box_floor_in") + n("box_height_in") / 2) + n("car_lb") * n("car_cg_in")) / full
R["wind_empty_mph"] = tip_wind(n("box_empty_lb") + n("car_lb"))
R["wind_full_mph"] = tip_wind(full)
R["box_top_ft"] = (n("box_floor_in") + n("box_height_in")) / 12
R["over_ground_ft"] = R["box_top_ft"] + n("rail_to_ground_in") / 12
R["bridge_spare_in"] = 12 * (n("bridge_clear_ft") - R["over_ground_ft"])
R["string_ft"] = n("string_cars") * n("length_ft")
R["dead_tow_lb"] = 3 * full * 0.032
R["no_brake_lb"] = full * 0.15
# both cars' bumpers squeeze, so the travel is twice one stroke, and a spring peaks at twice its average
R["bump_lb"] = 2 * 0.5 * (full * LB / 2) * MPH ** 2 / (2 * n("bumper_stroke_in") * 0.0254) / 4.448
R["split_mi"] = n("switch_gap_s") * v / (5 * MPH) * (n("cruise_mph") - 2.5) / 3600
for name, drag in (("solo", 1.0), ("swarm", n("swarm_drag"))):
    kw = force(full, v, extra=n("hill_allowance"), drag=drag) * v / 1000
    gal_h = (kw / n("engine_to_wheel") + n("onboard_kw")) / 0.8835 * 0.21 / 0.85 / 3.785  # 0.8835: engine fan and alternator losses
    R[f"mpg_{name}"] = n("cruise_mph") / gal_h
    R[f"kwh_mi_{name}"] = (kw / 0.90 + n("onboard_kw")) / n("cruise_mph")
draw = R["kwh_mi_swarm"] * n("cruise_mph")
R["draw_kw"] = draw
for kwh, kw in ((n("battery_kwh"), n("battery_kw")), (60, 250)):
    R[f"strip_share_{kwh}kwh"] = (draw / .95) / (kw * .95 + draw / .95)
    R[f"gap_mi_{kwh}kwh"] = kwh * 0.6 / draw * n("cruise_mph")
    R[f"cycle_mi_{kwh}kwh"] = kwh / ((1 - R[f"strip_share_{kwh}kwh"]) * draw / .95 / n("cruise_mph"))
R["swarm_mw"] = n("boxes_per_day") * n("avg_trip_mi") * (1 + n("empty_run")) * R["kwh_mi_swarm"] / 24 / 1000
R["i71_mw"] = R["swarm_mw"] * n("i71_share")
R["i71_peak_mw"] = 2.5 * R["i71_mw"]
R["feeder_ka"] = R["i71_peak_mw"] / n("grid_connections") / 2 / n("feeder_volts") * 1000
km = n("i71_mi") * 1.609344
R["cooling_mw"] = 2 * n("cable_heat_w_per_m") * km * n("cooling_w_per_w") / 1000
R["berths"] = 2 * n("boxes_per_day") / 24 * 2 / (60 / n("berth_minutes") * 0.6)

if __name__ == "__main__":
    show = [("Loaded weight", "full_lb", "{:,.0f} lb"), ("Speed up 3%, engine only", "hill_engine_mph", "{:.0f} mph"),
            ("Speed up 3%, engine and battery", "hill_mph", "{:.0f} mph"), ("Wheel power that needs at the target speed", "hill_kw_at_target", "{:.0f} kW"),
            ("Four servo motors, continuous", "motors_kw", "{:.0f} kW"), ("Pull needed to start on 4%", "start_need_lb", "{:,.0f} lb"),
            ("Pull the motors can give", "start_have_lb", "{:,.0f} lb"), ("Stopping distance down a 3% hill", "stop_down_ft", "{:.0f} ft"),
            ("Side wind that tips an empty box", "wind_empty_mph", "{:.0f} mph"),
            ("Side wind that tips a full box", "wind_full_mph", "{:.0f} mph"), ("Box top above the rail", "box_top_ft", "{:.1f} ft"),
            ("Box top above the ground on the chosen track", "over_ground_ft", "{:.1f} ft"),
            ("Longest string", "string_ft", "{:.0f} ft"), ("Lock pull, towing 3 dead cars up 3%", "dead_tow_lb", "{:,.0f} lb"),
            ("Lock push, one car with no brakes in a hard stop", "no_brake_lb", "{:,.0f} lb"), ("Bump at 1 mph, peak on the bumpers", "bump_lb", "{:,.0f} lb"),
            ("Miles needed to open one gap in a string", "split_mi", "{:.2f} mi"), ("Diesel, alone", "mpg_solo", "{:.1f} mpg"),
            ("Diesel, in the swarm", "mpg_swarm", "{:.1f} mpg"), ("Electric, in the swarm", "kwh_mi_swarm", "{:.2f} kWh a mile"),
            ("Power strip needed with today's 30 kWh battery", f"strip_share_{n('battery_kwh')}kwh", "{:.0%} of the miles"),
            ("Power strip needed with a 60 kWh, 250 kW battery", "strip_share_60kwh", "{:.0%} of the miles"),
            ("Miles per full charge used, today's battery", f"cycle_mi_{n('battery_kwh')}kwh", "{:.0f} mi"),
            ("Whole swarm on electricity, average", "swarm_mw", "{:.0f} MW"), ("I-71 share, average", "i71_mw", "{:.0f} MW"), ("I-71 share, peak", "i71_peak_mw", "{:.0f} MW"),
            ("Superconducting feeder current", "feeder_ka", "{:.1f} thousand amps"), ("Cooling for 243 miles, around the clock", "cooling_mw", "{:.0f} MW"),
            ("Slide port berths, statewide", "berths", "{:.0f}")]
    print("WORKED OUT FROM spec/numbers.json")
    for label, key, fmt in show:
        print(f"  {label:52s} {fmt.format(R[key])}")
    ok = lambda good: "PASS" if good else "FAIL"

    def made(key, unit, good):
        got = DONE[key]["value"]
        return ("not designed yet", "NOT DESIGNED") if got is None else (f"{got} {unit}".strip(), ok(good(got)))

    spare = R["bridge_spare_in"]
    tests = [("Climbs a 3% hill at 30 mph with a full box", f"{R['hill_mph']:.0f} mph", ok(round(R["hill_mph"]) >= t("hill_mph"))),
             ("Stops within 750 ft from 45 mph on wet rail", f"{R['stop_ft']:.0f} ft", ok(R["stop_ft"] <= t("stop_ft"))),
             ("Car weighs 38,000 lb or less, empty", f"{n('car_lb'):,} lb", ok(n("car_lb") <= t("car_max_lb"))),
             ("Loaded center of gravity 98 in or lower", f"{R['cg_in']:.0f} in", ok(R["cg_in"] <= t("cg_max_in"))),
             ("Empty box stands up to a 75 mph side wind", f"{R['wind_empty_mph']:.0f} mph", ok(R["wind_empty_mph"] >= t("wind_mph"))),
             ("6 in to spare under a 16 ft bridge", f"{spare:.0f} in to spare" if spare >= 0 else f"{-spare:.0f} in too tall", ok(spare >= t("bridge_spare_in"))),
             ("25% cheaper than a truck, door to door", *made("cheaper_pct", "%", lambda x: x >= t("cheaper_pct"))),
             ("Two cars lock together in 3 seconds", *made("lock_s", "s", lambda x: x <= t("lock_s"))),
             ("A box slides on or off in 5 minutes, no crane", *made("port_min", "min", lambda x: x <= n("port_minutes"))),
             ("I-71 runs with the engines off", *made("i71_engines_off", "", bool)),
             ("1,000 boxes a day from named shippers", *made("named_boxes", "boxes", lambda x: x >= t("named_boxes"))),
             ("No single failure causes a hit over 1 mph", *made("worst_hit_mph", "mph", lambda x: x <= 1))]
    print("\nTARGETS")
    for name, got, res in tests:
        print(f"  {res:12s} {name:52s} {got}")
    bad = sum(r != "PASS" for *_, r in tests)
    print(f"\n{len(tests) - bad} of {len(tests)} targets met.")
    sys.exit(0 if not bad else 1)
