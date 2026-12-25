"""Does it stop, and do the brakes grab by themselves? Run: python3 work/car-engineer/brakes.py      (plain Python 3)

Same stopping formula as spec/check.py for the wheel brakes, checked against a step-by-step run that can also add track brakes.
The caliper, the heat method and the fail-safe logic are the car-motors-brakes helper's (work/helpers/car-motors-brakes/brakes.py), run again here for the final car.
Wheel brakes can never pull harder than the wheels grip the rail, so on wet rail the grip sets the distance, whatever the brake or the weight.
"""
import itertools
import math

import car

G, LB, MPH, FT = 9.81, 0.45359237, 0.44704, 0.3048
FULL_LB = 38000 + 67200                       # the 38,000 lb goal, heavier than weigh.py says, so the answers hold if weight creeps up
HEAVY_LB = 38000 + 79366
WET, DRY, LEAVES = 0.10, 0.20, 0.03           # share of the weight. UK accident investigators' report on slippery rail, para 9: https://www.era.europa.eu/system/files/2023-08/070108_R252006_Prt.pdf
TARGET = 750                                  # ft
HK = "https://railway-news.com/download/brakes-with-a-system-hanning-kahl/"
CLAMP = 66000                                 # N, Hanning & Kahl HYS 658, "up to 66 kN": HK
PAD = 0.35                                    # pad grip on the disc, hot or wet (guess)
SHOE = 70000                                  # N pull onto the rail of one 1 m track brake (Hanning & Kahl HS 70): HK
RUB = dict(low=0.07, likely=0.10, high=0.15)  # how hard a track brake's iron rubs on wet rail (guess; no page found that gives it)
DROP_S = 0.7                                  # s more than the wheel brakes for the track brakes to drop 6 1/2 in and bite (guess)
IRON_J, HOT = 460, 300                        # J per kg per degree C, engineeringtoolbox.com/specific-heat-metals-d_152.html; how much hotter a disc may get (guess)
CASES = [("flat, 45 mph", 45, 0.0, 0.3), ("down 3%, 45 mph", 45, 0.03, 0.3), ("flat, 50 mph catch-up", 50, 0.0, 0.3), ("flat, 45 mph, brake slow by 1.5 s", 45, 0.0, 1.5),
         ("down 3%, 45 mph, brake slow by 1.5 s", 45, 0.03, 1.5)]


def stop_ft(mph, grip, hill, delay):
    v = mph * MPH
    return (v * v / (2 * (grip - hill) * G) + delay * v) / FT if grip > hill else math.inf


def run_ft(mph, grip, hill, delay, lb=FULL_LB, shoes=0, rub=0.0, dt=0.002):
    """Step by step: nothing happens for `delay`, then the wheels bite, then the track brakes."""
    v, x, t, m = mph * MPH, 0.0, 0.0, lb * LB
    while v > 0:
        a = -hill * G
        if t >= delay:
            a += grip * G
        if t >= delay + DROP_S:
            a += shoes * SHOE * rub / m
        if t < delay:
            a = 0.0                            # the drive motors hold the speed until the brakes come on, as in spec/check.py
        if a <= 0 and t > delay + DROP_S:
            return math.inf
        v -= a * dt
        x += max(v, 0) * dt
        t += dt
    return x / FT


def top_speed(grip, hill, delay, shoes=0, rub=0.0):
    mph = 1
    while run_ft(mph + 1, grip, hill, delay, shoes=shoes, rub=rub, dt=0.01) <= TARGET:
        mph += 1
        if mph > 80:
            break
    return mph


def caliper_g(n=4, lb=FULL_LB):
    r = (car.DISC["od"] - car.DISC["pad"]) / 2
    return n * 2 * PAD * CLAMP * r / (car.R * 0.0254) / (lb * LB * G)


def heat(mph, hill, grip, lb=FULL_LB, discs=4):
    v, kg = mph * MPH, lb * LB
    joules = 0.5 * kg * v * v * 1.035 + kg * G * hill * v * v / (2 * (grip - hill) * G)      # 3.5% for spinning parts (guess)
    return joules / discs / (car.disc_kg()[1] * IRON_J)


def grabs(power, oil, radio, computer, stuck):
    """Springs squeeze the pads. Oil holds them off. Two dump valves in line: each needs current to stay shut, and either one lets the oil out."""
    current = power and radio and computer
    held_off = oil and all(current or i in stuck for i in (1, 2))
    return not held_off


def report():
    ok_all, miss = [], []

    def line(ok, label, got, count=True):
        if count:
            ok_all.append(ok)
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<70s} {got}")

    print(f"STOPPING  (full car, {FULL_LB:,} lb, wet rail grip {WET}, target {TARGET} ft)")
    chk = run_ft(45, WET, 0, .3)
    print(f"  Check: formula {stop_ft(45, WET, 0, .3):.0f} ft, step by step {chk:.0f} ft ({'PASS' if abs(chk - stop_ft(45, WET, 0, .3)) < 3 else 'FAIL'})\n")
    print(f"  {'Case':<40s}{'wheel brakes only':>19s}{'plus 4 track brakes: ' + ', '.join(f'grip {v}' for v in RUB.values()):>62s}")
    worst = 0
    for nm, mph, hill, delay in CASES:
        base = stop_ft(mph, WET, hill, delay)
        tr = [run_ft(mph, WET, hill, delay, shoes=4, rub=v) for v in RUB.values()]
        worst = max(worst, tr[0])
        miss.append((nm, base))
        print(f"  {nm:<40s}{base:>9,.0f} ft {'PASS' if base <= TARGET else 'FAIL'}   " + "".join(f"{t:>12,.0f} ft {'PASS' if t <= TARGET else 'FAIL'}" for t in tr))
    need = next(r / 1000 for r in range(1, 200) if run_ft(45, WET, .03, 1.5, shoes=4, rub=r / 1000, dt=.01) <= TARGET)
    print(f"  The hardest case fits as long as the track brakes rub with a grip of {need:.3f} or more. That grip is a guess until it is tested on a rail.")
    print("  Without track brakes, the speed that fits 750 ft on wet rail: " + ", ".join(f"{nm.replace(', 45 mph', '')} {top_speed(WET, h, d)} mph" for nm, _, h, d in CASES[1:]))
    same = {}
    for k in ("low", "likely"):
        x = run_ft(45, WET, .03, 1.5, shoes=4, rub=RUB[k]) * FT - 1.5 * 45 * MPH
        same[k] = (45 * MPH) ** 2 / (2 * G * x) + .03
    print(f"  In spec/check.py's formula the track brakes are worth a brake_g of {same['likely']:.3f} (low {same['low']:.3f}) instead of {WET:.2f}")
    print("\nWORSE DAYS")
    n3 = run_ft(45, WET * .75, 0, .3)
    line(n3 <= TARGET, "one wheel brake dead, flat, wheel brakes only", f"{n3:,.0f} ft", False)
    n3 = [run_ft(45, WET * .75, 0.03, .3, shoes=4, rub=RUB[k]) for k in ("likely", "low")]
    line(n3[1] <= TARGET, "one wheel brake dead, down 3%, with track brakes at likely and low grip", f"{n3[0]:,.0f} and {n3[1]:,.0f} ft", False)
    lv = [run_ft(45, LEAVES, 0, .3), run_ft(45, LEAVES, 0, .3, shoes=4, rub=RUB["likely"])]
    line(lv[1] <= TARGET, f"wet leaves (grip {LEAVES}), flat: wheel brakes only {lv[0]:,.0f} ft; with track brakes", f"{lv[1]:,.0f} ft; {top_speed(LEAVES, 0, .3, 4, RUB['likely'])} mph fits 750 ft", False)
    lv = run_ft(45, LEAVES, .03, .3, shoes=4, rub=RUB["likely"])
    line(lv <= TARGET, "wet leaves, down 3%, with track brakes", f"{lv:,.0f} ft; {top_speed(LEAVES, .03, .3, 4, RUB['likely'])} mph fits 750 ft", False)
    hv = run_ft(45, WET, .03, 1.5, lb=HEAVY_LB, shoes=4, rub=RUB["likely"])
    line(hv <= TARGET, "79,366 lb box, down 3%, slow brake, with track brakes", f"{hv:,.0f} ft")
    print("\nTHE WHEEL BRAKES  (Hanning & Kahl HYS 658: springs squeeze, oil lets go; one on each wheel, 520 x 75 mm discs)")
    dry = max(run_ft(m_, min(DRY, caliper_g()), h, d) for _, m_, h, d in CASES)
    line(dry <= TARGET, "dry rail, hardest of the five cases, wheel brakes only", f"{dry:,.0f} ft (the brakes give {caliper_g():.2f} of the weight; dry rail would take {DRY:.2f})")
    line(caliper_g(3) >= WET, "three calipers still use all the grip of wet rail", f"{caliper_g(3):.2f} against {WET}")
    line(caliper_g(3, HEAVY_LB) >= .04, "three calipers hold a parked car with the heaviest box on a 4% hill", f"{caliper_g(3, HEAVY_LB):.2f} against 0.04")
    for nm, a in (("one stop from 45 mph, flat", (45, 0, WET)), ("one stop from 50 mph down 3%, wet", (50, .03, WET)), ("the same with one brake dead", (50, .03, WET, FULL_LB, 3)), ("the same with the heaviest box, four brakes", (50, .03, WET, HEAVY_LB, 4))):
        line(heat(*a) <= HOT, f"disc heat, {nm}", f"{heat(*a):.0f} C hotter, {HOT} allowed (guess)")
    v = 45 * MPH
    push = FULL_LB * LB * G * (.03 - .002) - .5 * 1.2 * 8 * v * v
    miles = HOT * car.disc_kg()[1] * IRON_J / (push * v / 4) * v / 1609.344
    print(f"        Holding 45 mph down a long 3% hill on the discs alone would overheat them after {miles:.1f} miles, so the motors hold the car back instead (motors.py)")
    print("\nDO THEY GRAB BY THEMSELVES?  (every mix of faults, on the brake's logic; a real brake must still be tested)")
    good = True
    for power, oil, radio, comp in itertools.product((1, 0), repeat=4):
        for stuck in ((), (1,), (2,)):
            want = not (power and oil and radio and comp)
            good &= grabs(power, oil, radio, comp, stuck) == want
    line(good, "power, oil, radio or computer lost, alone or together, even with one valve stuck", "brakes on in all 45 mixes, off only when all is well")
    line(grabs(0, 1, 1, 1, (1, 2)), "power lost and BOTH valves stuck", "brakes stay off: so test each valve at every start, and never leave on one valve", False)
    print("        The track brakes do need power. Their own 24 volt battery feeds them, so losing the main battery doesn't lose them.")
    flat = miss[0][1]
    print("\nDONE WHEN")
    print(f"  {'PASS' if flat <= TARGET else 'FAIL'}  Stops within 750 ft from 45 mph on wet rail: {flat:,.0f} ft on flat track with the wheel brakes alone")
    print(f"  {'PASS' if worst <= TARGET else 'FAIL'}  The other cases, with four track brakes at the low guess of their grip: {worst:,.0f} ft at worst. With wheel brakes alone they all miss, by up to {max(m[1] for m in miss) - TARGET:,.0f} ft")
    print(f"  {'PASS' if all(ok_all) else 'FAIL'}  the brake, heat and self-grab sums. The FAIL lines under WORSE DAYS, and both valves stuck, are true misses")
    return dict(flat=flat, miss=miss, worst=worst, need=need, same=same, heavy=hv)


if __name__ == "__main__":
    report()
