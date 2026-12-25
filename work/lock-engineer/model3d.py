"""The lock as a 3D part on the car's +y end, drawn from the shapes in lock.py. The other end is the same part turned half round.

Run: python3 work/lock-engineer/model3d.py      writes model3d.json and checks it fits the space the car engineer left
Plane "xy" means the points are (x across, y along) and from/to are heights above the rail. Plane "yz": points (y, z), from/to across.
"""
import json
import math
import os
import sys

from shapely.geometry import box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lock as K                                # noqa: E402

Y0, Z0 = K.Y_PIN, K.Z_EMPTY
STEEL, DARK, RED, GOLD, BLUE, GREEN, PALE = "#9aa3ab", "#5d666e", "#d64a3a", "#e6a12c", "#2f6fb5", "#3f8f6b", "#c9d2da"
parts = []


def flat(name, group, color, shape, z0, z1):
    """A shape seen from above (nose axes), from height z0 to z1 (from the middle of the lock)."""
    for g in ([shape] if shape.geom_type == "Polygon" else list(shape.geoms)):
        if g.area < 0.05:
            continue
        g = g.simplify(0.03)
        ring = lambda r: [[round(x, 2), round(y + Y0, 2)] for x, y in list(r.coords)[:-1]]
        parts.append(dict(name=name, group=group, color=color, shape="extrude", plane="xy", points=ring(g.exterior), holes=[ring(h) for h in g.interiors], **{"from": round(Z0 + z0, 2), "to": round(Z0 + z1, 2)}))


def side(name, group, color, pts, x0, x1):
    parts.append(dict(name=name, group=group, color=color, shape="extrude", plane="yz", points=[[round(y, 2), round(Z0 + z, 2)] for y, z in pts], holes=[], **{"from": x0, "to": x1}))


def bx(name, group, color, at, size):
    """at: x, y in car axes, z from the middle of the lock."""
    parts.append(dict(name=name, group=group, color=color, shape="box", at=[round(at[0], 2), round(at[1], 2), round(Z0 + at[2], 2)], size=[round(s, 2) for s in size], turn=[0, 0, 0]))


def cy(name, group, color, at, r, length, axis):
    parts.append(dict(name=name, group=group, color=color, shape="cylinder", at=[round(at[0], 2), round(at[1], 2), round(Z0 + at[2], 2)], radius=round(r, 3), length=round(length, 2), axis=axis))


def build():
    F, R, W, T = K.F, K.R, K.WEB_IN, K.WEB_T
    peg, fy = K.peg(), K.Y_FACE
    flat("Bottom web", "nose", STEEL, K.BODY, -W - T, -W)
    flat("Top web", "nose", STEEL, K.BODY, W, W + T)
    flat("Walls", "nose", STEEL, K.BODY.difference(K.chamber()), -W, W)
    flat("Peg roof", "nose", PALE, peg, 1.9, K.PEG_HALF)
    flat("Peg floor", "nose", PALE, peg, -K.PEG_HALF, -1.9)
    flat("Peg outer wall", "nose", PALE, peg.intersection(box(R + 1.55, F - 0.6, 20, 20)), -1.9, 1.9)
    flat("Guide horn", "nose", GREEN, K.horn(), -K.HORN_TALL / 2, K.HORN_TALL / 2)
    for s, w in ((1, "Top"), (-1, "Bottom")):
        side(f"{w} guide lip", "nose", GREEN, [(fy, s * K.LIP_IN), (fy + K.LIP_FWD, s * K.LIP_OUT), (fy + K.LIP_FWD, s * (K.LIP_OUT + 0.6)), (fy, s * (K.LIP_IN + 0.85))], -7.0, -0.4)
    for x in (-6.6, 0.0, 6.6):
        cy("Spring face pad", "nose", DARK, (x, fy + 0.1, -2.92 if x else 2.92), 0.45, 0.5, "y")
    cy("Back flange", "nose", STEEL, (0, Y0 + K.BACK - 0.4, 0), 4.0, 0.8, "y")

    flat("Hook plate", "hook-plate", RED, K.PLATE, -K.PLATE_T / 2, K.PLATE_T / 2)
    cy("Main pin", "hook-plate", DARK, (0, Y0, 1.4), K.PIN_R, 10.0, "z")
    cy("Link pin", "hook-plate", DARK, (R, Y0, 0), K.LINK_PIN_R, 4.0, "z")
    bx("Crank lug", "hook-plate", RED, (0, Y0 - 1.9, 5.95), (1.25, 3.4, 0.9))
    for s in (1, -1):
        bx("Link leg", "link", GOLD, (R, Y0 + K.LINK / 2, s * (K.PLATE_T / 2 + 0.1 + K.LEG_T / 2)), (K.LEG_W, K.LINK + 2.0, K.LEG_T))
    cy("Link bar", "link", GOLD, (R, Y0 + K.LINK, 0), K.BAR_R, K.PLATE_T + 0.2 + 2 * K.LEG_T, "z")

    cy("Gearbox", "servo", BLUE, (0, Y0, 4.35), 3.0, 2.3, "z")
    cy("Dog ring that opens and blocks the hook", "servo", DARK, (0, Y0, 6.65), 2.6, 0.5, "z")
    bx("Servo motor, 48 V", "servo", BLUE, (3.4, Y0 - 4.1, 6.1), (3.15, 3.15, 5.5))
    bx("Heated servo cover", "servo", PALE, (0, Y0 - 1.2, 7.4), (12.0, 9.6, 0.15))

    for x in (-3.8, 3.8):
        bx("Post for the power head", "power-head", STEEL, (x, fy - 3.4, 6.2), (0.8, 2.0, 6.0))
    bx("Power and data head", "power-head", DARK, (0, fy - 3.1, 10.4), (9.6, 5.6, 2.4))
    for x, n, c in ((-3.4, "Power pin, plus", RED), (-1.7, "Power pin, minus", BLUE), (1.7, "Power socket, minus", BLUE), (3.4, "Power socket, plus", RED)):
        pin = "pin" in n
        cy(n, "power-head", c, (x, fy - 0.2 + (0.55 if pin else 0.0), 10.7), 0.34 if pin else 0.55, 1.1 if pin else 0.25, "y")
    bx("Earth contact", "power-head", GREEN, (0, fy - 0.1, 10.7), (0.9, 0.3, 0.9))
    for x in (-4.2, 4.2):
        bx("Data and pilot pins", "power-head", GOLD, (x, fy - 0.1, 9.75), (0.7, 0.3, 0.7))
    bx("Flip lid", "power-lid", PALE, (0, fy + 0.35, 10.4), (10.0, 0.15, 2.7))

    back = Y0 + K.BACK - 0.8
    cy("Neck rod with the planned break", "neck", STEEL, (0, (K.Y_PIVOT + 2.0 + back) / 2, 0), K.ROD_D / 2, back - K.Y_PIVOT - 2.0, "y")
    cy("Crumple sleeve", "neck", GOLD, (0, back - 4.6, 0), 2.27, 8.0, "y")
    cy("Sleeve collar", "neck", STEEL, (0, back - 0.3, 0), 2.8, 0.6, "y")
    cy("Eye with ball bearing", "neck", STEEL, (0, K.Y_PIVOT, 0), 2.3, 2.4, "z")

    py = K.Y_PIVOT
    cy("Pivot pin", "spring-stem", DARK, (0, py, 0), K.PIVOT_D / 2, 7.0, "z")
    for s in (1, -1):
        bx("Fork lug", "spring-stem", STEEL, (0, py - 0.6, s * 1.75), (4.5, 5.0, 0.9))
    cy("Plunger", "spring-stem", STEEL, (0, py - 5.6, 0), 2.0, 5.4, "y")
    cy("Pull rod through the spring", "spring-stem", DARK, (0, py - 17.0, 0), K.PULL_D / 2, 17.0, "y")

    yp = K.Y_PLATE
    bx("Housing flange, bolts to the car", "mount", STEEL, (0, yp + K.FLANGE_T / 2, 0), (12.0, K.FLANGE_T, 12.0))
    cy("Ring spring housing", "mount", PALE, (0, yp + 11.0, 0), K.TUBE_OD / 2, 20.0, "y")
    cy("Housing front cap", "mount", STEEL, (0, yp + 21.4, 0), 4.0, 1.25, "y")
    for x in (-4.75, 0.0, 4.75):
        for z in (-4.75, 0.0, 4.75):
            if x or z:
                cy("Mounting bolt", "mount", DARK, (x, yp + K.FLANGE_T + 0.25, z), 0.56, 0.5, "y")
    for s in (1, -1):
        bx("Centering spring arm", "mount", STEEL, (s * 5.2, yp + 18.5, -1.0), (1.0, 35.0, 1.5))
        cy("Centering spring", "mount", GREEN, (s * 3.9, py + 7.0, -1.0), 0.9, 2.6, "x")
    bx("Neck support arm", "mount", STEEL, (0, yp + 20.0, -8.4), (2.4, 38.0, 0.9))
    cy("Neck support spring", "mount", GREEN, (0, yp + 37.0, -5.2), 1.3, 5.6, "z")
    bx("Safety sling", "mount", GOLD, (3.2, yp + 44.0, -5.6), (0.5, 12.0, 0.5))

    for s, w in ((-1, "left"), (1, "right")):
        cy(f"Cable to the {w} lever", "side-levers", DARK, (s * 26.0, 248.5, 5.0), 0.4, 40.0, "x")
        bx(f"Hand lever, {w} side, 24 in", "side-levers", RED, (s * 46.5, 248.5, -6.5), (1.0, 1.4, 24.0))
    return parts


def bounds(p):
    if p["shape"] == "box":
        return [(p["at"][i] - p["size"][i] / 2, p["at"][i] + p["size"][i] / 2) for i in range(3)]
    if p["shape"] == "cylinder":
        h = [p["length"] / 2 if a == p["axis"] else p["radius"] for a in "xyz"]
        return [(p["at"][i] - h[i], p["at"][i] + h[i]) for i in range(3)]
    a, b = zip(*p["points"])
    span = (p["from"], p["to"])
    return [(min(a), max(a)), (min(b), max(b)), span] if p["plane"] == "xy" else [span, (min(a), max(a)), (min(b), max(b))]


def main():
    build()
    c = math.cos(math.radians(K.PHI_OPEN))
    still = dict(axis="z", about=[0, 0, 0], degrees=0)
    moves = [dict(what="servo turns the hook plate open to let go", group="hook-plate", slide=[0, 0, 0], turn=dict(axis="z", about=[0, Y0, Z0], degrees=K.PHI_OPEN), start_s=0, end_s=0.45),
             dict(what="the link rides on the hook plate", group="link", slide=[round(K.R * (c - 1), 2), round(K.R * c, 2), 0], turn=still, start_s=0, end_s=0.45),
             dict(what="the lid over the power pins flips up as two cars meet", group="power-lid", slide=[0, 0, 0], turn=dict(axis="x", about=[0, K.Y_FACE, Z0 + 11.8], degrees=100), start_s=1.0, end_s=1.3)]
    labels = [dict(text=t, at=[x, y, z]) for t, x, y, z in (
        ("Hook plate", -3.5, 256, 36), ("Link", 3.5, 268, 36), ("Guide horn", -13, 268, 38), ("Servo and gearbox", 3, 253, 43), ("Power and data", 0, 259, 47),
        ("Crumple sleeve and planned break", 0, 244, 38), ("Swings here", 0, 227, 39), ("Ring spring inside", 0, 211, 39), ("Hand lever", 46, 248, 28))]
    json.dump(dict(units="in", parts=parts, moves=moves, labels=labels), open(os.path.join(HERE, "model3d.json"), "w"), indent=0)
    room = ((-24, 24), (200, 270), (23, 47))
    out = [p["name"] for p in parts if p["group"] != "side-levers" and any(lo < r[0] - 0.01 or hi > r[1] + 0.01 for (lo, hi), r in zip(bounds(p), room))]
    rear = [p["name"] for p in parts if p["group"] != "side-levers" and bounds(p)[1][0] < 240 and (max(abs(v) for v in bounds(p)[0]) > 12 and bounds(p)[1][1] < 240)]
    print(f"model3d.json: {len(parts)} parts, {len(moves)} moves. Inside the car engineer's lock space (x -24 to 24, y 200 to 270, z 23 to 47 in): {'PASS' if not out and not rear else 'MISS ' + ', '.join(out + rear)}")


if __name__ == "__main__":
    main()
