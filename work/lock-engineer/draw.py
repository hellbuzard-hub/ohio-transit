"""Draws the lock: lock.svg (from above, side, front, with sizes) and steps.svg (two cars locking, and the rescue adapter).

Run: python3 work/lock-engineer/draw.py       needs model3d.json (model3d.py) and motion.csv (join.py)
Shapes come from lock.py and model3d.json, positions in the steps from the simulated slow case, so the drawings can't drift from the sums.
"""
import csv
import json
import math
import os
import sys

from shapely import affinity
from shapely.geometry import Point, box

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lock as K                                # noqa: E402
import model3d as M                             # noqa: E402
import sums as U                                # noqa: E402

INK, SOFT, LINE = "#1f2933", "#52606d", "#c2410c"


def ft(v):
    """Inches to feet and inches, to the nearest quarter inch."""
    q = round(v * 4) / 4
    f, i = int(q // 12), q % 12
    whole, frac = int(i), {0: "", 0.25: " 1/4", 0.5: " 1/2", 0.75: " 3/4"}[round(i % 1, 2)]
    return (f"{f} ft " if f else "") + f"{whole}{frac} in"


class Sheet:
    def __init__(self, w, h):
        self.w, self.h, self.o = w, h, []

    def add(self, s):
        self.o.append(s)

    def text(self, x, y, s, size=24, color=INK, anchor="start", bold=False):
        self.add(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}>{s}</text>')

    def shape(self, g, f, fill, edge=INK, w=1.5, op=1.0, dash=""):
        d = ""
        for p in ([g] if g.geom_type == "Polygon" else [q for q in g.geoms if q.geom_type == "Polygon"]):
            for r in [p.exterior] + list(p.interiors):
                d += "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in (f(x, y) for x, y in r.coords)) + "Z"
        self.add(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" fill-opacity="{op}" stroke="{edge}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')

    def dim(self, x1, y1, x2, y2, s, dx=0, dy=-9, anchor="middle"):
        self.add(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{LINE}" stroke-width="2.5" marker-start="url(#a)" marker-end="url(#a)"/>')
        self.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, s, 24, LINE, anchor, True)

    def lead(self, x1, y1, x2, y2):
        self.add(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{SOFT}" stroke-width="1.8"/><circle cx="{x2:.0f}" cy="{y2:.0f}" r="4" fill="{SOFT}"/>')

    def save(self, name):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" font-family="Helvetica,Arial,sans-serif">'
                f'<defs><marker id="a" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="{LINE}"/></marker></defs>'
                f'<rect width="{self.w}" height="{self.h}" fill="white"/>')
        open(os.path.join(HERE, name), "w", encoding="utf-8").write(head + "".join(self.o) + "</svg>")


def flat_view(p, a, b):
    """Outline of a 3D part seen flat on axes a and b (0 across, 1 along, 2 up)."""
    if p["shape"] == "cylinder" and "xyz".index(p["axis"]) not in (a, b):
        return Point(p["at"][a], p["at"][b]).buffer(p["radius"])
    r = M.bounds(p)
    if p["shape"] == "extrude":
        plane = ["xyz".index(c) for c in p["plane"]]
        if set(plane) == {a, b}:
            from shapely.geometry import Polygon
            g = Polygon(p["points"], p["holes"])
            return g if plane == [a, b] else affinity.affine_transform(g, [0, 1, 1, 0, 0, 0])
    return box(r[a][0], r[b][0], r[a][1], r[b][1])


def views():
    parts = M.build()
    sh = Sheet(800, 1850)
    sh.text(24, 44, "The lock, one on each end of every car", 32, bold=True)
    sh.text(24, 78, "Same part both ends. Peg on the right, cup on the left, so any two fit.", 22, SOFT)
    s = 9.6
    # ---- from above
    top = 330
    f = lambda x, y: (28 + (y - 200) * s, top + x * s)
    nose = lambda g: affinity.translate(g, 0, K.Y_PIN)
    sh.text(24, 128, "From above, two cars locked, lid off", 27, bold=True)
    other = lambda g: nose(K.mated(g, 0.15))
    for p in parts:
        if p["group"] in ("mount", "neck", "spring-stem") and p["name"] not in ("Neck support arm", "Neck support spring", "Safety sling", "Mounting bolt"):
            sh.shape(flat_view(p, 0, 1), f, p["color"])
    walls = K.BODY.difference(K.chamber())
    for g, c in ((walls, "#cfe0f5"), (K.peg(), "#dfeaf8"), (K.horn(), "#cfe0f5")):
        sh.shape(other(g), f, c, "#33628f")
    for g, c in ((walls, M.STEEL), (K.peg(), M.PALE), (K.horn(), M.GREEN)):
        sh.shape(nose(g), f, c, op=0.9)
    link = box(K.R - K.LEG_W / 2, -1.0, K.R + K.LEG_W / 2, K.LINK + 0.9)
    sh.shape(other(link), f, "#f6d58f", "#7a5a10")
    sh.shape(nose(link), f, M.GOLD, "#7a5a10")
    sh.shape(other(K.PLATE), f, "#f0a59c", "#7d1d12")
    sh.shape(nose(K.PLATE), f, M.RED, "#7d1d12", 2)
    for g in (nose, other):
        for q, r in (((0, 0), K.PIN_R), ((K.R, 0), K.LINK_PIN_R), ((K.R, K.LINK), K.BAR_R)):
            sh.shape(g(Point(*q).buffer(r)), f, M.DARK, "#111")
    for y in (200, K.Y_PIVOT, K.Y_FACE):
        a, b = f(0, y)
        sh.add(f'<line x1="{a:.0f}" y1="{top - 165}" x2="{a:.0f}" y2="{top + 172}" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="5 5"/>')
    y1 = top + 172
    sh.dim(f(0, 200)[0], y1, f(0, 227)[0], y1, ft(27), dy=30)
    sh.dim(f(0, 227)[0], y1, f(0, 262)[0], y1, ft(35), dy=30)
    x = 768
    sh.dim(x, f(-14.35, 0)[1], x, f(7.1, 0)[1], "", 0)
    sh.text(792, f(-14.35, 0)[1] - 16, ft(14.35 + 7.1), 24, LINE, "end", True)
    sh.text(f(0, 200)[0] + 4, top - 142, "bolts to car", 22, SOFT)
    sh.text(f(0, 227)[0] + 5, top - 142, "swings here", 22, SOFT)
    sh.text(f(0, 262)[0] - 6, top - 142, "faces meet", 22, SOFT, "end")
    sh.text(28, top + 236, "Red: hook plate, turns on the pin in its middle.  Gold: link.", 23)
    sh.text(28, top + 266, "Each link sits in the other car's hook. The two arms of a hook", 23)
    sh.text(28, top + 296, "plate are equal, so a pull turns nothing. That is why it holds", 23)
    sh.text(28, top + 326, "with the power off. Pale blue is the other car.", 23)
    # ---- side
    base = 1275
    f = lambda y, z: (28 + (y - 200) * s, base - z * s)
    sh.text(24, 735, "From the side", 27, bold=True)
    order = sorted((p for p in parts if p["group"] != "side-levers" or "right" in p["name"]), key=lambda p: M.bounds(p)[0][1])
    for p in order:
        if p["group"] == "side-levers":
            sh.shape(flat_view(p, 1, 2), f, "none" if "Cable" in p["name"] else M.RED, M.RED, 2, 0.12, "7 5")
        else:
            sh.shape(flat_view(p, 1, 2), f, p["color"])
    sh.add(f'<rect x="10" y="{base}" width="780" height="9" fill="{SOFT}"/>')
    sh.text(28, base + 36, "top of rail", 22, SOFT)
    x = f(277.5, 0)[0]
    sh.dim(x, base, x, f(0, K.Z_EMPTY)[1], "", 0)
    sh.text(x - 10, base - 90, ft(K.Z_EMPTY), 24, LINE, "end", True)
    sh.text(x - 10, base - 62, "empty box", 21, LINE, "end")
    sh.text(x - 10, base - 36, f"({ft(K.Z_FULL)} full)", 21, LINE, "end")
    sh.add(f'<line x1="{f(200, 0)[0]:.0f}" y1="{f(0, K.Z_EMPTY)[1]:.0f}" x2="{x + 12:.0f}" y2="{f(0, K.Z_EMPTY)[1]:.0f}" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="5 5"/>')
    sh.dim(f(200, 0)[0], base - 82, f(262, 0)[0] - 140, base - 82, "", 0)
    sh.add(f'<rect x="{f(200, 0)[0] - 2:.0f}" y="{base - 100}" width="520" height="40" fill="white"/>')
    for t, tx, ty, py, pz, a in (("Servo, gears, heater", 318, 775, 253.6, 42.5, "mid"), ("Power and data", 606, 775, 259, 45, "start"), ("Ring spring inside", 30, 850, 211, 37.5, "start"),
                                 ("Crumple sleeve", 236, 822, 244, 36.5, "mid"), ("Hand lever, both sides", 300, base - 72, 248.3, 17.5, "end")):
        px, pp = f(py, pz)
        sh.lead(tx + dict(end=8, start=30, mid=150)[a], ty + (7 if ty < 900 else -8), px, pp)
        sh.text(tx, ty, t, 23, INK, "end" if a == "end" else "start")
    # ---- front
    cx, s = 225, 13.0
    f = lambda x, z: (cx - x * s, 1552 - (z - K.Z_EMPTY) * s)
    sh.text(24, 1360, "From the front", 27, bold=True)
    for p in sorted((p for p in parts if p["group"] not in ("side-levers", "mount")), key=lambda p: M.bounds(p)[1][1]):
        if p["name"] != "Flip lid":
            sh.shape(flat_view(p, 0, 2), f, p["color"])
    x = f(-16.0, 0)[0]
    sh.dim(x, f(0, K.Z_EMPTY - K.LIP_OUT)[1], x, f(0, K.Z_EMPTY + K.LIP_OUT)[1], "", 0)
    for i, (t, bold) in enumerate((("The slopes take in a lock", False), (f"{math.floor((K.LIP_OUT - K.PEG_HALF) * 10) / 10} in high or low", True), ("and the horn one 6 in to the side.", False), ("Two cars can differ by up to", False), (f"{K.HEIGHT_GAP} in in height.", False))):
        sh.text(x + 14, 1500 + 29 * i, t, 22, LINE if bold else INK, bold=bold)
    y = 1690
    sh.dim(f(K.HALF_W, 0)[0], y, f(-K.HALF_W, 0)[0], y, ft(2 * K.HALF_W) + " face", 0, 31)
    for i, t in enumerate((f"Weighs {K.total_lb():.0f} lb (460 to 580, guess). Works at 50,000 lb of pull.", "Nothing stays bent under 100,000 lb. A thin place in the neck rod breaks", "on purpose at 150,000 to 165,000 lb. The frame has to hold 170,000.")):
        sh.text(24, 1770 + 30 * i, t, 21.5, INK)
    sh.save("lock.svg")


def steps():
    rows = [[float(v) for v in r] for r in list(csv.reader(open(os.path.join(HERE, "motion.csv"))))[1:]]
    off, turn, gap0 = -5.6, math.radians(-4.1), K.START_GAP                       # the slow case in join.py
    base = (0.0, math.pi + turn)
    ax = [(-math.sin(b), math.cos(b)) for b in base]
    p0 = [(0.0, 0.0), (off - K.ARM * ax[1][0], K.ARM + gap0 - K.ARM * ax[1][1])]
    top = 1465
    sh = Sheet(800, top + 300)
    sh.text(24, 44, "How two cars lock", 32, bold=True)
    sh.text(24, 78, "The slow case, simulated: a full car rolls at 1 mph into an empty one", 22, SOFT)
    sh.text(24, 106, "where straight track meets a 300 ft curve. Ice on both faces.", 22, SOFT)
    t_touch = 0.0                                                          # motion.csv counts from first touch
    now = {r["case"]: r for r in csv.DictReader(open(os.path.join(HERE, "join.csv")))}
    now = next(r for n, r in now.items() if n.startswith("SLOW CASE"))
    pick = [(t_touch, "First touch", "The green horn catches the other lock,", "5.6 in off to one side."),
            (t_touch + 0.45, "Half in", "Horns and lips steer both locks into line.", "Each swings on its own pivot."),
            (t_touch + float(now["hooked_s"]), "Hooked", "Each gold link slides past the other's hook", "tip and a side spring drops it in."),
            (t_touch + float(now["sure_s"]), "Locked and sure", "The servos turned blocks behind both", "hooks, and the cars tugged to prove it.")]
    s = 10.4
    for n, (t, head, a, b) in enumerate(pick):
        r = min(rows, key=lambda q: abs(q[0] - t))
        ox, oy = 210 + 385 * (n % 2), 415 + 545 * (n // 2)
        mid_y = K.ARM + r[1] + r[11] / 2 + 3.0
        f = lambda x, y: (ox + (x + 2.5) * s, oy - (y - mid_y) * s)
        clip = f"c{n}"
        sh.add(f'<clipPath id="{clip}"><rect x="{ox - 190}" y="{oy - 235}" width="372" height="400"/></clipPath><g clip-path="url(#{clip})">')
        for k, (wall, peg, horn, plate, link) in enumerate(((M.STEEL, M.PALE, M.GREEN, M.RED, M.GOLD), ("#cfe0f5", "#dfeaf8", "#9fc7b3", "#f0a59c", "#f6d58f"))):
            Y, sp, th, ph, be = r[1 + k], r[3 + k], math.radians(r[5 + k]), r[7 + k], r[9 + k]
            g = base[k] + th
            e = (-math.sin(g), math.cos(g))
            pv = (p0[k][0] + ax[k][0] * Y, p0[k][1] + ax[k][1] * Y)
            pin = (pv[0] + e[0] * (K.ARM - K.F - sp), pv[1] + e[1] * (K.ARM - K.F - sp))
            put = lambda q: affinity.translate(affinity.rotate(q, g, origin=(0, 0), use_radians=True), *pin)
            neck = box(-1.0, -K.ARM + K.F, 1.0, K.BACK)
            sh.shape(put(neck), f, M.DARK)
            sh.shape(put(K.BODY.difference(K.chamber())), f, wall)
            sh.shape(put(K.horn()), f, horn)
            sh.shape(put(K.peg()), f, peg, op=0.8)
            lk = affinity.translate(affinity.rotate(box(-K.LEG_W / 2, -0.9, K.LEG_W / 2, K.LINK + 0.8), be, origin=(0, 0)), K.R * math.cos(math.radians(ph)), K.R * math.sin(math.radians(ph)))
            sh.shape(put(lk), f, link, "#7a5a10")
            sh.shape(put(affinity.rotate(K.PLATE, ph, origin=(0, 0))), f, plate, "#7d1d12")
            sh.shape(put(Point(0, 0).buffer(K.PIN_R)), f, M.DARK)
        sh.add("</g>")
        sh.add(f'<rect x="{ox - 190}" y="{oy - 235}" width="372" height="400" fill="none" stroke="#cbd2d9" stroke-width="1.5"/>')
        sh.text(ox - 186, oy - 375 + 125, f"{n + 1}. {head}, {r[0] - t_touch:.2f} s", 25, INK, bold=True)
        sh.text(ox - 186, oy + 192, a, 18.5, SOFT)
        sh.text(ox - 186, oy + 216, b, 18.5, SOFT)
    # ---- rescue adapter, from above
    sh.text(24, top - 195, "Rescue by an ordinary locomotive", 27, bold=True)
    sh.text(24, top - 163, "An adapter hangs in the locomotive's own coupler. It is fitted in the yard,", 21, SOFT)
    sh.text(24, top - 137, "with nothing in front. Then it rolls up and locks by itself.", 21, SOFT)
    s2 = 9.0
    f = lambda x, y: (430 + y * s2, top + x * s2)
    loco = box(-9.0, -44.0, 9.0, -30.0)
    sh.shape(loco, f, "#e4e7eb")
    knuckle = box(-6.5, -30, -3.4, -17).union(box(3.4, -30, 6.5, -17)).union(box(-6.5, -30, 6.5, -27)).union(Point(4.4, -17.5).buffer(2.4))
    tongue = box(-3.0, -26.6, 3.0, -15.5).union(box(-2.2, -16, 2.2, K.BACK)).difference(Point(4.4, -17.5).buffer(2.7))
    sh.shape(knuckle, f, "#b8c1ca")
    sh.shape(tongue, f, M.GOLD, "#7a5a10")
    for put, cs in ((lambda q: q, (M.STEEL, M.PALE, M.GREEN, M.RED, M.GOLD)), (lambda q: K.mated(q, 0.15), ("#cfe0f5", "#dfeaf8", "#9fc7b3", "#f0a59c", "#f6d58f"))):
        for g, c in zip((K.BODY.difference(K.chamber()), K.peg(), K.horn(), K.PLATE, box(K.R - K.LEG_W / 2, -0.9, K.R + K.LEG_W / 2, K.LINK + 0.8)), cs):
            sh.shape(put(g), f, c, op=0.95)
    sh.text(34, top + 128, "locomotive", 23, INK)
    sh.text(300, top + 160, f"adapter, {U.adapter_lb():.0f} lb", 23, INK, "middle")
    sh.text(540, top + 128, "dead car", 23, INK)
    sh.lead(300, top + 138, f(1.0, -13)[0], f(1.0, -13)[1])
    sh.text(24, top + 212, "A small box on the locomotive keeps the dead car's brakes off through the", 21, SOFT)
    sh.text(24, top + 238, "lock's data pins. Lose the locomotive, the air or the lock, and they clamp.", 21, SOFT)
    sh.text(24, top + 276, "Stuck lock: a hand lever on the side of each car. Nobody goes in between.", 21, INK, bold=True)
    sh.save("steps.svg")


if __name__ == "__main__":
    views()
    M.parts.clear()
    steps()
    print("wrote lock.svg and steps.svg")
