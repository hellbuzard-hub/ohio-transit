"""The long car: carries one 53 ft box, or a 40 ft one. It is the lead's no-engine car (work/lead/car2) with a "nose" bolted on each end.

Run: python3 work/car-engineer/long53/long53.py        (about a minute, needs numpy and shapely; add -v for every line of the borrowed scripts)
It loads that car, adds the parts below, and runs the car engineer's own weight, frame, ride and brake scripts and the lock engineer's own
joining model on it. It writes numbers.json and model3d.json beside itself and nothing anywhere else.
Inches and pounds. x across, y along, z up from the rail, middle of the car at 0. "guess" marks what nobody has looked up.
"""
import ast, contextlib, io, json, math, os, random, sys, types
sys.dont_write_bytecode = True                                  # leave no cache files in the other folders
import numpy as np
MY = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(MY, "..", "..", ".."); VERBOSE = "-v" in sys.argv
AT = lambda *p: os.path.join(ROOT, *p)

# ------------------------------------------------------------------ the 53 ft box
SEABOX, UP = "https://www.seabox.com/products/detail/SB5531.9-53ft-dry-freight", "https://www.up.com/shipping/intermodal/emp/empcont"
NSRULE = "https://qawww.norfolksouthern.com/content/dam/nscorp/pdf/intermodal-equipment-specifications.pdf"      # widest box they take: 8 ft 6 in
FITTINGS, PATENT = "https://www.discovercontainers.com/?p=8586", "https://patents.google.com/patent/US8689424"
STG = "https://www.stgusa.com/wp-content/uploads/2024/03/Domestic-Container-Specification.pdf"
RXO = "https://rxo.com/resources/shipper/intermodal-containers/"
LONG, WIDE, TALL = 636.0, 102.0, 114.5                          # outside, SEABOX
EMPTY, EMPTY_LOW, EMPTY_HIGH, FULL = 10300.0, 10000.0, 11070.0, 67200.0     # UP: 10,200 aluminum, 10,300 steel; STG 10,000; SEABOX 11,070. Top weight: UP and SEABOX. STG rates its boxes 71,650, more than this car takes
FIT_X, FIT_Y = 2259 / 25.4 / 2, 11985 / 25.4 / 2                # the eight extra fittings, "40ft apart", holes set in to match a 40 ft box: FITTINGS (2,260 mm in PATENT)
END_X = 2448 / 25.4 / 2                                         # holes at the 53 ft ends sit wider: PATENT (a ship version of the box)
PALLETS = {40: 20, 53: 26}                                      # RXO

# ------------------------------------------------------------------ the nose: what makes the car long
D = LONG / 2 - 240.0                                            # 78 in: the 53 ft box sticks out this much further than a 40 ft one
NOSE_T, STRUT, STRUT_Y, ARM3 = 0.3125, (4, 4, 0.25), (236.0, 264.0), (3, 3, 0.25)
FACE, PIVOT, PLATE = 262.0 + D, 227.0 + D, 200.0 + D            # the lock moves out by the same 78 in: work/lock-engineer/lock.py
SHORT, LONGC = dict(F=262.0, P=227.0, half=240.0, w=48.0), dict(F=FACE, P=PIVOT, half=LONG / 2, w=WIDE / 2)
TIE, PIN = math.dist((35.5, STRUT_Y[0], 40.1), (6, STRUT_Y[1], 34.5)), 1.5      # in: length of a nose tie, and of the pin through each of its ends
ARM = 35.0                                                      # lock pivot to lock face
KNEE = 9200.0                                                   # lb: load at which the stiff inner coil joins in. 8,500 on the 40 ft car. The heavier empty box sits right at 8,500 and fails the
                                                                # factory curve at 1.02 of 1.0. Best of 15 settings tried (3 spring rates, 5 start loads). Its price: the lock sits 0.23 in lower under a full box

checks = []                                                     # (group, passed, words, must, so). must = False: a limit to live with. so = the closest thing that works


def line(group, ok, words, must=True, so=""):
    checks.append((group, bool(ok), words, must, so)); print(f"  {'PASS' if ok else 'FAIL'}  {words}")


# ------------------------------------------------------------------ borrow the newest car without touching it
c2 = types.ModuleType("car2"); c2.__file__ = os.path.join(MY, "build.py")                # it takes this folder for its own
exec(compile(open(AT("work", "lead", "car2", "build.py"), encoding="utf-8").read(), "build.py", "exec"), c2.__dict__)
c2.my_open = lambda p, mode="r", *a, **k: open(p, mode, *a, **k) if "w" not in mode else (open(os.path.join(MY, "model3d.json"), mode, *a, **k) if p.endswith("model3d.json") else io.StringIO())
car, build2 = c2.car, c2.car.build
bx, ST, tube = car.bx, car.ST, car.tube_section


def grow(car):
    """The parts that turn the 40 ft car into the long one."""
    P = car.PARTS; P[:] = [p for p in P if not p["name"].startswith("Allowance")]; car.SPRING["knee"] = KNEE
    ends, sides = car.ENDS, car.SIDES; mir = lambda e, a, b: car.span(e * a, e * b)
    car.part("Center beams past the car's ends (the noses), 12 x 12 x 5/16 in", tube(12, 12, NOSE_T)["A"] * D * ST, "count",
             [bx(f"Nose beam, {en}", "frame", car.ORANGE, (-6, 6), mir(e, 201, PLATE - 1), (28.5, 40.5)) for e, en in ends], n=2)
    run, z0 = TIE, 37.3
    mid, turn = ((35.5 + 6) / 2, sum(STRUT_Y) / 2), math.degrees(math.atan2(STRUT_Y[1] - STRUT_Y[0], 35.5 - 6))
    car.part("Ties from the side beams to the noses, 4 x 4 x 1/4 in tube, pinned", tube(*STRUT)["A"] * run * ST, "count",
             [bx(f"Nose tie, {en}", "frame", car.ORANGE, (s * mid[0] - run / 2, s * mid[0] + run / 2), (e * mid[1] - 2, e * mid[1] + 2), (z0 - 2, z0 + 2), (0, 0, -s * e * turn)) for e, en in ends for s, _ in sides], n=4)
    car.part("Pins and 1 in lugs at the ends of the ties", (2 * 4 * 6 * 1.0 + math.pi / 4 * PIN ** 2 * 6) * ST, "count", [], n=8, at=[0, 0, z0])
    car.part("Lock plates at both ends of each nose, 1 in, with gussets", (14 * 14 + 150) * ST, "count",
             [bx("Nose plate", "frame", car.STEEL, (-7, 7), mir(e, *y), (27.5, 41.5)) for e, _ in ends for y in ((200, 201), (PLATE - 1, PLATE))], n=4)
    arm = tube(*ARM3)["A"] * ST
    car.part("Sensor pod arms, 3 x 3 x 1/4 in tube", arm * (2 * 30.5 + 2 * (318.2 - 274)), "count",
             [bx("Sensor arm", "frame", car.DARK, car.span(s * 6, s * 38), mir(e, 271, 274), (33, 36)) for e, _ in ends for s, _ in sides]
             + [bx("Sensor arm", "frame", car.DARK, car.span(s * 35, s * 38), mir(e, 274, 318.2), (33, 36)) for e, _ in ends for s, _ in sides], n=2)
    car.part("Sensor, brake and lock cables along the noses", 30, "guess", [bx("Cable tray", "frame", car.GREY, (-5, 5), mir(e, 203, 270), (40.5, 41.5)) for e, _ in ends], n=2)
    for p in P:                                                  # the sensor pods move out with the box's end
        if p["name"].startswith("Sensor pods"):
            for q in p["shapes"]: q["at"][1] += math.copysign(D, q["at"][1])
    sub = sum(p["total"] for p in P)
    car.part("Allowance: wiring, pipes, welds, bolts, paint and coolant, 8%", .08 * sub, "guess", [], at=[0, 0, sum(p["total"] * p["at"][2] for p in P) / sub])


def box53():
    """The 53 ft box, for the 3D page. Steel posts and fittings at the 40 ft spots, plain corners at its ends."""
    f, blue, dark, sp = car.FLOOR, car.BLUE, "#123763", car.span
    out = [bx("Shipping box, 53 ft", "box", blue, (-50, 50), (-317.4, 317.4), (f + .6, f + TALL - .6))]
    for s in (-1, 1):
        for e in (-1, 1):
            out.append(bx("Post at the 40 ft spot", "box", dark, sp(s * 50, s * 51), sp(e * 232.4, e * 239.4), (f + .6, f + TALL - .6)))
            for z in (f, f + TALL - 4.65):
                out.append(bx("Fitting at the 40 ft spot", "box", dark, sp(s * 41.6, s * 50.9), sp(e * 232.4, e * 239.4), (z, z + 4.65)))
                out.append(bx("Fitting at the box's end", "box", dark, sp(s * 44.6, s * 51), sp(e * 311, e * 318), (z, z + 4.65)))
    return out


def nose(self, e, a, at):
    """The nose, for the car engineer's frame model. The lock's pull goes in at its swing pin, where it really acts."""
    self.root, self.tip = getattr(self, "root", {}), getattr(self, "tip", {})
    r = self.root[e] = self._link(a, 0.0, e * 200.0, 34.5); pts = [r] + [self.node(0, e * y, 34.5) for y in (222.0, 243.0, STRUT_Y[1], PLATE)]
    for p, q in zip(pts, pts[1:]): self.bar(p, q, tube(12, 12, NOSE_T), "nose beam")
    pinned = dict(tube(*STRUT)); pinned.update({k: pinned[k] * 1e-4 for k in ("Iv", "Ih", "J")}, cv=0.0, ch=0.0)        # one pin at each end: it can pull and push but not bend
    for s in (-1, 1):
        i, j = self._link(at(s, e * car.CORNER_Y), s * 35.5, e * STRUT_Y[0], 40.1), self._link(pts[3], s * 6.0, e * STRUT_Y[1], 34.5)
        self.bar(i, j, pinned, "nose ties")
    self.tip[e] = pts[-1]; self.lock[e] = self._link(pts[-1], 0.0, e * PIVOT, 34.5)


def fix_frame(s):
    new = (s.replace("self.lock[e] = self._link(a, 0.0, e * 200.0, 34.5)", "self.nose(e, a, at)").replace('* p["lb"] * 31.0', '* p["lb"] * 4.0')
           .replace('startswith("Snow"):\n                for e in (1, -1):\n                    f[6 * self.lock[e] + 2]', 'startswith("Snow"):\n                for e in (1, -1):\n                    f[6 * self.root[e] + 2]')
           .replace('elif p["name"].startswith(("Sensor", "Corner pads")):', 'elif p["name"].startswith("Sensor"):\n                for e in (1, -1):\n                    f[6 * self.tip[e] + 2] -= p["total"] / 2\n            elif p["name"].startswith("Corner pads"):'))
    assert new.count("self.root[e]") == 1 and new.count("self.tip[e]") == 1 and "self.nose(" in new and "* 4.0" in new; return new


def quiet(fn, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = fn(*a, **k)
    if VERBOSE: print(b.getvalue())
    return r, b.getvalue()


def lock_places(fr, to_pivot, lb, unsprung, knee, empty, light):
    """For each load: height of the lock's swing pin, and how much that end of the car points up (in per in). Springs by hand, bending and tilt from the frame model.
    Set so a bare car's lock face is 35.5 in above the rail, as on the 40 ft car."""
    out, d, S = {}, fr.dead(), car.SPRING
    for name, box, shift in (("bare", 0, 0), ("empty box", empty, 0), ("light goods", light, 0), ("full box", FULL, 0), ("heavy end", FULL, .1)):
        on = (lb - unsprung + box) / 4; sink = on / S["k1"] if on < knee else knee / S["k1"] + (on - knee) / S["k2"]
        u = fr.solve(d + fr.box(box, shift)); i = fr.lock[1]; out[name] = (u[6 * i + 2] + u[6 * i + 3] * to_pivot - sum(u[6 * j + 2] for j in fr.seat) / 8 - sink, u[6 * i + 3])
    up = 35.5 - out["bare"][0] - ARM * out["bare"][1]; return {k: (h + up, t) for k, (h, t) in out.items()}


# ================================================================== the 40 ft car first, for comparing
car.build(); weigh = c2.load("weigh"); W40 = weigh.summary(); frame40 = c2.load("frame"); R40 = quiet(frame40.report)[0]; f40 = frame40.Frame()
rm0 = c2.load("ride_model")                                      # the ride model as it stands
LIGHT = 1000.0                                                   # lb a pallet of light goods, guess
S40 = lock_places(f40, 27.0, W40["lb"], 2 * W40["unsprung_axle"], car.SPRING["knee"], 8800.0, 8800 + 20 * LIGHT)
p40 = rm0.car(car_lb=W40["lb"], car_cg_in=W40["cg"][2], unsprung_axle_lb=W40["unsprung_axle"], frame_twist=f40.twist_rate(), spring=(car.SPRING["k1"], car.SPRING["knee"], car.SPRING["k2"]), damp=300.0, spring_half_in=car.BEARING_X)
w40, LV40 = rm0.Model(p40, "empty box"), max(rm0.Model(p40, b).curve(300.0, 3.0, 2.25, 57.75)[0] for b in rm0.BOXES)

# ================================================================== now the long car
def build(): build2(); grow(car); return car.PARTS
car.build = build; car.build(); car.POCKET = dict(x=(-24, 24), y=(PLATE, 270 + D), z=(23, 47)); car.box_shapes = box53
W = weigh.summary(); LB, HIGH = W["lb"], W["high"]

if __name__ == "__main__":
    print("THE LONG CAR, 53 FT BOX\n\n1. WEIGHT AND FIT")
    extra = LB - W40["lb"]
    print(f"  Length over the locks {2 * FACE / 12:.2f} ft (40 ft car: 43.67). 28 ft between axles, unchanged. Empty {LB:,.0f} lb ({W['low']:,.0f} to {HIGH:,.0f}), {extra:,.0f} lb more. Center of gravity {W['cg'][2]:.1f} in up")
    line("weight", HIGH <= 38000, f"38,000 lb or less, empty, even at the high end: {LB:,.0f} likely, {HIGH:,.0f} high")
    wheel = (LB / 2 + FULL * .6) / 2; line("weight", wheel <= 32875, f"heaviest wheel, full box with 60% of its load at one end: {wheel:,.0f} lb of the wheel's 32,875")
    line("fit", abs(FIT_X - car.CORNER_X) < .1 and abs(FIT_Y - car.CORNER_Y) < .1, f"the box's 40 ft fittings land on our corner locks: holes at x {FIT_X:.2f}, y {FIT_Y:.2f} in; locks at {car.CORNER_X}, {car.CORNER_Y}")
    for label, ok, got in car.check(): line("fit", ok, f"{label}: {got}")
    under = [(car.edges(s)[2][1], s["name"]) for p in car.PARTS for s in p["shapes"] if max(abs(car.edges(s)[1][0]), abs(car.edges(s)[1][1])) > 241]
    line("fit", max(under)[0] < car.FLOOR - 1, f"nothing on the nose touches the box above it: highest is the {max(under)[1].lower()}, {car.FLOOR - max(under)[0]:.1f} in below the box's floor")
    lane = [s["name"] for p in car.PARTS for s in p["shapes"] for e in (1, -1) if car.hits(car.edges(s), dict(x=(-48, 48), y=car.span(e * LONG / 2, e * (LONG / 2 + 9)), z=(44.5, 66)), .01)]
    line("fit", not lane, "clear lane for the port's arms past the 53 ft box's ends, and past a 40 ft box's ends too")

    print("\n2. FRAME")
    frame = c2.load("frame", fix=fix_frame); frame.Frame.nose = nose; R, said = quiet(frame.report); fr = frame.Frame(); d, one = fr.dead(), fr.box(FULL)
    for ln in said.splitlines():
        if ln.strip().startswith("FAIL"): line("frame", False, ln.strip()[4:].strip())
    w = R["res"][R["worst"]]; line("frame", w[2], f"at least twice as strong as the worst load: {w[1]:.2f} times under yield, {w[0]:,.0f} psi, {R['worst'].replace('TWICE', 'twice')}")
    line("frame", all(r[2] for r in R["res"].values()), f"all {len(R['res'])} loads in frame.py, now with the lock {D:.0f} in further out (40 ft car {R40['res'][R40['worst']][1]:.2f} times at worst)")
    over = 50000 / frame.worst(fr, d + 2 * one + fr.locks(50000, 12))[0]
    for nm, f, lim, need in (("a 50,000 lb pull, twice a full box", d + 2 * one + fr.locks(50000, 12), 50000, 2), ("a 120,000 lb push, full box, no lasting bend", d + one + fr.locks(-120000, 12), 50000, 1),
                             ("a 170,000 lb pull, full box, no break", d + one + fr.locks(170000, 12), 65000, 1)):                    # loads asked for in work/lock-engineer/report.md; 50,000 psi bends this steel, 65,000 breaks it (usual, guess)
        s, g, st = frame.worst(fr, f); line("frame", lim / s >= need, f"{nm}, lock's neck hard over at its 12 degree stop: {s:,.0f} psi in the {g}, {lim / s:.2f} times (needs {need})")
    u, u2 = fr.solve(d + one + fr.locks(170000, 12)), fr.solve(d + one + fr.locks(-120000, 12)); q = next((k @ (t @ u[ix])) for (ix, k, t, s, g), (a, b, *_) in zip(fr.parts, fr.el) if g == "nose beam" and a == fr.root[1])
    bolt = abs(q[0]) / 8 + (abs(q[4]) + abs(q[5])) / (4 * 10.0); line("frame", bolt < 72700, f"eight 1 in bolts hold the nose to today's lock plate: {bolt:,.0f} lb on the worst bolt at 170,000 lb of pull; a grade 8 bolt takes about 72,700 (usual value, guess)")
    tie = max(abs((k @ (t @ uu[ix]))[0]) for uu in (u, u2) for ix, k, t, s, g in fr.parts if g == "nose ties"); hold, buckle = 2 * math.pi / 4 * PIN ** 2 * 57700, math.pi ** 2 * 29e6 * tube(*STRUT)["Iv"] / TIE ** 2
    line("frame", tie * 1.5 < min(hold, buckle), f"nose ties: {tie:,.0f} lb at worst; their {PIN} in pins hold {hold:,.0f} and a tie buckles at {buckle:,.0f} (usual strengths, guess)")
    print(f"        corners sag {R['sag']['full box'][0]:.2f} in under a full box (40 ft car {R40['sag']['full box'][0]:.2f}): the box stands on the same four spots")

    print("\n3. RIDE, WIND AND BRAKES")
    sp = [(p["total"] * p["sprung"], [s for s in p["shapes"]], p["at"][1]) for p in car.PARTS]     # how spread out the car's own weight is along its length
    yaw = math.sqrt(sum(m * (np.mean([((car.edges(s)[1][0] + car.edges(s)[1][1]) / 2) ** 2 + (car.edges(s)[1][1] - car.edges(s)[1][0]) ** 2 / 12 for s in sh]) if sh else 135.0 ** 2) for m, sh, _ in sp) / sum(m for m, *_ in sp))
    rm = c2.load("ride_model", fix=lambda s: s.replace('w, h, ln = 96.0, p["box_height_in"], 480.0', f'w, h, ln = {WIDE}, p["box_height_in"], {LONG}').replace("CD_SIDE * q * 480.0", f"CD_SIDE * q * {LONG}"))
    ride = c2.load("ride", fix=lambda s: s.replace('p = dict(car_lb=w["lb"],', f'p = dict(box_empty_lb={EMPTY}, box_height_in={TALL}, length_ft={2 * FACE / 12}, car_yaw_gyr_in={yaw:.0f}, car_lb=w["lb"],').replace('"empty box": 8800', f'"empty box": {EMPTY}').replace("fr.box(8800)", f"fr.box({EMPTY})"))
    r, said = quiet(ride.report); rows = [" ".join(x.split()) for x in said.split("WHAT FAILS")[0].splitlines() if x.strip()[:4] in ("PASS", "FAIL")]
    known = ("side wind at 45", "class 1", "snow plow"); new = [x for x in rows if x.startswith("FAIL") and not any(k in x for k in known)]
    line("ride", not new, f"{sum(x.startswith('PASS') for x in rows)} of the {len(rows)} ride lines pass on class 4 track (sway, twists, dips, low joints, main curves, springs) and none fails that the 40 ft car passes. The stiff coil starts {(KNEE - 8500) / car.SPRING['k1']:.2f} in later: a thinner spacer")
    for x in new: line("ride", False, x[5:])
    one1 = next(max(float(t) for t in x.split("class 1")[1].split()[:3]) for x in rows if "300 ft factory curve class 1" in x)
    line("ride", one1 <= 1, f"300 ft factory curve on class 1 track, the worst kept: side push {one1:.2f} of the wheel's load, limit 1.0. The 40 ft car misses it too", must=False, so="keep factory curves to class 2, already the rule for the 40 ft car")
    for x in rows:
        if "snow plow stays" in x: line("ride", x.startswith("PASS"), x[5:] + ". The 40 ft car misses it too", must=False, so="same plow and same 0.4 in miss as today")
    p = ride.final_car(fr.twist_rate()); me = ride.Model(p, "empty box"); tip = me.wind_limit(0.0); pull = ride.curve_pull
    line("wind", tip >= 75, f"parked, empty tall box: a side wind tips it at {tip:.0f} mph, needs 75 (40 ft car {w40.wind_limit(0.0):.0f})")
    line("wind", r["wind"][45] >= 75, f"empty box at 45 mph in the sharpest main curve, 10% of the load left on the light wheels: {r['wind'][45]:.0f} mph of wind, not 75 (40 ft car {w40.wind_limit(.1, 45, pull(45)):.0f}). RULE: slow to 30 mph in gusts over {r['rule'][0]}, stop over {r['rule'][1]} (40 ft car 65 and 75)", must=False, so="the speed rule on this line; a full box is far steadier")
    b, said = quiet(c2.load("brakes").report); bad = [" ".join(x.split()) for x in said.splitlines() if x.strip().startswith("FAIL")]
    line("brakes", b["flat"] <= 750, f"stops in 750 ft from 45 mph, flat wet rail, full box, wheel brakes alone: {b['flat']:.0f} ft. Weight doesn't change it: the sums already use 38,000 lb of car")
    line("brakes", b["worst"] <= 750, f"down 3% and slow to bite, with the four track brakes at the low guess of their grip: {b['worst']:.0f} ft ({len(bad)} FAIL lines on worse days, the same as the 40 ft car)")
    m = c2.load("motors", fix=lambda s: s.replace("ROLL, CDA = 0.002, 8.0", "ROLL, CDA = 0.002, 8.9")); kw = lambda n: n * 250 * .92 - 5 * m.TO_WHEEL      # 8.9 m2: 6% wider, some more skin (guess)
    hill = [m.climb_speed(LB + FULL, .03, 4, kw(n)) for n in (2, 1)]; line("hills", hill[1] >= 30, f"30 mph up 3% with a full box: {hill[0]:.0f} mph on both batteries, {hill[1]:.0f} with one dead")

    print("\n4. CURVES  (the lock engineer's own track sums, curves.py)")
    cv = types.ModuleType("curves"); exec(compile(open(AT("work", "lock-engineer", "curves.py"), encoding="utf-8").read(), "curves.py", "exec"), cv.__dict__)
    FT = 12.0; into = lambda R_: [(1500, 0), (2500, R_ * FT)]; steady = lambda R_: [(4000, R_ * FT)]

    def meet(pieces, A, B):
        """Car A behind, car B ahead, slid along the track a foot at a time. Free: how far apart the two lock faces are. Locked: how far the necks swing."""
        ln = cv.Line(pieces); s = np.arange(60.0, ln.s[-1] - 1200, 12.0); c1, f1 = ln.car(s); base = s + A["F"] + B["F"]
        lo, hi = base - 24, base + 36
        for _ in range(24):
            t = (lo + hi) / 2; c, f = ln.car(t); gap = (((c - B["F"] * f) - (c1 + A["F"] * f1)) * f1).sum(-1); lo, hi = np.where(gap > 0, lo, t), np.where(gap > 0, t, hi)
        off, deg = cv.side(f1, (c - B["F"] * f) - (c1 + A["F"] * f1)), -cv.ang(f1, f)
        lo, hi = base - 44, base + 51
        for _ in range(24):
            t = (lo + hi) / 2; c, f = ln.car(t); far = np.linalg.norm((c - B["P"] * f) - (c1 + A["P"] * f1), axis=-1) > 2 * ARM; lo, hi = np.where(far, lo, t), np.where(far, t, hi)
        n = (c - B["P"] * f) - (c1 + A["P"] * f1); swing = np.maximum(np.abs(cv.ang(f1, n)), np.abs(cv.ang(f, n)))
        side = lambda v: np.stack([v[..., 1], -v[..., 0]], -1)
        def apart(ha, wa, hb, wb):
            """Gap between the facing ends of the locked cars; under 0 they'd overlap. Each corner is measured from the other end's flat face."""
            g = []
            for o, u_, h1, w1, O, U, h2, w2, sg in ((c1, f1, ha, wa, c, f, hb, wb, 1), (c, f, hb, wb, c1, f1, ha, wa, -1)):
                for k in (-1, 1):
                    v = O - sg * h2 * U + k * w2 * side(U) - (o + sg * h1 * u_); g.append(np.where(np.abs((v * side(u_)).sum(-1)) <= w1 + .01, sg * (v * u_).sum(-1), 1e9).min())
            return min(g)
        i = np.abs(off).argmax(); return dict(off=abs(off[i]), pair=(round(float(off[i]), 1), round(float(deg[i]), 1)), deg=np.abs(deg).max(), swing=swing.max(), boxes=apart(A["half"], A["w"], B["half"], B["w"]), pods=apart(A["F"] - 4.6, 47.0, B["F"] - 4.6, 47.0))
    old = meet(cv.CASES["Straight into a 300 ft factory curve"], SHORT, SHORT); olds = meet(cv.CASES["300 ft S curve, no straight between"], SHORT, SHORT)
    line("check", abs(old["off"] - 5.6) < .1 and abs(old["swing"] - 6.8) < .1 and abs(olds["swing"] - 9.5) < .1, f"my copy gives the lock engineer's numbers for two 40 ft cars: {old['off']:.1f} in off, neck {old['swing']:.1f} and {olds['swing']:.1f} degrees")
    PAIRS = (("two long cars", LONGC, LONGC), ("long behind short", LONGC, SHORT), ("short behind long", SHORT, LONGC), ("two 40 ft cars", SHORT, SHORT)); LP = PAIRS[:3]
    SLACK = math.degrees(2 * 1.4 / (2 * ARM)); STOP, REACH, PLAN = 12.0, 6.0, 5.6          # neck slack from wheel and spring play, neck stop (sim2d.py), the lock's proven reach (join.py --reach), the worst it was planned for
    print(f"  {'':<46s}" + "".join(f"{n:>24s}" for n, *_ in PAIRS)); tab = {}
    for name, pc in (("straight into 1,000 ft", into(1000)), ("steady 1,000 ft", steady(1000)), ("straight into 500 ft (a plant's turnout)", into(500)), ("straight into 300 ft", into(300)), ("steady 300 ft", steady(300))):
        tab[name] = [meet(pc, A, B) for _, A, B in PAIRS]
        print(f"  {name:<46s}" + "".join(f"{x['off']:>9.1f} in{x['deg']:>5.1f}d{x['swing'] + SLACK:>5.1f}n" for x in tab[name]))
    print("  (in = lock faces miss by this much sideways; d = angle between the cars; n = degrees the locked neck swings, 2.3 of play included. The lock takes 6.0 in, 8.3 d and 12 n)")
    for name, w_ in (("straight into 1,000 ft", "1,000 ft curve"), ("straight into 300 ft", "300 ft curve")):
        for (pn, *_), x in zip(LP, tab[name]):
            other = tab[name.replace("straight into", "steady")][[n for n, *_ in PAIRS].index(pn)]
            line("join", max(x["off"], other["off"]) <= REACH and max(x["deg"], other["deg"]) <= 8.3, f"{pn} lock on a {w_}: {max(x['off'], other['off']):.1f} in and {max(x['deg'], other['deg']):.1f} degrees out of line, the lock takes 6.0 and 8.3", must="1,000" in w_, so="join on gentler curves, pass 300 ft curves alone")
    def tightest(ok):
        lo, hi = 150.0, 3000.0
        for _ in range(10):
            t = (lo + hi) / 2; lo, hi = (lo, t) if ok(t) else (t, hi)
        return math.ceil(hi / 10) * 10
    joinR = {n: tightest(lambda R_: (lambda a, b_: max(a["off"], b_["off"]) <= PLAN and max(a["deg"], b_["deg"]) <= 8.3)(meet(into(R_), A, B), meet(steady(R_), A, B))) for n, A, B in PAIRS}
    ess = lambda R_, flat: [(1500, R_ * FT)] + ([(flat, 0)] if flat else []) + [(1500, -R_ * FT)]           # one curve, then its mirror, with or without 50 ft of straight between (the lock engineer's two cases)
    runR = {n: tightest(lambda R_: max(meet(pc, A, B)["swing"] for pc in (into(R_), steady(R_), ess(R_, 600))) + SLACK <= STOP) for n, A, B in PAIRS}
    runS = {n: tightest(lambda R_: meet(ess(R_, 0), A, B)["swing"] + SLACK <= STOP) for n, A, B in PAIRS}
    JOIN, RUN, RUNS = max(joinR[n] for n, *_ in LP), max(runR[n] for n, *_ in LP), max(runS[n] for n, *_ in LP); tell = lambda v: ", ".join(f"{n} {x} ft" for n, x in v.items())
    print(f"        tightest curve to JOIN on: {tell(joinR)}\n        tightest curve to pass LOCKED: {tell(runR)}\n        the same where a curve turns straight into its mirror, no straight between: {tell(runS)}")
    near = min(x["boxes"] for k in tab for x in tab[k][:3]); line("curves", near > 12, f"box ends never touch: {near:.0f} in apart at the closest, on a 300 ft curve; 44 on straight track")
    pod = {n: min(meet(pc, A, B)["pods"] for pc in (into(r_), steady(r_), ess(r_, 600), ess(max(r_, RUNS), 0))) for n, A, B, r_ in [(*x, RUN) for x in LP] + [(*PAIRS[3], 300)]}
    line("curves", min(pod[n] for n, *_ in LP) > 1, f"sensor pods of locked cars don't touch on a {RUN} ft curve: " + ", ".join(f"{n} {v:.1f}" for n, v in pod.items() if n != "two 40 ft cars") + f" in apart (two 40 ft cars on 300 ft: {pod['two 40 ft cars']:.1f})")
    sys.path.insert(0, AT("work", "lock-engineer")); import join as J
    P1, P2 = tab["straight into 1,000 ft"], meet(into(JOIN), LONGC, LONGC); jobs = [(f"{n}, straight into 1,000 ft", x["pair"]) for (n, *_), x in zip(LP, P1)] + [(f"two long cars, straight into {JOIN} ft", P2["pair"]), ("two long cars, steady 1,000 ft", (0.0, -round(tab["steady 1,000 ft"][0]["deg"], 1)))]
    cs = [J.C(n, *x, mu=mu, lbA=LB + FULL, lbB=LB, **J.ICE) for n, x in jobs for mu in (.1, .3)] + [J.C("Too tight: two long cars, straight into 300 ft", *tab["straight into 300 ft"][0]["pair"], mu=.3, lbA=LB + FULL, lbB=LB, **dict(J.ICE, gap0=26.0))]
    jr, _ = quiet(J.run, cs, t_max=5.0); held, sec = [bool(x) for x in jr["held"]], jr["sure"] - jr["touch"]
    line("join", all(held[:-1]) and max(sec[:-1]) <= 3, f"the lock engineer's joining model, icy faces, full car into bare one at 1 mph: all {len(cs) - 1} long-car joins at {JOIN} ft or gentler lock, slowest {np.nanmax(sec[:-1]):.2f} s (3 allowed)")
    line("join", held[-1], f"the same joining model, two long cars, straight into a 300 ft curve, {abs(cs[-1]['off'])} in out of line", must=False, so="as above")

    print("\n5. UP AND DOWN AT THE LOCK  (long ends nod more)")
    a = car.AXLE_Y; SL = lock_places(fr, 0.0, LB, 2 * W["unsprung_axle"], KNEE, EMPTY, EMPTY + 26 * LIGHT); face = lambda S, k: S[k][0] + ARM * S[k][1]
    print("  Measured at the lock's face. ride.py measures at its plate, 62 in further in, and gave the lock engineer 32.2 in under a full box: 0.3 too high")
    for n, S in (("long car", SL), ("40 ft car", S40)): print(f"  Lock face above the rail, {n}, new wheels: " + ", ".join(f"{k} {face(S, k):.1f}" for k in S) + " in")
    LIPS = 5.65; nod = lambda c: (c["F"] + a) / (262 + a)                         # the guide lips' reach (sums.py); how much more a dip under one axle moves a long car's lock
    UPS = (("two long cars", LONGC, SL, LONGC, SL), ("light long car, heavy 40 ft car", LONGC, SL, SHORT, S40), ("light 40 ft car, heavy long car", SHORT, S40, LONGC, SL), ("two 40 ft cars", SHORT, S40, SHORT, S40))
    def need(A, SA, B, SB, ka, kb, hump=1.0):
        """Inches of up-and-down the guide lips must take in: height step with the low car's wheels worn 1 in, plus the lock engineer's own guesses, half an inch of dip and 1 degree of hump, stretched for a longer car."""
        return face(SA, ka) - face(SB, kb) + 1.0 + 0.5 * (nod(A) + nod(B)) / 2 + ARM * math.sin(math.radians(hump * (A["F"] + B["F"]) / 524))
    say = lambda ka, kb, **k: ({n: need(A, SA, B, SB, ka, kb, **k) for n, A, SA, B, SB in UPS})
    words = lambda v: ", ".join(f"{n} {x:.1f}" for n, x in v.items()) + f" in; the guide lips take {LIPS}"
    STEPS = (("empty box", "full box", "a car with an empty box joins a full one on worn wheels", True), ("bare", "light goods", "a bare car joins one full of light goods, worn wheels", True), ("bare", "full box", "a bare car (no box at all) joins a full 67,200 lb one, worn wheels", False),
             ("empty box", "heavy end", "an empty box joins the heavy end of a full one loaded 60/40", False), ("bare", "heavy end", "a bare car joins the heavy end of a full one loaded 60/40", False))
    top = {(ka, kb): max(say(ka, kb).values()) for ka, kb, *_ in STEPS}; reach_ = math.ceil(max(top.values()) * 10) / 10
    for ka, kb, what, must in STEPS:
        v = say(ka, kb); line("height", max(v.values()) <= LIPS, f"{what}: {words(v)}", must, so=f"guide lips that take {math.ceil(top[ka, kb] * 10) / 10:.1f} in, or don't put these two side by side")

    def tilt(A, SA, B, SB, depth):
        """Most a locked neck tilts against either car, degrees, as light car A and heavy car B (wheels worn 1 in) roll through one dip 31 to 62 ft long."""
        worst = 0.0
        for wave in (31.0, 39.0, 50.0, 62.0):
            L = wave * FT; z = lambda s: np.where((s > 0) & (s < L), -depth / 2 * (1 - np.cos(2 * np.pi * s / L)), 0.0); s = np.arange(-1200.0, L + 400, 6.0); c_ = s + A["F"] + B["F"]
            z1, t1, z2, t2 = (z(s + a) + z(s - a)) / 2, (z(s + a) - z(s - a)) / (2 * a), (z(c_ + a) + z(c_ - a)) / 2, (z(c_ + a) - z(c_ - a)) / (2 * a)
            slope = ((z2 - t2 * B["P"] + SB[0] - 1.0) - (z1 + t1 * A["P"] + SA[0])) / (2 * ARM); worst = max(worst, np.abs(slope - t1 - SA[1]).max(), np.abs(slope - t2 + SB[1]).max())
        return math.degrees(worst)
    def deepest(ka, kb):
        """Deepest dip, in, that keeps every locked neck inside 5 degrees."""
        return {n: next((x / 100 for x in range(300, -1, -1) if tilt(A, SA[ka], B, SB[kb], x / 100) <= 5), 0.0) for n, A, SA, B, SB in UPS}
    tl = {n: tilt(A, SA["bare"], B, SB["full box"], 2.0) for n, A, SA, B, SB in UPS}
    half_up = lambda x: math.ceil(x * 2) / 2; turn_, turn2 = half_up(max(tl.values())), half_up(max(tilt(A, SA["bare"], B, SB["heavy end"], 2.0) for _, A, SA, B, SB in UPS))      # the second is for a full box loaded 60/40, heavy end at the joint
    print("  Locked neck through the deepest dip the law allows at 45 mph (2 in), heavy car on worn wheels. The neck's ball bearing turns 5 degrees")
    for ka, kb, what, must in (("bare", "light goods", "bare car and light goods", True), ("light goods", "full box", "light goods and a full box", True), ("empty box", "full box", "empty box and a full one", False), ("bare", "full box", "bare car and a full box", False)):
        v, deep, level = {n: tilt(A, SA[ka], B, SB[kb], 2.0) for n, A, SA, B, SB in UPS}, deepest(ka, kb), max(tilt(A, SA[ka], B, SB[kb], 0.0) for _, A, SA, B, SB in UPS)
        line("height", max(v.values()) <= 5, f"locked neck in a 2 in dip, {what}: " + ", ".join(f"{n} {x:.1f}" for n, x in v.items()) + f" degrees of 5 ({level:.1f} on dead flat track). Dips up to {min(deep.values()):.1f} in fit" + (" (all four), " + f"{deep['two 40 ft cars']:.1f} for two 40 ft cars" if max(v.values()) > 5 else ""), must,
             so=f"a bearing that turns {half_up(max(v.values())):.1f} degrees" + (f" ({turn2:.1f} if the full box is loaded 60/40)" if ka == "bare" else "") + ", or don't lock these two together")

    print("\n6. WHEELS AGAINST THE RAIL, AND WHY 28 FT BETWEEN AXLES STAYS")
    print(f"  {'between axles':>16s}{'side push over load, 300 ft':>30s}{'wheel slides sideways in a':>30s}{'locks miss, into 300 ft':>26s}{'tightest join':>16s}{'box middle swings in, 300 ft':>31s}"); opt = {}
    for wb in (28, 32, 36, 40):
        cv.AXLE = wb * 6.0; lv = max(rm.Model(dict(p, wheelbase_ft=float(wb), damp=300.0), bb).curve(300.0, 3.0, 2.25, 57.75)[0] for bb in rm.BOXES)
        miss = meet(into(300), LONGC, LONGC)["off"]; jr_ = tightest(lambda R_: max(meet(into(R_), LONGC, LONGC)["off"], meet(steady(R_), LONGC, LONGC)["off"]) <= PLAN); rub = wb / 2 * math.pi / 2; opt[wb] = (lv, rub, miss, jr_, (wb * 6) ** 2 / (2 * 3600))
        print(f"  {wb:>13d} ft{lv:>25.2f} of 1.0{rub:>16.0f} ft per 90 degrees{miss:>23.1f} in{jr_:>13d} ft{opt[wb][4]:>28.1f} in")
    cv.AXLE = 168.0
    line("rub", opt[28][0] <= 1.0, f"side push over wheel load on a 300 ft curve, class 2 track: {opt[28][0]:.2f} of 1.0 (40 ft car {LV40:.2f}). Same axles, same rub: the wheels don't know the nose is there")
    axle, lever = LB / 2, (PIVOT + 168) / 336; lim = (0.4 + 5 / (axle / 1000)) * axle / lever                      # side-force limit and sum: work/lock-engineer/loads.py
    push = {R_: lim / math.sin(math.radians(max(meet(into(R_), A, B)["swing"] for _, A, B in LP) + SLACK)) for R_ in (5000, 1000, RUN)}; up = (LB + FULL) / (30841 + FULL); slow, panic = 24914 * up, 53399 * up
    line("push", all(v > slow for v in push.values()), f"a bare long car in a locked string isn't shoved off the rail by the worst planned push, {slow:,.0f} lb: it stands " + ", ".join(f"{v:,.0f} at {k:,} ft" for k, v in push.items()))
    line("push", push[RUN] > panic, f"a bare long car in a locked string, emergency stop with brakes NOT matched to the load: pushed with {panic:,.0f} lb, it stands {push[RUN]:,.0f} on a {RUN} ft curve", must=False, so="brakes matched to the load, already asked for by the lock engineer")

    print("\n7. ROOM BESIDE THE TRACK")
    out = lambda y, R_: (y * y - a * a) / (2 * R_ * FT); inn = lambda R_: a * a / (2 * R_ * FT); full = ride.Model(p, "full box"); full.statics(acc_g=3 / 59.5); lean = math.radians(abs(full.last_roll_deg)) * (car.FLOOR + TALL - 16.5)
    room = {R_: (WIDE / 2 + out(LONG / 2, R_), 48 + out(240, R_), WIDE / 2 + inn(R_), 48 + inn(R_)) for R_ in (300, 500, 1000, 1350, 5000)}
    for R_, v in room.items(): print(f"  {R_:>5,d} ft curve: outside corner of the box reaches {v[0]:.1f} in from the middle of the track (40 ft car {v[1]:.1f}), inside middle {v[2]:.1f} ({v[3]:.1f})")
    print(f"        on straight track 51 in a side, not 48. In a main curve the top leans {lean:.1f} in more")
    wall = 96 - room[1350][0] - lean; line("room", wall > 24, f"walls 8 ft from the middle of the track: {96 - 51:.0f} in clear on the straight (48 today), {wall:.0f} at worst in the sharpest main curve, {96 - room[300][0]:.0f} on a 300 ft factory curve ({96 - room[300][1]:.0f} today)")
    low = car.FLOOR - r["drop"] - 1.0 - (car.SPRING["stop"] - r["drop"]); line("room", low - 18 > 12, f"pickup shoe and strip, 59 to 65 in out and 10 in up: the box passes over them, never lower than {low:.0f} in. The arm folds to 49 in out, under the box. No change")
    spare = 15.16 * 12 - 7 - car.FLOOR - TALL; line("room", spare >= 6, f"lowest bridge: {spare:.1f} in to spare (14.9 for a 40 ft box); this box is 1/2 in taller, and a flat bridge doesn't care about 3 in more width")

    print("\n8. THE LOADING PORT")
    def portmod(fix=lambda s: s):
        g = types.ModuleType("design"); g.__file__ = AT("work", "port-engineer", "design.py"); exec(compile(fix(open(g.__file__, encoding="utf-8").read()), "design.py", "exec"), g.__dict__); sys.modules["design"] = g; sys.modules["forces"] = types.ModuleType("forces")
        for nm in ("spots", "cost"):
            q_ = types.ModuleType(nm); sys.modules[nm] = q_; q_.__file__ = AT("work", "port-engineer", nm + ".py"); exec(compile(fix(open(q_.__file__, encoding="utf-8").read()), nm, "exec"), q_.__dict__)
        return g, q_
    G0, C0 = portmod(); G1, C1 = portmod(lambda s: s.replace("BOX = dict(x=96.0, y=480.0, z=114.0)", f"BOX = dict(x={WIDE}, y={LONG}, z={TALL})").replace("CAR_HALF = 48.0", "CAR_HALF = 51.0").replace("SLAB_WIDE_FT, SLAB_THICK_FT = 224 / 12", "SLAB_WIDE_FT, SLAB_THICK_FT = 236 / 12"))
    old_port = json.load(open(AT("work", "port-engineer", "cost_result.json"))); like = {k: v[0][1] for k, v in C0.P.items()}
    steel = (next(v for k, v in old_port["parts"].items() if k.startswith("Machine"))[1] - like["drives"] - like["senses"] - like["design_share"]) / 2 / like["steel_lb"]
    def stand_usd(C):
        """Low, middle and high price of one stand, the port engineer's own way: middle of 20,000 rows with every price moving on its own."""
        dice = random.Random(3); row = lambda pr_: sum(C.row(pr_, 8, steel).values()) / 8; many = sorted(row({k: dice.triangular(v[0][0], v[0][2], v[0][1]) for k, v in C.P.items()}) for _ in range(20000))
        return row({k: v[0][0] for k, v in C.P.items()}), many[10000], row({k: v[0][2] for k, v in C.P.items()})
    S0, S1 = stand_usd(C0), stand_usd(C1); pr = S1[1] / S0[1]; pass_, park = G0.AISLE_X - WIDE, G0.STAND_X - G0.AISLE_X - WIDE
    line("check", abs(S0[1] / old_port["stand"]["likely"] - 1) < .005, f"my copy of the port engineer's price sum gives their number for a 40 ft stand: ${S0[1]:,.0f}")
    line("port", False, f"today's stand can't take the box: its landing starts {G0.BOX['y'] / 2 + G0.SLOT:.0f} in from the middle, the box ends at {LONG / 2:.0f}", must=False, so="a stand built for both boxes, below")
    print(f"        carts stand {D:.0f} in further out at each end; pins reach {END_X:.0f} in from the middle, not {G0.HOLE_X:.1f}; stand to stand {G1.PITCH / 12:.0f} ft, not {G0.PITCH / 12:.0f}")
    print(f"        a 102 in box in today's aisle clears a passing car by {pass_:.0f} in, not 14, and a parked box by {park:.0f}, not 12. To keep both, move the stands {G1.STAND_X - G0.STAND_X:.0f} in back and the wall {G1.WALL_X - G0.WALL_X:.0f}")
    bend = lambda long, span: FULL / long * (span ** 2 / 8 - ((long - span) / 2) ** 2 / 2); hang, forty, iso = bend(LONG, LONG - 480 + 2 * FIT_Y), bend(LONG, 2 * FIT_Y), bend(480, 2 * FIT_Y)      # lb-in at the box's middle, load spread evenly
    line("port", False, f"may a full 53 ft box hang by its four bottom END corners, as the port's arms would hold it? Its sides then bend {hang / forty:.1f} times as hard as when lifted at the 40 ft spots, {hang / iso:.1f} times a 40 ft box in the same lift. No page I opened says a maker allows it", must=False, so="a maker's written word and a load test first; else lift it from the top fittings at the 40 ft spots")
    print(f"        a stand costs about {pr - 1:.0%} more: ${S1[1]:,.0f} (${S1[0]:,.0f} to ${S1[2]:,.0f}) against ${S0[1]:,.0f} by the port engineer's own prices, mostly guesses. One stand can serve both boxes if its landings slide {D:.0f} in (guess)")
    print(f"        ten long cars are {20 * FACE / 12:.0f} ft, not {20 * 262 / 12:.0f}: sidings built for ten 40 ft cars hold {int(20 * 262 // (2 * FACE))} long ones")

    print("\n9. MONEY AND GOODS")
    src = open(AT("sim", "costs.py"), encoding="utf-8").read(); GUESS = next(ast.literal_eval(x.value) for x in ast.parse(src).body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "GUESS")
    sheet = json.load(open(AT("spec", "numbers.json"), encoding="utf-8")); val = lambda k: sheet[k]["value"]
    rng = np.random.default_rng(3); tri = lambda t: rng.triangular(*t, 60000); med = lambda x: float(np.median(x)); crf = .05 * 1.05 ** 12 / (1.05 ** 12 - 1); MI = val("avg_trip_mi")
    steel_usd = tri(C0.P["steel_lb"][0]) * extra; price = tri(GUESS["car_price"]); yearmi, rep, upk, room_, kwhp = (tri(GUESS[k]) for k in ("car_miles_year", "car_repairs", "track_upkeep", "control_room_insurance", "power_kwh"))
    truck = MI * tri(GUESS["truck_mile"]) / (1 - tri(GUESS["truck_empty"])); empty = 1 - tri(GUESS["car_empty"]); ports = tri(GUESS["port_each"]) + tri(GUESS["port_each"])
    v45 = 45 * .44704; kwh = lambda lb, cda: (lb * .45359 * 9.81 * .003 + .5 * 1.2 * cda * val("swarm_drag") * v45 ** 2) * v45 / 1000 / 45 / .90 + 5 / 45      # same sum as spec/check.py
    def trip(cargo40, cargo53):
        g40, g53 = W40["lb"] + 8800 + cargo40, LB + EMPTY + cargo53
        c40 = MI * (price * crf / yearmi + rep + upk + room_ + kwhp * kwh(g40, 8.0)) / empty + ports
        c53 = MI * ((price + steel_usd) * crf / yearmi + rep * 1.03 + upk * (1 + .5 * (g53 / g40 - 1)) + room_ + kwhp * kwh(g53, 8.9)) / empty + ports * pr    # half the track's wear follows weight, 3% more repairs (guesses)
        return c40, c53, (c53 - ports * pr) / (c40 - ports)
    T = med(truck); w40, w53 = json.load(open(AT("work", "lead", "mega2.json")))["washers in a box"].values(); goods = {}
    print(f"  Price of a long car: ${med(steel_usd):,.0f} more (${np.percentile(steel_usd, 5):,.0f} to ${np.percentile(steel_usd, 95):,.0f}) on a $400,000 car (both guesses), plus its own design and test work, not priced")
    for name, n40, n53, lb, unit, tr in (("Amazon pallets", *PALLETS.values(), 1000, "pallet", 26), ("washers", w40, w53, 160, "washer", w53), ("steel coil", (FULL - 8800) / 2000, (FULL - EMPTY) / 2000, 2000, "ton", 22)):
        c40, c53, f = trip(n40 * lb, n53 * lb); goods[name] = (100 * (1 - med(c53) / n53 / (T / tr)), *np.percentile(100 * (1 - c53 / n53 / (truck / tr)), (10, 90)), f); c40, c53, f = med(c40), med(c53), med(f)
        print(f"  {name:<15s} {n40:5.1f} in a 40 ft box, {n53:5.1f} in a 53: ${c40 / n40:6.2f} and ${c53 / n53:6.2f} a {unit}, truck ${T / tr:6.2f}: {1 - c40 / n40 / (T / tr):.0%} and {1 - c53 / n53 / (T / tr):.0%} cheaper. A mile costs {f - 1:.1%} more in the long car")
    mg = json.load(open(AT("work", "lead", "mega2.json"))); day53 = mg["washer_boxes"]["53 ft"] + mg["goods_boxes"][1] + mg["amazon_boxes"][1]; per = 4333 / 10000        # cars owned for each box a day: work/lead/ten/load.json
    cars53, cars40 = day53 * per, (mg["washer_boxes"]["40 ft"] + (mg["goods_boxes"][1] + mg["amazon_boxes"][1]) * 1.3) * per
    print(f"  Washers, consumer goods and Amazon: {day53} long boxes a day of the {mg['all_boxes']} the big projects would ship, about {cars53:.0f} long cars. In 40 ft boxes the same goods need about {cars40:.0f} cars, which costs ${(cars40 * 4e5 - cars53 * (4e5 + med(steel_usd))) / 1e6:.0f} million more (guess)")

    quiet(c2.load, "model3d", main=True, fix=lambda s: s.replace('("Diesel engine, 142 hp", [0, 21, 42]), ("Generator", [0, -5, 33]), ("Battery, 60 kWh", [0, -89, 32]), ("Fuel tank, 50 gal", [0, -33, 25])', '("Battery 1, 60 kWh", [0, -89, 32]), ("Battery 2, 60 kWh", [0, 8, 32]), ("Fire wall", [0, -41, 32]), ("Nose: holds the lock past the box", [0, 240, 44])')
          .replace('("Room for the lock", [0, 235, 35])', f'("Room for the lock", [0, {PLATE + 35:.0f}, 35])').replace('("Box corner lock", [44, 236, 49])', '("Box corner lock, at the 40 ft spot", [44, 236, 49])'))
    N = lambda value, low, high, unit, why, source: dict(value=value, low=low, high=high, unit=unit, why=why, source=source); ME = "work/car-engineer/long53/long53.py"; r1 = lambda x: round(float(x), 1)
    json.dump({"about": dict(value="53 ft sister car, December 25, 2026. New rows for the shared sheet. One old row changes: lock_height_by_load_in", low=None, high=None, unit="", why="", source=ME),
        "long_length_ft": N(round(2 * FACE / 12, 2), None, None, "ft over the locks", "two 78 in noses on the 43.67 ft car, so boxes keep 44 in between them", ME),
        "long_wheelbase_ft": N(28, None, None, "ft", f"left alone: 36 ft would make the wheels rub {36 / 28 - 1:.0%} more in every curve and still not lock on a 300 ft one", ME),
        "long_car_lb": N(round(LB), round(W["low"]), round(HIGH), "lb empty", f"{extra:,.0f} lb of noses, plates, ties, sensor arms and cables on the 31,445 lb car. Range is a guess, as for that car", ME),
        "long_car_cg_in": N(r1(W["cg"][2]), 23, 26, "in above rail, car alone", "range is a guess", ME),
        "box53_empty_lb": N(EMPTY, EMPTY_LOW, EMPTY_HIGH, "lb", "steel 53 ft domestic box", UP + " ; low " + STG + " ; high " + SEABOX), "box53_full_lb": N(FULL, None, None, "lb", "same top weight as our 40 ft box. Some 53 ft boxes are rated 71,650 lb: this car takes them only up to 67,200", UP + " ; 71,650: " + STG), "box53_width_in": N(WIDE, None, None, "in", "3 in more a side", SEABOX),
        "box53_height_in": N(TALL, None, None, "in", "1/2 in more", SEABOX), "box53_fitting_y_in": N(round(FIT_Y, 2), None, None, "in from the middle", "its extra bottom fittings sit 40 ft apart and line up with ours", FITTINGS),
        "long_join_curve_ft": N(JOIN, None, None, "ft radius, tightest curve to join on", f"the lock reaches 6 in sideways; long ends swing {tab['straight into 300 ft'][0]['off']:.1f} in apart going into a 300 ft curve", ME),
        "long_locked_curve_ft": N(RUN, None, None, "ft radius, tightest curve to pass while locked", f"the lock's neck stops at 12 degrees. {RUNS} ft where a curve turns straight into its mirror with no straight between", ME), "long_alone_curve_ft": N(300, None, None, "ft radius, alone, class 2 track or better", f"side push {opt[28][0]:.2f} of the wheel's load, limit 1.0, as for the 40 ft car", ME),
        "long_side_reach_300ft_in": N(r1(room[300][0]), None, None, "in from the middle of the track, outside corner of the box, 300 ft curve", f"40 ft car {room[300][1]:.1f}. On straight track 51", ME),
        "long_wind_rule_mph": N({"slow_to_30_mph_at": r["rule"][0], "stop_at": r["rule"][1]}, None, None, "mph gusts, empty box", f"a third more side to catch wind. Parked it tips at {tip:.0f}", ME),
        "long_frame_strength_x": N(round(min(over, w[1]), 2), None, None, "times under yield", f"twice a full box and 50,000 lb at the lock, neck hard over at 12 degrees. At 7 degrees {w[1]:.2f}, where the 40 ft car has {R40['res'][R40['worst']][1]:.2f}", ME), "long_climb_mph": N(r1(hill[0]), r1(hill[1]), None, "mph up 3%, full box; low is with one battery dead", "motors have room to spare; the line's limit is 45", ME),
        "long_extra_usd": N(round(med(steel_usd), -2), round(float(np.percentile(steel_usd, 5)), -2), round(float(np.percentile(steel_usd, 95)), -2), "$ a car, over the 40 ft car", "extra steel at the port engineer's $5 to $12 a pound (guess). Design and testing not priced", ME),
        "long_mile_cost_x": N(round(med(goods["Amazon pallets"][3]), 3), *(round(float(x), 3) for x in np.percentile(goods["Amazon pallets"][3], (10, 90))), "times the 40 ft car's cost a mile, light goods", "the inventor guessed 1.06", ME), "long_saving_light_pct": N(*(round(float(x)) for x in goods["Amazon pallets"][:3]), "% below a truck, a pallet, running cost only", "26 pallets against 20", RXO + " ; " + ME),
        "port53_stand_usd": N(round(S1[1], -4), round(S0[0] if S1[0] < S0[0] else S1[0], -4), round(S1[2], -4), "$ a stand built for 53 ft boxes", f"{pr - 1:.0%} more than for 40 ft: {G1.PITCH / 12:.0f} ft from stand to stand, not {G0.PITCH / 12:.0f}", ME + " with work/port-engineer/cost.py"),
        "lock_updown_reach_wanted_in": N(reach_, math.ceil(top["bare", "full box"] * 10) / 10, None, "in the guide lips must take, up or down; 5.65 today", f"every load next to every other, long and 40 ft cars mixed. Low covers all but a box loaded 60/40. Two 40 ft cars need {say('bare', 'full box')['two 40 ft cars']:.1f}, and {say('bare', 'heavy end')['two 40 ft cars']:.1f} with 60/40", ME),
        "lock_tilt_wanted_deg": N(turn2, turn_, None, "degrees the neck's ball bearing must turn; 5 today", f"bare car locked to a full one on worn wheels, through a 2 in dip, box loaded 60/40; low is a box loaded evenly. Two 40 ft cars need {tl['two 40 ft cars']:.1f}", ME),
        "lock_height_by_load_in": N({n: r1(face(S40, k)) for n, k in (("no_box", "bare"), ("empty_box", "empty box"), ("full_box", "full box"))}, None, None, "in above the rail, lock face, 40 ft car, new wheels", "CORRECTS my first job (35.5, 34.5, 32.2). I measured at the lock's plate; its face hangs 62 in further out and droops more. The worst step between two 40 ft cars is 4.6 in, not 4.3", ME),
        "long_cars_needed": N(round(cars53, -1), round((mg["washer_boxes"]["53 ft"] * .5 + mg["goods_boxes"][0] + mg["amazon_boxes"][0]) * per, -1), round((mg["washer_boxes"]["53 ft"] + mg["goods_boxes"][2] + mg["amazon_boxes"][2]) * per, -1), "cars, if every big project is built", "guess: washers, consumer goods and Amazon at 0.43 cars for each box a day", ME)},
        open(os.path.join(MY, "numbers.json"), "w", encoding="utf-8"), indent=1)
    bad = [c for c in checks if not c[1]]; hard = [c for c in bad if c[3]]
    print("\nDONE WHEN  (PASS = every line. LIMITS = works inside the limits listed below. FAIL = must be fixed first)")
    for t, gs in (("weight and fit", ("weight", "fit")), ("frame", ("frame",)), ("ride", ("ride", "rub")), ("wind", ("wind",)), ("brakes and hills", ("brakes", "hills")), ("curves", ("curves", "push")), ("running in a string, with today's lock", ("join", "height")), ("room beside the track", ("room",)), ("loading port", ("port",))):
        mine = [c for c in checks if c[0] in gs]; word = "FAIL" if any(c in hard for c in mine) else "LIMITS" if any(c in bad for c in mine) else "PASS"; print(f"  {word:<6s}  {t}: {sum(c[1] for c in mine)} of {len(mine)} lines pass")
    print("  WHAT IT CAN'T DO"); [print(f"   {'MUST FIX: ' if c[3] else '- '}{c[2]}" + (f"\n       So: {c[4]}." if c[4] else "")) for c in bad]
