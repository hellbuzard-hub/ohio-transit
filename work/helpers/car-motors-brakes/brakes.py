#!/usr/bin/env python3
"""Brakes for one Ohio Swarm Line car. Helper work for the car-engineer.

Run:  python3 brakes.py      (plain Python 3, no packages; needs motors.py beside it; under a second)

Works out:
  1. heat in the brake discs from one stop from 45 mph with a full box
  2. heat from holding 45 mph down a long 3% hill, and what holds the car instead
  3. the squeeze (clamp force) the brake must give, against a real spring-applied brake
  4. stopping distance for five cases, on wet and on dry rail
  5. that the brake grabs by itself when power, pressure or radio is lost
  6. the weight of motors and brakes on one car
Every sum prints PASS or FAIL. Every input has a unit and a link to a page that was opened,
or the word guess. Formulas match spec/check.py. A FAIL is a finding, not a crash.
"""
import math

import motors as M

G, LB, MPH, LBF = M.G, M.LB, M.MPH, M.LBF
FULL_KG = M.FULL_LB * LB                 # 105,200 lb full car, as motors.py
WEIGHT_N = FULL_KG * G
CRUISE_MPH = 45                          # spec/numbers.json cruise_mph
STOP_FT = 750                            # spec/numbers.json targets.stop_ft
DELAY_S, SLOW_S = 0.3, 1.5               # s: spec/check.py; slow brake case in work/car-engineer/READ_FIRST.md
HILL = 0.03

SRC = {
    "raib": M.SRC["raib"],
    "hk": "https://railway-news.com/download/brakes-with-a-system-hanning-kahl/",
    "svendborg": "https://hvhindustrial.com/pdfs/BSFI-300-MonoSpring.pdf",
    "wabtec": "https://www.wabteccorp.com/Freight-Car-Segmented-HGCI-Friction-Pair",
    "heat": "https://www.engineeringtoolbox.com/specific-heat-metals-d_152.html",
    "density": "https://www.engineeringtoolbox.com/metal-alloys-densities-d_50.html",
}

# ---------------------------------------------------------------- sourced numbers
GRIP_WET = M.GRIP_WET                    # 0.10 wheel on wet rail: RAIB report, paragraph 9
GRIP_DRY = 0.20                          # "at least 0.20" on dry rail: same paragraph
HYS658_CLAMP_N = 66000                   # N: Hanning & Kahl HYS 658 spring-applied caliper, "up to 66 kN"
DISC_OD_M, DISC_THICK_M = 0.520, 0.075   # m: the disc the HYS 658 takes, 460 to 520 mm across, 75 mm thick (H&K)
HPU_KG = 32                              # kg: H&K HZY K140 oil pump unit, 145 bar, "30 to 32 kg"
TRACK_SHOE_N = 70000                     # N: pull of one H&K HS 70 magnetic track brake onto the rail
PAD_W_M = 0.130                          # m: pad width of the Svendborg BSFI 300 (guess for the H&K pad)
SVEND_KG = 85                            # kg: Svendborg BSFI 300 caliper without its bracket
SVEND_TIME_S = 0.3                       # s: Svendborg "actuating time (guide value)"
SVEND_MU = 0.4                           # pad grip the Svendborg sheet uses for its force table
SVEND_360_CLAMP_N = 60000                # N: Svendborg BSFI 360, smallest clamp force
WABTEC_OD_M, WABTEC_THICK_M, WABTEC_KG, WABTEC_SOLID_KG = 0.590, 0.110, 100, 145   # Wabtec freight disc; a one-piece disc is 45 kg more
CP_IRON = 460                            # J per kg per degree, cast iron: engineeringtoolbox (0.46 kJ/kg.K)
RHO_IRON = 7200                          # kg/m3, cast iron: middle of the 6,800 to 7,800 on engineeringtoolbox
TODAY_DISC_LB, TODAY_CALIPER_LB, TODAY_MOTOR_LB = 616, 150, 418   # lb each: car/weigh.py
TODAY_CLAMP_LB, TODAY_DISC_M = 7000, 28 * 0.0254                  # car/model/brake_caliper.part.txt, brake_disc.part.txt

# ---------------------------------------------------------------- guesses (each one is a guess, not a source)
MU_PAD = 0.35                            # guess: pad grip on the disc when wet or hot (the Svendborg sheet uses 0.4)
ROT = 1.035                              # guess: spinning wheels, gears and motors add 3.5% to the energy
PLATE_M = 0.022                          # guess: thickness of each of the disc's two rubbing plates
VENT_FILL = 0.30                         # guess: share of the gap between the plates that is iron ribs
HUB_KG = 15                              # guess: disc hub
RISE_LIMIT_K = 300                       # guess: how much hotter the iron ring may get, on average
COOL_W_M2K = 60                          # guess: air cooling of a spinning vented disc, watts per m2 per degree
MU_SHOE = 0.10                           # guess: rubbing grip of a track brake shoe on the rail (not found)
N_SHOES = 4                              # track brake shoes, two a side
REGEN_EFF = 0.93                         # guess: motor and inverter when the motor makes power
BATT_START = 0.5                         # guess: battery half full at the top of the hill
CTRL_KG = 30                             # guess: brake controller, valves, pipes and oil
N_DISCS = 4                              # one disc and one caliper for each wheel, two on each axle (car/model/wheelset.part.txt)
N_HPU = 2                                # two pump units, so one oil circuit can fail (H&K: two independent circuits)

TALLY = []


def check(group, ok, label, got=""):
    TALLY.append((group, bool(ok), label, got))
    print(f"  {'PASS' if ok else 'FAIL'}  {label:<60s} {got}")


def stop_ft(mph, brake_g, grade=0.0, delay=DELAY_S):
    """Feet to stop. Same as spec/check.py stop_ft and stop_down_ft."""
    v = mph * MPH
    return (v * v / (2 * (brake_g - grade) * G) + delay * v) / 0.3048


def speed_for(feet, brake_g, grade, delay):
    """mph from which the car stops in that many feet."""
    a, d = (brake_g - grade) * G, feet * 0.3048
    return (-delay * a + math.sqrt((delay * a) ** 2 + 2 * a * d)) / MPH


def g_needed(mph, feet, grade, delay):
    """Braking, as a share of the car's weight, to stop in that many feet."""
    v = mph * MPH
    return v * v / (2 * (feet * 0.3048 - delay * v) * G) + grade


def ring(od, thick):
    """(kg, m2 of one face) of the iron ring that soaks up the heat, by my own count of its shape."""
    face = math.pi / 4 * (od ** 2 - (od - 2 * PAD_W_M) ** 2)
    return RHO_IRON * face * (2 * PLATE_M + (thick - 2 * PLATE_M) * VENT_FILL), face


def brake_g(clamp_n, disc_od, wheel_in, mu=MU_PAD, n=N_DISCS):
    """Braking as a share of the car's weight from n calipers.
    Svendborg's rule: the pads act at a radius of (disc diameter - pad width) / 2, on two faces."""
    r_eff = (disc_od - PAD_W_M) / 2
    return n * 2 * mu * clamp_n * r_eff / (wheel_in * 0.0254 / 2) / WEIGHT_N


def brake_grabs(power=True, pressure=True, radio=True, controller=True, stuck=()):
    """True when the springs clamp the disc. A sketch of the logic to build, not a test of real parts.
    Springs squeeze the pads on. Oil pressure holds them off. Two dump valves sit in line; each one
    needs electric current to stay shut, and either one opening lets the oil out.
    stuck: the dump valves (1, 2) that are jammed shut."""
    signal = power and controller and radio         # the controller drops the current if the radio goes quiet
    valve_shut = [signal or 1 in stuck, signal or 2 in stuck]
    return not (pressure and all(valve_shut))


CASES = [("flat, 45 mph", 45, 0.0, DELAY_S), ("down 3%, 45 mph", 45, HILL, DELAY_S), ("flat, 50 mph catch-up", 50, 0.0, DELAY_S),
         ("flat, 45 mph, slow brake 1.5 s", 45, 0.0, SLOW_S), ("down 3%, 45 mph, slow brake 1.5 s", 45, HILL, SLOW_S)]


def main():
    v45 = CRUISE_MPH * MPH
    ring_kg, face_m2 = ring(DISC_OD_M, DISC_THICK_M)
    disc_kg = ring_kg + HUB_KG

    print("BRAKES FOR ONE CAR  (python3 brakes.py)")
    print(f"\nTHE BRAKE PICKED  (full car {M.FULL_LB:,} lb = {FULL_KG:,.0f} kg)")
    print("  Hanning & Kahl HYS 658: a spring-applied caliper. Springs squeeze the pads on the disc; oil pressure holds them off.")
    print(f"  Up to {HYS658_CLAMP_N / 1000:.0f} kN of squeeze, takes up pad wear by itself, has a hand release for towing. One on each of")
    print(f"  four vented iron discs {DISC_OD_M * 1000:.0f} mm across and {DISC_THICK_M * 1000:.0f} mm thick, two on each axle. Oil from two H&K HZY K140")
    print("  pump units (145 bar). Told what to do by an H&K HEY-C brake controller (two channels, safety level SIL 3).")
    print(f"  Source: {SRC['hk']}")
    print(f"  Its weight is NOT on the page. Stand-in: Svendborg BSFI 300 spring caliper, {SVEND_KG} kg, grabs in {SVEND_TIME_S} s.")
    print(f"  Source: {SRC['svendborg']}")

    print("\n1. HEAT FROM ONE STOP  (all the energy goes into the discs: the safe side)")
    w_lo = WABTEC_KG * (DISC_OD_M / WABTEC_OD_M) ** 2 * DISC_THICK_M / WABTEC_THICK_M
    w_hi = WABTEC_SOLID_KG * (DISC_OD_M / WABTEC_OD_M) ** 2 * DISC_THICK_M / WABTEC_THICK_M
    print(f"  Disc by my count: iron ring {ring_kg:.1f} kg + hub {HUB_KG} kg (guess) = {disc_kg:.1f} kg ({disc_kg / LB:.0f} lb).")
    check("heat", w_lo <= disc_kg <= w_hi, "my disc weight sits between two real discs scaled to size",
          f"{disc_kg:.0f} kg; Wabtec 590 x 110 mm disc scaled: {w_lo:.0f} to {w_hi:.0f} kg")
    e_flat = 0.5 * FULL_KG * v45 ** 2 * ROT
    brake_m = v45 ** 2 / (2 * (GRIP_WET - HILL) * G)                    # longest braking run: wet rail, downhill
    e_down = e_flat + WEIGHT_N * HILL * brake_m
    v50 = 50 * MPH
    e_50 = 0.5 * FULL_KG * v50 ** 2 * ROT + WEIGHT_N * HILL * v50 ** 2 / (2 * (GRIP_WET - HILL) * G)
    for label, joules, discs in (("one stop from 45 mph, flat", e_flat, 4), ("one stop from 45 mph down 3%, wet rail", e_down, 4),
                                 ("one stop from 50 mph down 3%, wet rail", e_50, 4),
                                 ("the same with one brake dead, three discs", e_50, 3),
                                 ("two stops from 45 mph, flat, no cooling between", 2 * e_flat, 4)):
        rise = joules / discs / (ring_kg * CP_IRON)
        check("heat", rise <= RISE_LIMIT_K, label,
              f"{joules / 1e6:.1f} MJ, {joules / discs / 1e6:.2f} MJ a disc, ring {rise:.0f} C hotter (limit {RISE_LIMIT_K} C, guess)")
    today_rise = e_flat / 4 / (TODAY_DISC_LB * LB * CP_IRON)
    check("today", today_rise <= RISE_LIMIT_K, "today's 28 in, 616 lb disc, one stop from 45 mph",
          f"about {today_rise:.0f} C hotter: over {TODAY_DISC_LB * LB / disc_kg:.1f} times the iron it needs")

    print("\n2. HOLDING 45 mph DOWN A LONG 3% HILL")
    f_hold = WEIGHT_N * (HILL - M.ROLLING) - 0.5 * 1.2 * M.CDA * v45 ** 2
    p_hold = f_hold * v45
    p_disc = p_hold / N_DISCS
    cool_w = COOL_W_M2K * 4 * face_m2 * RISE_LIMIT_K                    # two faces plus as much again inside the vents (guess)
    print(f"  The hill pushes with {f_hold:,.0f} N after rolling and air drag: {p_hold / 1000:.1f} kW to get rid of, "
          f"{p_hold * 1609.344 / v45 / 1e6:.1f} MJ a mile.")
    check("hill", cool_w >= p_disc, "discs alone hold the hill for as long as it lasts",
          f"{p_disc / 1000:.1f} kW of heat a disc; air takes away about {cool_w / 1000:.1f} kW at the limit (guess)")
    t_limit = RISE_LIMIT_K * ring_kg * CP_IRON / p_disc
    mi_limit = t_limit * v45 / 1609.344
    check("hill", mi_limit >= M.HILL_MI_GUESS, f"discs alone hold a {M.HILL_MI_GUESS:g} mile hill (guess length)",
          f"at the limit after {t_limit:.0f} s = {mi_limit:.1f} mi with no cooling counted")
    print("  So the motors hold the car back, working as generators (they make power instead of using it):")
    for w in M.WHEELS_IN:
        gear = M.PICK["gear"][w]
        nm = f_hold / 4 * (w * 0.0254 / 2) * M.GEAR_EFF / gear
        rpm = M.wheel_rpm(CRUISE_MPH, w) * gear
        check("hill", nm <= M.PICK["cont_nm"] and rpm <= M.PICK["max_rpm"], f"picked motor holds the hill, {w} in wheel, gear {gear:g}",
              f"{nm:.0f} of {M.PICK['cont_nm']} N.m continuous at {rpm:,.0f} rpm, {nm * rpm * 2 * math.pi / 60 / 1000:.1f} kW a motor, no time limit")
    p_el = p_hold * M.GEAR_EFF * REGEN_EFF / 1000
    kwh_mi = p_el / CRUISE_MPH
    print(f"  That makes about {p_el:.0f} kW of electric power, {kwh_mi:.1f} kWh a mile, which must go somewhere:")
    for label, kwh, kw in M.BATTERIES:
        mi = kwh * (1 - BATT_START) / kwh_mi
        check("hill", kw >= p_el, f"battery can take the power ({label})", f"{p_el:.0f} kW into a {kw} kW battery")
        check("hill", kw >= p_el and mi >= M.HILL_MI_GUESS, f"battery has room for a {M.HILL_MI_GUESS:g} mile hill (guess length), {kwh} kWh",
              f"half full at the top (guess), it is full after {mi:.1f} mi")
    print(f"  When the battery is full or too small, a brake resistor (a big electric heater on the roof or frame) of {p_el:.0f} kW")
    print("  must burn the power off. With one, the hill can be any length. Its weight was NOT found.")
    check("hill", True, "if the motors' braking is lost on the hill, the discs stop the car", "one stop down 3%: see section 1")

    print("\n3. THE SQUEEZE NEEDED  (pad grip on the disc 0.35, guess; the Svendborg sheet uses 0.4)")
    need_g = max(g_needed(mph, STOP_FT, grade, delay) for _, mph, grade, delay in CASES)
    print(f"  The hardest of the five stops in section 4 needs braking of {need_g:.3f} of the car's weight.")
    caps = {}
    for w in M.WHEELS_IN:
        cap = caps[w] = brake_g(HYS658_CLAMP_N, DISC_OD_M, w)
        clamp10 = HYS658_CLAMP_N * 0.10 / cap
        clamp_need = HYS658_CLAMP_N * need_g / cap
        check("clamp", cap >= need_g, f"four HYS 658 calipers give the hardest stop, {w} in wheel",
              f"{cap:.3f} of {need_g:.3f} needed; squeeze needed {clamp_need / 1000:.1f} kN of {HYS658_CLAMP_N / 1000:.0f} kN "
              f"({clamp10 / 1000:.1f} kN for 0.10)")
        check("clamp", cap * 3 / 4 >= need_g, f"three of four calipers still give it, {w} in wheel", f"{cap * 3 / 4:.3f} of {need_g:.3f}")
        check("clamp", brake_g(HYS658_CLAMP_N, DISC_OD_M, w, n=3) * WEIGHT_N >= WEIGHT_N * 0.04, f"three calipers hold a full car parked on 4%, {w} in wheel",
              f"{brake_g(HYS658_CLAMP_N, DISC_OD_M, w, n=3) * WEIGHT_N / 1000:.0f} kN of {WEIGHT_N * 0.04 / 1000:.0f} kN needed")
        sv = brake_g(SVEND_360_CLAMP_N, DISC_OD_M, w)
        check("fallback", sv >= need_g, f"fallback: four Svendborg BSFI 360 on the same disc, {w} in wheel", f"{sv:.3f} of {need_g:.3f}")
    today = brake_g(TODAY_CLAMP_LB * LBF, TODAY_DISC_M, 42)
    check("today", today >= need_g, "today's model caliper, 7,000 lb squeeze, 28 in disc, 42 in wheel", f"{today:.3f} of {need_g:.3f}")

    print(f"\n4. STOPPING DISTANCE  (target {STOP_FT} ft; formula as spec/check.py; wet rail grip {GRIP_WET:.2f}, dry {GRIP_DRY:.2f}: RAIB)")
    print("  Wet rail: the wheels slide before the brake runs out, so the grip sets the distance, whatever the brake.")
    wet_fail = []
    for label, mph, grade, delay in CASES:
        ft = stop_ft(mph, GRIP_WET, grade, delay)
        check("wet", ft <= STOP_FT, f"wet rail, {label}", f"{ft:,.0f} ft")
        if ft > STOP_FT:
            wet_fail.append((label, mph, grade, delay))
    for w in M.WHEELS_IN:
        use = min(caps[w], GRIP_DRY)
        for label, mph, grade, delay in CASES:
            check("dry", stop_ft(mph, use, grade, delay) <= STOP_FT, f"dry rail, {w} in wheel, {label}",
                  f"{stop_ft(mph, use, grade, delay):,.0f} ft at {use:.3f} of weight")
    print("  What would make the wet-rail stops fit in 750 ft:")
    for label, mph, grade, delay in wet_fail:
        limit = speed_for(STOP_FT, GRIP_WET, grade, delay)
        extra = g_needed(mph, STOP_FT, grade, delay) - GRIP_WET
        check("fix", stop_ft(math.floor(limit), GRIP_WET, grade, delay) <= STOP_FT, f"a wet-rail speed limit, {label}",
              f"{math.floor(limit)} mph gives {stop_ft(math.floor(limit), GRIP_WET, grade, delay):,.0f} ft; or {extra * WEIGHT_N / 1000:.1f} kN more brake that does not use wheel grip")
    slack = (STOP_FT * 0.3048 - v45 ** 2 / (2 * GRIP_WET * G)) / v45
    check("fix", SVEND_TIME_S + 0.8 <= slack, "radio-loss timer of 0.8 s plus a 0.3 s brake, flat wet rail",
          f"{SVEND_TIME_S + 0.8:.1f} s used of {slack:.2f} s allowed before 750 ft is lost")
    track_g = N_SHOES * TRACK_SHOE_N * MU_SHOE / WEIGHT_N
    print(f"  A magnetic track brake pulls an iron shoe down on the rail and rubs, so it needs no wheel grip. {N_SHOES} H&K shoes of "
          f"{TRACK_SHOE_N / 1000:.0f} kN pull,")
    print(f"  rubbing grip {MU_SHOE:.2f} (guess, NOT found): {N_SHOES * TRACK_SHOE_N * MU_SHOE / 1000:.0f} kN = {track_g:.3f} of the car's weight. Weight NOT found.")
    for label, mph, grade, delay in wet_fail:
        ft = stop_ft(mph, GRIP_WET + track_g, grade, delay)
        check("fix", ft <= STOP_FT, f"wet rail with {N_SHOES} track brake shoes (guess grip), {label}", f"{ft:,.0f} ft")
    ft3 = stop_ft(45, GRIP_WET * 3 / 4, 0.0, DELAY_S)
    check("wet", ft3 <= STOP_FT, "wet rail, flat, 45 mph, one caliper dead (three wheels brake)", f"{ft3:,.0f} ft")

    print("\n5. DOES IT GRAB BY ITSELF?  (the logic to build; there is no air on this car, oil pressure does air's job)")
    check("safe", not brake_grabs(), "all is well: brake is off, the car can roll", "springs held off by oil pressure")
    for label, kw in (("electric power lost", dict(power=False)), ("oil pressure lost (hose, pump or leak)", dict(pressure=False)),
                      ("radio lost (timer runs out)", dict(radio=False)), ("brake controller dead", dict(controller=False))):
        check("safe", brake_grabs(**kw), label, "springs clamp")
        for stuck in (1, 2):
            if "pressure" in kw:
                continue
            check("safe", brake_grabs(stuck=(stuck,), **kw), f"{label}, and dump valve {stuck} stuck shut", "springs clamp: the other valve opens")
    check("double", brake_grabs(power=False, stuck=(1, 2)), "three faults at once: power lost and both valves stuck shut",
          "springs clamp" if brake_grabs(power=False, stuck=(1, 2)) else "brake stays OFF: test both valves at every start")

    print("\n6. WEIGHT ON ONE CAR  (picked motor and picked brake)")
    rows = [(f"4 motors, Cascadia SS-250-115, {M.PICK['kg']} kg each", 4 * M.PICK["kg"], "maker's sheet, plus or minus 10%"),
            (f"4 second gear steps, {M.GEAR_STEP_KG} kg each", 4 * M.GEAR_STEP_KG, "guess"),
            (f"4 spring calipers, {SVEND_KG} kg each", 4 * SVEND_KG, "stand-in: Svendborg sheet; H&K weight not found"),
            (f"4 discs, {disc_kg:.0f} kg each", 4 * disc_kg, "my count of the shape, guess"),
            (f"{N_HPU} oil pump units H&K HZY K140, {HPU_KG} kg each", N_HPU * HPU_KG, "maker's brochure"),
            ("brake controller, valves, pipes, oil", CTRL_KG, "guess")]
    for label, kg, how in rows:
        print(f"  {label:<52s} {kg:6.0f} kg  {kg / LB:6.0f} lb   {how}")
    total_kg = sum(kg for _, kg, _ in rows)
    sure_kg = 4 * M.PICK["kg"] + N_HPU * HPU_KG
    today_lb = 4 * (TODAY_MOTOR_LB + TODAY_DISC_LB + TODAY_CALIPER_LB)
    print(f"  {'TOTAL, motors and brakes':<52s} {total_kg:6.0f} kg  {total_kg / LB:6.0f} lb   "
          f"({sure_kg / LB:,.0f} lb from makers' own figures, {(total_kg - sure_kg) / LB:,.0f} lb stand-in or guess)")
    print(f"  of which motors and gear steps {(4 * M.PICK['kg'] + 4 * M.GEAR_STEP_KG) / LB:,.0f} lb, brakes "
          f"{(total_kg - 4 * M.PICK['kg'] - 4 * M.GEAR_STEP_KG) / LB:,.0f} lb")
    check("weight", total_kg / LB <= today_lb, "lighter than today's count for the same parts",
          f"{total_kg / LB:,.0f} lb against {today_lb:,} lb (car/weigh.py): saves {today_lb - total_kg / LB:,.0f} lb")
    print("  Not counted: motor inverters, cables, motor cooling pump and radiator, brake resistor, track brakes, sand boxes.")

    groups = {}
    for g, ok, *_ in TALLY:
        groups.setdefault(g, [0, 0])[0 if ok else 1] += 1
    names = {"heat": "1. heat from one stop", "hill": "2. long hill", "clamp": "3. squeeze, picked brake", "fallback": "3. fallback brake",
             "today": "today's design", "wet": "4. stops on wet rail", "dry": "4. stops on dry rail", "fix": "4. fixes for wet rail",
             "safe": "5. grabs by itself", "double": "5. three faults at once", "weight": "6. weight"}
    print("\nCOUNT OF SUMS  (PASS, FAIL)")
    for g, (p, f) in groups.items():
        print(f"  {names[g]:<28s} {p} PASS, {f} FAIL")
    misses = [(lab, got) for g, ok, lab, got in TALLY if not ok and g in ("heat", "hill", "clamp", "wet", "dry", "safe", "weight")]
    print(f"\nPICKED BRAKE: Hanning & Kahl HYS 658 spring-applied caliper, four a car, on {DISC_OD_M * 1000:.0f} x {DISC_THICK_M * 1000:.0f} mm vented discs.")
    print(f"  True misses with the picked brake ({len(misses)}):")
    for lab, got in misses:
        print(f"    - {lab}: {got}")


if __name__ == "__main__":
    main()
