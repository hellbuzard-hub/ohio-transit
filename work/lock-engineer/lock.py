"""The lock's shape and sizes, in one place. Every other script and drawing here reads this file.

Run: python3 work/lock-engineer/lock.py      prints the weight of each part

Nose axes: origin at the main pin, x to the nose's own right, y forward to the other car, z up. Inches, pounds.
Car axes (car/model): x across, y along, z up from the rail. The nose at the +y end sits at (0, Y_PIN, Z_EMPTY).
"""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

# ---- where it sits on the car (settled with work/car-engineer/numbers.json)
Y_FACE = 262.0      # the face where two cars meet
Y_PLATE = 200.0     # the car's mounting plate, 12 x 12 in
Y_PIVOT = 227.0     # the neck swings here. It was 205; a 35 in arm lines two noses up where a 57 in arm jams (see KNEE below)
Z_EMPTY = 34.5      # center of the lock above the rail: empty box, new wheels
Z_FULL = 31.9       # same under a full box, at the face (was 32.2, measured at the wrong place); 35.5 with no box; 1 in less on worn wheels (work/car-engineer/long53/report.md)
HEIGHT_GAP = 4.6    # the most two cars' locks differ in height standing on flat track: one with no box on new wheels, one full on worn wheels
HEIGHT_NEED, HEIGHT_NEED_6040 = 6.6, 7.8     # in, the same with dips, humps and the 53 ft car; and with a full box loaded 60/40 (work/car-engineer/long53/report.md)
TILT = 8.5          # degrees the neck must tilt up or down (same report: full box loaded 60/40, 2 in dip)
SWING = 12.0        # degrees the neck can swing to each side before its rubber stops (sim2d.py)
BARE_LB, FULL_LB = 30841.0, 105200.0     # lightest car (work/car-engineer/weigh.py) and the heaviest: the 38,000 lb goal weight with a full 67,200 lb box
F = 5.5             # main pin to face
Y_PIN = Y_FACE - F
ARM = Y_FACE - Y_PIVOT     # pivot to face, 35 in
# KNEE: two noses meeting out of line act like a bent knee. A push straightens it only if friction is less than
# (half the face width) / (pivot to face). 57 in arm: 6.6 / 57 = 0.12, less than greased steel can promise. 35 in arm: 6.6 / 35 = 0.19.

# ---- the locking parts
R = 3.5             # main pin to link pin, and main pin to hook seat: equal arms, so a pull turns nothing
BAR_R = 0.75        # the bar at the end of the link, 1.5 in thick
SEAT_R = 0.78       # the hook's seat for that bar
PIN_R = 1.0         # main pin, 2 in thick
LINK_PIN_R = 0.70   # pin that holds a link to its own plate
PLATE_T = 2.25      # hook plate thickness
LEG_T, LEG_W = 0.6, 1.3      # each of a link's two legs: thick (up and down) by wide
PLAY = 0.40         # the link is this much longer than pin to pin with the faces hard together: room for ice
LINK = 2 * F + PLAY # link length, pin to bar
WRAP = 14.0         # degrees the hook's tip curls past straight ahead
HOOK_W = 2.05       # hook thickness round the outside of the seat
BEAK_W = 1.45       # hook thickness in front of the seat
TIP_R = 0.30        # rounding of the hook's tip
BOSS_R = 1.50       # ring of the hook plate round the main pin. Tip to boss must let the 1.5 in bar through: throat() below
RAMP = 38.0         # degrees, slope of the hook's front, so an arriving link always turns the plate open
PHI_MAX = 50.0      # degrees, plate against its open stop
PHI_OPEN = 45.0     # degrees, where the servo turns it to let go
CATCH_DEG = 27.0    # a spring catch holds the plate open from here on, until the other nose has left the cup

# ---- the nose casting
WEB_IN, WEB_T = 2.65, 0.55         # inside height above center, and thickness, of the top and bottom webs
WALL = 0.5
HALF_W = 7.1
BACK = -6.35
PEG_LEN, CUP_R = 6.75, 3.45
CLEAR = 0.12        # room round the peg inside the cup
LIP_IN, LIP_OUT, LIP_FWD = 3.35, 10.65, 7.3    # ONE guide lip, below the cup: a 45 degree slope from 3.35 in to 10.65 in below center.
LIP_X = (-9.6, -0.4)                           # in, side to side. The higher car's lip always lifts the lower car's peg, so a second lip on top did nothing but hit the other car's servo
PEG_HALF = 2.55     # half the peg's height
HORN_TALL = 6.0     # guide horn, top to bottom
START_GAP = 14.5     # in between faces when a simulated join starts: two horn tips, each 7.2 in out, can't touch yet at any offset
PAD_OUT = 0.60      # the spring pads of the two faces meet this far before the faces do (both together)
PAD_K = 4000.0      # lb per in, all pads together (guess). Holds 800 lb with the links tight, against rattle. Was 10,000: with ice on the faces a light car on icy rail could not squeeze that shut, and a hook iced part open never caught

# ---- the spring pack, crumple sleeve and planned break
TRAVEL = 3.0        # in, each way
PACK_P0 = 3000.0    # lb, preload
PACK_END = 50000.0  # lb, at full travel
PACK_K = (PACK_END - PACK_P0) / TRAVEL
PACK_BACK = 1 / 3   # a friction ring spring gives back a third: https://www.machinedesign.com/archive/article/21820821/friction-springs ("absorb up to 67%")
SLEEVE_LB, SLEEVE_IN = 110000.0, 5.5    # crumple sleeve round the neck rod: folds at this push, for this far
SLEEVE_TOL = 0.09    # guess: batch testing holds it to about this
ROD_D = 1.85         # neck rod, in
PULL_D = 2.0         # pull rod through the ring spring, in
MM = 1 / 25.4
PIVOT_D = 60 * MM    # pivot pin, in: the bore of the bearing below
BEAR = dict(name="SKF GEH 60 ES-2LS", od=105 * MM, inner_w=63 * MM, outer_w=40 * MM, tilt=17.0, static_lb=1560 * 224.809, lb=2.02 * 2.20462, src="https://docs.rs-online.com/dc49/A700000016246613.pdf")   # sizes as given in the repair order
EYE_R = 2.9          # eye round that bearing, outside radius, in; as thick as the bearing's outer ring
FORK_R = 2.6         # round back end of the fork: slides through the housing cap
LUG_IN, LUG_T, LUG_W = 1.40, 0.95, 5.0      # fork lugs: inside face above center, thickness, width
FORK_FACE, LUG_FWD = 3.15, 2.3              # the slot's floor is this far behind the pivot, the lugs reach this far ahead of it
CAP_T, CAP_FRONT = 1.10, 220.75             # housing cap; its front face, in from mid-car. The spring pack now starts at the car's plate, inside the flange
BOLT_D, BOLT_A = 0.875, 0.462               # eight mounting bolts, in, and the steel in their thread, sq in (usual table value: guess). Were 3/4 in
TUBE_OD, TUBE_ID = 6.8, 6.25      # spring housing, in
HOOK_SLOT = 1.25     # the peg's outer wall is cut away this far above and below center where the other car's hook sweeps
FLANGE_T = 1.25      # housing flange, 12 x 12 in with the corners cut. Was 1.0: too thin once the neck leans 8.5 degrees
NECK_LB = 157500.0  # planned break of the center rod, pull
NECK_TOL = 0.05     # guess: held by testing each batch of steel and turning the neck to suit

# ---- closing spring and servo (sums in sums.py)
SPRING_SHUT, SPRING_OPEN = 40.0, 60.0     # lb-ft on each plate, at 0 and at 45 degrees

SIDE_P0, SIDE_K = 30.0, 40.0      # lb and lb per in: side spring that pushes each link outward, under the other hook's tip (guess, tried in join.py)
CENTER_K = 25.0                   # lb at the face per inch off center: holds a free nose straight (guess; softer lines up better on a curve)
BLOCK_DEG = 4.0                   # how far a blocked plate can still turn: lets the two links share the load, and the hook still wraps 10 degrees

STEEL = 0.2836      # lb per cubic inch (7,850 kg/m3)

# ---- steels, ksi
KSI = 6.894757      # MPa per ksi
GRADE_E = dict(name="AAR Grade E cast steel", y=690 / KSI, u=830 / KSI, src="https://patents.google.com/patent/CA2748641A1/en")   # also 27 J at -40
FORGED = dict(name="4340 forged steel, condition V", y=850 / KSI, u=1000 / KSI, src="https://westyorkssteel.com/blog/en24-steel-information-strength-in-steel-for-over-100-years")
BOLT8 = dict(name="Grade 8 bolt", y=130.0, u=150.0, proof=120.0, src="guess: the usual published minimums, seen in search results only")


def pol(deg, r=1.0, c=(0.0, 0.0)):
    return (c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg)))


def hook_plate():
    """The turning plate, seen from above, in the shut position. Hook on the left, its own link's pin on the right.
    The hook's front is a ramp. The two arms are equal, so a straight push on both links would turn nothing; the ramp
    throws the push off center, so an arriving link always turns the plate the opening way."""
    s, s2 = (-R, 0.0), (-R, -PLAY - 0.05)                                      # seat, and how far back the bar can sit when the faces are tight
    ro = SEAT_R + HOOK_W
    lo = 90 - WRAP
    slot = LineString([s, s2]).buffer(SEAT_R)
    front = LineString([s, s2]).buffer(ro)
    up = SEAT_R + BEAK_W
    ramp = Polygon([(-R - 6, up + 6 * math.tan(math.radians(RAMP))), (-R + 6, up - 6 * math.tan(math.radians(RAMP))), (-R + 6, -9), (-R - 6, -9)])
    tx, ty = pol(lo, SEAT_R + TIP_R, s)
    ramp_y = lambda x: up - (x + R) * math.tan(math.radians(RAMP))
    tip = unary_union([Point(tx, ty).buffer(TIP_R), Polygon([(tx - 0.6, ty), (tx + TIP_R, ty), (tx + TIP_R, ramp_y(tx + TIP_R)), (tx - 0.6, ramp_y(tx - 0.6))])])
    side = Polygon([s, pol(lo, 9, s), (-R - 9, 9), (-R - 9, -9), (-R, -9)])     # everything on the hook's side of the tip
    hook = unary_union([front.intersection(ramp).intersection(side), tip, front.intersection(box(-R - 0.1, -9, -1.2, -1.3))])
    boss, eye = Point(0, 0).buffer(BOSS_R), Point(R, 0).buffer(1.42)
    spine = Polygon([(-R - 0.4, -PLAY - ro + 0.05), (-R - 0.4, -1.2), (-R + 0.3, -1.2), (-1.75, -0.6), (0, 1.0), (R, 1.42), (R, -1.42), (0.9, -2.65), (-1.0, -3.15)])
    fill = Polygon([(-R + 0.2, -1.4), (-R + 0.6, -0.6), (-2.2, 0.2), (-1.3, 0.9), (0, 0), (0, -2.0)])      # thick corner beside the main pin; the bar's way in is cut out of it below
    body = unary_union([hook, boss, eye, spine, fill]).buffer(0.3).buffer(-0.3)
    # the bar's way in, seen from the plate: down past the tip, under it, into the seat
    way = unary_union([slot, LineString([s2, s, (-2.88, -0.05), (-2.42, 0.25), (-2.19, 0.71), (-2.12, 1.15), (-2.05, 1.9), (-1.7, 4.5)]).buffer(BAR_R + 0.05)])
    body = body.difference(way.difference(tip)).buffer(-0.2).buffer(0.2)
    body = max(body.geoms, key=lambda g: g.area) if body.geom_type != "Polygon" else body
    holes = unary_union([Point(0, 0).buffer(PIN_R), Point(R, 0).buffer(LINK_PIN_R)])
    return Polygon(body.exterior), body.difference(holes)


PLATE_OUT, PLATE = hook_plate()


def throat():
    """Room between the hook's tip and the ring round the main pin, less the bar's own thickness."""
    tx, ty = pol(90 - WRAP, SEAT_R + TIP_R, (-R, 0.0))
    return math.hypot(tx, ty) - TIP_R - BOSS_R - 2 * BAR_R



def peg():
    """The peg seen from above (its roof and floor; between them it is open on the inner side for the link)."""
    c = R
    return Polygon([(c + 3.3, F), (c + 2.55, F + 5.3), (c + 2.1, F + 6.35), (c + 1.55, F + PEG_LEN), (c - 1.25, F + 4.7),
                    (c - 2.75, F + 2.5), (c - 3.25, F)]).buffer(-0.25).buffer(0.25).union(box(c - 3.2, F - 0.6, c + 3.3, F + 0.3))


def peg_wall(cut=False):
    """The wall down the peg's outer side. cut=True: what is left of it at the height of the other car's hook, which sweeps through as it opens."""
    w = peg().intersection(box(R + 1.55, F - 0.6, 20, 20))
    if not cut:
        return w
    sweep = unary_union([mated(affinity.rotate(PLATE_OUT, d, origin=(0, 0)), g) for d in range(-2, 53, 3) for g in (0.0, 0.3, 0.6)]).buffer(0.12)
    left = w.difference(sweep)
    return max(left.geoms, key=lambda q: q.area) if left.geom_type == "MultiPolygon" else left


def rib():
    """One of two ribs under the guide lip: (y from the face, z from center)."""
    return Polygon([(-4.0, -3.2), (0.0, -3.4), (0.0, -4.15), (6.9, -10.85), (5.5, -10.5), (0.0, -6.3), (-4.0, -4.0)])


HORN_TIP = (-13.7, F + 7.2)


def horn():
    """The guide horn beside the cup, seen from above."""
    return Polygon([(-7.0, 2.2), (-7.0, F - 0.3), (-7.22, F), (-7.32, F + 1.9), HORN_TIP, (-14.35, F + 6.9), (-9.6, F + 0.6), (-8.0, 1.4)]).buffer(-0.2).buffer(0.2).union(
        box(-7.3, 1.8, -6.95, F - 0.3))


def mated(shape, gap=0.0):
    """A shape on the other nose, seen from this one when the two are together (turned half round)."""
    return affinity.translate(affinity.rotate(shape, 180, origin=(0, 0)), 0, 2 * F + gap)


def chamber():
    """The hollow inside the nose, seen from above: the cup's mouth in front, room for the plate to turn behind."""
    room = Point(0, 0).buffer(6.5).intersection(box(-6.55, BACK + WALL, 6.55, F - 0.75))
    mouth = Polygon([(-R - CUP_R - 0.15, F + 0.01), (-R - CUP_R + 0.1, F - 0.9), (-R + CUP_R - 0.3, F - 0.9), (-R + CUP_R - 0.02, F + 0.01)])
    seat = unary_union([mated(peg(), g) for g in (0.0, 0.5, 1.0)]).buffer(CLEAR).intersection(box(-7.05, BACK, 0.2, F + 0.01))     # the other peg, with room round it
    slot = box(R - 1.9, F - 2, R + 0.95, F + 0.01)
    return unary_union([room, mouth, seat, slot]).buffer(0.05).buffer(-0.05)


BODY = box(-HALF_W, BACK, HALF_W, F).buffer(-0.5).buffer(0.5).union(box(-HALF_W, 2, HALF_W, F))


def outline():
    """What the other nose can touch, seen from above: walls, peg, horn and pin bosses, with the cup and chamber open."""
    solid = unary_union([BODY.difference(chamber()), peg(), horn(), Point(0, 0).buffer(BOSS_R - 0.04)])
    return solid


# ---- weights ---------------------------------------------------------------------------------------------------------

def area(p):
    return p.area


def parts():
    """(name, group, pounds, how it was worked out)"""
    v = lambda a, t: a * t * STEEL
    top_web = BODY.area - Point(0, 0).buffer(PIN_R).area - Polygon([(-6.4, 2.4), (-0.6, 2.4), (-0.6, F), (-6.4, F)]).area * 0.45      # cut back where the other peg comes in
    face = box(-HALF_W, -3.4, HALF_W, 3.4).difference(Point(-R, 0).buffer(CUP_R)).difference(box(R - 1.9, -1.9, R + 0.95, 1.9)).area
    roof = peg().area
    lip = Polygon([(0, LIP_IN), (LIP_FWD, LIP_OUT), (LIP_FWD, LIP_OUT + 0.6), (0, LIP_IN + 0.85)]).area
    cut = peg_wall().area - peg_wall(cut=True).area
    rod = v(math.pi, 15.5) + v(math.pi / 4 * (2.9 ** 2 - 2.0 ** 2), 1.2)                                  # with the head the fork's tail pulls on
    fork = v(math.pi / 4 * (4.0 ** 2 - 3.0 ** 2), 6.0) + v(math.pi / 4 * ((2 * FORK_R) ** 2 - 3.0 ** 2), 0.75) + v(math.pi / 4 * ((2 * FORK_R) ** 2 - 3.9 ** 2), 2.5) + v(math.pi * FORK_R ** 2, 1.0)
    lugs = 2 * v(LUG_W * (FORK_FACE + LUG_FWD) - math.pi / 4 * PIVOT_D ** 2, LUG_T)
    neck = math.pi / 4 * (6.8 ** 2 - 6.25 ** 2)
    out = [
        ("Top and bottom webs", "nose", v(top_web, WEB_T) * 2),
        ("Side and back walls", "nose", v(BODY.length * WALL * 0.80, 2 * WEB_IN)),
        ("Face plate", "nose", v(face, 0.75)),
        ("Pin bosses", "nose", v(math.pi * ((BOSS_R - 0.04) ** 2 - PIN_R ** 2), 2 * (WEB_IN - PLATE_T / 2))),
        ("Peg, slot for the other hook cut out", "nose", v(roof, 0.65) * 2 + v(0.6 * PEG_LEN, 3.8) - v(cut, 2 * HOOK_SLOT)),
        ("Guide horn", "nose", v(horn().area, HORN_TALL) * 0.50),
        ("Guide lip and its two ribs", "nose", v(lip, LIP_X[1] - LIP_X[0]) * 0.8 + 2 * v(rib().area, 0.5)),
        ("Back flange and neck", "nose", v(math.pi / 4 * 8.0 ** 2, 0.8)),
        ("Hook plate", "lock", v(PLATE.area, PLATE_T)),
        ("Link", "lock", 2 * v((LINK + 2.4) * LEG_W, LEG_T) + v(math.pi * BAR_R ** 2, PLATE_T + 0.2)),
        ("Main pin and link pin", "lock", v(math.pi * PIN_R ** 2, 10.0) + v(math.pi * LINK_PIN_R ** 2, 4.2)),
        ("Closing springs, crank, stops", "lock", 9.0),
        ("Face spring pads", "nose", 6.0),
        ("Servo motor", "servo", 2.12 * 2.2046 + 1.5),
        ("Gearbox, brake and dogs", "servo", 24.0),
        ("Neck rod with planned break", "arm", v(math.pi / 4 * ROD_D ** 2, 20.0)),
        ("Crumple sleeve and collar", "arm", None),
        ("Eye and ball bearing", "arm", v(math.pi / 4 * ((2 * EYE_R) ** 2 - BEAR["od"] ** 2), BEAR["outer_w"]) + 2.0 + BEAR["lb"]),      # 2 lb: taper into the neck rod (guess)
        ("Spring pack rings", "mount", None),
        ("Spring housing tube", "mount", v(neck, CAP_FRONT - CAP_T - Y_PLATE - FLANGE_T)),
        ("Housing flange, corners cut", "mount", v(0.8 * 12 * 12 - math.pi / 4 * 6.25 ** 2, FLANGE_T)),
        ("Housing front cap and guide", "mount", v(math.pi / 4 * (8.0 ** 2 - (2 * FORK_R + 0.1) ** 2), CAP_T)),
        ("Two pressure rings", "mount", v(math.pi / 4 * (6.2 ** 2 - 4.1 ** 2), 0.75) + v(math.pi / 4 * (6.2 ** 2 - 2.1 ** 2), 0.75)),
        ("Fork, plunger and pull rod", "mount", rod + fork + lugs),
        ("Pivot pin, spacers, roll pads", "mount", v(math.pi / 4 * PIVOT_D ** 2, 5.4) + 0.6),
        ("Centering springs, neck support, sling", "mount", 22.0),
        ("Eight mounting bolts", "mount", 8 * 0.62 * (BOLT_D / 0.75) ** 2),
        ("Power and data head with lid", "power", 26.0),
        ("Cables, side handles, sensors, heater, flap", "power", 22.0),
    ]
    rings = ring_pack()["lb"]
    sleeve = v(math.pi * 4.2 * 0.33, 8.0) + 6.0
    return [(n, g, {"Spring pack rings": rings, "Crumple sleeve and collar": sleeve}.get(n, w)) for n, g, w in out]


def ring_pack(end_lb=PACK_END, travel=TRAVEL):
    """Size a friction ring spring: steel rings with 14-degree cones that squeeze into each other.
    Pull in an outer ring = force / (pi x tan(cone + friction angle)); see torque and cold sums for the friction angle."""
    cone, rub = math.radians(14), math.radians(7.4)        # guess: usual cone angle; 7.4 degrees of friction gives back a third
    e, ri, ro = 30000.0, 2.35, 2.78                        # ksi; middle radius of inner and outer rings, in
    so, si = 145.0, 165.0                                  # ksi, stress in outer (pull) and inner (squeeze) rings at full load: guess, usual for ring springs
    hoop = end_lb / 1000 / (math.pi * math.tan(cone + rub))
    ao, ai = hoop / so, hoop / si
    per_cone = (so / e * ro + si / e * ri) / math.tan(cone)
    n = math.ceil(travel / per_cone)
    width = 1.25                                           # in, one ring
    lb = STEEL * (n / 2) * (ao * 2 * math.pi * ro + ai * 2 * math.pi * ri)
    back = math.tan(cone - rub) / math.tan(cone + rub)
    return dict(cones=n, length=n / 2 * width, lb=lb, back=back, od=2 * (ro + 0.22), outer_in2=ao, inner_in2=ai)


def total_lb():
    return sum(w for _, _, w in parts())


if __name__ == "__main__":
    print(f"Hook plate: {PLATE.area:.1f} sq in, {PLATE_T} in thick, reaches {max(math.hypot(*p) for p in PLATE_OUT.exterior.coords):.2f} in from the main pin")
    rp = ring_pack()
    print(f"Throat: the 1.5 in bar passes between hook tip and pin boss with {throat():.2f} in to spare")
    print(f"Ring spring: {rp['cones']} cone faces, {rp['length']:.1f} in long, {rp['od']:.1f} in across, {rp['lb']:.0f} lb, gives back {rp['back']:.0%} of the push")
    groups = {}
    for n, g, w in parts():
        groups[g] = groups.get(g, 0) + w
        print(f"  {n:46s} {w:6.1f} lb   {g}")
    print("  by group: " + ", ".join(f"{g} {w:.0f}" for g, w in groups.items()))
    print(f"WEIGHT, one lock (one end of a car): {total_lb():.0f} lb. Not in it: bolting plate on the car's side")
    lap = [outline().intersection(mated(outline(), g)).area for g in (0, 0.4, 1, 2, 4)]
    print("Two noses overlap (sq in, must be 0) at 0, 0.4, 1, 2, 4 in apart: " + ", ".join(f"{a:.3f}" for a in lap))
    room = BODY.difference(chamber())
    hits = [affinity.rotate(PLATE_OUT, d, origin=(0, 0)).intersection(room).area for d in (0, 10, 20, 30, 40, PHI_OPEN, PHI_MAX)]
    print(f"Hook plate into its own walls (sq in, must be 0), turned 0 to {PHI_MAX:.0f} degrees: " + ", ".join(f"{a:.3f}" for a in hits))
