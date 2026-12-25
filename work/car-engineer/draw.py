"""Draws views.svg from the same part list as everything else: python3 work/car-engineer/draw.py      (plain Python 3)"""
import math
import os

import car

HERE = os.path.dirname(os.path.abspath(__file__))
W = 900
SHAPES = [s for p in car.PARTS for s in p["shapes"]]
INK, MUTE = "#20282e", "#5b666e"
out = []


def ftin(v):
    eighths = round(v * 8)
    ft, rest = divmod(eighths, 96)
    inch, e = divmod(rest, 8)
    frac = "" if not e else " " + "/".join(str(x // math.gcd(e, 8)) for x in (e, 8))
    return f"{ft} ft {inch}{frac} in" if ft else f"{inch}{frac} in"


def add(s):
    out.append(s)


def text(x, y, s, size=24, anchor="middle", weight=400, color=INK):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{s}</text>')


def line(x1, y1, x2, y2, color=INK, w=1.5, dash=""):
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>')


def dim_h(x1, x2, y, s, ya=None):
    """Size arrow between x1 and x2 at height y; ya: where the thin lines start."""
    for x in (x1, x2):
        if ya is not None:
            line(x, ya, x, y + (5 if y > ya else -5), MUTE, 1)
    line(x1, y, x2, y)
    for x, d in ((x1, 1), (x2, -1)):
        add(f'<path d="M{x:.1f} {y:.1f} l{d * 11} -4.5 v9 z" fill="{INK}"/>')
    add(f'<rect x="{(x1 + x2) / 2 - len(s) * 6.3 - 5:.1f}" y="{y - 14:.1f}" width="{len(s) * 12.6 + 10:.1f}" height="28" fill="#fff"/>')
    text((x1 + x2) / 2, y + 8, s, weight=600)


def dim_v(x, y1, y2, s, side=1, xa=None):
    for y in (y1, y2):
        if xa is not None:
            line(xa, y, x + (5 if x > xa else -5), y, MUTE, 1)
    line(x, y1, x, y2)
    for y, d in ((min(y1, y2), 1), (max(y1, y2), -1)):
        add(f'<path d="M{x:.1f} {y:.1f} l-4.5 {d * 11} h9 z" fill="{INK}"/>')
    text(x + side * 9, (y1 + y2) / 2 + 8, s, anchor="start" if side > 0 else "end", weight=600)


def tag(x, y, s, px, py, anchor="middle", size=22):
    line(px, py, x, y + (6 if py > y else -19), MUTE, 1.2)
    add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="{INK}"/>')
    text(x, y, s, size, anchor)


def draw(s, fx, fz, k, h, cut=None, opacity=1.0):
    """One shape. h = the axis that runs across the page: 1 for the side view, 0 for the end view."""
    e = car.edges(s)
    st = f'fill="{s["color"]}" stroke="{INK}" stroke-width="1" fill-opacity="{opacity}"'
    if s["shape"] == "cylinder" and s["axis"] == ("x" if h == 1 else "y"):
        add(f'<circle cx="{fx(s["at"][h]):.1f}" cy="{fz(s["at"][2]):.1f}" r="{s["radius"] * k:.1f}" {st}/>')
    elif s["shape"] == "extrude" and h == 1:
        add(f'<polygon points="{" ".join(f"{fx(y):.1f},{fz(z):.1f}" for y, z in s["points"])}" {st}/>')
    else:
        z0, z1 = e[2]
        if s["shape"] == "extrude" and cut is not None and s["name"].startswith("Side beam"):
            z0, z1 = car.B["top"] - car.beam_depth(cut), car.B["top"]
        add(f'<rect x="{min(fx(e[h][0]), fx(e[h][1])):.1f}" y="{fz(z1):.1f}" width="{abs(fx(e[h][1]) - fx(e[h][0])):.1f}" height="{(z1 - z0) * k:.1f}" {st}/>')


def side(y0, y1, left, base, k, box):
    fx, fz = (lambda y: left + (y - y0) * k), (lambda z: base - z * k)
    add(f'<clipPath id="c{base:.0f}"><rect x="{fx(y0):.1f}" y="{fz(175):.1f}" width="{(y1 - y0) * k:.1f}" height="{176 * k + 40:.1f}"/></clipPath><g clip-path="url(#c{base:.0f})">')
    if box:
        for s in car.box_shapes():
            draw(s, fx, fz, k, 1)
        for i in range(1, 40):
            line(fx(-239 + i * 12), fz(car.FLOOR + 5), fx(-239 + i * 12), fz(car.FLOOR + 109), "#3a659e", 1)
    for s in sorted(SHAPES, key=lambda q: (q["name"].startswith("Side beam"), car.edges(q)[0][1])):
        if s["group"] == "covers" or s["name"] in ("Heat shield", "Wheel cover, front", "Wheel cover, rear"):
            continue
        if s["name"].startswith("Side beam, left") or (s["at"][0] if "at" in s else 0) < -30:
            continue
        draw(s, fx, fz, k, 1, opacity=0.45 if s["name"].startswith("Side beam") and not box else 1)
    for e in (1, -1):
        a, b = sorted((fx(e * 203), fx(e * 262)))
        add(f'<rect x="{a:.1f}" y="{fz(47):.1f}" width="{b - a:.1f}" height="{24 * k:.1f}" fill="none" stroke="{MUTE}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    add("</g>")
    line(fx(y0), fz(0), fx(y1), fz(0), INK, 3)
    return fx, fz


def build():
    out.clear()
    # ------------------------------------------------ 1 side view
    text(30, 44, "The new car, from the side", 30, "start", 700)
    text(30, 74, "To scale. Heights are above the top of the rail, with an empty box.", 21, "start", color=MUTE)
    k = 1.42
    fx, fz = side(-262, 262, 78, 402, k, True)
    top = car.FLOOR + 114
    dim_h(fx(-240), fx(240), 122, "40 ft box", fz(top))
    dim_h(fx(-car.AXLE_Y), fx(car.AXLE_Y), 440, ftin(2 * car.AXLE_Y) + " between axles", 402)
    dim_h(fx(-262), fx(262), 482, ftin(524) + " over the locks", 402)
    line(fx(-240), fz(top), 34, fz(top), MUTE, 1)
    line(38, fz(top), 38, fz(0))
    line(30, fz(0), fx(-262), fz(0), MUTE, 1)
    add(f'<text transform="translate(30 {(fz(top) + fz(0)) / 2:.1f}) rotate(-90)" font-size="24" font-weight="600" text-anchor="middle" fill="{INK}">{ftin(top)}</text>')
    line(fx(240), fz(car.FLOOR), 866, fz(car.FLOOR), MUTE, 1)
    line(858, fz(car.FLOOR), 858, fz(0))
    line(fx(262), fz(0), 866, fz(0), MUTE, 1)
    add(f'<text transform="translate(884 {fz(23):.1f}) rotate(-90)" font-size="22" font-weight="600" text-anchor="middle" fill="{INK}">{ftin(car.FLOOR)}</text>')
    # ------------------------------------------------ 2 the two halves
    k = 3.1
    text(30, 550, "Under the box, front half", 30, "start", 700)
    text(30, 580, "Near side beam drawn see-through. Dashed: room for the lock.", 21, "start", color=MUTE)
    fx, fz = side(-6, 264, 32, 800, k, False)
    for x, y, s, a, b in ((105, 626, "Engine", 20, 32), (262, 626, "Radiator", 56, 34), (400, 626, "Motor drives", 78, 32), (583, 626, "Converter", 105, 27), (762, 626, "Spring", 179, 22)):
        tag(x, y, s, fx(a), fz(b))
    for x, y, s, a, b in ((180, 850, "Engine sits 6 5/8 in up", 20, 9), (470, 850, "Track brake", 109, 9), (622, 850, "Motor, gears", 149.5, 15), (800, 850, "Pickup shoe", 170, 9.3)):
        tag(x, y, s, fx(a), fz(b))
    text(30, 906, "Under the box, rear half", 30, "start", 700)
    fx, fz = side(-264, 8, 32, 1098, k, False)
    for x, y, s, a, b in ((120, 940, "Room for lock", -232, 40), (455, 940, "Battery, 60 kWh", -92, 24), (660, 940, "Fuel tank", -33, 18), (810, 940, "Generator", -6, 26)):
        tag(x, y, s, fx(a), fz(b))
    for x, y, s, a, b in ((95, 1148, "Snow plow", -203, 8), (285, 1148, "33 in wheel", -166, 4), (460, 1148, "Track brake", -109, 9), (700, 1148, "Hangers and rails", -65, 11)):
        tag(x, y, s, fx(a), fz(b))
    # ------------------------------------------------ 3 cut at an axle
    text(30, 1210, "Cut through the front wheels, seen from behind", 30, "start", 700)
    k = 5.7
    fx, fz = (lambda x: 450 + x * k), (lambda z: 1600 - z * k)
    near = [s for s in SHAPES if car.edges(s)[1][1] > 147 and car.edges(s)[1][0] < 189 and s["group"] not in ("covers", "plows")]
    for s in sorted(near, key=lambda q: (q["name"].startswith("Side beam"), -car.edges(q)[1][0])):
        if s["name"].startswith("Cross beam"):
            continue
        draw(s, fx, fz, k, 0, cut=car.AXLE_Y)
        if s["name"].startswith("Side beam"):
            x0, x1 = sorted((fx(s["from"]), fx(s["to"])))
            add(f'<rect x="{x0 + 1.25 * k:.1f}" y="{fz(44.5):.1f}" width="{x1 - x0 - 2.5 * k:.1f}" height="{18 * k:.1f}" fill="#fff" stroke="{INK}"/>')
    add(f'<rect x="{fx(-48):.1f}" y="{fz(51):.1f}" width="{96 * k:.1f}" height="{5 * k:.1f}" fill="{car.BLUE}" stroke="{INK}"/>')
    text(450, fz(46.9), "box floor", 20, color="#fff")
    line(30, fz(0), 870, fz(0), INK, 3)
    for sgn in (-1, 1):
        add(f'<path d="M{fx(sgn * 28.25):.1f} {fz(0):.1f} h{sgn * 3 * k:.1f} l{sgn * -6} 12 v20 l{sgn * 14} 8 h{sgn * -33} l{sgn * 14} -8 v-20 z" fill="#8b9196" stroke="{INK}"/>')
    add(f'<rect x="{fx(59):.1f}" y="{fz(10) - 1.3 * k:.1f}" width="{6 * k:.1f}" height="{1.3 * k:.1f}" fill="{car.YELLOW}" stroke="{INK}"/>')
    for x, y, s, a, b in ((112, 1262, "Side beam", -46.8, 40), (290, 1262, "Center beam", -4, 38), (520, 1262, "Servo motor", 12, 20), (738, 1262, "Spring", 39.5, 22)):
        tag(x, y, s, fx(a), fz(b))
    for x, y, s, a, b in ((95, 1672, "Wheel", -30, 5), (255, 1672, "Gear case", -21, 10), (420, 1672, "Brake disc", -10.5, 7.6), (590, 1672, "Axle", 0.5, 16.5), (780, 1672, "Power strip", 62, 10.7)):
        tag(x, y, s, fx(a), fz(b))
    dim_h(fx(-48), fx(48), 1712, ftin(96) + " wide")
    text(866, fz(17), "Pickup arm", 22, "end")
    line(fx(55), fz(16.4), fx(55), fz(10.8), MUTE, 1.2)
    # ------------------------------------------------ 4 end view under a bridge
    text(30, 1778, "Under a 16 ft bridge", 30, "start", 700)
    k = 2.35
    fx, fz = (lambda x: 205 + x * k), (lambda z: 2290 - z * k)
    under = 16 * 12 - 7
    add(f'<rect x="30" y="{fz(under) - 26:.1f}" width="392" height="26" fill="#c9cdd0" stroke="{INK}"/>')
    text(226, fz(under) - 6, "bridge", 20)
    add(f'<rect x="30" y="{fz(0):.1f}" width="392" height="{7 * k:.1f}" fill="#e2e5e7" stroke="{INK}"/>')
    for s in [q for q in car.box_shapes() if q["name"].startswith("Shipping")] + sorted(SHAPES, key=lambda q: -car.edges(q)[1][0]):
        if car.edges(s)[1][0] < -150 or s["group"] == "box" or car.edges(s)[1][0] < 0:
            if not (s["name"].startswith(("Side beam", "Snow plow, rear", "Sensor", "Wheel", "Spring", "Cross beam, rear", "Lock plate, rear")) or s["group"] == "box"):
                continue
            draw(s, fx, fz, k, 0, cut=car.B["end"] - 1)
    add(f'<rect x="{fx(-24):.1f}" y="{fz(47):.1f}" width="{48 * k:.1f}" height="{24 * k:.1f}" fill="#fff" fill-opacity=".75" stroke="{MUTE}" stroke-dasharray="6 5"/>')
    dim_v(372, fz(under), fz(top), ftin(under - top), 1, 318)
    dim_v(372, fz(car.FLOOR), fz(0), ftin(car.FLOOR), 1, 318)
    import weigh
    w = weigh.summary()
    for i, (a, b) in enumerate((("Weight, empty", f"{w['lb']:,.0f} lb"), ("With a full box", f"{w['lb'] + 67200:,.0f} lb"), ("Load on a wheel", f"{(w['lb'] + 67200) / 4:,.0f} lb"),
                                ("Wheels", ftin(2 * car.R)), ("Lowest part, the plow", ftin(car.PLOW)), ("Pickup reaches", "65 in from the middle"), ("Track", "4 ft 8 1/2 in"))):
        text(520, 1850 + i * 66, a, 21, "start", color=MUTE)
        text(520, 1877 + i * 66, b, 26, "start", 600)
    text(30, 2345, "Drawn from the same part list as the weight and strength sums (car.py).", 20, "start", color=MUTE)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 2370" font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img" '
           f'aria-label="Scale drawings of the new container car"><rect width="{W}" height="2370" fill="#fff"/>' + "\n".join(out) + "</svg>\n")
    open(os.path.join(HERE, "views.svg"), "w", encoding="utf-8").write(svg)
    print(f"wrote views.svg ({len(svg) / 1000:.0f} KB)")


if __name__ == "__main__":
    build()
