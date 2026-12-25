"""Side and end view of the car, to scale, from the sizes in car/model. Run: python3 car/draw_views.py"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
K = 0.93                      # drawing units per inch
X0, Z0 = 294, 214             # middle of the car, top of rail (side view)
E0 = 634                      # middle of the end view
ORANGE, DARK, STEEL, PALE, BLUE, INK, TEAL = "#ee6420", "#b8480f", "#8b9196", "#d6dadc", "#1d4b87", "#10262c", "#0e6674"
s = []
X = lambda y: X0 + y * K
Z = lambda z: Z0 - z * K


def rect(a, b, z1, z2, fill, more="", o=X):
    s.append(f'<rect x="{o(a):.1f}" y="{Z(z2):.1f}" width="{(b-a)*K:.1f}" height="{(z2-z1)*K:.1f}" fill="{fill}" {more}/>')


def poly(pts, fill, more="", o=X):
    s.append(f'<path d="M' + "L".join(f"{o(a):.1f} {Z(z):.1f}" for a, z in pts) + f'Z" fill="{fill}" {more}/>')


def circ(a, z, r, fill, more="", o=X):
    s.append(f'<circle cx="{o(a):.1f}" cy="{Z(z):.1f}" r="{r*K:.1f}" fill="{fill}" {more}/>')


def text(x, y, t, size=11, anchor="middle", weight=400, fill=INK, more=""):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" {more}>{t}</text>')


def dim(x1, x2, y, t):
    s.append(f'<path d="M{x1:.1f} {y}H{x2:.1f}M{x1:.1f} {y-4}v8M{x2:.1f} {y-4}v8" stroke="{TEAL}" stroke-width="1" fill="none"/>')
    text((x1 + x2) / 2, y - 4, t, 11, weight=600, fill=TEAL)


def vdim(x, z1, z2, t, side=1):
    s.append(f'<path d="M{x} {Z(z1):.1f}V{Z(z2):.1f}M{x-4} {Z(z1):.1f}h8M{x-4} {Z(z2):.1f}h8" stroke="{TEAL}" stroke-width="1" fill="none"/>')
    yy = (Z(z1) + Z(z2)) / 2
    text(x + side * 5, yy, t, 11, "middle", 600, TEAL, f'transform="rotate(-90 {x + side * 5} {yy:.1f})" dominant-baseline="{"hanging" if side > 0 else "auto"}"')


def call(x, y, tx, ty, t, anchor="middle", fill=INK, weight=600):
    s.append(f'<path d="M{x:.1f} {y:.1f}L{tx:.1f} {ty:.1f}" stroke="{fill}" stroke-width="1"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{fill}"/>')
    text(tx, ty + (11 if ty > y else -4), t, 11, anchor, weight, fill)


line = f'stroke="{INK}" stroke-width=".8"'
# ---- side view ----
rect(-300, 300, -5, 0, "#6f7d78")
rect(-240, 240, 64, 178, BLUE, line)
for i in range(1, 44):
    s.append(f'<path d="M{X(-240+i*10.9):.1f} {Z(70):.1f}V{Z(172):.1f}" stroke="#2f63a5" stroke-width="1.3"/>')
for a in (-240, 233.6):
    rect(a, a + 6.4, 64, 178, "#17406f", line)
rect(-75, 75, 20, 50, "#f4f5f2")                                    # daylight through the frame
rect(-61, -46, 22, 52, "#aab0b4", line)                              # radiator
rect(-21, 17, 21, 53, "#9aa39b", line); rect(-17, 13, 47, 53, "#b7beb8")  # engine
rect(18, 24, 23, 43, "#7e8781", line); rect(24, 48, 23, 43, PALE, line)   # bell housing, alternator
for i in range(8):
    s.append(f'<path d="M{X(27+i*2.6):.1f} {Z(24):.1f}V{Z(42):.1f}" stroke="#8b9196" stroke-width=".7"/>')
rect(-74, 74, 18, 22, "#3a4247", line)                               # skid rails
b = "M" + "L".join(f"{X(a):.1f} {Z(z):.1f}" for a, z in ((-175, 16), (-175, 53.5), (175, 53.5), (175, 16))) + "Z"
r = 25 * K
for sgn in (-1, 1):                                                  # wheel arches
    b += f'M{X(sgn*138-25):.1f} {Z(16):.1f}V{Z(21):.1f}A{r:.1f} {r:.1f} 0 0 1 {X(sgn*138+25):.1f} {Z(21):.1f}V{Z(16):.1f}Z'
b += f'M{X(-75):.1f} {Z(22):.1f}H{X(75):.1f}V{Z(48):.1f}H{X(-75):.1f}Z'
for sgn in (-1, 1):
    circ(sgn * 138, 21, 22, "#737b80", line); circ(sgn * 138, 21, 18, "#a5abaf", line); circ(sgn * 138, 21, 7, STEEL, line)
s.append(f'<path d="{b}" fill="{ORANGE}" fill-rule="evenodd" {line}/>')
poly([(-246, 56.5), (-178, 53), (178, 53), (246, 56.5), (246, 63), (-246, 63)], ORANGE, line)
rect(-160, 160, 57, 59.2, "#f2b92c")
for a in (-94.5, 94.5):
    rect(a - 13, a + 13, 21, 49, PALE, line)
for sgn in (-1, 1):
    a = sgn * 138
    s.append(f'<path d="M{X(a-12.6):.1f} {Z(21):.1f}A{12.6*K:.1f} {12.6*K:.1f} 0 0 0 {X(a+12.6):.1f} {Z(21):.1f}L{X(a+10.3):.1f} {Z(34.75):.1f}A{10.3*K:.1f} {10.3*K:.1f} 0 0 0 {X(a-10.3):.1f} {Z(34.75):.1f}Z" fill="#59626a" {line}/>')
    circ(a, 34.75, 10, PALE, line); circ(a, 34.75, 6.5, "#eef0f0", line); circ(a, 34.75, 2.2, "#2b3238"); circ(a, 21, 3.6, STEEL, line)
    e = sorted((sgn * 246, sgn * 257)); rect(e[0], e[1], 56, 62.8, STEEL, line)
    e = sorted((sgn * 257, sgn * 262)); rect(e[0], e[1], 53.4, 65.4, "#20282e", line)
    e = sorted((sgn * 237, sgn * 245)); rect(e[0], e[1], 49.5, 56.5, ORANGE, line)
    e = sorted((sgn * 175, sgn * 189)); rect(e[0], e[1], 3.5, 16.6, DARK, line)
text(X(0), Z(116), "40 ft shipping container, up to 67,200 lb full", 14, weight=600, fill="#fff")
# ---- end view ----
E = lambda a: E0 + a * K
rect(-66, 66, -5, 0, "#6f7d78", o=E)
for sgn in (-1, 1):
    e = sorted((sgn * 25.6, sgn * 33.4)); rect(e[0], e[1], 0, 43, "#737b80", line, E)
    e = sorted((sgn * 40, sgn * 47.25)); rect(e[0], e[1], 16, 53.5, ORANGE, line, E)
    e = sorted((sgn * 47.5, sgn * 52.75)); rect(e[0], e[1], 8.4, 45, "#59626a", line, E)
    e = sorted((sgn * 52.75, sgn * 62.4)); rect(e[0], e[1], 24.75, 44.75, PALE, line, E)
rect(-48, 48, 19, 23, "#7e8781", line, E)
rect(-50, 50, 53, 63, ORANGE, line, E)
rect(-47, 47, 54, 62.8, PALE, line, E)
rect(-22, 22, 56, 60.5, "#2b3238", "", E)
poly([(-49, 3.5), (49, 3.5), (49, 16.6), (-49, 16.6)], DARK, line, E)
for sgn in (-1, 1):
    circ(sgn * 32, 59.4, 6, "#20282e", line, E)
rect(-48, 48, 64, 178, BLUE, line, E)
rect(-42, 42, 70, 172, "#2a5a9b", "", E)
# ---- sizes and labels ----
dim(X(-262), X(262), Z(178) - 12, "43 ft 8 in over the bumpers")
dim(E(-48), E(48), Z(178) - 12, "8 ft box")
dim(X(-138), X(138), Z(0) + 62, "23 ft between axles")
dim(E(-62.4), E(62.4), Z(0) + 62, "10 ft 5 in wide")
vdim(X(-262) - 12, 0, 178, "14 ft 10 in to the top", -1)
vdim(E(62.4) + 10, 0, 64, "64 in to box floor", 1)
Y = Z(0) + 24
call(X(-138), Z(34.75), X(-198), Y, "Servo motor on every wheel")
call(X(-94.5), Z(30), X(-94.5), Y, "Battery")
call(X(-2), Z(36), X(-2), Y, "Engine and alternator")
call(X(94.5), Z(30), X(94.5), Y, "Fuel tank")
call(X(258), Z(46), X(224), Y, "No lock here yet", "middle", "#a8380f", 700)
call(E(0), Z(47), E(0), Y, "No lock here yet", "middle", "#a8380f", 700)


def svg():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 728 292" role="img" aria-label="Side and end view of the car with sizes">'
            '<rect width="728" height="292" fill="#fff"/>' + "".join(s) + "</svg>")


if __name__ == "__main__":
    open(os.path.join(HERE, "views.svg"), "w").write(svg())
