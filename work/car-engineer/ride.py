"""Does this two-axle car stay on worn track? Run: python3 work/car-engineer/ride.py     (needs numpy, about 20 seconds)

The motion model is the car-stability helper's (ride_model.py, copied unchanged). It rolls the car over dips, twists and low joints,
finds the speed where sway starts to grow, and works out side wind and curves. This file feeds it the final car from car.py,
weigh.py and frame.py, checks two of its answers by hand, and sizes the spring coils. Limits and sources are listed in ride_model.py.
"""
import math
import re

import car
import frame
import ride_model as rm
import weigh

S = car.SPRING
BOX = {"full box": 67200, "empty box": 8800, "no box": 0}


class Model(rm.Model):
    """Same model, but the dampers push back in step with the load, as freight dampers do."""
    def __init__(self, p, box):
        q = dict(p)
        if isinstance(p["damp"], tuple):
            q["damp"] = p["damp"][rm.BOXES.index(box)]
        super().__init__(q, box)


rm.Model = Model


def final_car(kt, **change):
    w = weigh.summary()
    p = dict(car_lb=w["lb"], car_cg_in=w["cg"][2], unsprung_axle_lb=w["unsprung_axle"], wheelbase_ft=2 * car.AXLE_Y / 12, wheel_in=2 * car.R, box_floor_in=car.FLOOR,
             spring_half_in=car.BEARING_X, hold_half_in=car.BEARING_X, frame_twist=kt, spring=(S["k1"], S["knee"], S["k2"]), damp=S["damp"])
    p.update(change)
    return rm.car(**p)


def curve_pull(mph):
    """Sideways pull, in g, left over in the sharpest main curve, which is banked for 45 mph less 3 in. Same size either way at 0 and 45 mph."""
    full = (45 * rm.MPH) ** 2 / (rm.MAIN_CURVE_FT * 12 * rm.G)
    return abs((mph * rm.MPH) ** 2 / (rm.MAIN_CURVE_FT * 12 * rm.G) - (full - rm.DEFICIENCY_IN / (2 * rm.E0)))


def report():
    fr = frame.Frame()
    kt = fr.twist_rate()
    p = final_car(kt)
    r = rm.check_car(p, classes=(3, 4))
    ms = {b: r[b][0] for b in rm.BOXES}
    print("RIDE ON WORN TRACK")
    print(f"  Car {p['car_lb']:,.0f} lb, balance point {p['car_cg_in']:.0f} in up, {p['wheelbase_ft']:.0f} ft between axles, {p['wheel_in']:.0f} in wheels, frame twists {kt / 1e6:.0f} million lb-in per radian")
    print(f"  Springs at each wheel: {S['k1']:,.0f} lb/in up to {S['knee']:,.0f} lb, then {S['k2']:,.0f} lb/in. Dampers {S['damp'][0]:.0f} lb per in/s with a full box, {S['damp'][1]:.0f} without")
    q = 1.75
    # check by hand: twist takes load off a wheel through spring and frame in line
    k = 1 / (1 / S["k2"] + p["spring_half_in"] ** 2 / kt)
    hand = 1 - k * rm.TRACK[4]["twist"] / 4 * (p["spring_half_in"] / rm.E0) ** 2 / ms["full box"].q0
    got = ms["full box"].statics(twist_in=rm.TRACK[4]["twist"]).min() / ms["full box"].q0
    print(f"  Check by hand: on {rm.TRACK[4]['twist']} in of twist the lightest wheel of a full car keeps {hand:.0%}; the model says {got:.0%} ({'PASS' if abs(hand - got) < .03 else 'FAIL'}, within 3 points)")
    hz = ms["full box"].bounce_hz()
    hh = math.sqrt(4 * S["k2"] / ((p["car_lb"] + 67200 - 2 * p["unsprung_axle_lb"]) / 386.09)) / 2 / math.pi
    print(f"  Check by hand: a full car bounces {hh:.2f} times a second; the model says {hz:.2f} ({'PASS' if abs(hh - hz) < .05 else 'FAIL'})\n")
    names = {"sway0.05": "sway, new wheels: grows from, mph", "sway0.2": "sway, worn wheels: grows from, mph", "sway0.4": "sway, badly worn wheels: grows from, mph",
             "twist": "twisted track, standing: lightest wheel keeps %", "dip": "one dip at 45 and 50 mph: lightest wheel keeps %", "joints": "seven low joints, 5 to 50 mph: lightest wheel keeps %",
             "dips5": "five dips in a row, 10 to 50 mph: lightest wheel keeps %", "wind_still": "side wind, parked: tips at, mph", "wind_curve": "side wind at 45 mph in a curve, 10% of load left at, mph",
             "curve_load": "sharpest main curve at 45 mph: lightest wheel keeps %", "lv_main": "side push over load, sharpest main curve", "lv_fact": "side push over load, 300 ft factory curve", "rail_roll": "side push on one rail, factory curve"}
    limit = {"sway": "over 55", "twist": "10 or more", "dip": "10 or more", "joints": "10 or more", "wind": "75 or more", "curve_load": "60 or more", "lv": "1.0 or less", "rail": "0.64 or less"}
    print(f"  {'Test':<62s}{'track':>8s}{'full box':>10s}{'empty box':>11s}{'no box':>9s}   needs")
    seen, fails = {}, []
    for b in rm.BOXES:
        for name, number, lim, src, ok, key in r[b][1]:
            m = re.search(r"grows? at (\d+)|(?:keeps|tips at|10% at) ([\d.]+)|^([\d.]+)", number)
            v = next((g for g in m.groups() if g), "") if m else ("120+" if "no growing" in number else "?")
            seen.setdefault((key, name if key in ("twist3", "twist4") else ""), {})[b] = (v, ok)
    for (key, nm), got in seen.items():
        base = re.sub(r"\d$", "", key) if not key.startswith("sway") else key
        cls = key[-1] if key[-1].isdigit() and not key.startswith("sway") else ""
        label = names.get(key) or names.get(base, base)
        if key.startswith("twist") and "standing" not in nm:
            label = "one twist, 10 to 50 mph: lightest wheel keeps %"
        need = next(v for k_, v in limit.items() if key.startswith(k_))
        ok = all(g[1] for g in got.values())
        if not ok:
            fails.append((label, cls, [b for b in rm.BOXES if not got[b][1]]))
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<56s}{('class ' + cls) if cls else '':>8s}" + "".join(f"{got[b][0]:>10s}" for b in rm.BOXES) + f"    {need}")
    print("  (Track classes are the federal ones. 45 mph freight needs class 4 by law: 49 CFR 213.9. Classes 1 to 3 are rougher.)")
    # wind
    print("\nWIND WITH AN EMPTY BOX ON BOARD  (wind at which the lightest wheel still keeps 10% of its load, in the sharpest main curve)")
    em = ms["empty box"]
    row = {v: em.wind_limit(rm.MIN_LOAD, v, curve_pull(v)) for v in (0, 15, 30, 45)}
    print("  " + "; ".join(f"at {v} mph: {w:.0f} mph" for v, w in row.items()) + f"; parked on straight track: {em.wind_limit(rm.MIN_LOAD, 0, 0):.0f} mph (tips over at {em.wind_limit(0.0, 0, 0):.0f})")
    lows = {n: Model(final_car(kt, car_lb=lb), "empty box") for n, lb in (("light", weigh.summary()["low"]), ("heavy", weigh.summary()["high"]))}
    print("  If the car comes out " + ", ".join(f"{n} ({m.p['car_lb']:,.0f} lb): {m.wind_limit(rm.MIN_LOAD, 45, curve_pull(45)):.0f} mph at speed, tips parked at {m.wind_limit(0.0, 0, 0):.0f}" for n, m in lows.items()))
    rule = int(row[45] // 5 * 5)
    slow = int(row[30] // 5 * 5)
    print(f"  Rule: with an empty box, slow to 30 mph when gusts pass {rule} mph; stop on straight track when they pass {slow}. Full boxes need no rule: 10% left at {ms['full box'].wind_limit(rm.MIN_LOAD, 45, curve_pull(45)):.0f} mph wind")
    # heights
    print("\nHOW FAR IT SINKS")
    d, one = fr.dead(), fr.box(BOX["full box"])
    lk = lambda f: (lambda u: u[6 * fr.lock[1] + 2] - sum(u[6 * i + 2] for i in fr.seat) / 8)(fr.solve(f))
    lock0 = lk(d + fr.box(8800))
    drop = ms["full box"].d0 - ms["empty box"].d0
    rise = ms["empty box"].d0 - ms["no box"].d0
    lh = {"no box": 34.5 + rise + lk(d) - lock0, "empty box": 34.5, "full box": 34.5 - drop + lk(d + one) - lock0}
    print(f"  Springs: full box sits {drop:.2f} in lower than an empty one; with no box the car rides {rise:.2f} in higher")
    print(f"  Middle of the lock above the rail, new wheels: no box {lh['no box']:.1f} in, empty box 34.5, full box {lh['full box']:.1f}; full box on wheels worn 1 in lower: {lh['full box'] - 1:.1f}")
    print(f"  So two cars that link up can differ by as much as {lh['no box'] - lh['full box'] + 1:.1f} in in height (one bare on new wheels, one full on worn wheels)")
    lo, hi = car.PLOW - drop, car.PLOW + rise
    print(f"  {'PASS' if lo >= 3 and hi <= 6 else 'FAIL'}  snow plow stays 3 to 6 in above the rail (49 CFR 229.123, for locomotives): {lo:.1f} in under a full box, {car.PLOW} empty, {hi:.1f} with no box")
    big = (p["car_lb"] + 79366 - 2 * p["unsprung_axle_lb"]) / 4
    sink = ms["full box"].squeeze(big) - ms["empty box"].d0
    print(f"  {'PASS' if drop * 1 + 0.3 * ms['full box'].p0 / S['k2'] < S['stop'] else 'FAIL'}  a full box can bounce 30% before the springs reach their stops: needs {drop + 0.3 * ms['full box'].p0 / S['k2']:.2f} in of {S['stop']:.1f}")
    print(f"  {'PASS' if sink < S['stop'] else 'FAIL'}  a 79,366 lb box still rides on its springs: {sink:.2f} in of {S['stop']:.1f}, room to bounce {(S['stop'] - sink) * S['k2'] / big:.0%}")
    # coils
    print("\nSPRING COILS  (one of two nests at each wheel)")
    top = ms["empty box"].d0 + S["stop"]
    ok_all = True
    for c, nm, start in zip(car.coils(), ("outer", "inner"), (0.0, S["knee"] / S["k1"])):
        idx = c["dia"] / c["d"]
        wahl = (4 * idx - 1) / (4 * idx - 4) + 0.615 / idx
        tau = lambda x: 8 * c["k"] * max(x - start, 0) * c["dia"] / (math.pi * c["d"] ** 3) * wahl
        room = 11.8 - S["stop"]
        ok = tau(top) < 130000 and c["flat"] < room
        ok_all &= ok
        print(f"  {'PASS' if ok else 'FAIL'}  {nm}: {c['d']} in wire, {c['dia']} in coil, {c['n']:.1f} turns, {c['k']:,.0f} lb/in, {c['lb']:.0f} lb; {tau(ms['full box'].d0):,.0f} psi under a full box, {tau(top):,.0f} on the stops "
              f"(130,000 is usual, guess); squashed flat {c['flat']:.1f} in, room {room:.1f}")
    print("\nWHAT FAILS, IN PLAIN WORDS")
    for label, cls, who in fails:
        print(f"  FAIL  {label}{' on class ' + cls + ' track' if cls else ''}: {', '.join(who)}")
    main = [f for f in fails if not (f[0].startswith("side push over load, 300") and f[1] == "1") and "wind at 45" not in f[0]]
    print(f"  {'PASS' if not main else 'FAIL'}  everything else, at 45 and 50 mph on class 4 track")
    return dict(drop=drop, rise=rise, lock=lh, wind=row, rule=(rule, slow), fails=fails)


if __name__ == "__main__":
    report()
