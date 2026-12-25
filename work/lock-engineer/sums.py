"""The smaller sums: reach up and down, opening, cold and ice, power through the lock, the way the pull goes, and rescue.

Run: python3 work/lock-engineer/sums.py      runs in a second. "guess" marks what I could not look up.
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import join as J                                # noqa: E402
import lock as K                                # noqa: E402

MPA = 145.04                                    # psi per MPa


def reach():
    print("REACH, up and down (sideways and angle are in join.py)")
    can = K.LIP_OUT - K.PEG_HALF
    need = K.HEIGHT_NEED_6040
    print(f"  Locks can meet {K.HEIGHT_GAP} in apart in height (one car empty on new wheels, one full on worn ones), and {K.HEIGHT_NEED} in with dips, humps and the 53 ft car, or {need} in with a full box loaded 60/40 (work/car-engineer/long53/report.md).")
    print(f"  The guide lip takes in {can:.2f} in up or down: {'PASS' if can >= need else 'MISS'}")
    k, mu = 100.0, 0.3                                                          # lb per in at the face, neck support spring (guess)
    lift = need / 2 * k
    push = lift * (1 + mu) / (1 - mu)
    print(f"  Lifting one nose and pressing the other down takes {push:,.0f} lb of push on the 45 degree lip; a creeping car may push 1,000 lb (creep_push_lb). In motion: height.py.")
    print(f"  Tilt: the neck needs {K.TILT} degrees; the bearing turns {K.BEAR['tilt']:.0f} (maker's sheet) and nothing touches at {K.TILT} (clash.py).")
    return can >= need


def lean():
    """Does a 50,000 lb pull or push on a tilted neck lift the end wheels of a bare car?"""
    print("\nLEAN ON THE CAR (neck tilted, bare car)")
    rows = [r for r in csv.reader(open(os.path.join(HERE, "load_table.csv"), encoding="utf-8")) if len(r) > 3]
    worst = max(max(float(r[1]), float(r[2])) for r in rows if r[3] in ("normal running", "towing", "joining", "emergency stop, brakes matched to load"))
    car, pull = 31445.0, 50000.0                                                # lb, spec/numbers.json car_lb
    axle, arm = car / 2, (K.Y_PIVOT + 168) / 336                                # lb on one axle; the pull acts at the pivot, outside the axles
    up = pull * math.sin(math.radians(K.TILT))
    print(f"  At {K.TILT} degrees a {pull:,.0f} lb pull leans {up:,.0f} lb. A pull lifts the LOWER of two cars, a push lifts the HIGHER one. The bare car is the higher one beside a full car, so a pull presses it down and a push lifts it.")
    left = axle - up * arm
    print(f"  Lifted at one end, the near axle of a {car:,.0f} lb car keeps {left:,.0f} of its {axle:,.0f} lb ({left / axle:.0%}): the wheels stay down. They would lift at {axle / arm / math.sin(math.radians(K.TILT)):,.0f} lb.")
    keep, least = 0.51, 0.10                                                    # share of wheel load kept in the worst class 4 dip or twist, and the least the car engineer allows: work/car-engineer/report.md, ride.py
    lim = lambda deg: (keep - least) * axle / arm / math.sin(math.radians(deg))
    print(f"  But bouncing through a dip at 45 mph a wheel already drops to {keep:.0%} of its load, and the car engineer wants {least:.0%} always left. That leaves room for {lim(K.TILT):,.0f} lb at {K.TILT} degrees and {lim(7.0):,.0f} at 7.0.")
    side = math.sin(math.radians(6.8 + math.degrees(2 * 1.4 / (2 * K.ARM))))    # swing on a 300 ft curve with loose play, as in loads.py
    curve = (0.4 * axle + 5000) / arm / (side + 0.4 * math.sin(math.radians(K.TILT)))
    print(f"  On a 300 ft curve at walking pace, the side-force limit (loads.py) allows {curve:,.0f} lb with the neck tilted {K.TILT} degrees the lifting way.")
    print(f"LEAN: 50,000 lb does not lift the wheels of a standing bare car, but the limit with the neck at {K.TILT} degrees in motion should be {math.floor(min(lim(K.TILT), curve) / 1000) * 1000:,.0f} lb. Planned running, towing and joining peak at {worst:,.0f} lb (loads.py): {'PASS' if min(lim(K.TILT), curve) > worst else 'MISS'}")


def opening():
    print("\nOPENING (friction at the hook plates, by hand sum; release.py runs it in motion)")
    mu, eff = 0.12, 0.88
    per_lb = 2 * mu * (K.PIN_R + 0.5 * K.LINK_PIN_R + 0.5 * K.BAR_R) / 12        # both plates
    spring = 2 * K.SPRING_OPEN
    servo = J.SERVO_TQ / 12
    print(f"  Twist needed: {spring:.0f} lb-ft for the two closing springs plus {per_lb:.4f} lb-ft for each lb of pull. One servo gives {servo:.0f} lb-ft at its slowest, both {2 * servo:.0f}.")
    print(f"  So one servo turns both hooks under up to {(servo - spring) / per_lb:,.0f} lb of pull, two servos under {(2 * servo - spring) / per_lb:,.0f} lb.")
    for pull in (0, 5000):
        print(f"  Side lever, {pull:,} lb of pull: {(spring + per_lb * pull) / (2 * 2.0 * eff):.0f} lb on a 24 in lever")
    print(f"  Servo: 48 V, 750 W, 2.39 N-m steady, 7.17 N-m for a moment, 171 to 1 gears, 75% through (guess): {servo:.0f} lb-ft, {J.SERVO_DEG_S:.0f} degrees a second.")
    return servo


def cold(servo):
    print("\nCOLD, 20 below zero F (-29 C)")
    t = 1.527 * math.log(29) + 2.096                                            # MPa, https://www.mdpi.com/2073-4441/14/24/4079/html
    print(f"  Ice at -29 C crushes at {t:.1f} MPa = {t * MPA:,.0f} psi, so a sheet of ice across the 25 sq in of face lands would not crush. The lock leaves room for it: "
          f"{K.PLAY + 0.05:.2f} in of play against 0.24 in (3 mm on each face).")
    snow = 0.26 * MPA                                                           # psi, hardest packed snow tested, 500 kg/m3: https://www.cambridge.org/core/product/D592A1275EF0FBFA1F1754ACBF2AB0A8/core-reader
    w, h, land = 1.0, 0.12, 25.0
    squeeze = 2 * snow * (0.75 + w / (4 * h)) * land
    tip, side = 2.2 * 2 * K.PEG_HALF, 2 * (6.5 + 2 * K.PEG_HALF) * K.PEG_LEN
    cup = 9 * snow * tip + 0.3 * snow * side
    print(f"  Packed snow (shear strength {snow:.0f} psi, the hardest tested) left on the faces: {squeeze:,.0f} lb squeezes it to {h} in between 1 in wide lands.")
    print(f"  A cup rammed full of it: {cup:,.0f} lb to push the peg in. A 1 mph join pushes 11,161 lb or more (join.py, two bare cars); the motors alone only 4,000. So it goes in on the bump, or on a second try.")
    ring = 2 * math.pi * ((K.BOSS_R - 0.04) ** 2 - K.PIN_R ** 2)
    grip = 0.57 * MPA                                                           # psi, ice on metal at -25 C: https://www.mdpi.com/2226-4310/9/10/589
    stuck = (grip * ring * 1.25 + grip * 10.0 * 3.5) / 12
    print(f"  Hook plate frozen to its bosses, plus 10 sq in of ice bridging to the walls (guess): {stuck:.0f} lb-ft to crack it loose, and {stuck + K.SPRING_OPEN:.0f} with the spring. One servo gives {servo:.0f}: {'PASS' if servo > stuck + K.SPRING_OPEN else 'MISS'}")
    print(f"  Side lever on a hook frozen that hard: {(stuck + K.SPRING_OPEN) / (2 * 2.0 * 0.88):.0f} lb of pull on the 24 in lever. Heavy for one person.")
    area, dt = 6.5 * 0.0929, 31.0                                               # m2 of nose skin, degrees C above -29 to reach +2
    mass = 260 * 0.4536
    print(f"  Heater: {15 * area * dt:.0f} W holds the nose just above freezing in still air, {25 * area * dt:.0f} W in wind (heat loss 15 and 25 W per m2 and degree, guess). Warming it from cold takes {mass * 0.46 * dt / 3600:.2f} kWh, so half an hour at 1 kW.")
    print("  Not proven on paper: grease in the ring spring (its maker's range stops at -20 C, https://machinedesign.com/archive/article/21812581/friction-springs-put-a-damper-on-things), the servo's own cold rating, and real wind-packed snow.")
    return cup, stuck


def power():
    print("\nPOWER THROUGH THE LOCK")
    need, volts, amps = 93.0, 800.0, 200.0                                      # kW, the engine it stands in for: work/car-engineer/report.md
    print(f"  Two power pins, {volts:.0f} V and {amps:.0f} A: {volts * amps / 1000:.0f} kW. A dead car's engine and generator made {need:.0f} kW ({need * 1000 / volts:.0f} A): {'PASS' if volts * amps / 1000 >= need else 'MISS'}. It carries one dead car's power at a time, not the whole string's.")
    heat = 2 * amps ** 2 * 150e-6
    print(f"  Heat in the two contacts at {amps:.0f} A: {heat:.0f} W, at 150 millionths of an ohm each (guess).")
    short = 0.6
    ms = short / 17.6 * 1000
    print(f"  Two short pilot pins part {short} in before the power pins. At 1 mph that is {ms:.0f} thousandths of a second's warning. A 20 ms contactor (a heavy switch, guess) is open by then: {'PASS' if ms > 20 else 'MISS'}")
    roll = 0.002 * K.FULL_LB
    print(f"  Towing one dead full car: {roll:.0f} lb on the flat, {roll + 0.03 * K.FULL_LB:,.0f} lb up 3%. The lock carries that by pull alone, so the wires only have to run brakes, computer, lights and lock.")


def path():
    print("\nTHE WAY THE PULL GOES")
    print("  Pull: other car's hook > link > hook plate > main pin > nose > neck rod > pivot pin > pull rod > ring spring > housing > 8 bolts > plate at y = 200 > the car's two side beams.")
    area, length, e = 2 * 21.0, 400.0, 29e6                                     # sq in, both side beams: work/car-engineer/car.py beam_section
    give = 50000 * length / (area * e)
    play = 0.2                                                                  # in, loose play of a corner lock in the box's corner casting (guess)
    box = 15.0                                                     # sq in of steel along a container's floor rails (guess)
    print(f"  At 50,000 lb the side beams ({area:.0f} sq in together) stretch {give:.3f} in end to end. The box's corner locks have about {play} in of play (guess), so they don't come up tight and the box carries none of it.")
    share = box / (box + area)
    print(f"  If the corners were jammed tight instead, the box would take {50000 * share:,.0f} lb of the 50,000 (its floor rails about {box:.0f} sq in, guess), under its 1 g lengthwise rating for a full box (guess).")
    return give < play


def adapter_lb():
    """Our nose with its hook, springs and hand lever, on a tongue shaped like an ordinary coupler's knuckle (the tongue is a guess at the shape)."""
    return sum(w for _, g, w in K.parts() if g in ("nose", "lock")) + math.pi / 4 * 5.0 ** 2 * 16 * K.STEEL * 0.8 + 12


def rescue():
    print("\nRESCUE")
    total = adapter_lb()
    print(f"  Adapter: our nose with its hook, springs and hand lever on a tongue shaped like an ordinary coupler's knuckle (guess at the shape): {total:.0f} lb.")
    print("  Too heavy to lift by hand, so it is hung on the locomotive with the shop hoist, in the yard, with nothing in front of it. One at each hub. No car carries one.")
    lo, hi = 31.5, 34.5                                                         # in, locomotive and car coupler height: https://www.law.cornell.edu/cfr/text/49/231.31
    worst = max(hi - (K.Z_FULL - 1.0), 35.5 - lo)
    print(f"  A locomotive's coupler sits {lo} to {hi} in up. Our lock sits {K.Z_FULL - 1.0:.1f} to 35.5. Worst step {worst:.1f} in, the guide lip takes {K.LIP_OUT - K.PEG_HALF:.2f}: {'PASS' if worst < K.LIP_OUT - K.PEG_HALF else 'MISS'}")
    ten = 10 * K.FULL_LB * (0.03 + 0.002)
    print(f"  Pull for ten dead full cars up 3%: {ten:,.0f} lb, under the 50,000 lb the lock works at. One: {ten / 10:,.0f} lb.")
    print("  Brakes: springs hold a dead car's brakes on. The locomotive's 74 V supply (guess) feeds a small box that holds them off through the lock's data pins; lose the locomotive, the air pipe or the lock, and they clamp.")
    return total


def main():
    a = reach()
    lean()
    servo = opening()
    cold(servo)
    power()
    b = path()
    rescue()
    print(f"\nSUMS: up-and-down reach {'PASS' if a else 'MISS'}, pull stays out of the box {'PASS' if b else 'MISS'}")


if __name__ == "__main__":
    main()
