"""Slide port: draws the end view and the plan straight from model3d.json, and the shared public port.
Run: python3 work/port-engineer/draw.py   (after model.py)
"""
import json
import os

from design import *

M = json.load(open(os.path.join(HERE, "model3d.json")))
INK, SOFT = "#23282c", "#66707a"


def ft(v):
    v = int(round(v))
    return f"{v // 12} ft {v % 12} in" if v % 12 else f"{v // 12} ft"


class Sheet:
    def __init__(self, x0, x1, y0, y1, width=1000, title="", sub=""):
        self.k = (width - 40) / (x1 - x0)
        self.x0, self.y1, self.top = x0, y1, 96
        self.w, self.h = width, int((y1 - y0) * self.k + self.top + 24)
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="Arial, Helvetica, sans-serif">',
                  f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>', f'<text x="20" y="40" font-size="30" font-weight="700" fill="{INK}">{title}</text>',
                  f'<text x="20" y="74" font-size="21" fill="{SOFT}">{sub}</text>']

    def p(self, x, y): return 20 + (x - self.x0) * self.k, self.top + (self.y1 - y) * self.k

    def rect(self, x, y, fill, stroke=INK, dash="", op=1, sw=1.2):
        ax, ay = self.p(min(x), max(y))
        self.o.append(f'<rect x="{ax:.1f}" y="{ay:.1f}" width="{abs(x[1] - x[0]) * self.k:.1f}" height="{abs(y[1] - y[0]) * self.k:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{op}"' + (f' stroke-dasharray="{dash}"' if dash else "") + "/>")

    def circ(self, x, y, r, fill):
        a, b = self.p(x, y)
        self.o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r * self.k:.1f}" fill="{fill}" stroke="{INK}" stroke-width="1.2"/>')

    def text(self, x, y, s, size=22, color=INK, anchor="middle", bold=False):
        a, b = self.p(x, y)
        halo = f'paint-order="stroke" stroke="#fff" stroke-width="5" stroke-linejoin="round"'
        self.o.append(f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" {halo}' + (' font-weight="700"' if bold else "") + f">{s}</text>")

    def dim(self, a, b, at, s, up=True, size=22):
        """A measured line from a to b (across if up is True, else up the page)."""
        (x1, y1), (x2, y2) = (self.p(a, at), self.p(b, at)) if up else (self.p(at, a), self.p(at, b))
        self.o.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="#c2321f" stroke-width="2"/>')
        for x, y in ((x1, y1), (x2, y2)):
            self.o.append(f'<path d="M{x - 5:.1f} {y + 5:.1f}L{x + 5:.1f} {y - 5:.1f}" stroke="#c2321f" stroke-width="2.5"/>')
        tx, ty, anc = ((x1 + x2) / 2, y1 - 8, "middle") if up else (x1 + 10, (y1 + y2) / 2 + 7, "start")
        self.o.append(f'<text x="{tx:.1f}" y="{ty:.1f}" font-size="{size}" fill="#c2321f" text-anchor="{anc}" font-weight="700" paint-order="stroke" stroke="#fff" stroke-width="5">{s}</text>')

    def save(self, name):
        open(os.path.join(HERE, name), "w", encoding="utf-8").write("\n".join(self.o + ["</svg>"]))
        print("wrote", name)


def span(p, i):
    if p["shape"] == "box":
        return p["at"][i] - p["size"][i] / 2, p["at"][i] + p["size"][i] / 2
    half = p["length"] / 2 if "xyz"[i] == p["axis"] else p["radius"]
    return p["at"][i] - half, p["at"][i] + half


def end_view():
    s = Sheet(-90, 300, -32, 190, title="Slide port, end view", sub="Arms lift the box by its corner holes, pull it over the aisle, then set it on posts")
    s.rect((-60, 164), (-25, -7), "#cfd3cf")
    s.rect((164, 300), (-25, -7), "#e4e6e2", stroke="#b9bdb8")
    for x in (-RAIL_X, RAIL_X):
        s.rect((x - 1.5, x + 1.5), (-7, 0), "#5f676d")
        s.circ(x, 16.5, 16.5, "#8b9196")
    s.rect((-44, 44), (22, FLOOR), "#ee6420", op=.85)
    s.text(0, 30, "car", 24, bold=True)
    s.rect((-48, 48), (FLOOR, FLOOR + 114), "#b5483a", op=.9)
    s.text(0, 104, "box", 26, bold=True)
    order = sorted((p for p in M["parts"] if p["group"] in ("base", "cart+", "outer+", "middle+", "inner+") and not p["name"].startswith(("Slab", "Landing side", "Shutter", "Scanner", "Safety", "Hinged")) and span(p, 1)[1] > 0), key=lambda p: (p["group"] != "base", span(p, 1)[0]))
    for p in order:
        if p["name"].startswith("Door"):
            continue
        s.rect(span(p, 0), span(p, 2), p["color"], op=.95 if p["group"] != "base" else .8)
    s.rect((STAND_X - 48, STAND_X + 48), (FLOOR, FLOOR + 114), "#b5483a", dash="9 6", op=.18)
    s.text(STAND_X, 112, "box on its stand", 23, bold=True)
    s.text(STAND_X, 100, "people fill it here", 20, SOFT)
    lo = arm_z(FLOOR - SQUASH)
    for k, dx in (("middle", AISLE_X / 2), ("inner", AISLE_X)):
        s.rect((AISLE_X - dx - 50, AISLE_X - dx + 50), lo[k], "#2f6db5", dash="8 6", op=.12, sw=2)
    s.text(0, 72, "arm reaching out", 21, SOFT)
    s.text(AISLE_X, 124, "cart and arm", 24, bold=True)
    s.text(262, 172, "plant wall", 22, bold=True)
    s.dim(0, AISLE_X, 178, ft(AISLE_X))
    s.dim(AISLE_X, STAND_X, 178, ft(STAND_X - AISLE_X))
    s.dim(0, FLOOR, -76, f"{FLOOR:.0f} in", up=False)
    s.dim(GROUND, FLOOR, 200, ft(FLOOR - GROUND), up=False)
    s.save("port_end.svg")


def plan_view():
    s = Sheet(-440, 440, -90, 300, title="Slide port, seen from above", sub="One stand and its two landings. Rows repeat this every 57 ft")
    w = lambda p: (span(p, 1), span(p, 0))
    s.rect((-440, 440), (-60, 164), "#e4e6e2", stroke="#b9bdb8")
    for x in (-RAIL_X, RAIL_X):
        s.rect((-440, 440), (x - 1.5, x + 1.5), "#5f676d", sw=0)
    s.rect((-262, 262), (-46, 46), "#ee6420", op=.8)
    s.rect((-240, 240), (-48, 48), "#b5483a", op=.85)
    s.text(0, -8, "car and box, stopped", 26, bold=True)
    names = ("Slab", "Shutter housing", "Stand cross", "Door", "Fence")
    for p in M["parts"]:
        if p["group"] == "box" or p["name"].startswith(names):
            continue
        s.rect(*w(p), p["color"], op=.9)
    s.rect((-240, 240), (STAND_X - 48, STAND_X + 48), "#b5483a", dash="9 6", op=.2)
    s.text(0, STAND_X - 6, "stand", 26, bold=True)
    for m in (-1, 1):
        s.text(m * 342, STAND_X - 6, "landing", 24, bold=True)
        s.text(m * 380, AISLE_X - 6, "cart", 24, bold=True)
        s.rect((m * 342 - 60, m * 342 + 60), (WALL_X - 3, WALL_X + 8), "#f2b632")
        s.text(m * 342, WALL_X + 14, "door", 20, SOFT)
    s.text(40, AISLE_X - 6, "aisle: nobody may enter", 24, SOFT)
    s.rect((-440, 440), (-72, -68), "#f2b632")
    s.text(-300, -86, "fence", 20, SOFT)
    s.dim(-240, 240, 66, "40 ft")
    s.dim(240 + SLOT, 240 + SLOT + LANDING, 180, "14 ft")
    s.dim(0, STAND_X, -205, ft(STAND_X), up=False)
    s.save("port_plan.svg")


def public_port():
    """Drawn with a break in the middle: stands 2 to 5 look like stand 1."""
    f = lambda v: v / 12
    s = Sheet(-8, 252, -14, 86, width=1200, title="A shared public port for towns and small shops", sub="One siding, one machine, 6 stands for vans, 2 truck places. About 87 boxes a day")
    s.rect((-8, 252), (-5, 14), "#e4e6e2", stroke="#b9bdb8")
    for x in (-2.5, 2.5):
        s.rect((-8, 252), (x - .15, x + .15), "#5f676d", sw=0)
    s.text(60, -11.5, "siding: cars come in at one end and leave by the other", 23, SOFT)
    wall = f(WALL_X)
    s.rect((0, 128), (wall, wall + 32), "#f4f1e8")
    s.text(64, wall + 17, "shared hall: pallets wait here,", 25, bold=True)
    s.text(64, wall + 11, "forklift and helpers to borrow", 25, bold=True)
    def landing(x):
        s.rect((x, x + 14), (f(164), wall), "#a9a59b")
        s.rect((x + 2, x + 12), (wall - .7, wall + .7), "#f2b632")
    for x0, name in ((14, "box 1"), (71, "box 6")):
        landing(x0 - 14)
        s.rect((x0 + 1.5, x0 + 41.5), (f(170), f(266)), "#b5483a", op=.75)
        s.text(x0 + 21.5, f(210), name, 24, bold=True)
    landing(114)
    s.text(64, f(210), "...", 40, bold=True)
    for x in (6, 40, 74, 108):
        s.rect((x, x + 12), (wall + 31.3, wall + 32.7), "#f2b632")
        s.rect((x + 2.5, x + 9.5), (wall + 34, wall + 52), "#dfe6ec")
    s.text(64, wall + 56, "vans and pickups back up to the yellow doors", 23, SOFT)
    for x0, name in ((136, "truck 1"), (194, "truck 2")):
        s.rect((x0, x0 + 40), (f(170), f(266)), "#b5483a", op=.4, dash="9 6")
        s.rect((x0 + 41, x0 + 54), (f(172), f(264)), "#ffffff")
        s.text(x0 + 20, f(210), name, 24, bold=True)
    s.text(192, wall + 14, "trucks pull in here,", 24, bold=True)
    s.text(192, wall + 8, "the machine sets a box on them", 24, bold=True)
    s.rect((71, 115), (5.6, 12.6), "#2f6db5", op=.85)
    s.text(93, 7.2, "machine", 24, bold=True)
    s.rect((14, 58), (-4, 4), "#ee6420", op=.8)
    s.text(36, -1.6, "car", 24, bold=True)
    s.save("public_port.svg")


if __name__ == "__main__":
    end_view()
    plan_view()
    public_port()
