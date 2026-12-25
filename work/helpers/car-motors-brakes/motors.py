#!/usr/bin/env python3
"""Motors for one Ohio Swarm Line car. Helper work for the car-engineer.

Run:  python3 motors.py      (plain Python 3, no packages, runs in under a second)

Sizes the four wheel motors against three jobs:
  1. climb a 3% hill at 30 mph with a full box, for as long as the hill lasts
  2. start a full car on a 4% hill with only three of the four motors working
  3. not turn too fast at the 50 mph catch-up speed
Every sum prints PASS or FAIL. Every input below has a unit and a link to a page that was
opened, or the word guess. Constants and formulas match spec/check.py.
A FAIL is a finding, not a crash: it shows what does not work.
"""
import math

G, LB, MPH, HP = 9.81, 0.45359237, 0.44704, 0.7457   # as spec/check.py
LBF = 4.448                    # newtons in one pound of force, as spec/check.py
NM_PER_LBFT = 1.3558179        # newton-metres in one pound-foot (unit change)

# ---------------------------------------------------------------- the car and the job
CAR_LB = 38000                 # lb, the car weight goal: spec/numbers.json targets.car_max_lb
BOX_LB = 67200                 # lb, a full box: spec/numbers.json box_full_lb
FULL_LB = CAR_LB + BOX_LB      # 105,200 lb, the weight the task names
CAR_TODAY_LB = 45680           # lb, car/weigh.py "with end locks and a bigger battery"
BOX_NEW_LB = 79366             # lb, newer boxes: work/car-engineer/READ_FIRST.md
ROLLING = 0.002                # spec/numbers.json rolling
CDA = 8.0                      # m2, spec/numbers.json cda_m2
CLIMB_GRADE, CLIMB_MPH = 0.03, 30    # spec/numbers.json targets.hill_mph
START_GRADE, START_ACC = 0.04, 0.05  # 4% hill and 0.05 m/s2 of pick-up, as spec/check.py start_need_lb
TOP_MPH = 50                   # mph, catch-up speed: the task and READ_FIRST.md
WHEELS_IN = (42, 33)           # 42 in: the task and spec/numbers.json. 33 in: settled in work/car-engineer/numbers.json
BUS_V = 800                    # volts: spec/numbers.json motor_hp note "800 V"
ALT_KW, ONBOARD_KW, ENG_TO_WHEEL = 132, 5, 0.9   # spec/numbers.json alternator_kw, onboard_kw, engine_to_wheel
BATTERIES = (("today's sheet: 30 kWh, 100 kW", 30, 100),     # spec/numbers.json battery_kwh, battery_kw
             ("planning: 60 kWh, 250 kW", 60, 250))          # work/car-engineer/READ_FIRST.md

# ---------------------------------------------------------------- guesses (each one is a guess, not a source)
GEAR_EFF = 0.97                # guess: share of motor torque that reaches the wheel through gears and bearings
WEAR_IN = 2.0                  # guess: wheel diameter worn away before the wheel is changed
OVERSPEED = 1.10               # guess: 10% spare speed above 50 mph before the motor's top speed
LOW_BUS_V = 700                # guess: bus voltage with a low battery
HILL_MI_GUESS = 5.0            # guess: no hill length was found anywhere in work/, map/ or docs/
BATT_USABLE = 0.6              # share of the battery used in one go, as spec/check.py gap_mi
TAU_TODAY_MIN = (10, 20, 30)   # guess: heat time constant of today's made-up 55 hp motor
GEAR_STEP_KG = 45              # guess: one more gear pair, shaft, two bearings and a bigger case, per wheel
ONE_STEP_CLEAR_IN = 6.0        # guess: rail to gear pitch line (5 in clear and a 1 in case wall)
ONE_STEP_PINION_IN = 3.4       # guess: smallest sound pinion, 17 teeth at 5 teeth per inch

# ---------------------------------------------------------------- sourced numbers
GRIP_WET = 0.10                # wheel-on-rail grip in wet weather: UK RAIB report 25 (part 3)/2007, paragraph 9
SRC = {
    "raib": "https://www.era.europa.eu/system/files/2023-08/070108_R252006_Prt.pdf",
    "emrax": "https://emrax.com/wp-content/uploads/2026/08/EMRAX_348_datasheet_v1.7.pdf",
    "emrax_page": "https://emrax.com/e-motors/emrax-348/",
    "ss250": "https://18ee8201-0d88-4084-82c8-3d41854c8186.filesusr.com/ugd/c4c070_212f3e832f4f4ac18a15605e7b51ff69.pdf",
    "ss250_page": "https://www.cascadiamotion.com/ss-250-115",
    "ss320": "https://18ee8201-0d88-4084-82c8-3d41854c8186.filesusr.com/ugd/c4c070_08e5db76fba24afeb143903f4c41851c.pdf",
    "ss320_page": "https://www.cascadiamotion.com/ss-320-144",
}

# Today's motor is a wish in car/model/drive_motor.part.txt, not a product. 418 lb each is from car/weigh.py.
TODAY = dict(key="T", name="today's model motor, 55 hp, 610 lb-ft peak", cont_nm=math.inf, cont_kw=55 * HP,
             peak_nm=610 * NM_PER_LBFT, peak_s=None, max_rpm=math.inf, rpm_per_volt=None, kg=418 * LB,
             gear={42: 4.0, 33: 4.0}, steps=1, src="spec/numbers.json motor_hp, motor_peak_lbft, gear; car/weigh.py")

# Three real motors. Torque in N.m (newton-metres), power in kW, weight in kg, all read off the makers' sheets.
MOTORS = [
    dict(key="A", name="EMRAX 348, medium-voltage winding, liquid cooled",
         cont_nm=360,          # N.m continuous, liquid cooled
         cont_kw=120,          # kW continuous (S1), medium-voltage winding, liquid cooled
         peak_nm=1000,         # N.m peak
         peak_s=30,            # s: the sheet's peak rating is "S2 30 s"
         max_rpm=4500,         # rpm, "limiting speed" (5,500 is the short-time maximum)
         rpm_per_volt=3.96,    # rpm per volt at nominal load, medium-voltage winding
         kg=43.9,              # kg (the sheet says 43.1 to 43.9)
         volts="100 to 830 V", cooling="water and glycol, 8 l/min at least, 40 C at most going in, air 30 C at most",
         sensor="resolver or encoder, on the sheet",
         price="not shown: 'get a quote'", gear={42: 6.5, 33: 5.2}, steps=1, src=SRC["emrax"]),
    dict(key="B", name="Cascadia Motion SS-250-115 (BorgWarner HVH250-115 core)",
         cont_nm=312,          # N.m continuous
         cont_kw=190,          # kW continuous
         peak_nm=590,          # N.m maximum
         peak_s=None,          # the sheet gives no time for the peak
         max_rpm=12000,        # rpm
         rpm_per_volt=None, kg=57,   # kg dry, plus or minus 10%
         volts="800 V", cooling="its own oil pump and oil-to-water cooler; water and glycol, 45 C on the sheet's curves",
         sensor="not named on the sheet: ask the maker",
         price="not shown: 'request a quote'", gear={42: 12.0, 33: 9.5}, steps=2, src=SRC["ss250"]),
    dict(key="C", name="Cascadia Motion SS-320-144 (BorgWarner HVH320-144 core)",
         cont_nm=940,          # N.m continuous "at 3600 rpm"
         cont_kw=350,          # kW continuous "at 3600 rpm"
         peak_nm=1260,         # N.m maximum
         peak_s=None, max_rpm=7000, rpm_per_volt=None,
         kg=179,               # kg dry, plus or minus 10%
         volts="700 V", cooling="its own oil pump and oil-to-water coolers; water up to 80 C, less power above 45 C",
         sensor="not named on the sheet: ask the maker",
         price="not shown: 'request a quote'", gear={42: 4.0, 33: 3.5}, steps=1, src=SRC["ss320"]),
]
PICK = MOTORS[1]               # the motor this report picks

TALLY = []                     # (group, passed, label, what it got)


def check(group, ok, label, got=""):
    TALLY.append((group, bool(ok), label, got))
    print(f"  {'PASS' if ok else 'FAIL'}  {label:<60s} {got}")


def force(lb, v, grade=0.0):
    """Newtons needed at v m/s: rolling, hill and air. Same as spec/check.py force()."""
    return lb * LB * G * (ROLLING + grade) + 0.5 * 1.2 * CDA * v * v


def start_need_lb(lb):
    """Pounds of pull to start on the 4% hill. Same as spec/check.py start_need_lb."""
    return lb * (ROLLING + START_GRADE) + lb * LB * START_ACC / LBF


def wheel_rpm(mph, wheel_in):
    return mph * MPH / (math.pi * wheel_in * 0.0254) * 60


def hold_time_s(need_nm, cont_nm, peak_nm, peak_s):
    """Seconds a cool motor can give need_nm before its windings reach their limit.
    Simple heat model (a guess, the usual 'I squared t' rule): heating goes with torque squared,
    and one time constant is fitted to the peak time on the maker's sheet.
    inf = no limit. None = cannot say, the sheet gives no peak time."""
    if need_nm <= cont_nm:
        return math.inf
    if need_nm > peak_nm:
        return 0.0
    if peak_s is None:
        return None
    tau = -peak_s / math.log(1 - (cont_nm / peak_nm) ** 2)
    return -tau * math.log(1 - (cont_nm / need_nm) ** 2)


def time_words(s, mph=CLIMB_MPH):
    if s is None:
        return "cannot say: the sheet gives no peak time"
    if math.isinf(s):
        return "no time limit"
    return f"{s / 60:.1f} min, {s / 3600 * mph:.1f} mi"


def size(m, wheel_in, full_lb=FULL_LB):
    """All the sums for one motor on one wheel size."""
    gear, r = m["gear"][wheel_in], wheel_in * 0.0254 / 2
    f_climb = force(full_lb, CLIMB_MPH * MPH, CLIMB_GRADE)
    climb_rpm = wheel_rpm(CLIMB_MPH, wheel_in) * gear
    # continuous torque at the climb speed: the sheet's torque, or its power at that speed if that is less
    cont_nm = min(m["cont_nm"], m["cont_kw"] * 1000 / (climb_rpm * 2 * math.pi / 60))
    start_n = start_need_lb(full_lb) * LBF
    worn_rpm50 = wheel_rpm(TOP_MPH, wheel_in - WEAR_IN)
    d = dict(gear=gear, r=r, cont_nm=cont_nm, climb_rpm=climb_rpm,
             climb_nm=f_climb * r / (4 * gear * GEAR_EFF),         # each of four motors
             climb3_nm=f_climb * r / (3 * gear * GEAR_EFF),        # each of three, one motor out
             start3_nm=start_n * r / (3 * gear * GEAR_EFF),        # each of three, hill start
             start2_nm=start_n * r / (2 * gear * GEAR_EFF),        # each of two
             top_rpm=worn_rpm50 * gear * OVERSPEED,                # worn wheel and 10% spare
             rpm50=wheel_rpm(TOP_MPH, wheel_in) * gear,            # new wheel, exactly 50 mph
             g_min_climb=f_climb * r / (4 * GEAR_EFF * m["cont_nm"]),
             g_min_start=start_n * r / (3 * GEAR_EFF * m["peak_nm"]),
             g_max=m["max_rpm"] / (worn_rpm50 * OVERSPEED))
    if m["rpm_per_volt"]:
        d["g_max"] = min(d["g_max"], m["rpm_per_volt"] * BUS_V / (worn_rpm50 * OVERSPEED))
    d["cont_kw_at_climb"] = cont_nm * climb_rpm * 2 * math.pi / 60 / 1000
    d["one_step_max"] = (wheel_in - 2 * ONE_STEP_CLEAR_IN) / ONE_STEP_PINION_IN
    return d


def show_motor(m, wheel_in):
    d = size(m, wheel_in)
    k = f"{m['key']}{wheel_in}"
    steps = "one step" if m["steps"] == 1 else "two steps"
    print(f"\n {m['key']}. {m['name']}, {wheel_in} in wheel, gear {d['gear']:g} to 1 ({steps})")
    lo = max(d["g_min_climb"], d["g_min_start"])
    check(k, lo <= d["gear"] <= d["g_max"], "gear sits inside what this motor allows",
          f"{d['gear']:g} to 1; allowed {lo:.2f} to {d['g_max']:.1f} to 1")
    check(k, (m["steps"] == 2) or d["gear"] <= d["one_step_max"], "the gear fits in the steps named (guess sketch)",
          f"one step tops out near {d['one_step_max']:.1f} to 1 on this wheel")
    spare = (d["cont_nm"] / d["climb_nm"] - 1) * 100
    check(k, d["climb_nm"] <= d["cont_nm"], "holds the 3% climb at 30 mph on four motors",
          f"needs {d['climb_nm']:.0f} of {d['cont_nm']:.0f} N.m continuous, {spare:+.0f}% spare")
    t4 = hold_time_s(d["climb_nm"], d["cont_nm"], m["peak_nm"], m["peak_s"])
    check(k, t4 is not None and math.isinf(t4), "time on the climb before it overheats, four motors", time_words(t4))
    t3 = hold_time_s(d["climb3_nm"], d["cont_nm"], m["peak_nm"], m["peak_s"])
    check(k, t3 is not None and math.isinf(t3), "time on the climb with one motor out, three pulling",
          f"needs {d['climb3_nm']:.0f} N.m: {time_words(t3)}")
    check(k, d["start3_nm"] <= m["peak_nm"], "three of four start a full car on a 4% hill",
          f"needs {d['start3_nm']:.0f} of {m['peak_nm']:.0f} N.m peak, {(m['peak_nm'] / d['start3_nm'] - 1) * 100:+.0f}% spare")
    check(k, d["top_rpm"] <= m["max_rpm"], "50 mph, worn wheel, 10% spare, against the top speed",
          f"{d['top_rpm']:,.0f} of {m['max_rpm']:,.0f} rpm ({d['rpm50']:,.0f} rpm at 50 mph on a new wheel)")
    if m["rpm_per_volt"]:
        for volts, why in ((BUS_V, "full bus voltage"), (LOW_BUS_V, "low battery, guess")):
            reach = m["rpm_per_volt"] * volts
            check(k, d["rpm50"] <= reach, f"50 mph on {volts} V ({why})",
                  f"needs {d['rpm50']:,.0f} rpm, reaches {reach:,.0f} rpm under load")
    return d


def main():
    full_kg, weight_n = FULL_LB * LB, FULL_LB * LB * G
    v = CLIMB_MPH * MPH
    f_climb = force(FULL_LB, v, CLIMB_GRADE)
    kw_rim = f_climb * v / 1000
    need_lb = start_need_lb(FULL_LB)

    print("MOTORS FOR ONE CAR  (python3 motors.py)")
    print(f"\nTHE JOB  (full car {FULL_LB:,} lb = {full_kg:,.0f} kg: car goal {CAR_LB:,} lb + box {BOX_LB:,} lb)")
    print(f"  Climb 3% at 30 mph: {f_climb:,.0f} N of pull, {kw_rim:.1f} kW at the wheel rims, "
          f"{kw_rim / 4:.1f} kW a wheel, {kw_rim / 4 / GEAR_EFF:.1f} kW at each motor shaft")
    print(f"  Start on 4%: {need_lb:,.0f} lb of pull = {need_lb * LBF:,.0f} N")
    for w in WHEELS_IN:
        print(f"  {w} in wheel: {wheel_rpm(TOP_MPH, w):.1f} turns a minute at 50 mph, {wheel_rpm(CLIMB_MPH, w):.1f} at 30 mph")
    check("job", abs(kw_rim - 212) < 1, "climb power matches the 212 kW in the task", f"{kw_rim:.1f} kW")
    check("job", abs(need_lb - 4955) < 1, "start pull matches the 4,955 lb in READ_FIRST.md", f"{need_lb:,.0f} lb")
    grip3 = need_lb * LBF / (3 * weight_n / 4)
    check("job", grip3 <= GRIP_WET, "wet rail grip is enough for three wheels to start on 4%",
          f"needs {grip3:.3f} of {GRIP_WET:.2f} (RAIB, wet weather)")
    grip2 = need_lb * LBF / (2 * weight_n / 4)
    check("job", grip2 <= GRIP_WET, "wet rail grip is enough for two wheels to start on 4%",
          f"needs {grip2:.3f} of {GRIP_WET:.2f}: no room to spare")

    print("\nTODAY'S DESIGN  (55 hp, 610 lb-ft peak, 4 to 1; a wish in the model, not a product)")
    have_kw = 4 * TODAY["cont_kw"]
    check("today", have_kw >= kw_rim, "four 55 hp motors hold the climb", f"{have_kw:.0f} kW of {kw_rim:.1f} kW needed")
    over = kw_rim / GEAR_EFF / have_kw
    frac = -math.log(1 - 1 / over ** 2)
    mins = ", ".join(f"{frac * t:.0f}" for t in TAU_TODAY_MIN)
    check("today", False, "time on the climb before it overheats",
          f"{over:.2f} times its rating: {frac:.2f} of its heat time constant = {mins} min "
          f"if that is {', '.join(map(str, TAU_TODAY_MIN))} min (guess)")
    for w in WHEELS_IN:
        pull3 = 3 * 610 * TODAY["gear"][w] / (w / 24)               # lb, the spec/check.py way, no gear loss
        check("today", pull3 * GEAR_EFF >= need_lb, f"three of four start on a 4% hill, {w} in wheel",
              f"{pull3:,.0f} lb ({pull3 * GEAR_EFF:,.0f} lb after gear loss) of {need_lb:,.0f} lb needed")

    print("\nTHREE REAL MOTORS")
    for m in MOTORS:
        print(f"\n {m['key']}. {m['name']}: {m['cont_nm']} N.m and {m['cont_kw']} kW continuous, {m['peak_nm']} N.m peak"
              f"{' for ' + str(m['peak_s']) + ' s' if m['peak_s'] else ' (no time given)'}, top speed {m['max_rpm']:,} rpm,")
        print(f"    {m['kg']} kg ({m['kg'] / LB:.0f} lb), {m['volts']}, cooling: {m['cooling']}.")
        print(f"    Position sensor (what makes it a servo motor): {m['sensor']}.")
        print(f"    Price {m['price']}. Sheet: {m['src']}")
        for w in WHEELS_IN:
            show_motor(m, w)

    print("\nTHE PICK: B, Cascadia Motion SS-250-115. Harder tests on the pick:")
    for w in WHEELS_IN:
        d = size(PICK, w)
        check("pick", d["start2_nm"] <= PICK["peak_nm"], f"two of four still start on 4%, {w} in wheel",
              f"needs {d['start2_nm']:.0f} of {PICK['peak_nm']} N.m peak")
        for label, lb in ((f"car at today's {CAR_TODAY_LB:,} lb", CAR_TODAY_LB + BOX_LB),
                          (f"newer {BOX_NEW_LB:,} lb box", CAR_LB + BOX_NEW_LB),
                          ("both at once", CAR_TODAY_LB + BOX_NEW_LB)):
            e = size(PICK, w, lb)
            check("pick", e["climb_nm"] <= e["cont_nm"] and e["start3_nm"] <= PICK["peak_nm"],
                  f"{w} in wheel, {label} ({lb:,} lb)",
                  f"climb {e['climb_nm']:.0f} of {e['cont_nm']:.0f} N.m, three-motor start {e['start3_nm']:.0f} of {PICK['peak_nm']} N.m")
    # a one-step gear for the pick on the settled 33 in wheel: is it enough?
    one = dict(PICK, gear={33: 6.0, 42: 7.5}, steps=1)
    print("  The same motor with a one-step 6 to 1 gear on the 33 in wheel (lighter, but is it enough?):")
    for label, lb in ((f"{FULL_LB:,} lb", FULL_LB), (f"today's car weight, {CAR_TODAY_LB + BOX_LB:,} lb", CAR_TODAY_LB + BOX_LB),
                      (f"newer box, {CAR_LB + BOX_NEW_LB:,} lb", CAR_LB + BOX_NEW_LB)):
        e = size(one, 33, lb)
        check("option", e["climb_nm"] <= e["cont_nm"], f"one-step 6 to 1 holds the climb, {label}",
              f"climb {e['climb_nm']:.0f} of {e['cont_nm']:.0f} N.m")

    print("\nWHERE THE CLIMB POWER COMES FROM  (not the motors' job, but it caps the climb; formulas as spec/check.py)")
    eng_kw = (ALT_KW - ONBOARD_KW) * ENG_TO_WHEEL
    for label, kwh, kw in BATTERIES:
        have = eng_kw + kw * 0.92
        check("supply", have >= kw_rim, f"engine and battery give the climb power ({label})",
              f"{eng_kw:.0f} + {kw * 0.92:.0f} = {have:.0f} kW of {kw_rim:.1f} kW at the rims")
        batt_kw = (kw_rim - eng_kw) / 0.92
        mi = kwh * BATT_USABLE / batt_kw * CLIMB_MPH
        check("supply", mi >= HILL_MI_GUESS and kw >= batt_kw, f"battery feeds a {HILL_MI_GUESS:g} mile climb (guess length), {kwh} kWh",
              f"must give {batt_kw:.0f} kW (it can give {kw} kW); its energy lasts "
              f"{kwh * BATT_USABLE / batt_kw * 60:.0f} min = {mi:.1f} mi of 3% at 30 mph")

    print("\nWEIGHT OF FOUR MOTORS, ONE CAR  (motor only: no inverter, cables, pump or radiator)")
    today_lb = 4 * 418
    print(f"  today's count (car/weigh.py): 4 x 418 lb = {today_lb:,} lb")
    for m in MOTORS:
        lb4 = 4 * m["kg"] / LB
        extra = 4 * GEAR_STEP_KG / LB if m["steps"] == 2 else 0
        note = f" + {extra:.0f} lb for a second gear step (guess) = {lb4 + extra:,.0f} lb" if extra else ""
        print(f"  {m['key']}: 4 x {m['kg']} kg = {4 * m['kg']:.0f} kg = {lb4:,.0f} lb{note}; "
              f"saves {today_lb - lb4 - extra:,.0f} lb against today's count")

    print("\nNUMBERS TO HAND ON  (the pick, for spec/numbers.json; the lead decides)")
    for w in WHEELS_IN:
        d = size(PICK, w)
        hp = math.floor(d["cont_kw_at_climb"] / HP)
        lbft = math.floor(PICK["peak_nm"] / NM_PER_LBFT)
        pull4 = 4 * lbft * d["gear"] / (w / 24)
        print(f"  {w} in wheel: gear {d['gear']:g}, motor_hp {hp} (continuous at 30 mph: {d['cont_nm']:.0f} N.m at {d['climb_rpm']:,.0f} rpm = "
              f"{d['cont_kw_at_climb']:.1f} kW), motor_peak_lbft {lbft}")
        check("pick", 4 * hp * HP >= kw_rim / GEAR_EFF, f"spec/check.py 'four servo motors, continuous', {w} in wheel",
              f"{4 * hp * HP:.0f} kW of {kw_rim / GEAR_EFF:.0f} kW needed at the shafts")
        check("pick", pull4 * 3 / 4 * GEAR_EFF >= need_lb, f"spec/check.py 'pull the motors can give', {w} in wheel",
              f"{pull4:,.0f} lb on four, {pull4 * 3 / 4:,.0f} lb on three, of {need_lb:,.0f} lb needed")

    groups = {}
    for g, ok, *_ in TALLY:
        groups.setdefault(g, [0, 0])[0 if ok else 1] += 1
    print("\nCOUNT OF SUMS  (PASS, FAIL)")
    names = {"job": "the job", "today": "today's design", "pick": "harder tests on the pick", "option": "one-step gear option",
             "supply": "engine and battery"}
    for g, (p, f) in groups.items():
        print(f"  {names.get(g, 'motor ' + g[0] + ' on a ' + g[1:] + ' in wheel'):<36s} {p} PASS, {f} FAIL")
    pick_fail = [lab for g, ok, lab, _ in TALLY if not ok and (g in ("pick", "B42", "B33"))]
    print(f"\nPICKED MOTOR: {PICK['name']}, {PICK['kg']} kg each, gear {PICK['gear'][42]:g} to 1 on a 42 in wheel or "
          f"{PICK['gear'][33]:g} to 1 on a 33 in wheel.")
    print(f"  Sums on the pick that FAIL: {len(pick_fail)}" + ("".join("\n    - " + x for x in pick_fail) if pick_fail else ""))


if __name__ == "__main__":
    main()
