"""The new car as ONE list of parts. Weight, frame strength, ride, drawings and the 3D model all read this file,
so they cannot disagree. Run weigh.py for the table; running this file only checks that nothing collides.

Inches and pounds. x across the car, y along it, z up from the top of the rail, origin mid-car (same axes as car/model).
Heights are for new wheels and an empty box on the car. "how" says where each weight comes from:
  sheet = a maker's page that was opened, count = worked out here from the size, other = another engineer's number, guess = guess.
"""
import math

ST, IRON, AL = 0.2836, 0.2565, 0.0968      # lb per cubic inch: steel, ductile iron, aluminum (same densities as car/weigh.py)

# ------------------------------------------------------------------ the layout everybody else leans on (numbers.json)
FLOOR = 46.0                 # underside of the box
AXLE_Y = 168.0               # middle of the car to each axle: 28 ft wheelbase
R, Z_AXLE = 16.5, 16.5       # 33 in wheel
RAIL_X = 29.75               # middle of the track to where a wheel touches the rail
WHEEL_IN_X, WHEEL_OUT_X = 26.69, 32.41    # faces of the wheel rim (AAR wide-flange wheel, rim 5 23/32 in wide)
BEARING_X = 39.5             # axle bearing and spring line: 79 in apart, the usual spacing for this axle size (guess, not opened)
SPRING_DY = 11.0             # each bearing sits between two spring nests, this far fore and aft
CORNER_X, CORNER_Y = 44.45, 235.93        # middle of the box's bottom corner castings (standard 40 ft box)
PAN = 6.65                   # lowest thing hung from the frame, all but the plows (height.py works this out)
PLOW = 5.2                   # bottom edge of the snow plows with an empty box; bolted in slots so it can be reset as wheels wear. Rule for locomotives: 3 to 6 in, 49 CFR 229.123
POCKET = dict(x=(-24, 24), y=(200, 270), z=(23, 47))   # keep clear for the lock, both ends
PICKUP = dict(x=(48, 68), y=(150, 186), z=(3, 18))     # shoe arm room, one side; the other is at the opposite corner

# ------------------------------------------------------------------ side beam: welded box, outside the wheels
B = dict(top=45.0, bottom=26.0, tip_bottom=36.0, taper_y=186.0, end=240.0, x_in=35.5, x_out=47.5, flange=0.50, web=0.25, web_gap=10.0)
B["x"] = (B["x_in"] + B["x_out"]) / 2
CROSS_OUT = dict(y=(190.0, 200.0), z=(28.0, 42.0), t=0.3125)      # cross beam outside the axle; the lock bolts to its face at y = 200
CROSS_IN = dict(y=(136.0, 146.0), z=(28.0, 42.0), t=0.25)         # cross beam inside the axle
STUB = dict(x=(-6.0, 6.0), y=(146.0, 190.0), z=(28.5, 40.5), t=0.3125)   # joins the two over the axle, so both take the pull
TIES = dict(y=(-86.0, -46.0, 0.0, 46.0, 86.0), w=6.0, h=4.0, t=0.25, z=41.0)   # flat tubes over the machinery

# springs at each wheel: soft coil first, then a stiff coil joins in. Picked by trying 16 sets in ride.py's model. Rates are for one wheel (two nests).
# outer and inner: wire and coil diameter, in. stop: how much further than its empty-box height the car can sink before it sits on rubber stops, in
SPRING = dict(k1=2200.0, knee=8500.0, k2=8000.0, damp=(600.0, 300.0, 300.0), outer=(1.1, 7.0), inner=(1.0, 4.2), stop=3.1)
DISC = dict(od=0.520, thick=0.075, pad=0.130, plate=0.022, ribs=0.30, hub_kg=15.0)     # m; the largest disc the caliper takes (maker's brochure); pad, plates, ribs, hub: guess
HANGERS = (-132.0, -86.0, -46.0, 0.0, 46.0, 86.0, 132.0)          # U-shaped frames that hang the machinery under the side beams


def beam_depth(y):
    """Depth of the side beam at y."""
    a = abs(y)
    if a <= B["taper_y"]:
        return B["top"] - B["bottom"]
    s = (a - B["taper_y"]) / (B["end"] - B["taper_y"])
    return B["top"] - (B["bottom"] + s * (B["tip_bottom"] - B["bottom"]))


def beam_section(depth):
    """Area, bending and twisting stiffness of the side beam. Top and bottom plate, two webs."""
    tf, tw, bf = B["flange"], B["web"], B["x_out"] - B["x_in"]
    hw, zf = depth - 2 * tf, (depth - tf) / 2
    area = 2 * bf * tf + 2 * hw * tw
    iv = 2 * bf * tf * zf ** 2 + 2 * bf * tf ** 3 / 12 + 2 * tw * hw ** 3 / 12          # bending up and down
    xw = B["web_gap"] / 2 - tw / 2
    ih = 2 * tf * bf ** 3 / 12 + 2 * hw * tw * xw ** 2                                 # bending sideways
    am = (B["web_gap"] - tw) * (depth - tf)                                            # area inside the middle of the walls
    j = 4 * am ** 2 / (2 * (B["web_gap"] - tw) / tf + 2 * (depth - tf) / tw)
    return dict(A=area, Iv=iv, Ih=ih, J=j, Am=am, tmin=tw, cv=depth / 2, ch=bf / 2, Aweb=2 * hw * tw, Aflange=2 * bf * tf)


def tube_section(w, h, t):
    """Plain square or rectangular tube, w wide (sideways) and h deep (up and down)."""
    a = w * h - (w - 2 * t) * (h - 2 * t)
    iv = (w * h ** 3 - (w - 2 * t) * (h - 2 * t) ** 3) / 12
    ih = (h * w ** 3 - (h - 2 * t) * (w - 2 * t) ** 3) / 12
    am = (w - t) * (h - t)
    return dict(A=a, Iv=iv, Ih=ih, J=4 * am ** 2 * t / (2 * (w + h - 2 * t)), Am=am, tmin=t, cv=h / 2, ch=w / 2, Aweb=2 * h * t, Aflange=2 * w * t)


def coils():
    """Turns, height when squashed flat (in) and weight (lb) of the two coils in one nest."""
    out = []
    for (d, dia), k in ((SPRING["outer"], SPRING["k1"] / 2), (SPRING["inner"], (SPRING["k2"] - SPRING["k1"]) / 2)):
        n = 11.5e6 * d ** 4 / (8 * dia ** 3 * k)                                        # working turns; 11.5e6 psi shear stiffness of spring steel (usual value, guess)
        out.append(dict(d=d, dia=dia, k=k, n=n, flat=(n + 1.5) * d, lb=math.pi / 4 * d ** 2 * math.pi * dia * (n + 1.5) * ST))
    return out


def disc_kg():
    """(whole disc, the iron ring that soaks up the heat), kg. Shape as counted by the car-motors-brakes helper."""
    face = math.pi / 4 * (DISC["od"] ** 2 - (DISC["od"] - 2 * DISC["pad"]) ** 2)
    ring = 7200 * face * (2 * DISC["plate"] + (DISC["thick"] - 2 * DISC["plate"]) * DISC["ribs"])
    return ring + DISC["hub_kg"], ring


# ------------------------------------------------------------------ the list
PARTS = []
ORANGE, DARK, STEEL, PALE, INK, GREY, YELLOW, BLUE, GREEN, RED = ("#ee6420", "#b8480f", "#8b9196", "#d6dadc", "#20282e", "#59626a", "#f2b92c",
                                                                "#1d4b87", "#7f9a83", "#b3261e")


def bx(name, group, color, x, y, z, turn=(0, 0, 0)):
    """A box given by its edges."""
    return dict(name=name, group=group, color=color, shape="box", at=[(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2],
                size=[x[1] - x[0], y[1] - y[0], z[1] - z[0]], turn=list(turn))


def cy(name, group, color, at, radius, length, axis):
    return dict(name=name, group=group, color=color, shape="cylinder", at=list(at), radius=radius, length=length, axis=axis)


def ex(name, group, color, points, x):
    return dict(name=name, group=group, color=color, shape="extrude", plane="yz", points=[list(p) for p in points], holes=[], **{"from": x[0], "to": x[1]})


def middle(s):
    """Volume and center of one shape."""
    if s["shape"] == "box":
        return s["size"][0] * s["size"][1] * s["size"][2], s["at"]
    if s["shape"] == "cylinder":
        return math.pi * s["radius"] ** 2 * s["length"], s["at"]
    a = cy_ = cz = 0.0
    p = s["points"]
    for (y1, z1), (y2, z2) in zip(p, p[1:] + p[:1]):
        c = y1 * z2 - y2 * z1
        a, cy_, cz = a + c / 2, cy_ + (y1 + y2) * c / 6, cz + (z1 + z2) * c / 6
    return abs(a) * abs(s["to"] - s["from"]), [(s["from"] + s["to"]) / 2, cy_ / a, cz / a]


def part(name, lb, how, shapes, n=1, at=None, sprung=1.0, note="", src=""):
    """lb is for one. shapes holds all n of them. sprung = share of the weight that rides on the springs."""
    if at is None:
        v = [middle(s) for s in shapes]
        t = sum(a for a, _ in v)
        at = [sum(a * c[i] for a, c in v) / t for i in range(3)]
    PARTS.append(dict(name=name, n=n, lb=lb, total=n * lb, how=how, shapes=shapes, at=at, sprung=sprung, note=note, src=src))


SIDES = ((-1, "left"), (1, "right"))
ENDS = ((1, "front"), (-1, "rear"))


def span(a, b):
    return (min(a, b), max(a, b))


def build():
    PARTS.clear()
    # ============================ frame
    steps = 480
    vol = sum(beam_section(beam_depth(-B["end"] + (i + .5) * 2 * B["end"] / steps))["A"] for i in range(steps)) * 2 * B["end"] / steps
    prof = [(-B["end"], B["top"]), (B["end"], B["top"]), (B["end"], B["tip_bottom"]), (B["taper_y"], B["bottom"]), (-B["taper_y"], B["bottom"]), (-B["end"], B["tip_bottom"])]
    part("Side beams, welded box 12 x 19 in, 1/2 in top and bottom, 1/4 in sides", vol * ST, "count",
         [ex(f"Side beam, {w}", "frame", ORANGE, prof, span(s * B["x_in"], s * B["x_out"])) for s, w in SIDES], n=2)
    part("Stiffener plates inside the side beams, 1/4 in, 14 a side", 14 * 9.5 * 17.5 * .25 * ST, "count", [], n=2, at=[0, 0, 36])
    lx = 2 * (B["x_in"] + 1)
    for c, label, color in ((CROSS_OUT, "outside the axle, carries the lock", ORANGE), (CROSS_IN, "inside the axle", ORANGE)):
        w, h = c["y"][1] - c["y"][0], c["z"][1] - c["z"][0]
        part(f"Cross beams {label}, {w:.0f} x {h:.0f} x {c['t']} in", tube_section(w, h, c["t"])["A"] * lx * ST, "count",
             [bx(f"Cross beam, {e}", "frame", color, (-B["x_in"], B["x_in"]), span(s * c["y"][0], s * c["y"][1]), c["z"]) for s, e in ENDS], n=2)
    part("Center beams over the axles, 12 x 12 x 5/16 in", tube_section(12, 12, STUB["t"])["A"] * (STUB["y"][1] - STUB["y"][0]) * ST, "count",
         [bx(f"Center beam, {e}", "frame", ORANGE, STUB["x"], span(s * STUB["y"][0], s * STUB["y"][1]), STUB["z"]) for s, e in ENDS], n=2)
    part("Lock plates and their gussets, 1 in", (14 * 14 * 1.0 + 150) * ST, "count",
         [bx(f"Lock plate, {e}", "frame", STEEL, (-6, 6), span(s * 199.0, s * 200.0), (28.5, 40.5)) for s, e in ENDS], n=2)
    part("Ties over the machinery, 6 x 4 x 1/4 in tube", tube_section(TIES["w"], TIES["h"], TIES["t"])["A"] * lx * ST, "count",
         [bx("Tie", "frame", ORANGE, (-B["x_in"], B["x_in"]), (y - 3, y + 3), (TIES["z"] - 2, TIES["z"] + 2)) for y in TIES["y"]], n=len(TIES["y"]))
    part("Wheel covers, 1/8 in sheet", 71 * 44 * .125 * ST, "count",
         [bx(f"Wheel cover, {e}", "frame", DARK, (-B["x_in"], B["x_in"]), span(s * 146, s * 190), (42.0, 42.2)) for s, e in ENDS], n=2)
    hang = HANGERS
    post, low = tube_section(3, 3, .25)["A"], tube_section(4, 3, .25)["A"]
    sh = []
    for y in hang:
        sh.append(bx("Hanger, bottom", "frame", DARK, (-35.4, 35.4), (y - 2, y + 2), (PAN + .1, PAN + 3.1)))
        for s, _ in SIDES:
            sh.append(bx("Hanger, post", "frame", DARK, span(s * 32.4, s * 35.4), (y - 1.5, y + 1.5), (PAN + 3.1, 39.0)))
    part("Hangers that carry the machinery, 3 x 3 and 4 x 3 x 1/4 in tube", (2 * post * (39 - PAN - 3.1) + low * 70.8) * ST, "count", sh, n=len(hang))
    part("Rails under the machinery, 3 x 3 x 1/4 in tube, bolted in long holes so they slide", post * 262 * ST, "count",
         [bx("Machinery rail", "frame", DARK, span(s * 16, s * 19), (-131, 131), (PAN + 3.1, PAN + 6.1)) for s, _ in SIDES], n=2)
    part("Drip pan under engine and tank, 1/8 in aluminum", 66 * 92 * .125 * AL, "count", [bx("Drip pan", "frame", GREY, (-32, 32), (-46, 46), (PAN - .02, PAN + .1))])
    part("Heat shield over the engine, 16 gauge steel", 70 * 92 * .06 * ST, "count", [bx("Heat shield", "frame", PALE, (-35, 35), (-46, 46), (43.1, 43.2))])
    # ============================ box corners
    part("Corner pads and twist locks", 38 + 26, "count",
         [bx("Corner lock", "corner-locks", INK, span(s * (CORNER_X - 3.05), s * (CORNER_X + 3.05)), span(e * (CORNER_Y - 3.4), e * (CORNER_Y + 3.4)), (45.0, 46.0)) for s, _ in SIDES for e, _ in ENDS],
         n=4, src="car/weigh.py")
    # ============================ wheels and axles
    rim = math.pi * (R ** 2 - (R - 2.5) ** 2) * (WHEEL_OUT_X - WHEEL_IN_X) + 2 * math.pi * 17.0 * 1.2     # 2 1/2 in rim (AAR P-33) and the flange
    wheel = rim + math.pi * ((R - 2.5) ** 2 - 5.94 ** 2) * 1.0 + math.pi * (5.94 ** 2 - 4.4 ** 2) * 7.0 + 60
    axle = 2 * math.pi / 4 * (6.19 ** 2 * 12.6 + 7.5 ** 2 * 2 + 8.8 ** 2 * 7.5) + math.pi / 4 * (7.25 ** 2 * 26 + 8.2 ** 2 * 24)
    sh = []
    for e, en in ENDS:
        g = f"wheels-{en}"
        sh.append(cy(f"Axle, {en}", g, STEEL, (0, e * AXLE_Y, Z_AXLE), 3.8, 2 * 44.5, "x"))
        for s, w in SIDES:
            sh += [cy(f"Wheel, {en} {w}", g, "#737b80", (s * 30.1, e * AXLE_Y, Z_AXLE), R, 4.6, "x"),
                   cy(f"Wheel flange, {en} {w}", g, "#5f676c", (s * 27.3, e * AXLE_Y, Z_AXLE), R + 1, 1.2, "x"),
                   cy(f"Wheel hub, {en} {w}", g, "#a5abaf", (s * 32.6, e * AXLE_Y, Z_AXLE), 5.9, 1.0, "x")]
    part("Wheels, 33 in, thick rim (AAR P-33)", wheel * ST, "count", [q for q in sh if "Wheel" in q["name"]], n=4, sprung=0,
         src="sizes: AAR M-107/M-208 Fig. B.9, https://ldz.lv/sites/default/files/iepirkumi/Wheel%20metal_2.pdf")
    part("Axles, 7 1/4 in, 6 1/2 x 12 bearings' size", axle * ST, "count", [q for q in sh if "Axle" in q["name"]], n=2, sprung=0)
    # ============================ springs, bearings, arms
    sh, ar, da = [], [], []
    for e, en in ENDS:
        for s, w in SIDES:
            g = "springs"
            for d in (-1, 1):
                sh.append(cy("Spring", g, YELLOW, (s * BEARING_X, e * AXLE_Y + d * SPRING_DY, 19.6), 4.1, 11.8, "z"))
            ar.append(cy(f"Axle bearing, {en} {w}", g, GREY, (s * BEARING_X, e * AXLE_Y, Z_AXLE), 5.3, 8.0, "x"))
            ar.append(bx(f"Bearing arm, {en} {w}", g, GREY, span(s * 36, s * 43), span(e * AXLE_Y - 15.2, e * AXLE_Y + 15.2), (11.7, 13.6)))
            da.append(cy(f"Damper, {en} {w}", g, INK, (s * 45.6, e * (AXLE_Y - 19), 19.5), 1.3, 12.0, "z"))
    part("Springs, two nests a wheel, soft coil with a stiff coil inside", 2 * (sum(c["lb"] for c in coils()) + 9), "count", sh, n=4, sprung=0.5, note="ride.py sizes them; 9 lb of seats a nest is a guess")
    part("Bearing arms, cast iron, with rubber pivot", 190 + 50, "count", [q for q in ar if "arm" in q["name"]], n=4, sprung=0.25)
    part("Axle bearings, 6 1/2 x 12", 95, "guess", [q for q in ar if "bearing" in q["name"]], n=4, sprung=0)
    part("Dampers", 25, "guess", da, n=4, sprung=0.5)
    # ============================ four drives: a servo motor, two gear steps and a case beside every wheel
    mo, ge = [], []
    for e, en in ENDS:
        for s, w in SIDES:
            g = f"motor-{en}-{w}"
            y = e * (AXLE_Y - 15.5)
            mo.append(cy(f"Servo motor, {en} {w}", g, "#2f8f9d", (s * 12.0, y, 17.0), 5.6, 12.0, "x"))
            mo.append(cy(f"Motor position sensor, {en} {w}", g, INK, (s * 5.4, y, 17.0), 2.0, 1.2, "x"))
            ge.append(ex(f"Gear case, {en} {w}", g, GREY, [(e * (AXLE_Y + 9.2), 12.5), (e * (AXLE_Y + 9.2), 20.5), (e * (AXLE_Y + 4), 25.4), (e * (AXLE_Y - 5), 25.4), (e * (AXLE_Y - 21), 22.4),
                                                           (e * (AXLE_Y - 21), 11.0), (e * (AXLE_Y - 9), 7.4), (e * (AXLE_Y + 4), 7.4)], span(s * 18.0, s * 24.6)))
    part("Servo motors, Cascadia SS-250-115", 126, "sheet", mo, n=4, sprung=0.4,
         src="57 kg: https://18ee8201-0d88-4084-82c8-3d41854c8186.filesusr.com/ugd/c4c070_212f3e832f4f4ac18a15605e7b51ff69.pdf")
    part("Gears, shafts and bearings, 9.5 to 1 in two steps", gears()["lb"], "count", [], n=4, at=[0, 0, 16.5], sprung=0.15)
    part("Gear cases, cast iron, with torque link", 175, "count", ge, n=4, sprung=0.25)
    # ============================ brakes
    di, ca, tr = [], [], []
    for e, en in ENDS:
        for s, w in SIDES:
            di.append(cy(f"Brake disc, {en} {w}", f"wheels-{en}", "#c2c7ca", (s * 10.5, e * AXLE_Y, Z_AXLE), DISC["od"] / 2 / .0254, DISC["thick"] / .0254, "x"))
            ca.append(bx(f"Brake caliper, {en} {w}", "brakes", RED, span(s * 5.2, s * 15.8), span(e * (AXLE_Y + 5.5), e * (AXLE_Y + 19.5)), (11, 23)))
            tr.append(bx(f"Magnetic track brake, {en} {w}", "track-brakes", RED, span(s * 27.6, s * 31.9), span(e * 89.3, e * 128.7), (PAN, PAN + 4.6)))
    part("Brake discs, 520 x 75 mm, vented iron", disc_kg()[0] / .45359237, "count", di, n=4, sprung=0, note="helper's count of the shape; two real Wabtec discs scaled to this size give 53 and 77 kg",
         src="size the caliper takes: https://railway-news.com/download/brakes-with-a-system-hanning-kahl/")
    part("Brake calipers, spring-applied", 187, "sheet", ca, n=4, sprung=0,
         src="85 kg, stand-in (Svendborg BSFI 300) for the Hanning & Kahl HYS 658: https://hvhindustrial.com/pdfs/BSFI-300-MonoSpring.pdf")
    part("Magnetic track brakes, 70 kN pull each, with lifting gear", 180, "guess", tr, n=4)
    part("Brake oil pumps, controller, valves, pipes", 141 + 66, "sheet", [bx("Brake oil pumps and controller", "brakes", RED, (-30, -8), (120, 130), (12.8, 27))],
         src="two pumps 32 kg each: https://railway-news.com/download/brakes-with-a-system-hanning-kahl/ ; the rest guess")
    # ============================ engine and power
    part("Engine, Cat C3.6 diesel, 142 hp", 840, "sheet",
         [bx("Engine block", "engine", GREEN, (-9, 9), (8, 34.3), (13, 30)), bx("Engine head and turbo", "engine", "#93ac97", (-11.1, 11.1), (10, 33), (30, 38.65)), bx("Engine sump", "engine", "#6d8571", (-7, 7), (9, 33), (7.65, 13))],
         at=[0, 21, 23], src="https://www.cat.com/en_US/products/new/power-systems/industrial/industrial-diesel-engines/1000022861.html")
    part("Exhaust cleaner, pipes, muffler, additive tank", 230, "guess", [cy("Exhaust cleaner", "engine", "#a9792b", (24, 16, 31), 6, 34, "y"), bx("Exhaust pipe", "engine", "#a9792b", (28, 46), (30, 33), (21, 24))])
    part("Air filter", 45, "guess", [cy("Air filter", "engine", PALE, (-24, 22, 31), 5.5, 18, "y")], src="car/model/air_filter.part.txt")
    part("Generator, Danfoss EM-PMI375-T800", 463 + 40, "sheet", [cy("Generator", "generator", "#c88a2b", (0, -5, 21), 8.9, 22, "y")],
         src="210 kg: https://assets.danfoss.com/documents/161618/AI269157546702zh-000101.pdf (plus 40 lb coupling, guess)")
    part("Cooling pack: radiator and fans", 300, "guess", [bx("Radiator", "cooling", INK, (-33, 33), (50, 62), (13, 40)), cy("Fan", "cooling", STEEL, (-16, 48.6, 26.5), 12, 2.6, "y"), cy("Fan", "cooling", STEEL, (16, 48.6, 26.5), 12, 2.6, "y")])
    part("Fuel tank with 50 gal", 355 + 90, "count", [bx("Fuel tank", "fuel", "#6b7f52", (-33, 33), (-44, -21), (13, 21.2))], note="66 x 23 x 8.2 in holds 54 gal")
    part("Battery, 60 kWh, 250 kW", 1300, "other", [bx("Battery", "battery", "#3d6fb0", (-24, 24), (-128, -50), (13, 27)), bx("Battery lid", "battery", "#6f97cc", (-24.6, 24.6), (-128.6, -49.4), (27, 28.2))], src="work/power-engineer/numbers.json")
    part("Power cabinet: rectifier and four motor drives", 640, "guess", [bx("Power cabinet", "cabinet", PALE, (-24, 24), (66, 90), (13, 38.5))], src="car/model/power_cabinet.part.txt")
    part("Voltage converter for the pickup, 1,500 to 800 V", 400, "other", [bx("Voltage converter", "cabinet", "#b9c2c8", (-24, 24), (94, 116), (13, 33))], src="work/power-engineer/numbers.json")
    part("Computers and radio, two sets", 160, "guess", [bx("Computers and radio, set 1", "computers", "#7a5aa6", (6, 30), (119, 130), (13, 27)), bx("Computers and radio, set 2", "computers", "#7a5aa6", (-30, -6), (-46.5, -30), (28, 38))], src="car/model/control_box.part.txt")
    part("Backup battery, 24 volts, for track brakes and computers", 110, "guess", [bx("Backup battery", "computers", "#4b4f8f", (14, 30), (-16, -4), (13, 22))])
    # ============================ pickup, sensors, plows, locks, covers
    sh = []
    for s, e, w in ((1, 1, "front right"), (-1, -1, "rear left")):
        g = "pickup-" + w.replace(" ", "-")
        sh += [bx(f"Pickup bracket, {w}", "springs", GREY, span(s * 44.6, s * 47.9), span(e * 164, e * 172), (10, 16)),
               bx(f"Pickup arm, {w}", g, "#e0b13a", span(s * 48, s * 59), span(e * 166, e * 170), (8.2, 10.6)),
               bx(f"Pickup shoe, {w}", g, "#a14b20", span(s * 59, s * 65), span(e * 160, e * 176), (8.6, 10.0))]
    part("Pickup shoe arms, one each side", 120, "other", sh, n=2, sprung=0, src="work/power-engineer/numbers.json")
    part("Sensor pods: radar, laser scanner, cameras, lamps", 105, "guess",
         [bx("Sensor pod", "sensors", INK, span(s * 26, s * 47), span(e * 240.2, e * 257), (29, 44)) for s, _ in SIDES for e, _ in ENDS]
         + [bx("Sensor window", "sensors", "#79c7d9", span(s * 29, s * 44), span(e * 257, e * 257.4), (33, 40)) for s, _ in SIDES for e, _ in ENDS], n=4, src="car/model/sensor_end.part.txt")
    plow = (2 * 49.7 * (16.6 - PLOW) * .375 + 96 * 8 * .1875 + 4 * 14 * 2.75 + 60) * ST
    sh = []
    for e, en in ENDS:
        sh += [bx(f"Snow plow, {en} left", "plows", DARK, (-48.5, 0.3), (e * 203 - .4, e * 203 + .4), (PLOW, 16.6), (0, 0, e * 10)),
               bx(f"Snow plow, {en} right", "plows", DARK, (-0.3, 48.5), (e * 203 - .4, e * 203 + .4), (PLOW, 16.6), (0, 0, -e * 10))]
        sh += [bx("Plow leg", "plows", DARK, span(s * 26.5, s * 29.5), span(e * 193, e * 196), (12, 28)) for s, _ in SIDES]
    part("Snow plows", plow, "count", sh, n=2)
    part("End locks", 450, "other", [], n=2, at=[0, 0, 34.5], src="work/lock-engineer/numbers.json (not drawn, its pocket is left empty)")
    part("Side covers, lamps, steps", 162, "guess",
         [bx("Side cover", "covers", "#f3f4f1", span(s * 47.55, s * 47.75), span(e * 4, e * 132), (PAN + 6, 25.8)) for s, _ in SIDES for e, _ in ENDS], src="car/weigh.py")
    sub = sum(p["total"] for p in PARTS)
    zc = sum(p["total"] * p["at"][2] for p in PARTS) / sub
    part("Allowance: wiring, pipes, welds, bolts, paint, oil and coolant, 8%", .08 * sub, "guess", [], at=[0, 0, zc], note="car/weigh.py used 6%")
    return PARTS


def gears():
    """Two gear steps, 9.5 to 1, sized for the motor's full peak. Steel gears, spur, weight counted as solid discs less webs."""
    big, pin2, g1, p1 = 16.0, 4.6, 8.7, 3.187                                # pitch diameters, in
    ratio = big / pin2 * g1 / p1
    face2, face1 = 3.2, 1.9
    lb = (math.pi / 4 * ((big ** 2 - 8.2 ** 2) * face2 * .72 + pin2 ** 2 * 4.6 + (g1 ** 2 - 2.5 ** 2) * face1 * .75 + p1 ** 2 * 3.5) * ST
          + 2 * 17 + 2 * 5 + 2 * 3 + 9)                                       # two big axle bearings, four small ones, shaft: guess
    return dict(ratio=ratio, big=big, pin2=pin2, g1=g1, p1=p1, face1=face1, face2=face2, lb=lb)


def box_shapes():
    """The shipping container, for the drawings and the 3D page. Not part of the car's weight."""
    out = [bx("Shipping box, 40 ft", "box", BLUE, (-47, 47), (-239.4, 239.4), (FLOOR + .6, FLOOR + 113.4))]
    for s, _ in SIDES:
        for e, _ in ENDS:
            for z in (FLOOR, FLOOR + 114 - 4.65):
                out.append(bx("Box corner casting", "box", "#123763", span(s * 41.6, s * 48), span(e * 233, e * 240), (z, z + 4.65)))
    return out


def totals(parts=None):
    p = parts or PARTS
    w = sum(q["total"] for q in p)
    c = [sum(q["total"] * q["at"][i] for q in p) / w for i in range(3)]
    un = sum(q["total"] * (1 - q["sprung"]) for q in p)
    return dict(lb=w, cg=c, unsprung=un)


def edges(s):
    """Outside box of a shape: ((x0,x1),(y0,y1),(z0,z1)). Turned plates are given a little extra."""
    if s["shape"] == "box":
        a, z = s["at"], s["size"]
        e = [(a[i] - z[i] / 2, a[i] + z[i] / 2) for i in range(3)]
        if any(s["turn"]):
            g = math.sin(math.radians(abs(s["turn"][2]))) * z[0] / 2
            e[1] = (e[1][0] - g, e[1][1] + g)
        return e
    if s["shape"] == "cylinder":
        i = "xyz".index(s["axis"])
        return [(s["at"][k] - (s["length"] / 2 if k == i else s["radius"]), s["at"][k] + (s["length"] / 2 if k == i else s["radius"])) for k in range(3)]
    ys, zs = [p[0] for p in s["points"]], [p[1] for p in s["points"]]
    return [(min(s["from"], s["to"]), max(s["from"], s["to"])), (min(ys), max(ys)), (min(zs), max(zs))]


def hits(e, zone, gap=0.0):
    return all(e[i][0] < zone[k][1] - gap and e[i][1] > zone[k][0] + gap for i, k in enumerate("xyz"))


def check():
    """The promises made to the other engineers, tested on the real shapes."""
    build()
    shapes = [s for p in PARTS for s in p["shapes"]]
    res = []
    for sgn, nm in ((1, "+y end"), (-1, "-y end")):
        z = dict(x=POCKET["x"], y=span(sgn * POCKET["y"][0], sgn * POCKET["y"][1]), z=POCKET["z"])
        bad = sorted({s["name"] for s in shapes if hits(edges(s), z, 0.001)})
        res.append((f"lock pocket is empty, {nm}", not bad, ", ".join(bad) or "nothing inside it"))
    wide = [s["name"] for s in shapes if max(abs(edges(s)[0][0]), abs(edges(s)[0][1])) > 48.001 and not s["group"].startswith("pickup") and s["group"] != "plows"]
    res.append(("nothing but the pickup is wider than the 96 in box", not wide, ", ".join(sorted(set(wide))) or "48.0 in each side at most"))
    for s_, e_, nm in ((1, 1, "right"), (-1, -1, "left")):
        zone = [span(s_ * PICKUP["x"][0], s_ * PICKUP["x"][1]), span(e_ * PICKUP["y"][0], e_ * PICKUP["y"][1]), PICKUP["z"]]
        mine = [edges(s) for s in shapes if s["group"].startswith("pickup") and (s["at"][0] > 0) == (s_ > 0)]
        ok = all(m[i][0] >= zone[i][0] - .01 and m[i][1] <= zone[i][1] + .01 for m in mine for i in range(3))
        res.append((f"pickup stays in its room, {nm} side", ok, f"reaches {max(max(abs(m[0][0]), abs(m[0][1])) for m in mine):.0f} in from the middle of the track"))
    low = min(((edges(s)[2][0], s["name"]) for s in shapes if s["group"] not in ("plows",) and not s["group"].startswith(("wheels", "motor", "pickup", "springs"))))
    res.append((f"nothing on the springs hangs below {PAN} in", low[0] >= PAN - .03, f"lowest is {low[1]}, {low[0]:.2f} in"))
    left = PLOW - SPRING["stop"]
    res.append(("snow plow can't touch the rail, even with the springs on their stops", left >= 1.5, f"{left:.1f} in left at worst (reset for wheel wear)"))
    port = [s["name"] for s in shapes for e in (1, -1) if hits(edges(s), dict(x=(-48, 48), y=span(e * 240, e * 249), z=(44.5, 66)), .01)]
    res.append(("clear lane for the port's arms past the box ends", not port, ", ".join(port) or "clear"))
    # moving parts against fixed parts: wheels, drives and brakes may rise this much toward the frame
    rise = 3.1
    fixed = [s for s in shapes if s["group"] in ("frame", "engine", "generator", "battery", "cabinet", "cooling", "fuel", "computers", "plows", "track-brakes")
             or "oil pumps" in s["name"]]
    moving = [s for s in shapes if s["group"].startswith(("wheels", "motor")) or "caliper" in s["name"] or "Axle bearing" in s["name"]]
    bad = set()
    for m in moving:
        em = edges(m)
        em = [em[0], em[1], (em[2][0], em[2][1] + rise)]
        for f in fixed:
            ef = edges(f)
            if f["shape"] == "extrude":                      # the side beam: use its depth at that place, not its outside box
                y = min(abs(em[1][0]), abs(em[1][1]))
                ef = [ef[0], ef[1], (B["top"] - beam_depth(y), B["top"])]
            if hits(em, dict(x=ef[0], y=ef[1], z=ef[2]), .01):
                bad.add(f"{m['name']} and {f['name']}")
    res.append((f"wheels, drives and brakes clear the frame when the springs squeeze {rise} in more", not bad, "; ".join(sorted(bad)) or "clear"))
    eq = [s for s in shapes if s["group"] in ("engine", "generator", "battery", "cabinet", "cooling", "fuel", "computers", "track-brakes") or "oil pumps" in s["name"]]
    bad = {f"{a['name']} and {b['name']}" for i, a in enumerate(eq) for b in eq[i + 1:] if a["group"] != b["group"] and hits(edges(a), dict(zip("xyz", edges(b))), .05)}
    fr = [s for s in shapes if s["group"] == "frame" and s["name"] not in ("Drip pan",)]
    bad |= {f"{a['name']} and {b['name']}" for a in eq for b in fr if b["shape"] == "box" and hits(edges(a), dict(zip("xyz", edges(b))), .05)}
    res.append(("machinery does not overlap itself or the frame", not bad, "; ".join(sorted(bad)) or "clear"))
    return res


build()

if __name__ == "__main__":
    print("DOES IT FIT?  (tested on the shapes in this file)")
    for label, ok, got in check():
        print(f"  {'PASS' if ok else 'FAIL'}  {label:<88s} {got}")
    print(f"  shapes for the 3D page: {sum(len(p['shapes']) for p in PARTS) + len(box_shapes())}")
