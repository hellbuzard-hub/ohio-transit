"""Checks the numbers written on the 3D models against the sheet and the sums behind them. Run: python3 work/lead/scene_checks.py"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
N = {k: v["value"] for k, v in json.load(open(os.path.join(R, "spec", "numbers.json"), encoding="utf-8")).items() if isinstance(v, dict) and "value" in v}
M = json.load(open(os.path.join(R, "work", "lead", "mega2.json"), encoding="utf-8"))
T = "\n".join(open(os.path.join(R, "web", f), encoding="utf-8").read() for f in sorted(os.listdir(os.path.join(R, "web"))) if re.fullmatch(r"scenes.*\.js", f))
def said(p):
    m = re.search(p, T); assert m, "not on any model: " + p
    return [float(x.replace(",", "")) for x in m.groups()]
ft = lambda f, i: f + i / 12
force = lambda motors: motors * N["motor_peak_lbft"] * N["gear"] / (N["wheel_in"] / 24) * N["engine_to_wheel"]
full = N["car_lb"] + N["box_full_lb"]
steep = lambda g: full * (g + .010)                     # a parked car on roller bearings takes about 20 lb a ton to get moving, a guess
mega = lambda k: [float(x.replace(",", "")) for x in re.findall(r"[\d,.]+", str(M[k])) if x.strip(",.")]
C = [
 ("speed and closest gap", said(r"run at (\d+) mph, never closer than ([\d.]+) seconds"), [N["cruise_mph"], N["switch_gap_s"]], 0),
 ("lowest bridge, ft", [ft(*said(r"gives (\d+) feet (\d+) inches"))], [N["bridge_clear_ft"]], .05),
 ("car needs, ft: floor + box + rail + bounce 2 + track error 1 + spare 6", [ft(*said(r"needs (\d+) feet (\d+), with 6"))], [(N["box_floor_in"] + N["box_height_in"] + N["rail_to_ground_in"] + 9) / 12], .05),
 ("strips on I-71", said(r"One of (\d+)\. A generator"), [N["strip_generators"]], 0),
 ("grid ties", said(r"One of (\d+) on the first line"), [N["grid_connections"]], 0),
 ("strip volts", said(r"A ([\d,]+) volt rail"), [N["feeder_volts"]], 0),
 ("longer car, extra ft", said(r"This car is (\d+) feet longer"), [N["long_car_length_ft"] - N["length_ft"]], .05),
 ("longer car, lb", said(r"weighs ([\d,]+) lb empty"), [N["long_car_lb"]], 0),
 ("lock closing speed", said(r"creep together at ([\d.]+) mph"), [N["join_mph"]], 0),
 ("battery pack, kWh", said(r"(\d+) kilowatt-hours each"), [N["battery_kwh"] / 2], 0),
 ("rescue track, miles", said(r"One every (\d+) miles, or every 8 on the first line\. The next string"), [N["rescue_track_every_mi"]], 0),
 ("stuck car cleared, min", said(r"pushes it in here, in about (\d+) minutes\.'"), [N["dead_car_by_hand_min"]], 0),
 ("wait at a junction, min", said(r"busiest one: ([\d.]+) minute"), [N["junction_wait_min"]], .05),
 ("rescue base, miles: 695 over 21 bases", said(r"One about every (\d+) miles"), [695 / 21], .5),
 ("first line, miles", said(r"through Columbus: (\d+) miles, all on its own land except the last (\d+)"), [N["i71_mi"], json.load(open(os.path.join(R, "work", "lead", "route", "route.json"), encoding="utf-8"))["middle_miles"]], .51),
 ("washer boxes a day", said(r"About (\d+) long boxes a day, or (\d+) if"), [M["washer_boxes"]["53 ft"], M["washer_boxes"]["40 ft"]], 5),
 ("Amazon boxes a day", said(r"About (\d+) containers a day move between"), [M["amazon_boxes"][1]], 0),
 ("motors our cars need, weeks of work", [1], [round(19065 / mega("big motors a year")[0] * 52)], 0),
 ("mast spacing, ft (300 m)", said(r"One every ([\d,]+) feet"), [300 / .3048], 20),
]
bad = 0
for what, a, b, tol in C:
    ok = len(a) == len(b) and all(abs(x - y) <= tol + 1e-9 for x, y in zip(a, b)); bad += not ok
    print("ok  " if ok else "BAD ", what, "| on the model", [round(x, 2) for x in a], "| sheet", [round(x, 2) for x in b])
ok = force(3) > steep(.04); bad += not ok
print("ok  " if ok else "BAD ", f"three motors start a full box on a 4% hill: push {force(3):,.0f} lb, needs {steep(.04):,.0f} lb")
print("all good" if not bad else f"{bad} wrong"); sys.exit(bool(bad))
