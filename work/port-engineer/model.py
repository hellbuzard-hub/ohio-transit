"""Slide port: writes model3d.json (one stand, two landings, two carts, one box) with the moves for one box sliding off,
and checks that nothing touches. Run: python3 work/port-engineer/model.py

Axes: a car stopped at the port. x across (port on +x), y along, z up from the top of the rail, inches.
"""
import json
import os

from design import *

FLOOR_LOADED = FLOOR - SQUASH                 # box underside while it sits on the car with its load
HIGH = arm_z(FLOOR_LOADED + LIFT)             # beams at home, up high
STAND_TOP = FLOOR                             # posts hold the box at the height of an empty car's floor
BLUE, STEEL, YELLOW, GREY, CONC, BOXC, DOORC, FLOORC = "#2f6db5", "#8b9196", "#f2b632", "#5f676d", "#cfd3cf", "#b5483a", "#e9e4d8", "#a9a59b"

parts, moves, labels = [], [], []


def box(name, group, color, x, y, z):
    """x, y, z are (from, to) pairs."""
    at = [round((a + b) / 2, 3) for a, b in (x, y, z)]
    size = [round(b - a, 3) for a, b in (x, y, z)]
    assert min(size) > 0, name
    parts.append({"name": name, "group": group, "color": color, "shape": "box", "at": at, "size": size, "turn": [0, 0, 0]})


def rod(name, group, color, at, radius, length, axis):
    parts.append({"name": name, "group": group, "color": color, "shape": "cylinder", "at": [round(v, 3) for v in at], "radius": radius, "length": length, "axis": axis})


def move(what, group, t0, t1, slide=(0, 0, 0), turn=None):
    m = {"what": what, "group": group, "slide": [round(v, 3) for v in slide], "start_s": round(t0, 2), "end_s": round(t1, 2)}
    if turn:
        m["turn"] = turn
    moves.append(m)


def ground():
    z0 = GROUND
    y_end = 430
    box("Slab under the carts, joined to the track slab", "base", CONC, (60, 164), (-y_end, y_end), (z0 - 18, z0))
    for x in CART_RAIL_X:
        box(f"Cart rail, {'track' if x < AISLE_X else 'stand'} side", "base", GREY, (x - 1.5, x + 1.5), (-y_end, y_end), (z0, z0 + 6.5))
    box("Building wall", "base", DOORC, (WALL_X, WALL_X + 8), (-y_end, y_end), (z0, 190))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = STAND_X + sx * HOLE_X, sy * 236
            box("Stand post", "base", GREY, (x - 4, x + 4), (y - 4, y + 4), (z0, STAND_TOP - 1.5))
            box("Stand pad under a corner", "base", STEEL, (x - 3.5, x + 3.5), (y - 3.5, y + 3.5), (STAND_TOP - 1.5, STAND_TOP))
            box("Turning lock in the post", f"lock{'+' if sx > 0 else '-'}{'+' if sy > 0 else '-'}", YELLOW, (x - 1.2, x + 1.2), (y - 2.2, y + 2.2), (STAND_TOP, STAND_TOP + LOCK_TALL))
    box("Stand cross beam", "base", GREY, (STAND_X - HOLE_X, STAND_X + HOLE_X), (-240, -232), (10, 16))
    box("Stand cross beam", "base", GREY, (STAND_X - HOLE_X, STAND_X + HOLE_X), (232, 240), (10, 16))
    for s in (-1, 1):
        y = sorted((s * (240 + SLOT), s * (240 + SLOT + LANDING)))
        box("Landing floor", "base", FLOORC, (AISLE_X + 54, WALL_X), y, (STAND_TOP - 6, STAND_TOP))
        for x in (170, 270):
            for yy in (y[0] + 6, y[1] - 6):
                box("Landing leg", "base", GREY, (x - 3, x + 3), (yy - 3, yy + 3), (z0, STAND_TOP - 6))
        box("Landing side panel toward the aisle", "base", STEEL, (AISLE_X + 54, AISLE_X + 56), y, (STAND_TOP, STAND_TOP + 84))
        box("Door through the building wall", "base", YELLOW, (WALL_X - 3, WALL_X), (s * 342 - 60, s * 342 + 60), (STAND_TOP, STAND_TOP + 120))
        face = s * (240 + SLOT)
        fy = sorted((face, face + s * 2))
        box("Shutter toward the box", "shutters", YELLOW, (170, 266), fy, (STAND_TOP + 0.5, STAND_TOP + 120))
        box("Shutter housing", "base", GREY, (168, 268), sorted((face, face + s * 14)), (STAND_TOP + 122, STAND_TOP + 136))
        box("Hinged plate, folded up", f"plate{'+' if s > 0 else '-'}", STEEL, (172, 264), fy, (STAND_TOP, STAND_TOP + SLOT + 4))
    for z in (GROUND + 24, GROUND + 70):
        box("Fence rail beyond the track", "fence", YELLOW, (-71, -69), (-y_end, y_end), (z, z + 2))
    for y in range(-420, 421, 120):
        box("Fence post", "fence", YELLOW, (-72, -68), (y - 2, y + 2), (GROUND, GROUND + 74))
    for y in (-y_end + 10, y_end - 10):
        rod("Safety scanner on a post", "base", YELLOW, (58, y, 12), 3, 8, "z")
        box("Scanner post", "base", GREY, (56.5, 59.5), (y - 1.5, y + 1.5), (z0, 8))


def cart(s):
    """One cart with its arm. s is +1 for the end past +y, -1 for the other."""
    g = "+" if s > 0 else "-"
    c, off = f"cart{g}", SLIDE_IN

    def yb(a, b):                                  # y range for the +y cart, mirrored for the other
        lo, hi = a + off, b + off
        return (lo, hi) if s > 0 else (-hi, -lo)
    z0 = GROUND
    for x in CART_RAIL_X:
        for y in CART_WHEEL_Y:
            rod("Cart wheel", c, STEEL, (x, s * (y + off), z0 + 6.5 + 6), 6, 4, "x")
        box("Cart side frame", c, BLUE, (x - 4, x + 4), yb(242, 300), (z0 + 12, z0 + 22))
    box("Cart deck", c, BLUE, (70, 150), yb(258, 300), (z0 + 14, z0 + 20))
    box("Ballast block", c, GREY, (100, 158), yb(266, 298), (z0 + 20, z0 + 40))
    top = HIGH["outer"][1]
    for x, what in ((62, "Lift mast, track side"), (150, "Lift mast, stand side")):
        box(what, c, BLUE, (x, x + 8), yb(250, 262), (z0 + 20, top + 6))
        rod("Screw jack", c, YELLOW, (x + 4, s * (256 + off), (z0 + top) / 2), 2, top - z0 - 30, "z")
        rod("Hold-down claw under the back rail head", c, YELLOW, (CART_RAIL_X[1], s * (270 + off), z0 + 2), 1.5, 8, "y")
    box("Control and battery box", c, GREY, (74, 96), yb(268, 296), (z0 + 20, z0 + 50))
    for k, colr in (("outer", BLUE), ("middle", STEEL), ("inner", BLUE)):
        d, w = ARM_SIZE[k]
        box(f"Arm, {k} beam", f"{k}{g}", colr, (AISLE_X - STAGE / 2, AISLE_X + STAGE / 2), yb(ARM_Y - w / 2, ARM_Y + w / 2), HIGH[k])
    zb = HIGH["inner"][0]
    hole = FLOOR_LOADED + LIFT + HOLE_Z
    for sx in (-1, 1):
        x = AISLE_X + sx * HOLE_X
        box("Pin hanger", f"inner{g}", YELLOW, (x - 3.5, x + 3.5), yb(240.75, 246.75), (hole - 1.6, zb))
        yp = (240 - PIN["reach"], 240.75)
        rod("Pin that goes in the corner hole", f"inner{g}", YELLOW, (x, s * (sum(yp) / 2 + off), hole), PIN["wide"] / 2, round(yp[1] - yp[0], 3), "y")
    box("Eye that finds the hole", f"inner{g}", GREY, (AISLE_X - 6, AISLE_X + 6), yb(242, 246), (zb - 5, zb))


def the_box():
    z = FLOOR_LOADED
    box("Shipping container, 40 ft, full", "box", BOXC, (-48, 48), (-240, 240), (z, z + BOX["z"]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            xs, ys = sorted((sx * (48.2 - CAST[0]), sx * 48.2)), sorted((sy * (240.2 - CAST[1]), sy * 240.2))
            box("Corner casting", "box", GREY, xs, ys, (z - 0.2, z + CAST[2]))


def animate():
    steps = {s["step"]: s for s in json.load(open(os.path.join(HERE, "timeline.json")))["steps"]}
    t_stop = steps["Brakes set, car and port agree by radio"]["start_s"]
    span = lambda name: (steps[name]["start_s"] - t_stop, steps[name]["end_s"] - t_stop)
    both = lambda *g: [f"{k}{e}" for k in g for e in "+-"]
    down = LIFT - (STAND_TOP - FLOOR_LOADED)                       # from carried height to the stand's pads
    t = span("Empty arms reach across the car's two ends")
    for g in both("middle"): move("Arms reach over the car", g, *t, (-AISLE_X / 2, 0, 0))
    for g in both("inner"): move("Arms reach over the car", g, *t, (-AISLE_X, 0, 0))
    t = span("Arms come down to the holes")
    for g in both("outer", "middle", "inner"): move("Arms come down", g, *t, (0, 0, -LIFT))
    t = span("Pins go in")
    for e, sy in (("+", -SLIDE_IN), ("-", SLIDE_IN)):
        for g in ("cart", "outer", "middle", "inner"): move("Carts push the pins into the box", g + e, *t, (0, sy, 0))
    t = (span("Lift half an inch, weigh it, check nothing moves inside")[0], span("Lift clear of the car")[1])
    for g in both("outer", "middle", "inner") + ["box"]: move("Lift the box off the car", g, *t, (0, 0, LIFT))
    t = span("Draw the box in over the aisle")
    for g in both("middle"): move("Draw the box in", g, *t, (AISLE_X / 2, 0, 0))
    for g in both("inner") + ["box"]: move("Draw the box in", g, *t, (AISLE_X, 0, 0))
    out = STAND_X - AISLE_X
    t = span("Reach out over the stand")
    for g in both("middle"): move("Reach out over the stand", g, *t, (out / 2, 0, 0))
    for g in both("inner") + ["box"]: move("Reach out over the stand", g, *t, (out, 0, 0))
    a, b = span("Set the box down")
    for g in both("outer", "middle", "inner") + ["box"]: move("Set the box on its posts", g, a, b - 1, (0, 0, -down))
    for g in both("outer", "middle", "inner"): move("Arms drop a hair so the pins come free", g, b - 1, b, (0, 0, -0.3))
    t = span("Stand's four locks shut")
    for sx in (-1, 1):
        for sy in (-1, 1):
            move("Post locks turn", f"lock{'+' if sx > 0 else '-'}{'+' if sy > 0 else '-'}", *t, turn={"axis": "z", "about": [STAND_X + sx * HOLE_X, sy * 236, STAND_TOP], "degrees": 90})
    t = span("Pins out")
    for e, sy in (("+", SLIDE_IN), ("-", -SLIDE_IN)):
        for g in ("cart", "outer", "middle", "inner"): move("Pins come out", g + e, *t, (0, sy, 0))
    t = span("Arms come home")
    for g in both("middle"): move("Arms come home", g, *t, (-out / 2, 0, down + 0.3))
    for g in both("inner"): move("Arms come home", g, *t, (-out, 0, down + 0.3))
    for g in both("outer"): move("Arms come home", g, *t, (0, 0, down + 0.3))
    e = t[1] + 1
    move("Shutters open once the arms are home", "shutters", e, e + 4, (0, 0, 118))
    for s, g in ((1, "plate+"), (-1, "plate-")):
        move("Plate folds down to the box", g, e + 4, e + 7, turn={"axis": "x", "about": [STAND_X, s * (240 + SLOT), STAND_TOP], "degrees": 90 * s})
    return e + 7


def ends_right():
    """Add up every move: the box must end on its posts and the carts and arms must end where they began."""
    total = {}
    for m in moves:
        t = total.setdefault(m["group"], [0, 0, 0])
        for i in range(3):
            t[i] += m["slide"][i]
    want = {"box": (STAND_X, 0, STAND_TOP - FLOOR_LOADED)}
    bad = [g for g, t in total.items() if g[:-1] in ("cart", "outer", "middle", "inner") or g == "box"
           if max(abs(a - b) for a, b in zip(t, want.get(g, (0, 0, 0)))) > 0.01]
    print(f"{'PASS' if not bad else 'MISS'}  after all moves the box sits on its posts and the arms are home" + (f": wrong {bad}" if bad else ""))
    return not bad


def clearances():
    """Smallest air gaps between things that pass each other. Every floor height gives the same gaps, because the arm, posts and landing all move with it."""
    rows = []
    for floor in (46.0, 55.0, 64.0):
        f = floor - SQUASH
        lo = arm_z(f)
        hang_low = f + HOLE_Z - 1.6
        rows.append((floor, lo["inner"][0] - f, hang_low - f, (HOLE_H - PIN["tall"]) / 2,
                     LIFT - SQUASH - LOCK_TALL, floor + 7, arm_z(f + LIFT)["outer"][1]))
    print("  box floor   arm over car's middle   hanger over car's edge   room above, below pin   air over car locks   landing above road   top of arm")
    for r in rows:
        print(f"    {r[0]:4.0f} in          {r[1]:5.2f} in                {r[2]:5.2f} in                {r[3]:5.2f} in             {r[4]:4.2f} in            {r[5]:4.0f} in         {r[6]:4.0f} in")
    fixed = {
        "carried box to a passing car's side": (AISLE_X - 48) - CAR_HALF,
        "carried box to a parked box": (STAND_X - 48) - (AISLE_X + 48),
        "arm at the stand to the building wall": WALL_X - (STAND_X + 50),
        "arm to the landing edge, pins in": (240 + SLOT) - (ARM_Y + ARM_SIZE["outer"][1] / 2),
        "arm at home to the next box in a locked string": (2 * LOCK_FACE - 240) - (ARM_Y + SLIDE_IN + ARM_SIZE["outer"][1] / 2),
        "pin tip to the box end, before pushing in": SLIDE_IN - PIN["reach"],
    }
    for k, v in fixed.items():
        print(f"  {k:<52s} {v:6.2f} in")
    good = all(v > 0 for v in fixed.values()) and all(r[1] >= 7 and r[2] > 0.5 and r[4] > 0 for r in rows)
    print(f"{'PASS' if good else 'MISS'}  nothing touches, at any box floor from 46 to 64 in (smallest fixed gap {min(fixed.values()):.2f} in)")
    return good


def main():
    ground(); cart(1); cart(-1); the_box()
    end = animate()
    for text, at in (("Two carts, one past each end of the box", [AISLE_X, 280, 40]), ("Arm of three beams that slide out", [AISLE_X, 246, 100]),
                     ("Pins go in the corner holes", [AISLE_X - 44.5, 240, 52]), ("Stand: four posts with turning locks", [STAND_X, 200, 30]),
                     ("Landing: people work here, behind a shutter", [220, 342, 60]), ("Door into the plant", [WALL_X, 342, 120]), ("The car stops here", [0, 0, 20]), ("Safety scanner", [58, 420, 14])):
        labels.append({"text": text, "at": at})
    json.dump({"units": "in", "parts": parts, "moves": moves, "labels": labels}, open(os.path.join(HERE, "model3d.json"), "w"), separators=(",", ":"))
    print(f"3D PORT: {len(parts)} parts, {len(moves)} moves over {end:.0f} s after the car stops, {len(labels)} labels, {os.path.getsize(os.path.join(HERE, 'model3d.json')) / 1024:.0f} KB")
    a, b = ends_right(), clearances()
    return a and b


if __name__ == "__main__":
    main()
