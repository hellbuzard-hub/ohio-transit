"""Can the servo motors climb, start and run without overheating? Run: python3 work/car-engineer/motors.py   (plain Python 3)

Motor facts are read off the maker's sheet. The pick is the car-motors-brakes helper's (work/helpers/car-motors-brakes/motors.py);
the sums here are done again from scratch, for the new car, and then driven over the real hills of I-71.
All force and power sums use the same formulas as spec/check.py. The car is taken at the 38,000 lb goal, heavier than weigh.py says,
so the answers still hold if the car gains weight.
"""
import csv
import math
import os

import car

HERE = os.path.dirname(os.path.abspath(__file__))
GRADES = os.path.join(HERE, "..", "power-engineer", "data", "i71_grade.csv")     # every 0.1 mile, from USGS heights
G, LB, MPH, HP, LBF = 9.81, 0.45359237, 0.44704, 0.7457, 4.448
CAR_LB, BOX_LB = 38000, 67200
ROLL, CDA = 0.002, 8.0                       # spec/numbers.json (guesses there)
SRC = "https://18ee8201-0d88-4084-82c8-3d41854c8186.filesusr.com/ugd/c4c070_212f3e832f4f4ac18a15605e7b51ff69.pdf"
CONT_NM, CONT_KW, PEAK_NM, MAX_RPM = 312, 190, 590, 12000     # Cascadia SS-250-115 sheet
GEAR, GEAR_EFF = car.gears()["ratio"], 0.97                   # two steps; loss is a guess
WHEEL_M = 2 * car.R * 0.0254
OLD = dict(kw=55 * HP, peak=610 * 1.3558, gear=4.0)           # today's model motor, on 42 in wheels
ENGINE_KW = 142 * HP                                          # Cat C3.6 sheet: 142 hp
GEN_KW = ENGINE_KW * 0.8835                                   # fan and generator losses, same share as spec/check.py (guess)
BATT_KWH, BATT_KW, ONBOARD = 60, 250, 5                       # power-engineer; spec/numbers.json
TO_WHEEL, FROM_WHEEL, BATT_EFF = 0.90, 0.85, 0.96             # electric power to rim; rim back to electric; into or out of the battery (guesses)
FULL = CAR_LB + BOX_LB


def force(lb, v, grade=0.0):
    return lb * LB * G * (ROLL + grade) + 0.5 * 1.2 * CDA * v * v          # newtons


def motor_nm(pull_n, motors):
    return pull_n * WHEEL_M / 2 / GEAR / GEAR_EFF / motors


def rpm(mph, wheel_in=2 * car.R):
    return mph * MPH / (math.pi * wheel_in * 0.0254) * 60 * GEAR


def cont_nm(mph):
    return min(CONT_NM, CONT_KW * 1000 / (max(rpm(mph), 1) * 2 * math.pi / 60))


def climb_speed(lb, grade, motors, kw):
    """Fastest steady speed, held for ever by the motors and by kw of wheel power."""
    v = 0
    for i in range(1, 601):
        mph = i / 10
        f = force(lb, mph * MPH, grade)
        if motor_nm(f, motors) > cont_nm(mph) or f * mph * MPH / 1000 > kw:
            break
        v = mph
    return v


def gear_sums():
    """Bending stress at the root of the gear teeth at the motor's full peak (Lewis formula with a shape factor)."""
    g = car.gears()
    nm = PEAK_NM * 0.7376 * 12                                             # lb-in at the motor
    t1 = 2 * nm / g["p1"]
    t2 = 2 * nm * (g["g1"] / g["p1"]) / g["pin2"]
    s1, s2 = (t * 5.0 / (f * 0.33) * 1.4 for t, f in ((t1, g["face1"]), (t2, g["face2"])))   # 5 teeth per inch of diameter, shape 0.33, 1.4 for shock (guesses)
    return s1, s2


def drive(profile, lb, start_kwh, engine, limit=45.0, floor=0.15, top=0.95):
    """Runs one car over the hills at up to limit mph. Slows when power or battery runs short. Returns what happened."""
    e, mph, t, low, hot = start_kwh, limit, 0.0, start_kwh, 0.0
    slow_mi, slowest, burn = 0.0, limit, 0.0
    tau = 600.0                                                            # s, how fast a motor warms up (guess)
    heat = 0.0
    for miles, grade in profile:
        v = limit
        while v > 3:                                                       # drop speed until the power is there
            f = force(lb, v * MPH, grade)
            wheel = f * v * MPH / 1000
            need = wheel / TO_WHEEL + ONBOARD if wheel > 0 else ONBOARD
            have = (GEN_KW if engine else 0) + (BATT_KW if e > floor * BATT_KWH else 0)
            if need <= have and motor_nm(abs(f), 4) <= PEAK_NM:
                break
            v -= 0.5
        h = miles / v
        f = force(lb, v * MPH, grade)
        wheel = f * v * MPH / 1000
        if wheel > 0:
            need = wheel / TO_WHEEL + ONBOARD
        else:
            need = wheel * FROM_WHEEL + ONBOARD                            # motors hold the car back and charge the battery
        gen = GEN_KW if engine and e < 0.6 * BATT_KWH else (min(GEN_KW, max(need, 0)) if engine else 0)
        flow = gen - need                                                  # + charges
        flow = min(flow, BATT_KW)
        e += flow * h * (BATT_EFF if flow > 0 else 1 / BATT_EFF)
        if e > top * BATT_KWH:
            burn += e - top * BATT_KWH
            e = top * BATT_KWH
        t += h
        q = (motor_nm(abs(f), 4) / cont_nm(v)) ** 2
        heat += (q - heat) * (1 - math.exp(-h * 3600 / tau))
        hot = max(hot, heat)
        low = min(low, e)
        if v < limit - 0.1:
            slow_mi += miles
            slowest = min(slowest, v)
    return dict(end=e, low=low, hours=t, hot=math.sqrt(hot), slow_mi=slow_mi, slowest=slowest, burn=burn)


def hills(profile, steep=0.02):
    """Longest unbroken climb at `steep` or more, and the most height gained in one climb."""
    best, run, rise = (0, 0), 0.0, 0.0
    for miles, g in profile:
        if g >= steep:
            run, rise = run + miles, rise + miles * 5280 * g
            best = max(best, (run, rise))
        else:
            run = rise = 0.0
    return best


def report():
    ok_all = []

    def line(ok, label, got):
        ok_all.append(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<70s} {got}")

    f30 = force(FULL, 30 * MPH, 0.03)
    kw30 = f30 * 30 * MPH / 1000
    need_start = FULL * (ROLL + 0.04) + FULL * LB * 0.05 / LBF                # lb, same as spec/check.py
    print("SERVO MOTORS  (full car at 105,200 lb: the 38,000 lb goal plus a full box)")
    print(f"  Climbing 3% at 30 mph takes {f30 / LBF:,.0f} lb of pull and {kw30:.0f} kW at the wheels. The old four 55 hp motors hold {4 * OLD['kw']:.0f} kW.")
    print(f"  Picked: Cascadia SS-250-115, {CONT_NM} N.m ({CONT_NM * .7376:.0f} lb-ft) and {CONT_KW} kW all day, {PEAK_NM} N.m ({PEAK_NM * .7376:.0f} lb-ft) peak, 57 kg. {SRC}")
    print(f"  Gear {GEAR:.2f} to 1 in two steps. At 30 mph the motor turns {rpm(30):,.0f} times a minute and holds {cont_nm(30) * rpm(30) * 2 * math.pi / 60000 / HP:.0f} hp all day; at 45 mph, {cont_nm(45) * rpm(45) * 2 * math.pi / 60000 / HP:.0f} hp.")
    n4, n3 = motor_nm(f30, 4), motor_nm(f30, 3)
    line(n4 <= cont_nm(30), "climb 3% at 30 mph for ever, four motors", f"{n4:.0f} of {cont_nm(30):.0f} N.m")
    line(n3 <= cont_nm(30), "the same with one motor out", f"{n3:.0f} of {cont_nm(30):.0f} N.m")
    s3 = motor_nm(need_start * LBF, 3)
    line(s3 <= PEAK_NM, "start a full car on a 4% hill with one motor out", f"{s3:.0f} of {PEAK_NM} N.m peak; pull {3 * PEAK_NM * GEAR * GEAR_EFF * 2 / WHEEL_M / LBF:,.0f} lb of {need_start:,.0f} needed")
    grip = need_start / FULL / 0.75
    line(grip <= 0.10, "wet rail grips well enough for that start", f"needs {grip:.3f} of 0.10")
    worn = rpm(50, 2 * car.R - 2) * 1.1
    line(worn <= MAX_RPM, "top speed: 50 mph, wheels worn 2 in, 10% over", f"{worn:,.0f} of {MAX_RPM:,} turns a minute")
    s1, s2 = gear_sums()
    line(max(s1, s2) <= 65000, "gear teeth at full peak (65,000 psi is usual for hardened gears, guess)", f"{s1:,.0f} and {s2:,.0f} psi")
    print("\nPOWER ON THE 3% HILL")
    gen_wheel, bat_wheel = (GEN_KW - ONBOARD) * TO_WHEEL, BATT_KW * 0.92
    print(f"  Engine {ENGINE_KW:.0f} kW gives {GEN_KW:.0f} kW of electricity, {gen_wheel:.0f} kW at the wheels. Battery adds {bat_wheel:.0f} kW.")
    both = climb_speed(FULL, 0.03, 4, gen_wheel + bat_wheel)
    eng = climb_speed(FULL, 0.03, 4, gen_wheel)
    bat = climb_speed(FULL, 0.03, 4, bat_wheel - ONBOARD * TO_WHEEL)
    draw = kw30 / TO_WHEEL + ONBOARD
    mins = 0.8 * BATT_KWH / (draw - GEN_KW) * 60
    line(both >= 30, "30 mph up a 3% hill with a full box, engine and battery", f"{both:.1f} mph")
    line(bat >= 30, "the same on the battery alone, engine off", f"{bat:.1f} mph")
    print(f"        engine alone, battery flat: {eng:.1f} mph")
    flat = climb_speed(FULL, 0.001, 4, gen_wheel)
    line(flat >= 45, "45 mph on level track on the engine alone (0.1% added for small hills)", f"{flat:.1f} mph")
    print(f"        at 30 mph the battery lasts {mins:.0f} minutes, {mins / 2:.1f} miles of 3% hill (using 80% of it)")
    # the real road
    if os.path.exists(GRADES):
        r = list(csv.DictReader(open(GRADES)))
        gr = [float(x["grade_pct"]) / 100 for x in r]
        gr3 = [max(-0.03, min(0.03, g)) for g in gr]                          # the line engineer holds the track to 3% (planning figure)
        north = [(0.1, g) for g in gr3]
        south = [(0.1, -g) for g in reversed(gr3)]
        print("\nTHE REAL HILLS OF I-71  (248 miles, height every 0.1 mile, held to 3%; work/power-engineer/data/i71_grade.csv)")
        for nm, pr in (("north", north), ("south", south)):
            h2, rise2 = hills(pr, 0.02)
            h0, rise0 = hills(pr, 0.005)
            print(f"  Going {nm}: longest climb at 2% or more is {h2:.1f} miles and {rise2:.0f} ft, {h2 / 30 * 60:.1f} minutes at 30 mph; longest at 0.5% or more, {h0:.1f} miles and {rise0:.0f} ft")
        for nm, pr in (("north", north), ("south", south)):
            a = drive(pr, FULL, 0.7 * BATT_KWH, True)
            line(a["slowest"] >= 30 and a["low"] > 0.15 * BATT_KWH and a["hot"] < 1, f"full car, alone, whole road {nm}: never under 30 mph, never flat or hot",
                 f"battery never under {a['low'] / BATT_KWH:.0%}, hottest motor {a['hot']:.0%} of its all-day rating")
            print(f"        it can't hold 45 mph everywhere: it drops to {a['slowest']:.0f} mph, and spends {a['slow_mi']:.1f} miles under 45")
        print("  (The battery starts 70% full. This is the hard case: one car, no power strip, no draft from other cars.)")
    # holding back downhill
    f_dn = -force(FULL, 45 * MPH, -0.03)
    kw_dn = f_dn * 45 * MPH / 1000
    el = kw_dn * FROM_WHEEL
    line(motor_nm(f_dn, 4) <= cont_nm(45) and el <= BATT_KW, "motors alone hold 45 mph down a 3% hill, no brakes used", f"{motor_nm(f_dn, 4) * GEAR_EFF ** 2:.0f} of {cont_nm(45):.0f} N.m; {el:.0f} kW goes into a {BATT_KW} kW battery")
    print(f"        a half-full battery has room for {0.45 * BATT_KWH / (el - ONBOARD) * 45:.1f} miles of 3% hill, so cars must reach the top of a long hill at least 20 kWh short of full")
    hv = CAR_LB + 79366
    print("\nIF A 79,366 lb BOX TURNS UP")
    line(climb_speed(hv, 0.03, 4, gen_wheel + bat_wheel) >= 30, "30 mph up a 3% hill, engine and battery", f"{climb_speed(hv, 0.03, 4, gen_wheel + bat_wheel):.1f} mph")
    line(motor_nm((hv * (ROLL + 0.04) + hv * LB * 0.05 / LBF) * LBF, 3) <= PEAK_NM, "start on a 4% hill with one motor out", f"{motor_nm((hv * (ROLL + 0.04) + hv * LB * 0.05 / LBF) * LBF, 3):.0f} of {PEAK_NM} N.m")
    print("\nDONE WHEN")
    print(f"  {'PASS' if both >= 30 else 'FAIL'}  30 mph up a 3% hill with a full box: {both:.1f} mph, held by the motors with no time limit")
    print(f"  {'PASS' if all(ok_all) else 'FAIL'}  every motor sum above")
    return dict(gen_kw=GEN_KW, hill=both, engine_only=eng, cont_hp=cont_nm(30) * rpm(30) * 2 * math.pi / 60000 / HP, peak_lbft=PEAK_NM * .7376, gear=GEAR)


if __name__ == "__main__":
    report()
