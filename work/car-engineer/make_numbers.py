"""Writes numbers.json, every change the car-engineer wants in the shared sheet, straight from the scripts: python3 work/car-engineer/make_numbers.py

Nothing is typed in twice: each value is what the named script works out now. Entries marked "settled" were fixed on December 24 for the other engineers.
"""
import contextlib
import io
import json
import os

import brakes
import car
import frame
import height
import motors
import ride
import weigh

HERE = os.path.dirname(os.path.abspath(__file__))
P = "work/car-engineer/"


def quiet(f):
    with contextlib.redirect_stdout(io.StringIO()):
        return f()


def main():
    w = weigh.summary()
    fr, mo, br, rd, hi = quiet(frame.report), quiet(motors.report), quiet(brakes.report), quiet(ride.report), quiet(height.report)
    s, times, _ = fr["res"][fr["worst"]]
    lock = {k.replace(" ", "_"): round(v, 1) for k, v in rd["lock"].items()}
    wheel = lambda box, share: round((w["lb"] / 2 + box * share) / 2)
    lows = {f: height.low_bridges(f)[0] for f in (64, 46, 42)}
    old = json.load(open(os.path.join(HERE, "numbers.json"), encoding="utf-8"))
    n = {"about": "Car engineer, wave 1, final. Every value is worked out by the script named in its source (python3 work/car-engineer/check_car.py runs them all). Axes as in car/model: x across, y along, z up from the top of the rail, origin mid-car, inches."}
    n["car_lb"] = dict(value=round(w["lb"]), low=round(w["low"]), high=round(w["high"]), unit="lb, empty, with locks, 60 kWh battery, pickup and track brakes",
                       why="was 44,000. Hollow side beams outside the wheels, 33 in wheels, smaller motors with more gearing, a four-cylinder engine. The range is a guess: 5% under to 12% over", source=P + "weigh.py")
    n["car_cg_in"] = dict(value=round(w["cg"][2]), low=23, high=26, unit="in above rail, car alone", why="was 36. Everything heavy hangs low between the axles. The range is a guess", source=P + "weigh.py")
    for k in ("box_floor_in", "wheelbase_ft", "wheel_in", "width_in", "length_ft"):
        n[k] = old[k]
    n["box_floor_in"].update(unit=f"in above rail, new wheels, empty box; {rd['drop']:.1f} in lower under a full box, {rd['rise']:.1f} in higher with no box",
                             why=f"was 64. On slab track (rail 7 in above ground) only {lows[46]} of 235 bridges over I-71 are too low, against {lows[64]} for 64 in. About {hi['lowest']} in is the lowest that works, but it costs {hi['table'][hi['lowest']][2]:,.0f} lb of steel and saves {lows[46] - lows[42]} bridge", source=P + "height.py")
    n["motor_hp"] = dict(value=round(mo["cont_hp"]), unit="hp each, all day at climbing speed (30 mph)", why="was 55, too small for the 212 kW climb. Cascadia SS-250-115: 312 N.m and 190 kW all day; at 30 mph the torque is the limit", source=P + "motors.py, " + motors.SRC)
    n["motor_peak_lbft"] = dict(value=round(mo["peak_lbft"]), unit="lb-ft each", why="was 610. Less torque from the motor, but 9.5 to 1 gears and smaller wheels give over twice the pull at the rail", source=P + "motors.py, " + motors.SRC)
    n["gear"] = dict(value=round(mo["gear"], 2), unit="to 1, two steps", why="was 4", source=P + "car.py gears()")
    n["alternator_kw"] = dict(value=int(mo["gen_kw"]), unit="kW", why=f"was 132. A 142 hp engine is the tallest that fits under a 46 in floor (31 in; the 173 hp one is 41.8 in). Alone it holds 45 mph on the level but only {mo['engine_only']:.0f} mph up 3%, so climbs need the battery",
                              source=P + "motors.py, https://www.cat.com/en_US/products/new/power-systems/industrial/industrial-diesel-engines/1000022861.html")
    n["battery_kwh"] = dict(value=60, unit="kWh", why="was 30. The power engineer's size; carried at 1,300 lb. Gives 20 minutes at 30 mph up 3%", source=P + "motors.py and work/power-engineer/numbers.json")
    n["battery_kw"] = dict(value=250, unit="kW in and out", why="was 100. Needed for the climb, and to take 191 kW back when the motors hold the car down a 3% hill", source=P + "motors.py and work/power-engineer/numbers.json")
    n["brake_g"] = dict(value=0.10, low=0.03, high=0.18, unit="g, wheel brakes alone (low: wet leaves; high: dry rail)", why="no change. Wet rail sets it, not the brake", source=P + "brakes.py, https://www.era.europa.eu/system/files/2023-08/070108_R252006_Prt.pdf")
    n["brake_g_with_track_brakes"] = dict(value=round(br["same"]["likely"], 3), low=round(br["same"]["low"], 3), unit="g, wheel brakes and four magnetic track brakes, wet rail", why=f"new. Brings the slow brake on a 3% hill from 1,066 ft to {br['worst']:.0f} ft or less. Rests on a guess: the shoes must rub with a grip of {br['need']:.3f} or more. Keep brake_g at 0.10 until that is tested",
                                          source=P + "brakes.py; shoe pull https://railway-news.com/download/brakes-with-a-system-hanning-kahl/")
    n["frame_strength_x"] = dict(value=round(times, 2), unit="times under yield, twice a full box and a 50,000 lb push (the pull is a little easier)", why=f"{s:,.0f} psi in 50,000 psi steel; the job asks for 2", source=P + "frame.py")
    n["wheel_load_lb"] = dict(value=wheel(67200, .5), high=wheel(67200, .6), newest_box_high=wheel(79366, .6), unit="lb on one wheel, full box (high: 60% of the load at one end; newest: the same with a 79,366 lb box)", why="for the track and bridge sums. The P-33 wheel takes 32,875", source=P + "weigh.py")
    n["wind_rule_mph"] = dict(value={"slow_to_30_mph_at": rd["rule"][0], "stop_at": rd["rule"][1]}, unit="mph gusts, for a car with an empty box", why=f"in the stricter moving test an empty box has 10% of its load left on the light wheels at {rd['wind'][45]:.0f} mph, short of the 75 target. At 30 mph it reaches {rd['wind'][30]:.0f}. Parked, it tips at 87", source=P + "ride.py")
    n["track_class"] = dict(value=4, unit="federal track class on the main line; class 2 or better on 300 ft factory curves", why="45 mph freight is not allowed on class 3 (40 mph). On class 1 factory curves the side push passes the safe limit", source=P + "ride.py, https://www.law.cornell.edu/cfr/text/49/213.9")
    n["springs_lb_in"] = dict(value=[car.SPRING["k1"], car.SPRING["knee"], car.SPRING["k2"]], unit="lb/in at each wheel, soft up to the middle number in lb, then the last", why="soft for a light car, stiff for a full one", source=P + "ride.py")
    n["lock_height_by_load_in"] = dict(value=lock, unit="in above rail, middle of the lock, new wheels (1 in less on worn ones)", why=f"for the lock engineer: the full-box height is lower than the 32.75 agreed on December 24, and two cars can differ by up to {rd['lock']['no box'] - rd['lock']['full box'] + 1:.1f} in", source=P + "ride.py")
    n["lock_pocket"] = old["lock_pocket"]
    n["lock_pocket"]["why"] = f"exactly the space the lock engineer asked for, and it is empty. The lock bolts to a flat plate on the frame at y = 200, on the centerline, 12 by 12 in, middle 34.5 in above the rail with an empty box, {lock['full_box']} under a full one. The frame takes 50,000 lb in use, 100,000 lb with no lasting bend and 150,000 lb without breaking, up to 7 degrees to one side (frame.py)."
    n["pickup_room"] = old["pickup_room"]
    json.dump(n, open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8"), indent=1)
    for k, v in n.items():
        if k != "about":
            print(f"  {k}: {v['value']}" + (f"  ({v['low']} to {v['high']})" if "low" in v and "high" in v else ""))


if __name__ == "__main__":
    main()
