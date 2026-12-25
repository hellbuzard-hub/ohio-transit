"""Rough weight and center of gravity of the car, counted from the part files in car/model.

Hand-built from the main shapes (small bolts, welds, wiring, pipes and fluids are one allowance line),
so treat the total as good to about 10%. Needs: pip install shapely
"""
import math
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union as U

LB = 0.036127  # lb per cubic inch per g/cm3
ST, IRON, GRAY, AL = 7.85, 7.10, 7.20, 2.68
rows = []


def add(name, n, lb, z):
    rows.append((name, n, lb, z))


def circ(x, y, r):
    return Point(x, y).buffer(r, 64)


# --- welded frame (frame.part.txt) ---
deck, half, tip, ax, az, belly, arch, pl, cap = 63, 175, 246, 138, 21, 16, 25, 0.25, 0.75
low, tlow = deck - 10, deck - 6.5
beam = Polygon([(-tip, tlow), (-half - 3, low), (half + 3, low), (tip, tlow), (tip, deck), (-tip, deck)])
void = Polygon([(-tip + .5, tlow + cap), (-half + 12, low + cap), (-half + 13, low + .5), (half - 13, low + .5),
                (half - 12, low + cap), (tip - .5, tlow + cap), (tip - .5, deck - cap), (-tip + .5, deck - cap)])
add("Deck beams", 2, (beam.area * 10 - void.area * 9.25) * ST * LB, beam.centroid.y)
side = box(-half, belly, half, low + .5)
for s in (1, -1):
    side = side.difference(U([circ(s * ax, az, arch), box(s * ax - arch, az - 12, s * ax + arch, az)]))
side = side.difference(box(-75, belly + 6, 75, low - 5))
inner = side.buffer(-pl)
add("Deep base sides", 2, (side.area * 7.25 - inner.area * (7.25 - 2 * pl)) * ST * LB, side.centroid.y)
tube = (6 * 6 - 5.25 ** 2) * 80 * ST * LB
add("Cross tubes, high", 12, tube, deck - 3)
add("Cross tubes, low", 6, tube, belly + 3.3)
add("End beams", 2, (9 * 6.4 - 8 * 5.4) * 80 * ST * LB, deck - 3.2)
ears = (13 * 9 + math.pi * 4.5 ** 2 - math.pi * 1.5 ** 2) * 2.5 * ST * LB
add("Pivot ears", 4, ears, az)
add("Spring seats, gussets, posts", 4, (10.7 * 11 * 1.5 + 2 * .5 * 20 + 2 * 7 * .5 * 7.5) * ST * LB, az + arch)
add("Box pads and lock wells", 4, (10 * 10 - math.pi * 2.3 ** 2) * 1.1 * ST * LB, deck)
add("Battery and tank rails, jack pads", 4, (3 * 28.7 * 4 + 7 * 8 * 1.05) * ST * LB, belly + 3)
add("Tow eyes", 2, 50 * 1.2 * ST * LB, deck - 9.5)
add("Deck plate, 3/16 in", 1, 79.6 * 356 * .1875 * ST * LB, deck)

# --- wheels and the four servo drives ---
r = 21
axle = [(0, 4), (22, 4), (24.5, 4.4), (36, 4.4), (37, 3.6), (48.2, 3.6), (52, 3.5)]
va = 2 * sum(math.pi / 3 * (x2 - x1) * (r1 * r1 + r1 * r2 + r2 * r2) for (x1, r1), (x2, r2) in zip(axle, axle[1:]))
wheel = Polygon([(25.6, 3), (33.4, 3), (33.4, 6), (31.4, 7), (29.6, 11), (30.3, r - 3.4), (32.4, r - 2.6), (32.4, r - .15),
                 (28.4, r + .05), (27.9, r + 1), (26.7, r + 1), (26.7, r - 2.6), (28.7, r - 3.7), (28, 11), (27.6, 7), (25.6, 6)])
wheel = wheel.intersection(box(0, 4.4, 60, 30))
add("Wheelsets, 42 in", 2, (va + 2 * 2 * math.pi * wheel.centroid.y * wheel.area) * ST * LB, az)
add("Brake discs", 4, (math.pi * ((14 ** 2 - 7.9 ** 2) * 4.3 + (7.9 ** 2 - 4 ** 2) * 5.6) - 20 * math.pi * .85 ** 2 * 5.6) * GRAY * LB, az)
add("Axle gears, 88 teeth", 4, (math.pi * (11 ** 2 - 3.5 ** 2) * 3.4 - math.pi * (9.3 ** 2 - 5.2 ** 2) * 2.0) * ST * LB, az)
add("Motor gears and shafts, 22 teeth", 4, math.pi * (2.75 ** 2 * 3.6 + 1.5 ** 2 * 2.8) * ST * LB, az + 13.75)
case = U([circ(0, 0, 12.6), circ(0, 13.75, 10.3), Polygon([(-12.6, 0), (12.6, 0), (10.3, 13.75), (-10.3, 13.75)])])
room = U([circ(0, 0, 12), circ(0, 13.75, 9.7), Polygon([(-12, 0), (12, 0), (9.7, 13.75), (-9.7, 13.75)])])
arm = (math.pi * 7.5 ** 2 * 9.6 + 500 + case.area * 4.5 - room.area * 3.9 + 325 + 25
       - math.pi * 5.25 ** 2 * 9 - math.pi * 3.75 ** 2 * 2 - 60)  # hub, link, gear case, spring block, spigot, less bores
add("Drive arms", 4, arm * IRON * LB, az + 3)
add("Gear covers", 4, ((case.area - math.pi * 3.2 ** 2) * .75 + math.pi * 3.6 ** 2 * .8) * IRON * LB, az + 6.5)
motor = math.pi * (10 ** 2 * 1.1 + 9.4 ** 2 * 6.3 + 10 ** 2 * 1.0 + 6 ** 2 * .7 - 1.6 ** 2 * 3)
add("Servo drive motors, 55 hp", 4, motor * 4.70 * LB, az + 13.75)
add("Axle bearings, springs, dampers, pins", 4, 45 + 95 + 25 + 40, az + 14)
add("Brake calipers", 4, 150, az)

# --- power pack and ends (weights written in the part files) ---
for n, lb, z in (("Engine, 200 hp diesel", 1250, 37), ("Alternator, 150 kW", 1050, 33), ("Power cabinet", 640, 35), ("Radiator and fans", 420, 37),
                 ("Battery, 30 kWh", 780, 29), ("Fuel tank with 80 gal", 760, 30.6), ("Air filter, exhaust, control box", 45 + 45 + 160, 42)):
    add(n, 1, lb, z)
skid = (2 * 148 * (5 * 4 - 4.4 * 3.4) + 5 * 28 * (4 * 3.4 - 3.4 * 2.8) + 4 * 9 * 5.8 * .6 + 4 * math.pi * 4 * 3.4) * ST * LB
add("Power pack skid", 1, skid, 20)
add("Sensor ends", 2, 210, deck - 5)
buf = math.pi * (3.2 ** 2 * 7.4 * .55 + 2.5 ** 2 * 5 * .6 + 6 ** 2 * 1.2) + 10 * 5.8 * .8
add("Bumpers", 4, buf * ST * LB, deck - 3.6)
add("Snow plows", 2, (100 * 13.5 * .375 + 98 * 9 * .6 + 2 * 7 * 14 * .75 + 3 * 80 * .6) * ST * LB, 11)
add("Corner twist locks", 4, 38, deck - 3)
add("Hatches, lamps, scanners", 1, 4 * 28 + 4 * 3 + 2 * 9 + 20, 38)
sub = sum(n * lb for _, n, lb, _ in rows)
add("Allowance: wiring, pipes, welds, bolts, paint, fluids (6%)", 1, .06 * sub, 38)
# --- not in the model yet ---
add("End locks, two, not designed yet (guess)", 2, 350, deck - 6)
add("Bigger battery and power pickup (guess)", 1, 1400, 29)

if __name__ == "__main__":
    tot = mom = 0
    for name, n, lb, z in rows:
        w = n * lb
        tot += w
        mom += w * z
        print(f"{name:58s} {n:2d} x {lb:7.0f} = {w:7.0f} lb")
    now = tot - 2 * 350 - 1400
    zc = mom / tot
    print(f"\nCar as modeled today: about {now:,.0f} lb")
    print(f"With end locks and a bigger battery: about {tot:,.0f} lb, center of gravity {zc:.0f} in above the rail")
    bx = 67200
    print(f"Loaded: {tot + bx:,.0f} lb, combined center of gravity {(mom + bx * (64 + 57)) / (tot + bx):.0f} in (box filled evenly to the roof)")
