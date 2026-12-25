"""Draws the cross-sections, the exit and the mile strip as SVG on white, to scale, in feet and inches.

Run: python3 work/line-engineer/draw.py        Needs numpy. Writes section_middle.svg, section_at_bridge.svg, section_other.svg, exit.svg, mile_strip.svg
Sizes come from corridor.py (car, trough), costs.py (ramp), bridges.py (heights) and corridor() (widths), so a change there redraws everything.
"""
import csv
import os

import bridges
import corridor as c
import costs

HERE = os.path.dirname(os.path.abspath(__file__))
INK, GREY, ROAD, WALL, SLAB, BOX, FRAME, STRIP, GRASS, RED = "#1c2430", "#5b6675", "#c9ced6", "#8d97a5", "#b9b3a6", "#2f6db5", "#3c4654", "#e0a100", "#8fb573", "#c0392b"
T, CAR = c.TROUGH, c.CAR
RAIL = T["rail_above_lane_in"] / 12


def ftin(ft):
    n = round(ft * 12)
    return f"{n // 12} ft {n % 12} in" if n % 12 else f"{n // 12} ft"


class Sheet:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def raw(self, s):
        self.out.append(s)

    def text(self, x, y, s, size=22, fill=INK, anchor="start", bold=False):
        self.raw(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{" font-weight=\'700\'" if bold else ""}>{s}</text>')

    def save(self, name, title):
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="Arial, Helvetica, sans-serif" role="img" aria-label="{title}"><title>{title}</title>'
             f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.out) + "</svg>")
        open(os.path.join(HERE, name), "w", encoding="utf-8").write(s)
        print(name, f"{len(s) / 1000:.0f} kB")


class View:
    """A to-scale window on a sheet: x in ft from the middle, z in ft above the lane edge."""

    def __init__(self, sheet, x0, z0, px):
        self.s, self.x0, self.z0, self.px = sheet, x0, z0, px

    def X(self, x):
        return self.x0 + x * self.px

    def Z(self, z):
        return self.z0 - z * self.px

    def rect(self, a, b, lo, hi, fill, stroke="none", w=1, extra=""):
        self.s.raw(f'<rect x="{self.X(min(a, b)):.1f}" y="{self.Z(hi):.1f}" width="{abs(b - a) * self.px:.1f}" height="{(hi - lo) * self.px:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

    def poly(self, pts, fill, stroke="none", w=1):
        self.s.raw(f'<polygon points="{" ".join(f"{self.X(x):.1f},{self.Z(z):.1f}" for x, z in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')

    def line(self, a, b, color=INK, w=2, dash=""):
        self.s.raw(f'<line x1="{self.X(a[0]):.1f}" y1="{self.Z(a[1]):.1f}" x2="{self.X(b[0]):.1f}" y2="{self.Z(b[1]):.1f}" stroke="{color}" stroke-width="{w}"{f" stroke-dasharray=\'{dash}\'" if dash else ""}/>')

    def circle(self, x, z, r, fill, stroke="none", w=1):
        self.s.raw(f'<circle cx="{self.X(x):.1f}" cy="{self.Z(z):.1f}" r="{r * self.px:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')

    def text(self, x, z, s, size=20, fill=INK, anchor="middle", bold=False):
        self.s.text(self.X(x), self.Z(z), s, size, fill, anchor, bold)

    def dim(self, a, b, z, label=None, size=20, color=GREY, up=True):
        """Dimension line across, with end ticks."""
        self.line((a, z), (b, z), color, 2)
        for x in (a, b):
            self.s.raw(f'<line x1="{self.X(x):.1f}" y1="{self.Z(z) - 7:.1f}" x2="{self.X(x):.1f}" y2="{self.Z(z) + 7:.1f}" stroke="{color}" stroke-width="2"/>')
        self.s.text(self.X((a + b) / 2), self.Z(z) + (-8 if up else 22), ftin(abs(b - a)) if label is None else label, size, color, "middle")

    def vdim(self, x, lo, hi, label=None, size=20, color=GREY, side=1):
        self.line((x, lo), (x, hi), color, 2)
        for z in (lo, hi):
            self.s.raw(f'<line x1="{self.X(x) - 7:.1f}" y1="{self.Z(z):.1f}" x2="{self.X(x) + 7:.1f}" y2="{self.Z(z):.1f}" stroke="{color}" stroke-width="2"/>')
        self.s.text(self.X(x) + 10 * side, self.Z((lo + hi) / 2) + 7, ftin(hi - lo) if label is None else label, size, color, "start" if side > 0 else "end")

    # ---- things that repeat ----
    def car(self, x, inward, rail=RAIL):
        """End view of a car on its track. inward = +1 or -1, the side the power strip is on."""
        i = 1 / 12
        self.rect(x - 4, x + 4, rail + 46 * i, rail + 160 * i, BOX, INK, 2)
        for k in range(1, 8):
            self.line((x - 4 + k, rail + 50 * i), (x - 4 + k, rail + 156 * i), "#5b8fcb", 1.5)
        self.rect(x - 3.9, x + 3.9, rail + 24 * i, rail + 46 * i, FRAME)
        for s in (-1, 1):
            self.rect(x + s * 2.47 - .23, x + s * 2.47 + .23, rail, rail + 33 * i, "#111820")
        shoe = x + inward * CAR["shoe_in"] * i
        self.line((x + inward * 3.9, rail + 26 * i), (shoe, rail + 8 * i), INK, 4)
        self.line((x + inward * (CAR["shoe_in"] - 12) * i, rail + 8 * i), (shoe, rail + 8 * i), INK, 5)
        p = x + inward * CAR["strip_center_in"] * i
        self.rect(p - .28, p + .28, rail + 10 * i, rail + 17 * i, STRIP, INK, 1)

    def slab_track(self, x, rail=RAIL):
        self.rect(x - 4.5, x + 4.5, rail - .75 - 1, rail - .75, SLAB, INK, 1)
        for s in (-1, 1):
            self.rect(x + s * 2.47 - .2, x + s * 2.47 + .2, rail - .75, rail, INK)

    def stone_track(self, x, rail):
        self.poly([(x - 5.2, rail - .4), (x + 5.2, rail - .4), (x + 8, rail - 26 / 12), (x - 8, rail - 26 / 12)], "#d7d2c6", GREY, 1)
        self.rect(x - 4.25, x + 4.25, rail - 1.17, rail - .58, "#9a8f7c", INK, 1)
        for s in (-1, 1):
            self.rect(x + s * 2.47 - .2, x + s * 2.47 + .2, rail - .58, rail, INK)

    def wall(self, side, screen=True):
        face = T["track_spacing_ft"] / 2 + T["track_to_wall_ft"]
        h = T["wall_tall_in"] / 12
        self.poly([(side * face, -1), (side * face, h), (side * (face + 1), h), (side * (face + T["wall_ft"]), 0), (side * (face + T["wall_ft"]), -1)], WALL, INK, 1.5)
        if screen:
            for k in range(3):
                self.line((side * (face + .5), h), (side * (face + .5), h + 4), INK, 2)
            for k in range(9):
                self.line((side * (face + .2), h + .45 * k), (side * (face + .8), h + .45 * k), GREY, 1)

    def truck(self, x):
        self.rect(x - 4.25, x + 4.25, 1.2, 13.5, "#eef1f5", GREY, 2)
        for s in (-1, 1):
            self.rect(x + s * 3.3 - .8, x + s * 3.3 + .8, 0, 3.3, "#6b7480")

    def road(self, a, b):
        self.rect(a, b, -1, 0, ROAD)


def middle(v, half, room=10, lanes=1, truck=True, ground=True, legs=False):
    far = half + 12 * lanes + 1
    if ground:
        v.rect(-far, far, -6.4, -1, "#efe9dc")
    face = 18 + T["wall_ft"]
    for s in (-1, 1):
        v.road(s * half, s * far)
        grass = max(0, half - face - 10.2)
        v.rect(s * (face + grass), s * half, -1, 0, "#dfe3e8")
        if grass:
            v.rect(s * face, s * (face + grass), -1, 0, GRASS)
        v.line((s * half, 0), (s * half, .15), "#d8a400", 6)
        v.wall(s)
        v.slab_track(s * 10)
        v.car(s * 10, -s)
        if truck:
            v.truck(s * (half + 6))
    v.rect(-18, 18, -2.2, -1.2, "#d9d4c7")
    v.circle(4.4 if legs else 0, -4.1, 1, "#fff", INK, 3)


def sheet_middle():
    s = Sheet(1000, 1150)
    s.text(30, 44, "In the middle of I-71", 34, bold=True)
    s.text(30, 78, "Two slab tracks in a walled trough 40 ft wide. Looking north. To scale.", 22, GREY)
    v = View(s, 500, 365, 10.6)
    s.text(30, 130, "Where I-71 has three lanes each way: a 60 ft middle", 26, bold=True)
    middle(v, 30)
    for sd in (-1, 1):
        v.dim(sd * 19.92, sd * 30, 6.2, "10 ft", 22)
        v.text(sd * 25, 9.0, "shoulder", 20, GREY)
        v.dim(sd * 10, sd * 18, 16.4, "8 ft", 22)
    v.dim(-10, 10, 16.4, "20 ft", 22)
    v.vdim(-4.9, RAIL, RAIL + 160 / 12, "", 22)
    v.text(.6, 9.8, "car", 21, GREY)
    v.text(.6, 7.7, "13 ft 4 in", 21, GREY)
    v.dim(-30, 30, -7.4, "60 ft between the lane edges", 22, up=False)
    y = 512
    s.text(30, y, "Wall: concrete, 57 in tall, 23 in thick, with a 4 ft screen on top. Stops trucks, trash and deer.", 21)
    s.text(30, y + 32, "Rail: 7 in above the lane edge. Power strip (yellow): between the tracks, 10 in above the rail.", 21)
    s.text(30, y + 64, "Pipe: 24 in drain down the middle, let out under the road about every 1,200 ft.", 21)
    s.text(30, 640, "Where I-71 has two lanes each way: an 84 ft middle", 26, bold=True)
    v = View(s, 500, 850, 9.0)
    middle(v, 42)
    for sd in (-1, 1):
        v.dim(sd * 19.92, sd * 42, 6.4, "22 ft", 22)
        v.text(sd * 31, 12.4, "room for a", 20, GREY)
        v.text(sd * 31, 10.0, "third lane", 20, GREY)
    v.dim(-19.92, 19.92, 17, "40 ft trough", 22)
    v.dim(-42, 42, -7.6, "84 ft between the lane edges", 22, up=False)
    y = 985
    s.text(30, y, "The state can still add a lane each way here later. In a 60 ft middle it can not.", 21)
    s.text(30, y + 32, "Where the middle is 54 to 56 ft (mile 91 to 95 and 226 to 231) the shoulders shrink to 7 or 8 ft,", 21)
    s.text(30, y + 64, "so the state must sign off on a narrow shoulder there.", 21)
    s.text(30, y + 104, "The trucks beside it are 8 ft 6 in wide and 13 ft 6 in tall, drawn for size.", 21, GREY)
    s.save("section_middle.svg", "Cross-section of the line in the middle of I-71, 60 ft and 84 ft wide")


def sheet_bridge():
    K = [r for r in bridges.over() if r["base_plan"] == "yes" and r["height_ft"] != ""]
    low = min(K, key=lambda r: r["height_ft"])
    h, top = low["height_ft"], RAIL + 160 / 12
    s = Sheet(1000, 820)
    s.text(30, 44, "Under the lowest bridge on the route", 34, bold=True)
    s.text(30, 78, f"Mile {low['i71_mile']}, Williamsport-Chesterville Road. Beams {ftin(h)} above the lanes. To scale.", 22, GREY)
    v = View(s, 500, 415, 12.2)
    middle(v, 30, lanes=.55, truck=False, legs=True)
    v.rect(-37.6, 37.6, h, h + 3.4, "#9aa3af", INK, 2)
    v.rect(-37.6, 37.6, h + 3.4, h + 4.6, "#c3c9d1", INK, 2)
    v.rect(-1.5, 1.5, -5, h, "#aeb6c1", INK, 2)
    v.rect(-2, 2, -4, RAIL + 12, "#d6dae0", INK, 2, 'fill-opacity="0.8"')
    v.rect(-5, 5, -7, -5, "#aeb6c1", INK, 2)
    v.line((-37, h), (37, h), RED, 3)
    v.line((14.2, top), (21.5, top), RED, 2, "8 6")
    v.line((20.6, top), (20.6, h), RED, 3)
    v.text(21.6, 12.3, f"{12 * (h - top):.1f} in", 25, RED, "start", True)
    v.vdim(-29, 0, top, "", 23)
    v.text(-28.2, 8.6, ftin(top), 22, GREY, "start")
    v.text(-28.2, 6.7, "car top", 20, GREY, "start")
    v.vdim(32, 0, h, "", 23)
    v.text(31.2, 6.4, ftin(h), 22, GREY, "end")
    for sd in (-1, 1):
        v.line((sd * 10, h + 5), (sd * 10, h + 7.2), GREY, 1.5)
        v.dim(sd * 2, sd * 10, h + 6.2, "8 ft", 21)
    v.text(0, 8.0, "leg", 21)
    y = 552
    s.text(30, y, f"{12 * (h - top):.1f} in, less 2 in of spring bounce and 1 in of track error, leaves {low['spare_in_new_car_slab']:.1f} in. The rule is 6 in.", 22, bold=True)
    for i, t in enumerate((f"All {len(K)} bridges over the base plan with a height on record pass.",
                           "One has no height on record: State Route 314, mile 155.06. Someone must measure it.",
                           "Every bridge has legs in the middle. The tracks pass on either side, so no leg has to move.",
                           "Each leg gets a crash wall 12 ft above the rail and 4 ft thick over a 3 ft leg (leg width is a guess).",
                           "8 ft from the middle of a track to a wall is what Ohio law asks (Revised Code 4963.42).")):
        s.text(30, y + 38 + 34 * i, t, 20.5)
    s.text(30, y + 38 + 34 * 5, "The state's own manual normally wants 18 ft (section 701.3). With legs in the middle, 8 is what fits.", 20.5, GREY)
    s.save("section_at_bridge.svg", "Cross-section under the lowest bridge on the route")


def sheet_other():
    s = Sheet(1000, 1700)
    s.text(30, 44, "Everywhere else", 34, bold=True)
    # farmland under a new road bridge
    s.text(30, 90, "Farmland round Columbus: stone track on its own land", 26, bold=True)
    v = View(s, 470, 470, 9.0)
    rail = 26 / 12
    v.rect(-51, 58, -2.2, 0, GRASS)
    for sd in (-1, 1):
        v.poly([(sd * 25, 0), (sd * 29, -1.8), (sd * 33, 0)], "#fff")
        v.stone_track(sd * 10, rail)
        v.car(sd * 10, -sd, rail)
    v.rect(36, 48, -.6, .1, "#cbbf9f")
    for x in (-38, 53):
        v.line((x, 0), (x, 10), INK, 3)
        for k in range(1, 10):
            v.line((x - .6, k), (x + .6, k), GREY, 1)
    top = rail + 23 + 4 / 12
    v.rect(-51, 58, top, top + 3.6, "#9aa3af", INK, 2)
    v.rect(-51, 58, top + 3.6, top + 5, "#c3c9d1", INK, 2)
    v.vdim(0, rail, top, "", 22)
    v.text(1, 21.4, "23 ft 4 in", 22, GREY, "start")
    v.text(-45, 31.6, "new road bridge", 21, INK, "start")
    v.text(42, 2, "service road", 19, GREY)
    v.text(-44, 11, "10 ft fence", 19, GREY)
    v.text(49, 11, "fence", 19, GREY)
    v.dim(-38, 53, -4, "91 ft on level ground, about 120 ft with banks", 21, up=False)
    s.text(30, 560, "New bridges clear Ohio's 21 ft law, the state manual's 23 ft and the federal 23 ft 4 in.", 20)
    # river bridge
    s.text(30, 620, "Little Miami River, mile 34.2 to 36.1: our own bridge beside the highway's", 26, bold=True)
    v = View(s, 610, 905, 2.05)
    v.rect(-290, 180, -4, 0, GRASS)
    v.rect(-150, 60, -4, 0, "#7fb2d6")
    for a, b in ((-62.5, -7.5), (7.5, 62.5)):
        v.rect(a, b, 100, 104, "#c3c9d1", INK, 1.5)
        v.rect((a + b) / 2 - 8, (a + b) / 2 + 8, 0, 100, "#aeb6c1", INK, 1.5)
    v.rect(-206, -166, 100, 104, "#9aa3af", INK, 2)
    v.rect(-192, -180, 0, 100, "#aeb6c1", INK, 2)
    for x in (-196, -176):
        v.rect(x - 4, x + 4, 107.8, 117.3, BOX, INK, 1)
        v.rect(x - 3.5, x + 3.5, 104, 107.8, FRAME)
    v.text(-186, 122, "our bridge, 40 ft wide", 20)
    v.text(0, 110, "I-71, twin bridges, 15 ft apart", 20)
    v.vdim(110, 0, 100, "239 ft", 21)
    v.text(110, -16, "(height squeezed to fit)", 18, GREY)
    s.text(30, 965, "2,252 ft long. The river is a national scenic river, so new legs near it need their own review.", 20)
    # split roads
    s.text(30, 1025, "Mile 178.4 to 180.9: the two roads split round a hill, the line gets its own ground", 25, bold=True)
    v = View(s, 500, 1190, 3.4)
    v.poly([(-140, 0), (-90, 0), (-55, 9), (-24, 11), (24, 11), (60, 6), (95, -4), (140, -4), (140, -12), (-140, -12)], GRASS)
    v.rect(-130, -94, -.5, .8, "#7d8794")
    v.rect(98, 134, -4.5, -3.2, "#7d8794")
    for sd in (-1, 1):
        v.rect(sd * 10 - 4.5, sd * 10 + 4.5, 11, 12, SLAB, INK, 1)
        v.rect(sd * 10 - 4, sd * 10 + 4, 12.6 + 3.8, 12.6 + 13.3, BOX, INK, 1)
        v.rect(sd * 10 - 3.6, sd * 10 + 3.6, 12.6, 12.6 + 3.8, FRAME)
    v.text(-112, 5, "southbound", 19, GREY)
    v.text(116, 1, "northbound", 19, GREY)
    v.dim(-94, 98, -19, "up to 431 ft between the roads", 21, up=False)
    # raised
    s.text(30, 1330, "In the cities: raised over the middle. Priced, not in the base plan", 26, bold=True)
    v = View(s, 470, 1650, 6.6)
    v.rect(-52, 52, -1, 0, ROAD)
    v.rect(-3, 3, 0, 18.5, "#aeb6c1", INK, 2)
    v.poly([(-3, 14), (3, 14), (17, 18.5), (-17, 18.5)], "#aeb6c1", INK, 2)
    v.rect(-20, 20, 18.5, 23, "#9aa3af", INK, 2)
    for sd in (-1, 1):
        v.poly([(sd * 3, 0), (sd * 3, 4.75), (sd * 4, 4.75), (sd * 5, 0)], WALL, INK, 1)
        v.slab_track(sd * 10, 24.6)
        v.car(sd * 10, -sd, 24.6)
        v.rect(sd * 19, sd * 20, 23, 27, WALL, INK, 1)
        v.truck(sd * 24)
        v.truck(sd * 37)
    v.vdim(-46, 0, 18.5, ftin(18.5), 21, side=-1)
    s.text(815, 1470, "About $310", 24, RED, bold=True)
    s.text(815, 1500, "million a mile.", 24, RED, bold=True)
    s.text(815, 1536, "The middle of", 20)
    s.text(815, 1562, "I-71 costs", 20)
    s.text(815, 1588, "about $25.", 20)
    s.save("section_other.svg", "Cross-sections in farmland, at the river bridge, between the split roads and in the cities")


def sheet_exit():
    s = Sheet(1000, 1230)
    s.text(30, 44, "From the highway to a factory door", 34, bold=True)
    s.text(30, 78, "A ramp rises between the two mains and crosses over one side of I-71. North is to the right.", 21, GREY)
    s.text(30, 126, "From above (length squeezed about five times)", 24, bold=True)
    kx, ky = .37, 2.0
    X = lambda ft: 40 + ft * kx
    Y = lambda ft: 322 - ft * ky
    r = lambda a, b, lo, hi, f: s.raw(f'<rect x="{X(a):.0f}" y="{Y(hi):.0f}" width="{(b - a) * kx:.0f}" height="{(hi - lo) * ky:.0f}" fill="{f}"/>')
    path = lambda pts, color, w, o=1: s.raw(f'<polyline points="{" ".join(f"{X(a):.0f},{Y(b):.0f}" for a, b in pts)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-opacity="{o}" stroke-linejoin="round"/>')
    r(0, 2500, 36, 72, ROAD)
    r(0, 2500, -72, -36, ROAD)
    r(0, 2500, -26, 26, "#f3efe5")
    for k in (48, 60, -48, -60):
        s.raw(f'<line x1="{X(0)}" y1="{Y(k):.0f}" x2="{X(2500):.0f}" y2="{Y(k):.0f}" stroke="#fff" stroke-width="2" stroke-dasharray="14 18"/>')
    for sg in (1, -1):
        path([(0, sg * 26), (2500, sg * 26)], WALL, 5)
        path([(0, sg * 10), (150, sg * 10), (330, sg * 16), (2150, sg * 16), (2330, sg * 10), (2500, sg * 10)], INK, 4.5)
    path([(330, 0), (1700, 0)], BOX, 5)
    for a, b, sg in ((420, 640, -1), (900, 680, 1)):                      # off the mains into the middle track
        path([(a, sg * 16), (b, 0)], BOX, 4)
    for a, b, sg in ((560, 780, -1), (760, 540, 1)):                      # out of the middle track onto the mains
        path([(a, 0), (b, sg * 16)], "#7da7d6", 4)
    curve = [(1700, 0), (1800, -3), (1900, -14), (1980, -32), (2060, -56), (2140, -84), (2300, -110), (2480, -128)]
    path(curve[1:6], BOX, 20, .3)
    path(curve, BOX, 6)
    s.text(X(20), Y(78), "southbound lanes", 20, GREY)
    s.text(X(20), Y(-85), "northbound lanes", 20, GREY)
    s.text(X(340), Y(29), "middle track with 8 switches", 20, BOX, bold=True)
    s.text(X(1240), Y(5), "ramp, 780 ft", 20, BOX, bold=True)
    s.text(X(1560), Y(-92), "bridge, 300 ft", 20, BOX, bold=True)
    s.text(X(2230), Y(-143), "to the port", 20, BOX, bold=True)
    s.text(30, 650, "Northbound cars switch into the middle track and climb. Southbound cars switch in, stop, and run", 20.5)
    s.text(30, 680, "back up the ramp: a car runs either way round, so one bridge serves both directions.", 20.5)
    s.text(30, 734, "From the side", 24, bold=True)
    R, L, k, z, x0, y0 = costs.RISE, costs.RAMP, .46, 4.8, 60, 934
    P = [(0, 0), (L, R), (L + 300, R), (2 * L + 300, 0)]
    pts = " ".join(f"{x0 + a * k:.0f},{y0 - b * z:.0f}" for a, b in P)
    s.raw(f'<polygon points="{pts}" fill="#e3ddd0"/><polyline points="{pts}" fill="none" stroke="{BOX}" stroke-width="7"/>')
    s.raw(f'<rect x="{x0 + L * k:.0f}" y="{y0 - (R - 6.4) * z:.0f}" width="{300 * k:.0f}" height="{(R - 6.4) * z:.0f}" fill="#fff"/><rect x="{x0 + L * k:.0f}" y="{y0 - R * z + 4:.0f}" width="{300 * k:.0f}" height="{6.4 * z:.0f}" fill="#9aa3af" stroke="{INK}"/>')
    s.raw(f'<line x1="30" y1="{y0}" x2="960" y2="{y0}" stroke="{INK}" stroke-width="3"/>')
    tick = lambda ft: f'<line x1="{x0 + ft * k:.0f}" y1="{y0 + 14}" x2="{x0 + ft * k:.0f}" y2="{y0 + 30}" stroke="{GREY}" stroke-width="2"/>'
    for a, b, t in ((0, L, f"{L:,.0f} ft at 3%"), (L, L + 300, "300 ft"), (L + 300, 2 * L + 300, f"{L:,.0f} ft at 3%")):
        s.raw(f'<line x1="{x0 + a * k:.0f}" y1="{y0 + 22}" x2="{x0 + b * k:.0f}" y2="{y0 + 22}" stroke="{GREY}" stroke-width="2"/>' + tick(a) + tick(b))
        s.text(x0 + (a + b) / 2 * k, y0 + 50, t, 21, GREY, "middle")
    s.text(x0 + (L + 150) * k, y0 - 26, "17 ft clear", 20, GREY, "middle")
    s.text(x0 + (L + 150) * k, y0 - R * z - 14, f"up {ftin(R)}", 20, GREY, "middle")
    e = [x / 1e6 for x in costs.three(lambda v: costs.all_in(costs.exit_ramp(v), v))]
    fe, sp, br = (costs.three(lambda v, f=f: costs.all_in(f(v), v, False))[1] / 1e6 for f in (costs.farm_exit, costs.spur_mile, costs.road_over))
    for i, t in enumerate((f"One exit costs ${e[0]:.0f} to ${e[2]:.0f} million, likely ${e[1]:.0f} million, all in. A new highway interchange is about ${costs.P['interchange'][1] / 1e6:.0f} million.",
                           "In a 60 ft middle the lanes move out 6 ft each side for 2,000 ft. In an 84 ft middle they stay put.",
                           "From the port to the door: one stone track, curves down to 300 ft radius, hills up to 4%, fenced.",
                           f"That spur costs about ${sp:.0f} million a mile, plus ${br:.0f} million for a bridge at every public road it meets.",
                           f"On farmland an exit is a side track and two crossovers, about ${fe:.0f} million. No ramp, no bridge over traffic.")):
        s.text(30, 1034 + 36 * i, t, 20)
    s.save("exit.svg", "Exit from the middle of I-71 to a port and on to a factory")


def sheet_strip():
    C = c.corridor()
    s = Sheet(1000, 1090)
    s.text(30, 44, "How wide the middle of I-71 is, mile by mile", 34, bold=True)
    s.text(30, 78, "Lane edge to lane edge. The line needs 40 ft plus shoulders. Red: does not fit. Grey: fits, not used.", 20.5, GREY)
    x0, w, y0, k = 90, 870, 470, 3.0
    X = lambda m: x0 + m / c.END_OF_I71 * w
    for f in (0, 40, 60, 84):
        y = y0 - f * k
        s.raw(f'<line x1="{x0}" y1="{y:.0f}" x2="{x0 + w}" y2="{y:.0f}" stroke="{"#c0392b" if f == 40 else "#d9dee5"}" stroke-width="{3 if f == 40 else 2}"{" stroke-dasharray=\'9 6\'" if f == 40 else ""}/>')
        s.text(x0 - 10, y + 7, f"{f} ft", 20, GREY, "end")
    col = {"wide middle": "#2f8f5b", "middle": "#5fae7f", "tight middle": "#a9cf9e", "raised": "#d98880", "river bridge": "#2f6db5", "split roads": "#7f6bb3"}
    runs = []                                                             # neighbors with the same width and color become one bar
    for q in C:
        look = (min(q["middle_ft"], 100), col[q["section"]] if q["base_plan"] == "yes" or q["section"] == "raised" else "#c4cbd4")
        if runs and runs[-1][2] == look:
            runs[-1][1] = q["i71_mile"] + .1
        else:
            runs.append([q["i71_mile"], q["i71_mile"] + .1, look])
    for m0, m1, (f, fill) in runs:
        s.raw(f'<rect x="{X(m0):.1f}" y="{y0 - f * k:.0f}" width="{X(m1) - X(m0) + .3:.1f}" height="{f * k:.0f}" fill="{fill}"/>')
    for m in range(0, 250, 25):
        s.raw(f'<line x1="{X(m):.0f}" y1="{y0}" x2="{X(m):.0f}" y2="{y0 + 8}" stroke="{INK}" stroke-width="2"/>')
        s.text(X(m), y0 + 30, str(m), 20, GREY, "middle")
    s.text(x0 + w / 2, y0 + 58, "I-71 mile (0 is the Ohio River at Cincinnati, 248 is Cleveland)", 20, GREY, "middle")
    for m, n in ((10, "Cincinnati"), (111, "Columbus"), (241, "Cleveland")):
        s.text(min(X(m), 925), 135, n, 22, RED, "middle", True)
    y = 568
    s.text(30, y, "Miles", 20, GREY)
    s.text(190, y, "Where the line runs", 20, GREY)
    s.text(690, y, "Cost, $ million a mile", 20, GREY)
    s.text(690, y + 24, "low", 19, GREY)
    s.text(780, y + 24, "likely", 19, GREY)
    s.text(885, y + 24, "high", 19, GREY)
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "costs.csv"), encoding="utf-8")) if r["base_plan"] == "yes"]
    names = {"wide middle": "wide middle, 84 ft", "middle": "middle, 60 ft", "tight middle": "middle, 54 to 56 ft", "river bridge": "own bridge beside the highway", "split roads": "between the split roads", "farmland": "farmland round Columbus"}
    rows.sort(key=lambda r: float(r["from_mile"]))
    for i, r in enumerate(rows):
        yy = y + 56 + i * 31
        s.raw(f'<rect x="30" y="{yy - 17}" width="14" height="20" fill="{col.get(r["cross_section"], "#caa64b")}"/>')
        s.text(52, yy, f"{float(r['from_mile']):g} to {float(r['to_mile']):g}", 20)
        s.text(190, yy, names[r["cross_section"]], 20)
        for x, q in ((690, "low"), (780, "likely"), (885, "high")):
            s.text(x, yy, f"{float(r[q + '_musd_per_mile']):.0f}", 20, bold=q == "likely")
    s.text(30, y + 56 + len(rows) * 31 + 14, "Red stretches are priced raised, about $310 million a mile, and are not in the base plan.", 20, RED)
    s.text(30, y + 56 + len(rows) * 31 + 44, "Tall red spikes are short places where the two roads of I-71 split apart inside a city.", 20, GREY)
    s.save("mile_strip.svg", "Width of the middle of I-71 by mile, and cost of each stretch")


if __name__ == "__main__":
    for f in (sheet_middle, sheet_bridge, sheet_other, sheet_exit, sheet_strip):
        f()
