#!/usr/bin/env python3
"""Blind check of the Ohio Swarm Line.

Works out the key numbers from spec/numbers.json alone, from first principles.

  python3 work/blind-checker/blind.py          work the sums, print them, write numbers.json
  python3 work/blind-checker/blind.py --lock   the same, and save a dated copy that is never overwritten

Every number this script adds that is not on the sheet is in MINE below, with a
low, a likely and a high, and a source link or the word "guess".
"""
import datetime
import hashlib
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SHEET = ROOT / "spec" / "numbers.json"
LOCKS = HERE / "locked"

# ---- fixed conversions (exact, or standard values) ----
G = 9.80665            # m/s2, gravity
LB = 0.45359237        # kg in a pound
LBF = LB * G           # N in a pound of force
MI = 1609.344          # m in a mile
FT = 0.3048            # m in a foot
IN = 0.0254            # m in an inch
MPH = 0.44704          # m/s in 1 mph
HP = 745.699872        # W in a horsepower
GAUGE_IN = 56.5        # in, between the rails, from the sheet's note on wheel_in
BOX_LEN_FT = 40.0      # ft, a 40 ft box
BOX_WIDE_IN = 96.0     # in, from the sheet's note on width_in
HILL = 0.03            # the 3% hill named in the target

# ---- what I had to add: (low, likely, high, unit, where from) ----
MINE = {
    "air": (1.20, 1.225, 1.32, "kg/m3", "standard air at 59 F; high is a 10 F January day, by the gas law"),
    "gear_eff": (0.97, 0.98, 0.99, "share", "guess: loss in one gear step, motor shaft to wheel rim"),
    "brake_lag_s": (0.3, 1.0, 2.5, "s", "guess: time from 'stop' to brakes fully on; high is a train with air and electric brakes, "
                    "https://www.era.europa.eu/system/files/2022-11/Introduction%20to%20ETCS%20braking%20curves.pdf"),
    "rail_head_in": (2.7, 3.0, 3.2, "in", "guess: the wheels bear on the middle of the rail tops, one rail-top width wider than the gauge"),
    "side_push": (1.2, 1.5, 1.8, "drag number", "wind tunnel, tall container wagons, wind square-on: about 1.5 and 1.8 read off the graphs, "
                  "https://people.eng.unimelb.edu.au/imarusic/proceedings/16/Alam%20F.pdf"),
    "car_side_solid": (0.3, 0.5, 0.8, "share", "guess: how much of the car's side below the box blocks wind"),
    "car_side_bottom_in": (10, 14, 20, "in above rail", "guess"),
    "batt_round_trip": (0.88, 0.93, 0.96, "share", "guess: energy back out of the battery over energy put in"),
    "batt_usable": (0.6, 0.8, 0.9, "share", "guess: how much of the battery can be used daily"),
    "peak_hour": (1.2, 1.5, 2.0, "x average hour", "guess"),
    "berth_busy": (0.6, 0.75, 0.85, "share", "guess: how busy a loading spot can be before cars queue"),
    "pipes": (1, 1, 2, "pipes", "guess: the sheet says 'per pipe' and never says how many"),
    # only used for the extra checks at the end, not for the 15 answers
    "battery_cycles": (2500, 5000, 9000, "full cycles", "low and high measured on this battery chemistry, charged over 2 hours, "
                       "https://www.osti.gov/pages/servlets/purl/1650174 ; likely is a guess"),
    "bank_wind": (1.0, 1.3, 1.3, "x wind on the flat", "on top of a 7 m bank, "
                  "https://assets.publishing.service.gov.uk/media/547c9019ed915d4c10000177/R122009_090527_Containers.pdf"),
    "cable_amps": (3500, 3500, 3500, "A", "rating of the Paris railway cable, https://www.nexans.com/success-stories/electrification-solutions/"
                   "success-stories/superconducting-cables-to-strengthen-and-secure-the-power-supply-at-montparnasse-train-station/"),
    "box_new_max_lb": (79366, 79366, 79366, "lb", "36,000 kg, today's limit for a 40 ft high-cube, "
                       "https://cdn.standards.iteh.ai/samples/81611/d390bd2275d8473ebb13701cc77e0dfd/ISO-668-2020-Amd-1-2022.pdf"),
}

# ---- the sheet's own guesses, moved to a fair low and high (guess) ----
SPREAD = {
    "car_lb": (0.90, 1.10),          # the sheet says good to about 10%
    "rolling": (0.65, 1.5),
    "hill_allowance": (0.5, 2.0),
    "cda_m2": (0.75, 1.25),
    "swarm_drag": (0.8, 1.25),
    "onboard_kw": (0.6, 1.6),
    "engine_to_wheel": (0.94, 1.04),
}

NEEDED = """box_full_lb box_empty_lb car_lb car_cg_in length_ft box_floor_in box_height_in wheel_in
motor_hp motor_peak_lbft gear alternator_kw engine_to_wheel battery_kwh battery_kw bumper_stroke_in
lock_strength_lb string_cars cruise_mph switch_gap_s brake_g rolling hill_allowance cda_m2 swarm_drag
onboard_kw avg_trip_mi boxes_per_day empty_run i71_mi i71_share rail_to_ground_in bridge_clear_ft
feeder_volts grid_connections cable_heat_w_per_m cooling_w_per_w berth_minutes""".split()


def read_sheet():
    raw = json.loads(SHEET.read_text(encoding="utf-8"))
    s = {k: v["value"] for k, v in raw.items() if isinstance(v, dict) and "value" in v}
    missing = [k for k in NEEDED if not isinstance(s.get(k), (int, float))]
    if missing:
        sys.exit("STOP: the sheet no longer has a number for: " + ", ".join(missing)
                 + "\nFix NEEDED and the sums in blind.py to match the new sheet.")
    t = {k: v["value"] for k, v in raw.get("targets", {}).items() if isinstance(v, dict)}
    # two numbers live only in the sheet's notes, so read them from the words
    s["slab_in"] = from_note(raw, "rail_to_ground_in", r"slab track is about (\d+(?:\.\d+)?)", 7.0)
    s["switch_move_s"] = from_note(raw, "switch_gap_s", r"about (\d+(?:\.\d+)?) s", 4.0)
    s["room_for_boxes"] = from_note(raw, "boxes_per_day", r"leave room for ([\d,]+)", 15000.0)
    return raw, s, t


def from_note(raw, key, pattern, fallback):
    hit = re.search(pattern, raw.get(key, {}).get("note", ""))
    if hit:
        return float(hit.group(1).replace(",", ""))
    print(f"NOTE: could not find the number in the note on {key}; using {fallback}. Check this by eye.")
    return fallback


def force_n(weight_lb, slope, cda, air, v):
    """Push needed to hold a steady speed: weight times slope, plus air drag. v in m/s, answer in newtons."""
    return weight_lb * LBF * slope + 0.5 * air * cda * v * v


def speed_for(power_w, weight_lb, slope, cda, air):
    """Top steady speed (m/s) for a given power at the wheel rim, by halving the gap."""
    lo, hi = 0.0, 90.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if force_n(weight_lb, slope, cda, air, mid) * mid < power_w:
            lo = mid
        else:
            hi = mid
    return lo


def sums(s, a, t):
    """Every answer, from the sheet s, my additions a and the targets t."""
    r = {}
    n = int(s["string_cars"])
    v = s["cruise_mph"] * MPH
    full = s["car_lb"] + s["box_full_lb"]
    r["loaded_lb"] = full
    r["wheel_load_lb"] = full / 4

    # --- speed up a 3% hill. Three limits: the motors, engine plus battery, engine alone.
    slope = HILL + s["rolling"]           # hill_allowance is an average over all trips, so it is left out here
    climb = lambda kw: speed_for(kw * 1000, full, slope, s["cda_m2"], a["air"]) / MPH
    motors = 4 * s["motor_hp"] * HP / 1000 * a["gear_eff"]
    engine = (s["alternator_kw"] - s["onboard_kw"]) * s["engine_to_wheel"]
    both = (s["alternator_kw"] + s["battery_kw"] - s["onboard_kw"]) * s["engine_to_wheel"]
    r["hill_mph"] = climb(min(motors, both))
    r["hill_engine_only_mph"] = climb(min(motors, engine))
    r["hill_all_out_mph"] = climb(both)
    battery = (s["battery_kw"] - s["onboard_kw"]) * s["engine_to_wheel"]
    r["hill_battery_only_mph"] = climb(min(motors, battery))        # engine off, between power strips
    goal = t.get("hill_mph", 30) * MPH
    r["hill_need_rim_kw"] = force_n(full, slope, s["cda_m2"], a["air"], goal) * goal / 1000
    r["hill_need_motor_hp_each"] = r["hill_need_rim_kw"] * 1000 / a["gear_eff"] / HP / 4
    r["hill_need_electric_kw"] = r["hill_need_rim_kw"] / s["engine_to_wheel"] + s["onboard_kw"]
    r["pull_peak_lb"] = 4 * s["motor_peak_lbft"] * s["gear"] / (s["wheel_in"] / 2 / 12)
    r["hill_push_needed_lb"] = full * slope

    # --- stopping from cruise on wet rail: brakes only, then with the time brakes take to bite
    r["stop_brakes_only_ft"] = v * v / (2 * s["brake_g"] * G) / FT
    r["stop_ft"] = r["stop_brakes_only_ft"] + v * a["brake_lag_s"] / FT
    r["stop_1pct_down_ft"] = v * v / (2 * (s["brake_g"] - 0.01) * G) / FT + v * a["brake_lag_s"] / FT
    r["stop_3pct_down_ft"] = v * v / (2 * (s["brake_g"] - 0.03) * G) / FT + v * a["brake_lag_s"] / FT

    # --- loaded center of gravity: box filled evenly to the roof, which is the high case
    box_mid = s["box_floor_in"] + s["box_height_in"] / 2
    r["cg_in"] = (s["car_lb"] * s["car_cg_in"] + s["box_full_lb"] * box_mid) / full
    #     low case: a dense load that fills only the bottom half of the box
    inside = s["box_height_in"] - 8.0                    # guess: floor 6.5 in thick, roof 1.5 in
    cargo_mid = s["box_floor_in"] + 6.5 + inside / 4
    shell_mid = s["box_floor_in"] + 48.0                 # guess: middle of an empty box, a bit low because of its floor
    r["cg_dense_load_in"] = (s["car_lb"] * s["car_cg_in"] + s["box_empty_lb"] * shell_mid
                             + (s["box_full_lb"] - s["box_empty_lb"]) * cargo_mid) / full

    # --- side wind that tips a car carrying an empty box, box locked down
    half = (GAUGE_IN + a["rail_head_in"]) / 2 * IN
    hold = (s["car_lb"] + s["box_empty_lb"]) * LBF * half
    box_area = BOX_LEN_FT * s["box_height_in"] / 12 * FT * FT
    deep = s["box_floor_in"] - a["car_side_bottom_in"]
    car_area = s["length_ft"] * deep / 12 * a["car_side_solid"] * FT * FT
    lever = a["side_push"] * (box_area * box_mid + car_area * (s["box_floor_in"] + a["car_side_bottom_in"]) / 2) * IN
    tip = math.sqrt(hold / (0.5 * a["air"] * lever))
    r["wind_mph"] = tip / MPH
    # rolling at cruise adds a headwind; the push goes with the two winds combined
    r["wind_moving_mph"] = math.sqrt(max(tip * tip - v * v, 0)) / MPH
    # same wind on the box by itself, if nothing locks it to the car
    alone_hold = s["box_empty_lb"] * LBF * BOX_WIDE_IN / 2 * IN
    alone_lever = a["side_push"] * box_area * s["box_height_in"] / 2 * IN
    r["wind_box_not_locked_mph"] = math.sqrt(alone_hold / (0.5 * a["air"] * alone_lever)) / MPH

    # --- box height above the ground, top and bottom, on both kinds of track
    r["box_top_stone_in"] = s["rail_to_ground_in"] + s["box_floor_in"] + s["box_height_in"]
    r["box_top_slab_in"] = s["slab_in"] + s["box_floor_in"] + s["box_height_in"]
    r["box_floor_stone_in"] = s["rail_to_ground_in"] + s["box_floor_in"]
    r["box_floor_slab_in"] = s["slab_in"] + s["box_floor_in"]
    r["bridge_spare_stone_in"] = s["bridge_clear_ft"] * 12 - r["box_top_stone_in"]
    r["bridge_spare_slab_in"] = s["bridge_clear_ft"] * 12 - r["box_top_slab_in"]

    # --- pull on a lock. A hill pulls every car alike, so it adds nothing inside a string
    #     where all cars drive. Locks feel only the difference between neighbors.
    brake = s["brake_g"] * full
    k = n // 2
    r["lock_worst_lb"] = k * (n - k) / n * (r["pull_peak_lb"] + brake)   # front half pulls flat out, back half brakes
    r["lock_dead_car_hill_lb"] = full * slope                            # one dead car hauled up the hill
    r["lock_dead_car_stop_lb"] = brake                                   # one car with no brakes in a hard stop
    r["lock_tow_whole_string_hill_lb"] = (n - 1) * full * slope          # front car hauls all the rest, dead
    r["lock_brake_g_that_breaks_it"] = (s["lock_strength_lb"] * n / (k * (n - k)) - r["pull_peak_lb"]) / full

    # --- bump when one full car joins the rest of the string at 1 mph
    vj = 1.0 * MPH
    share = (n - 1) / n                                  # the string moves a little too
    both_in = 2 * s["bumper_stroke_in"] * IN             # bumpers on both cars squeeze
    r["bump_avg_g"] = share * vj * vj / (2 * both_in) / G
    r["bump_g"] = 2 * r["bump_avg_g"]                    # a plain spring peaks at twice its average
    r["bump_wall_avg_g"] = vj * vj / (2 * s["bumper_stroke_in"] * IN) / G
    r["bump_force_lb"] = r["bump_g"] * full

    # --- electricity per mile at cruise, in the swarm
    def kwh_mi(weight):
        push = force_n(weight, s["rolling"] + s["hill_allowance"], s["cda_m2"] * s["swarm_drag"], a["air"], v)
        return push * MI / 3.6e6 / s["engine_to_wheel"] + s["onboard_kw"] / s["cruise_mph"]
    r["kwh_per_mile_full"] = kwh_mi(full)
    r["kwh_per_mile_car_only"] = kwh_mi(s["car_lb"])
    r["kwh_per_box_mile"] = r["kwh_per_mile_full"] + s["empty_run"] * r["kwh_per_mile_car_only"]
    r["car_cruise_kw"] = r["kwh_per_mile_full"] * s["cruise_mph"]

    # --- power for the whole swarm, averaged over the day, and in the busy hour
    box_miles = s["boxes_per_day"] * s["avg_trip_mi"]
    r["box_miles_per_day"] = box_miles
    r["swarm_mw"] = box_miles * r["kwh_per_box_mile"] / 24 / 1000
    r["swarm_peak_mw"] = r["swarm_mw"] * a["peak_hour"]
    r["cars_moving"] = box_miles * (1 + s["empty_run"]) / s["cruise_mph"] / 24

    # --- amps in the I-71 power line. Each grid connection feeds the line both ways.
    r["i71_mw"] = r["swarm_mw"] * s["i71_share"]
    r["amps"] = r["i71_mw"] * 1e6 / (2 * s["grid_connections"]) / s["feeder_volts"]
    r["amps_peak"] = r["amps"] * a["peak_hour"]
    r["amps_peak_one_out"] = r["amps_peak"] * 3          # an end connection fails, its neighbor feeds 1.5 sections one way

    # --- share of the line that needs power strips, engines off: what the battery
    #     gives between strips must go back in while over them
    draw = r["car_cruise_kw"] / math.sqrt(a["batt_round_trip"])
    charge = s["battery_kw"] * math.sqrt(a["batt_round_trip"])
    r["strip_share"] = draw / (draw + charge)
    r["longest_gap_mi"] = s["battery_kwh"] * a["batt_usable"] / draw * s["cruise_mph"]
    r["miles_per_battery_cycle"] = s["battery_kwh"] / (draw / s["cruise_mph"] * (1 - r["strip_share"]))

    # --- cooling the superconducting line on I-71
    per_pipe = s["cable_heat_w_per_m"] * s["i71_mi"] * MI * s["cooling_w_per_w"] / 1e6
    r["cooling_mw_per_pipe"] = per_pipe
    r["cooling_mw"] = per_pipe * a["pipes"]
    r["cooling_vs_i71"] = r["cooling_mw"] / r["i71_mw"]

    # --- loading spots: every box is loaded once and unloaded once
    r["berths_flat_out"] = 2 * s["boxes_per_day"] * s["berth_minutes"] / 1440
    r["berths"] = r["berths_flat_out"] * a["peak_hour"] / a["berth_busy"]

    # --- string length
    r["string_ft"] = n * s["length_ft"]

    # --- extra checks that fall out of the same numbers
    r["i71_cars_per_hour_each_way"] = box_miles * (1 + s["empty_run"]) * s["i71_share"] / s["i71_mi"] / 24 / 2
    r["split_gap_needed_s"] = s["switch_move_s"] + r["stop_ft"] * FT / v
    r["split_gap_needed_no_lag_s"] = s["switch_move_s"] + r["stop_brakes_only_ft"] * FT / v
    # steepest hill a full car can take without dropping below cruise speed
    flat = force_n(full, s["rolling"], s["cda_m2"] * s["swarm_drag"], a["air"], v)
    r["steepest_at_cruise_motors_pct"] = (min(motors, both) * 1000 / v - flat) / (full * LBF) * 100
    r["steepest_at_cruise_battery_pct"] = (min(motors, battery) * 1000 / v - flat) / (full * LBF) * 100
    r["battery_life_mi"] = a["battery_cycles"] * r["miles_per_battery_cycle"]
    r["battery_charge_rate"] = s["battery_kw"] / s["battery_kwh"]                  # 1 = full in an hour, 2 = in half an hour
    r["wind_on_bank_mph"] = r["wind_mph"] / a["bank_wind"]                         # weather-station wind that tips it up there
    r["amps_peak_at_room"] = r["amps_peak"] * s["room_for_boxes"] / s["boxes_per_day"]
    r["cables_busy_hour"] = r["amps_peak"] / a["cable_amps"]
    r["cables_busy_hour_one_out"] = r["amps_peak_one_out"] / a["cable_amps"]
    r["loaded_new_max_lb"] = s["car_lb"] + a["box_new_max_lb"]
    r["hill_new_max_mph"] = speed_for(min(motors, both) * 1000, r["loaded_new_max_lb"], slope, s["cda_m2"], a["air"]) / MPH
    return r


# ---- which way each answer moves: overrides for its low and its high ----
#  "s:" scales a sheet number by SPREAD, "a:" picks the low (0) or high (2) of one of mine
CASES = {
    "loaded_lb": (["s:car_lb:0"], ["s:car_lb:1"]),
    "stop_ft": (["a:brake_lag_s:0"], ["a:brake_lag_s:2"]),
    "wind_mph": (["a:side_push:2", "a:car_side_solid:2", "s:car_lb:0", "a:air:2"],
                 ["a:side_push:0", "a:car_side_solid:0", "s:car_lb:1", "a:air:0"]),
    "kwh_per_mile_full": (["s:rolling:0", "s:hill_allowance:0", "s:cda_m2:0", "s:onboard_kw:0", "s:engine_to_wheel:1"],
                          ["s:rolling:1", "s:hill_allowance:1", "s:cda_m2:1", "s:onboard_kw:1", "s:engine_to_wheel:0", "a:air:2"]),
    "berths": (["a:peak_hour:0", "a:berth_busy:2"], ["a:peak_hour:2", "a:berth_busy:0"]),
}
CASES["kwh_per_box_mile"] = CASES["swarm_mw"] = CASES["amps"] = CASES["strip_share"] = CASES["kwh_per_mile_full"]


def shift(s, a, rules):
    s, a = dict(s), dict(a)
    for rule in rules:
        kind, key, which = rule.split(":")
        if kind == "s":
            s[key] = s[key] * SPREAD[key][int(which)]
        else:
            a[key] = MINE[key][int(which)]
    return s, a


def answers(s, t):
    """The 15 asked-for answers with a low, likely and high."""
    a = {k: v[1] for k, v in MINE.items()}
    r = sums(s, a, t)

    def band(key):
        lo, hi = (sums(*shift(s, a, c), t)[key] for c in CASES[key])
        return min(lo, hi, r[key]), max(lo, hi, r[key])

    heat, cool = s["cable_heat_w_per_m"], s["cooling_w_per_w"]
    one = r["cooling_mw_per_pipe"]
    rows = [
        # key, plain name, likely, (low, high), unit
        ("loaded_lb", "Loaded weight, car plus full box", r["loaded_lb"], band("loaded_lb"), "lb"),
        ("hill_mph", "Speed up a 3% hill, full box, engine + battery, motors at rating", r["hill_mph"],
         (r["hill_engine_only_mph"], r["hill_all_out_mph"]), "mph"),
        ("stop_ft", "Stopping distance from cruise, wet rail, with brake lag", r["stop_ft"], band("stop_ft"), "ft"),
        ("cg_in", "Loaded center of gravity, box full to the roof", r["cg_in"], (r["cg_dense_load_in"], r["cg_in"]), "in above rail"),
        ("wind_mph", "Side wind that tips an empty box and its car, standing", r["wind_mph"], band("wind_mph"), "mph"),
        ("box_top_stone_in", "Top of box above ground, stone track", r["box_top_stone_in"], None, "in"),
        ("box_top_slab_in", "Top of box above ground, slab track", r["box_top_slab_in"], None, "in"),
        ("lock_worst_lb", "Worst pull on a lock: front half pulls, back half brakes", r["lock_worst_lb"],
         (r["lock_dead_car_stop_lb"], 2 * r["lock_worst_lb"]), "lb"),
        ("bump_g", "Bump at 1 mph, peak, one full car joining the string", r["bump_g"],
         (r["bump_avg_g"], 2 * r["bump_wall_avg_g"]), "g"),
        ("kwh_per_mile_full", "Electricity per mile, one full car in the swarm", r["kwh_per_mile_full"], band("kwh_per_mile_full"), "kWh/mi"),
        ("kwh_per_box_mile", "Electricity per box-mile, empty runs included", r["kwh_per_box_mile"], band("kwh_per_box_mile"), "kWh/mi"),
        ("swarm_mw", "Power for the whole swarm, day average", r["swarm_mw"], band("swarm_mw"), "MW"),
        ("amps", "Amps in the I-71 power line beside a grid connection, day average", r["amps"], band("amps"), "A"),
        ("strip_share", "Share of the line that needs power strips, engines off", r["strip_share"], band("strip_share"), "share"),
        ("cooling_mw", "Cooling power, I-71, one pipe", r["cooling_mw"],
         (one / heat / cool * 0.1 * 7, 2 * one / cool * 20), "MW"),
        ("berths", "Loading spots, with busy hours and room to breathe", r["berths"], band("berths"), "spots"),
        ("string_ft", "String length", r["string_ft"], None, "ft"),
    ]
    return a, r, rows


def self_check(s, a, r):
    """Do three of the sums again a different way: step through time instead of using a formula."""
    out = {}
    full_kg = r["loaded_lb"] * LB
    # 1. hill: start at walking pace with the motors at rating and see where the speed settles
    kw = min(4 * s["motor_hp"] * HP / 1000 * a["gear_eff"],
             (s["alternator_kw"] + s["battery_kw"] - s["onboard_kw"]) * s["engine_to_wheel"])
    v, dt = 1.0, 0.05
    for _ in range(int(900 / dt)):
        push = min(kw * 1000 / v, r["pull_peak_lb"] * LBF)
        v += (push - force_n(r["loaded_lb"], HILL + s["rolling"], s["cda_m2"], a["air"], v)) / full_kg * dt
    out["hill_mph"] = v / MPH
    # 2. stop: coast through the lag, then brake
    v, x, clock, dt = s["cruise_mph"] * MPH, 0.0, 0.0, 0.0005
    while v > 0:
        slow = s["brake_g"] * G if clock >= a["brake_lag_s"] else 0.0
        x += v * dt
        v -= slow * dt
        clock += dt
    out["stop_ft"] = x / FT
    # 3. lock: the string joined by stiff springs, front half pulls, back half brakes.
    #    Heavy damping shows the settled pull. Light damping shows the jolt if it all comes on at once.
    out["lock_worst_lb"], _ = chain(s, r, 1.5e6)
    _, high = chain(s, r, 1.5e4)
    _, low = chain(s, r, 1.5e6)
    out["lock_jolt_low"], out["lock_jolt_high"] = low / r["lock_worst_lb"], high / r["lock_worst_lb"]
    return out


def chain(s, r, damp, spring=1.0e7, dt=0.0005, seconds=20):
    """Settled and peak pull (lb) in a string of cars. spring (N/m) and damp (N per m/s) are guesses: no lock exists yet."""
    n, m = int(s["string_cars"]), r["loaded_lb"] * LB
    drive = [r["pull_peak_lb"] * LBF if i < n // 2 else -s["brake_g"] * r["loaded_lb"] * LBF for i in range(n)]
    x, u, peak, pull = [0.0] * n, [0.0] * n, 0.0, [0.0]
    for _ in range(int(seconds / dt)):
        pull = [spring * (x[i] - x[i + 1]) + damp * (u[i] - u[i + 1]) for i in range(n - 1)]
        peak = max(peak, max(pull))
        for i in range(n):
            u[i] += (drive[i] - (pull[i] if i < n - 1 else 0) + (pull[i - 1] if i > 0 else 0)) / m * dt
        for i in range(n):
            x[i] += u[i] * dt
    return max(pull) / LBF, peak / LBF


def show(x):
    return f"{x:,.0f}" if abs(x) >= 100 else f"{x:,.1f}" if abs(x) >= 10 else f"{x:,.3g}"


def main():
    raw, s, t = read_sheet()
    digest = hashlib.sha256(SHEET.read_bytes()).hexdigest()[:12]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    a, r, rows = answers(s, t)
    test = self_check(s, a, r)

    print(f"Blind check of spec/numbers.json, version {digest}, {now}\n")
    print(f"{'':66} {'low':>9} {'likely':>9} {'high':>9}")
    for key, name, mid, band, unit in rows:
        lo, hi = band or (mid, mid)
        print(f"{name:66} {show(lo):>9} {show(mid):>9} {show(hi):>9}  {unit}")
    print("\nThe rest of the working:")
    asked = {row[0] for row in rows}
    for key, val in r.items():
        if key not in asked:
            print(f"  {key:34} {show(val):>12}")
    print("\nSame sums by stepping through time (should match):")
    for key, val in test.items():
        base = f"  formula gives {show(r[key])}" if key in r else ""
        print(f"  {key:34} {show(val):>12}{base}")

    book = {
        "about": "Blind checker's own answers. Worked from spec/numbers.json alone by blind.py.",
        "sheet_version": digest,
        "made": now,
        "answers": {k: {"value": m, "low": (b or (m, m))[0], "high": (b or (m, m))[1], "unit": u, "what": nm}
                    for k, nm, m, b, u in rows},
        "working": r,
        "added_by_me": {k: {"low": v[0], "likely": v[1], "high": v[2], "unit": v[3], "source": v[4]} for k, v in MINE.items()},
        "sheet_values_used": s,
    }
    (HERE / "numbers.json").write_text(json.dumps(book, indent=1), encoding="utf-8")
    if "--lock" in sys.argv:
        LOCKS.mkdir(exist_ok=True)
        name = LOCKS / f"{now.replace(':', '')}_{digest}.json"
        with open(name, "x", encoding="utf-8") as f:
            json.dump(book, f, indent=1)
        print(f"\nLocked: {name.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
