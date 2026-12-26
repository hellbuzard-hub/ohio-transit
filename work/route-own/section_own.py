"""Draws section_own.svg: the line on its own land, cut across, to scale. Made narrow so the words can be read on a phone (390 px wide).
Run: python3 work/route-own/section_own.py       Then: bash work/lead/shot.sh work/route-own/section_own.svg work/route-own/look/section_own.png 780 1262
Uses the line engineer's drawing tools (work/line-engineer/draw.py), so the car, the track, the fence and the colors are the same as in section_middle.svg."""
import contextlib, io, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); LE = os.path.join(H, "..", "line-engineer"); sys.path.insert(0, LE); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()): import draw as d
from draw import INK, GREY, ROAD, GRASS, RED, SLAB
P = json.load(open(os.path.join(H, "data", "price.json"))); wide = P["acres"] * 43560 / (P["miles"] * 5280)                         # average width of the strip, ft
RAIL, WEST, EAST = 26 / 12, -52, 68                                                                   # rail height over the fields; edges of the 120 ft strip, ft from the middle of the two tracks
SOIL = "#efe9dc"
class Sheet(d.Sheet):
    def save(self, name, title):
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" font-family="Arial, Helvetica, sans-serif" role="img" aria-label="{title}"><title>{title}</title><rect width="{self.w}" height="{self.h}" fill="#fff"/>' + "".join(self.out) + "</svg>")
        open(os.path.join(H, name), "w", encoding="utf-8").write(s); print(name, f"{len(s) / 1000:.0f} kB")
def ground(v, a, b, deep=3.2):
    v.rect(a, b, -deep, 0, SOIL); v.rect(a, b, -.55, 0, GRASS)
def ditches(v):
    for s in (-1, 1): v.poly([(s * 25, .05), (s * 28.2, -1.9), (s * 29.8, -1.9), (s * 33, .05)], "#fff"); v.line((s * 25, 0), (s * 28.2, -1.9), GREY, 1.5); v.line((s * 28.2, -1.9), (s * 29.8, -1.9), "#4a90d9", 3); v.line((s * 29.8, -1.9), (s * 33, 0), GREY, 1.5)
def bank(v): v.poly([(-22, 0), (-19, .55), (19, .55), (22, 0)], "#cfc6b2", GREY, 1)
def width(v, a, b, z, t, bold=False):
    """a width line with its words clear below it"""
    v.line((a, z), (b, z), INK, 2)
    for x in (a, b): v.s.raw(f'<line x1="{v.X(x):.1f}" y1="{v.Z(z) - 8:.1f}" x2="{v.X(x):.1f}" y2="{v.Z(z) + 8:.1f}" stroke="{INK}" stroke-width="2"/>')
    v.s.text(v.X((a + b) / 2), v.Z(z) + 34, t, T, INK, "middle", bold)
def fence(v, x, w=3):
    v.line((x, 0), (x, 10), INK, w)
    for k in range(1, 10): v.line((x - .9, k), (x + .9, k), GREY, 1.2)
s = Sheet(780, 1262); T = 25
s.text(30, 46, "The line on its own land", 38, bold=True); s.text(30, 82, "Cut across, looking north. Drawn to scale.", T, GREY)
# ---- the whole strip, with I-71 a mile off
PX = 3.95; v = d.View(s, 30 + 119 * PX, 268, PX); s.text(30, 134, "The whole strip, and I-71", 29, bold=True)
ground(v, -119, -70); v.road(-119, -74); v.line((-104.5, .1), (-101.5, .1), "#fff", 3); v.line((-92.5, .1), (-89.5, .1), "#fff", 3); v.line((-80, .15), (-79.2, .15), "#d8a400", 4); v.truck(-97); v.truck(-85.5)
ground(v, -60, EAST + 3); bank(v); ditches(v)
for x in (-10, 10): v.stone_track(x, RAIL)
v.car(10, -1, RAIL); v.rect(36, 48, -.7, .2, "#b9ab86", GREY, 1); fence(v, WEST + .5); fence(v, EAST - .5)
for x in (-70, -60):                                                                                  # the break: a mile of fields left out
    z = [(-1.4, -5.5), (1.4, -3), (-1.4, -.5), (1.4, 2), (-1.4, 4.5), (1.4, 7), (-1.4, 9.5), (0, 11)]
    for a, b in zip(z, z[1:]): v.line((x + a[0], a[1]), (x + b[0], b[1]), INK, 2.5)
v.text(-65, 20.6, "about", T, INK, bold=True); v.text(-65, 14.4, "1 mile", T, INK, bold=True); v.text(-97, 16.6, "I-71", T, INK, bold=True)
v.text(10, 18.4, "a string of cars", T, INK)
for x, t, z in ((-51.5, "fence", -8.7), (-29, "ditch", -8.7), (29, "ditch", -8.7), (0, "two tracks", -8.7), (42, "service road", -15.4), (61.5, "fence", -8.7)): v.line((x if x != 61.5 else 67.5, -3.4 if t != "fence" else -.6), (x if x != 61.5 else 65.5, z + (5.6 if z < -10 else 5)), GREY, 1.5); v.text(x, z, t, T - 1)
width(v, WEST, EAST, -20.5, "120 ft of land", True)
# ---- close up
PX = 12.6; y0 = 760; v = d.View(s, 390, y0, PX); s.text(30, 452, "Close up: the two tracks", 29, bold=True)
v.rect(-30, 30, -3, 0, SOIL); v.rect(-30, -22, -.35, 0, GRASS); v.rect(22, 30, -.35, 0, GRASS); bank(v)
for q in (-1, 1): v.poly([(q * 25, .05), (q * 28.2, -1.9), (q * 29.8, -1.9), (q * 30, -1.8), (q * 30, .05)], "#fff"); v.line((q * 25, 0), (q * 28.2, -1.9), GREY, 1.5); v.line((q * 28.2, -1.9), (q * 29.8, -1.9), "#4a90d9", 4)
for x in (-10, 10): v.stone_track(x, RAIL)
v.car(10, -1, RAIL); i = 1 / 12; p = -10 + d.CAR["strip_center_in"] * i; v.rect(p - .28, p + .28, RAIL + 10 * i, RAIL + 17 * i, d.STRIP, INK, 1)
top = RAIL + 160 * i; v.vdim(15.6, RAIL, top, "13 ft 4 in", T, INK); v.dim(6, 14, top + 1.1, "8 ft", T, INK)
v.text(-16.2, 19.2, "A car with a 40 ft box,", T, INK, bold=True); v.text(-16.2, 16.8, "seen from its end.", T, INK); v.text(-16.2, 14.4, "The rest of its string", T, INK); v.text(-16.2, 12.0, "rolls right behind it.", T, INK); v.line((-5.2, 17.6), (5.4, 13.4), GREY, 2)
v.text(-19.6, 8.2, "Empty track,", T, INK); v.text(-19.6, 5.9, "for the way back", T, INK); v.line((-14.8, 5.2), (-12.6, 2.6), GREY, 2)
v.text(0, 8.0, "power", T, "#8a6200", bold=True); v.text(0, 5.8, "strips", T, "#8a6200", bold=True); v.line((-1.6, 5.2), (p + .3, RAIL + 1.3), "#8a6200", 2); v.line((1.6, 5.2), (10 - d.CAR["strip_center_in"] * i - .3, RAIL + 1.3), "#8a6200", 2)
width(v, -10, 10, -3.9, "20 ft from track to track"); v.text(26, 4.6, "ditch", T); v.line((27, 3.9), (28.6, -1.1), GREY, 1.5)
y = 893
for k, t in enumerate(("The rails lie on crushed stone, 26 in above the fields,", "so water and snow run off into the ditches.", "", "The fence is 10 ft high on both sides, for deer and people.", "", "The service road is 12 ft wide. Fire trucks and repair crews", "use it, and no lane of I-71 ever has to close for them.", "", "No road meets the track. Each one goes over it or under it,", "or is joined to the next road.", "", f"Where the line cuts through a hill or rides on a bank it needs", f"more land. The average is {wide:.0f} ft. Only part of I-71 is drawn;", "its trucks are 13 ft 6 in tall.")):
    if t: s.text(30, y, t, T, INK if k < 11 else GREY); y += 32
    else: y += 14
s.save("section_own.svg", "Cross-section of the line on its own land about a mile from I-71: two tracks, ditches, service road and fence on a strip 120 ft wide")
