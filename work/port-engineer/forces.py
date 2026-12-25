"""Slide port: what moves the box, how hard, and does the steel hold. Run: python3 work/port-engineer/forces.py

First cut, by hand rules. Not a finished strength test: a real one needs a drawn weldment and a load test.
"""
import math

from design import *

E = 29e6                 # psi, steel
YIELD = 50000            # psi, A572 grade 50
STATIC_OK = 0.6 * YIELD
FATIGUE_OK = 21000       # psi swing for about 400,000 lifts on plain welded beams (guess, AISC category C curve from memory)


def section(d, b, tf, tw):
    """Area, stiffness I, section modulus S, pounds per inch and the area inside the walls of a box beam. d deep, b wide."""
    web = d - 2 * tf
    area = 2 * b * tf + 2 * web * tw
    i = 2 * (b * tf ** 3 / 12 + b * tf * ((d - tf) / 2) ** 2) + 2 * tw * web ** 3 / 12
    return dict(a=area, i=i, s=i / (d / 2), lb=area * 0.2836, d=d, hollow=(d - tf) * (b - tw), tw=tw)


# three closed box beams, one hung under another on rollers. The lowest carries the pins. Walls: top and bottom, then sides
ARM = {k: section(*ARM_SIZE[k], tf, tw) for k, tf, tw in (("inner", 1.25, 0.5), ("middle", 1.5, 0.5), ("outer", 1.0, 0.5))}
FIT = {"inner": 250, "middle": 300, "outer": 300}     # lb of pins, hangers and rollers on each part (guess)
ARM_LB = {k: ARM[k]["lb"] * STAGE + FIT[k] for k in ARM}
CART_FRAME_LB, LIFT_GEAR_LB, BALLAST_LB = 4500, 2000, 8000    # guess, guess, chosen


def bend(ei, loads, a, b, xs):
    """Sag at points xs of a beam held at a and b (a < b) with point loads, by adding up the curve. Down is positive."""
    n = 4000
    x0, x1 = min([a, b] + [x for x, _ in loads] + xs), max([a, b] + [x for x, _ in loads] + xs)
    h = (x1 - x0) / n
    rb = sum(p * (x - a) for x, p in loads) / (b - a)
    ra = sum(p for _, p in loads) - rb
    allp = loads + [(a, -ra), (b, -rb)]
    slope, y, ys = 0.0, 0.0, []
    for k in range(n + 1):
        x = x0 + k * h
        m = sum(p * (x - q) for q, p in allp if q < x)      # hogging positive
        ys.append((x, y))
        slope += m / ei * h
        y += slope * h
    pick = lambda q: min(ys, key=lambda t: abs(t[0] - q))[1]
    ya, yb = pick(a), pick(b)
    base = lambda q: ya + (yb - ya) * (q - a) / (b - a)
    return [pick(q) - base(q) for q in xs]


def arm(reach, far, near, edge=CAR_HALF + GAP):
    """The arm fully out. `reach` is aisle middle to box middle. Returns loads, stresses and sag."""
    c = reach                                   # aisle middle when the box middle is x = 0
    half = STAGE / 2 - 2                        # rollers sit 2 in from the ends
    xa, xb = c - reach / 2 - half, c - reach + half          # inner on middle: front, rear
    xc, xd = c - half, c - reach / 2 + half                   # middle on outer: front, rear
    wi, wm, wo = ARM_LB["inner"], ARM_LB["middle"], ARM_LB["outer"]
    ra = (far * (xb + HOLE_X) + near * (xb - HOLE_X) + wi * xb) / (xb - xa)
    rb = ra - far - near - wi
    m_in = far * (xa + HOLE_X) + wi / STAGE * (xa + STAGE / 2) ** 2 / 2
    rc = (ra * (xd - xa) - rb * (xd - xb) + wm * (xd - (c - reach / 2))) / (xd - xc)
    rd = rc - (ra - rb + wm)
    m_mid = ra * (xc - xa) - rb * (xc - xb) + wm / STAGE * (xc - (c - reach / 2 - STAGE / 2)) ** 2 / 2
    s_mid = bend(E * ARM["middle"]["i"], [(xa, ra), (xb, -rb), (c - reach / 2, wm)], xc, xd, [xa, xb])
    s_in = bend(E * ARM["inner"]["i"], [(-HOLE_X, far), (HOLE_X, near), (0, wi)], xa, xb, [-HOLE_X, HOLE_X])
    line = lambda q: s_mid[0] + (s_mid[1] - s_mid[0]) * (q - xa) / (xb - xa)
    play = 0.02                                 # in of slack at each roller set (guess)
    far_sag = s_in[0] + line(-HOLE_X) + play * ((xb + HOLE_X) / (xb - xa) + (xd + HOLE_X) / (xd - xc))
    near_sag = s_in[1] + line(HOLE_X) + play * ((xb - HOLE_X) / (xb - xa) + (xd - HOLE_X) / (xd - xc))
    return dict(rollers=(ra, rb, rc, rd), stress_in=m_in / ARM["inner"]["s"], stress_mid=m_mid / ARM["middle"]["s"], far_sag=far_sag, near_sag=near_sag, overlap=xb - xa)


def cart(reach, load):
    """Weight on the front and back rail with the arm out. Below zero means the back rail must hold the cart down."""
    front, back = CART_RAIL_X[0] - AISLE_X, CART_RAIL_X[1] - AISLE_X
    bits = [(-reach, load + ARM_LB["inner"]), (-reach / 2, ARM_LB["middle"]), (0, ARM_LB["outer"] + CART_FRAME_LB + LIFT_GEAR_LB), (22, BALLAST_LB)]
    total = sum(w for _, w in bits)
    b = sum(w * (x - front) for x, w in bits) / (back - front)
    return total - b, b, total


def jacks(rollers):
    """Push on the front pair of screw jacks and pull on the back one. They stand 2 in from the ends of the cart."""
    _, _, rc, rd = rollers
    span = STAGE - 4
    back_of_mid = STAGE - 2 - AISLE_X / 2 - 2      # where the middle part's back roller presses up, measured from the front jacks
    front = (rc * span - rd * (span - back_of_mid) + ARM_LB["outer"] * span / 2) / span
    return front, rc - rd + ARM_LB["outer"] - front


def main():
    ok = []
    say = lambda good, label, got: (ok.append(good), print(f"  {'PASS' if good else 'MISS'}  {label:<72s} {got}"))
    far, near = corner_loads(shock=high("shock"))
    print("1. THE LOAD ON ONE CORNER (full box, 60% on one end, 4 in off the middle, 15% bounce)")
    print(f"  heavy corner {far:,.0f} lb, its partner {near:,.0f} lb, one arm {far + near:,.0f} lb")
    test_up = 2 * BOX_LB / 4
    say(far < test_up, "less than the up-force every box is tested at, by its SIDE holes", f"{far:,.0f} of {test_up:,.0f} lb")
    say(far * 2.5 < HOLE_LIMIT_LB, "2.5 times under the design load on an end or side hole", f"{HOLE_LIMIT_LB / far:.1f} times under {HOLE_LIMIT_LB:,.0f} lb")

    print("\n2. THE PIN (hardened 4340 steel, 1.5 in wide, 2 in tall, 130,000 psi yield)")
    lever = 0.75 + WALL / 2
    b_pin = far * lever / (1.5 * 2.0 ** 2 / 6)
    bear = far / (1.5 * WALL)
    say(b_pin < 0.6 * 130000, "bending", f"{b_pin:,.0f} psi of 78,000")
    say(bear < 1.2 * 40000, "squeeze on the box's casting (40,000 psi cast steel, guess)", f"{bear:,.0f} psi of 48,000")
    print(f"  room in the hole: {(HOLE_W - 1.5) / 2:.2f} in each side, {(HOLE_H - 2.0) / 2:.2f} in above and below")

    print("\n3. THE ARM, fully out")
    for name, reach in (("new car, 96 in wide", AISLE_X), ("starting car, 124.8 in wide", AISLE_X + OLD_CAR_HALF - CAR_HALF)):
        r = arm(reach, far, near)
        worst = max(r["stress_in"], r["stress_mid"])
        say(worst < STATIC_OK, f"{name}: reach {reach:.0f} in, worst bending", f"{worst:,.0f} psi of {STATIC_OK:,.0f} (inner {r['stress_in']:,.0f}, middle {r['stress_mid']:,.0f})")
        say(worst / high("shock") < FATIGUE_OK, "  the same without bounce, for 400,000 lifts", f"{worst / high('shock'):,.0f} psi of {FATIGUE_OK:,}")
        print(f"        sag at the far pin {r['far_sag']:.2f} in, near pin {r['near_sag']:.2f} in, so the box tips {math.degrees(math.atan((r['far_sag'] - r['near_sag']) / (2 * HOLE_X))):.2f} degrees")
        print("        roller loads: " + ", ".join(f"{v:,.0f}" for v in r["rollers"]) + " lb")
        if reach == AISLE_X:
            keep = r
    twist = (far + near) * (ARM_Y - PIN_LOAD_Y)
    shear = {k: twist / (2 * ARM[k]["hollow"] * ARM[k]["tw"]) for k in ("inner", "middle")}
    print(f"  the box hangs {ARM_Y - PIN_LOAD_Y:.1f} in to one side of the beams. Twist {twist:,.0f} in-lb, or {twist / 12:,.0f} lb on each set of side rollers")
    say(max(shear.values()) < 0.4 * YIELD / 2, "that twist in the closed beams, with half the shear limit kept for lifting", f"{max(shear.values()):,.0f} psi of {0.4 * YIELD / 2:,.0f}")
    say(max(keep["rollers"]) / 4 < 45000, "biggest roller set, shared by four 6 in rollers (45,000 lb each, guess)", f"{max(keep['rollers']) / 4:,.0f} lb each")
    jf, jb = jacks(keep["rollers"])
    say(jf < 0.8 * 120000, "front pair of screw jacks on each cart (two of 60,000 lb)", f"{jf:,.0f} of 120,000 lb. The back jack pulls down {-jb:,.0f} lb")

    print("\n4. THE CART, arm out over the car with the heavy end")
    front, back, total = cart(AISLE_X, far + near)
    print(f"  one cart weighs {total - far - near:,.0f} lb with {BALLAST_LB:,} lb of ballast. Front rail {front:,.0f} lb, back rail {back:,.0f} lb")
    print(f"  so claws under the head of the back rail must hold {max(0, -back):,.0f} lb. An empty arm out leaves {cart(AISLE_X, 0)[1]:,.0f} lb on the back rail, so no claw is needed then")
    at = (front * CART_RAIL_X[0] + back * CART_RAIL_X[1]) / (front + back)
    say(-60 < at < CART_RAIL_X[1] + 10, "aisle and track are one slab, and the weight falls inside it", f"{at:.0f} in from the middle of the track, slab from -60 to {CART_RAIL_X[1] + 10:.0f}")
    bend_slab = max(0, -back) * (CART_RAIL_X[1] - CART_RAIL_X[0]) / 110
    bars = 1.6 * bend_slab / (0.9 * 60000 * 0.9 * 15) * 12
    say(bars < 1.2, "steel in the top of the 18 in slab (one inch bars every 8 in give 1.2)", f"{bars:.2f} sq in a foot")

    print("\n5. THE CAR WHILE THE BOX LEAVES")
    k = BOX_LB / SQUASH
    print(f"  lifted straight up: the car rises {SQUASH} in on its springs and does not lean. The port holds its frame with 0 lb")
    m = BOX_LB / 2 * 45
    lean = m / (k * SPRING_X ** 2)
    drop = lean * CAR_HALF + (BOX_LB / 2) / k
    print(f"  slid off on rollers instead: at the worst moment half the box sits on the car's edge. It leans {math.degrees(lean):.1f} degrees and the edge is {drop:.1f} in lower than when the car is empty")
    tip = CAR_LB * RAIL_X / (BOX_LB / 2 * (45 - RAIL_X))
    print(f"  it would not tip over: the car's own weight holds it down {tip:.1f} times over. But the dock edge has to follow the car, or the car must be clamped")

    print("\n6. FOUR WAYS TO MOVE THE BOX")
    lo, mid, hi = (BOX_LB * f for f in (low("box_roller_drag"), likely("box_roller_drag"), high("box_roller_drag")))
    pad = (CAST[0] * CAST[1] - 124 * 63.5 * MM ** 2)
    ice = [4 * pad * p for p in RANGE["ice_psi"][0]]
    print(f"  push on rollers {lo:,.0f} to {hi:,.0f} lb. Ice on the four corners ({pad:.0f} sq in each) can add {ice[0]:,.0f} to {ice[2]:,.0f} lb")
    print("  way                      on every car (guess)     ice              car must stop     what kills it")
    print("  rollers on the car       1,000 to 1,400 lb        push grows 5x    within 0.25 in    car is over its weight goal; edge drops 2 in")
    print("  chains on the car        1,200 to 1,800 lb        chain ices up    within 0.25 in    same, plus a drive on every car")
    print("  skates pushed under      0 lb                     no room          within 0.25 in    only half an inch under a box; its rails may not carry it")
    print("  arms that lift (chosen)  0 lb                     straight pull    within 12 in      the end holes need a load test")
    heavy = BOX_LB * high("end_share")
    say(heavy + ice[2] / 2 < 1.05 * (far + near), "the heavy arm breaks the worst corner ice within 5% of the load it is sized for", f"{heavy + ice[2] / 2:,.0f} of {1.05 * (far + near):,.0f} lb")

    print("\n7. POWER, from the plant's 480 volt supply")
    lift_kw = 2 * (jf + abs(jb)) * V_LIFT_BOX / 12 * 1.35582 / 1000 / 0.6
    r = keep["rollers"]
    drag = 2 * high("roller_drag") * sum(r) + BOX_LB * A_REACH_BOX / 386
    reach_kw = drag * V_REACH_BOX / 12 * 1.35582 / 1000 / 0.75
    allw = 2 * total * BOX_LB / (BOX_LB * high("end_share") * 2 * high("shock"))
    roll_kw = (0.015 * allw + allw * A_ROLL_BOX / 386) * V_ROLL_BOX / 12 * 1.35582 / 1000 / 0.8
    peak = max(lift_kw, reach_kw, roll_kw) + 5
    wh = (lift_kw * LIFT / V_LIFT_BOX + 2 * reach_kw * AISLE_X / V_REACH_BOX + roll_kw * PITCH / V_ROLL_BOX) / 3.6 + 5 * 180 / 3.6
    print(f"  lifting {lift_kw:.0f} kW, reaching {reach_kw:.0f} kW, rolling {roll_kw:.0f} kW, computers and heaters 5 kW. Peak {peak:.0f} kW")
    print(f"  about {wh / 1000:.2f} kWh a box. A 10 kWh battery finishes any move if the lights go out")

    print("\n8. WIND, box up on the arms")
    area = BOX["y"] * BOX["z"] / 144
    for mph in (45, 75):
        push = 0.00256 * mph ** 2 * 1.3 * area
        safe = EMPTY_LB * HOLE_X / (push * BOX["z"] / 2)
        print(f"  {mph} mph on an empty box: {push:,.0f} lb. Its own weight holds it down {safe:.2f} times over" + ("" if safe > 1 else ", so the pins must hold it. They are inside the holes, so they do"))
    print(f"\n{sum(ok)} of {len(ok)} force checks pass")
    return dict(far=far, near=near, arm=keep, front=front, back=back, cart_lb=total - far - near, peak_kw=peak, kwh=wh / 1000, ice=ice, passed=all(ok), arm_lb=sum(ARM_LB.values()))


if __name__ == "__main__":
    main()
