"""Weight of the new car, part by part, next to the old one. Run: python3 work/car-engineer/weigh.py
Reads the parts from car.py. Needs plain Python 3. Writes weights.csv beside this file."""
import csv
import os

import car

HERE = os.path.dirname(os.path.abspath(__file__))
BOX_FULL, BOX_EMPTY = 67200, 8800          # lb, spec/numbers.json
LIMIT, OLD = 38000, 45680                  # lb: the target, and car/weigh.py with locks and a bigger battery
LOW, HIGH = 0.95, 1.12                     # guess: how far a first count like this can be off. New cars gain weight, so more room above
GROUPS = [  # (group in the table, words that pick the parts, the same thing in car/weigh.py, lb there)
    ("Frame", ("Side beams", "Stiffener", "Cross beams", "Center beams", "Lock plates", "Ties", "Wheel covers", "Hangers", "Rails", "Drip", "Heat", "Corner pads"),
     "deck beams, base sides, tubes, ears, seats, pads, rails, tow eyes, deck plate, skid, twist locks", 5748 + 3070 + 2297 + 1149 + 653 + 492 + 283 + 104 + 457 + 34 + 1507 + 669 + 152),
    ("Wheels and axles", ("Wheels", "Axles"), "wheelsets, 42 in", 8105),
    ("Springs, bearings, arms", ("Springs", "Bearing arms", "Axle bearings", "Dampers"), "bearings, springs, dampers, pins; drive arms", 820 + 2346),
    ("Motors and gears", ("Servo", "Gears", "Gear cases"), "motors, gears, covers", 1673 + 894 + 119 + 572),
    ("Brakes", ("Brake", "Magnetic"), "discs and calipers", 2463 + 600),
    ("Engine and power", ("Engine", "Exhaust", "Air filter", "Generator", "Cooling", "Fuel", "Battery", "Power cabinet", "Voltage", "Computers", "Backup"),
     "engine, alternator, cabinet, radiator, battery, tank, filter, exhaust, controls, bigger battery and pickup", 1250 + 1050 + 640 + 420 + 780 + 760 + 250 + 1400),
    ("Pickup, sensors, plows, locks, covers", ("Pickup", "Sensor", "Snow", "End locks", "Side covers"), "sensor ends, bumpers, plows, locks, hatches", 420 + 422 + 752 + 700 + 162),
    ("Allowance", ("Allowance",), "allowance", 2467),
]


def summary():
    t = car.totals()
    return dict(lb=t["lb"], cg=t["cg"], unsprung_axle=t["unsprung"] / 2, low=t["lb"] * LOW, high=t["lb"] * HIGH)


if __name__ == "__main__":
    rows = []
    print("THE NEW CAR, PART BY PART  (how: sheet = maker's page, count = from the size, other = another engineer, guess)\n")
    for g, keys, old_name, old in GROUPS:
        mine = [p for p in car.PARTS if p["name"].startswith(keys)]
        w = sum(p["total"] for p in mine)
        print(f"{g.upper():<78s} {w:7,.0f} lb   (old car {old:,.0f})")
        for p in mine:
            print(f"   {p['name']:<75s} {p['n']:2d} x {p['lb']:6,.0f} = {p['total']:6,.0f}   {p['how']}")
            rows.append([g, p["name"], p["n"], round(p["lb"]), round(p["total"]), round(p["at"][2], 1), p["how"], p["src"]])
    left = [p["name"] for p in car.PARTS if not any(p["name"].startswith(k) for _, k, _, _ in GROUPS)]
    assert not left, left
    s = summary()
    t = s["lb"]
    by = {h: sum(p["total"] for p in car.PARTS if p["how"] == h) for h in ("sheet", "count", "other", "guess")}
    print(f"\nEMPTY CAR: {t:,.0f} lb likely, {s['low']:,.0f} low, {s['high']:,.0f} high (guess: 5% under to 12% over)")
    print(f"   of that, makers' pages {by['sheet']:,.0f}, counted from size {by['count']:,.0f}, other engineers {by['other']:,.0f}, guesses {by['guess']:,.0f} lb")
    print(f"   {OLD - t:,.0f} lb lighter than the old car ({OLD:,} lb)")
    print(f"   center of gravity {s['cg'][2]:.1f} in above the rail, {s['cg'][1]:+.1f} in along the car from the middle")
    print(f"   weight on each axle that does not ride on the springs: {s['unsprung_axle']:,.0f} lb")
    for nm, b in (("full box", BOX_FULL), ("empty box", BOX_EMPTY)):
        z = (t * s["cg"][2] + b * (car.FLOOR + 57)) / (t + b)
        print(f"   with {nm}: {t + b:,.0f} lb, {(t + b) / 4:,.0f} lb a wheel, center of gravity {z:.1f} in")
    print("\nLOAD ON ONE WHEEL  (limit 32,875 lb for a 33 in P-33 wheel; 27,500 for the thinner J-33: AAR M-107/M-208 Fig. B.9)")
    for nm, b in (("full 67,200 lb box", BOX_FULL), ("newest 79,366 lb box", 79366)):
        for how, share in (("loaded evenly", .5), ("60% of it at one end", .6)):
            q = (t / 2 + b * share) / 2
            print(f"  {'PASS' if q <= 32875 else 'FAIL'}  {nm}, {how}: {q:,.0f} lb")
    print("\nDONE WHEN")
    print(f"  {'PASS' if s['high'] <= LIMIT else 'FAIL'}  38,000 lb or less, empty, even at the high end: {t:,.0f} lb likely, {s['high']:,.0f} lb high")
    with open(os.path.join(HERE, "weights.csv"), "w", newline="") as f:
        csv.writer(f).writerows([["group", "part", "count", "lb_each", "lb_total", "height_in", "how", "source"]] + rows)
