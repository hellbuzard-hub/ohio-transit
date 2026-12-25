"""Slide port: every shared size and number in one place. The other scripts import this one.

Axes are the car's: x across the track (the port is on the +x side), y along it, z up from the top of the rail,
origin at the middle of a car stopped at the port. Inches and pounds unless a name says otherwise.
Uncertain numbers are (low, likely, high) with a source link or the word guess.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))

ISO1161 = "https://cdn.standards.iteh.ai/samples/5732/47ab26d2905e4de791ec1ae065f22a11/ISO-1161-1984.pdf (figure 3)"
ISO1161_LOAD = "https://cdn.standards.iteh.ai/samples/1628/55f661d8171148d1a90f3d9872015447/ISO-1161-1979.pdf (figure 5)"
ISO1496 = "https://law.resource.org/pub/us/cfr/ibr/004/iso.1496-1.1990.pdf (test 3)"
NETHS = "https://www.zhaw.ch/storage/engineering/institute-zentren/ims/upload/25Y_Jubil%C3%A4um/Automatic_Horizontal_Container_Transshipment_System040712e.pdf"

MM = 1 / 25.4

# ---------------------------------------------------------------- the car, from work/car-engineer/numbers.json
FLOOR = 46.0            # box floor above the rail, car empty. The port must work from 46 to 64.
CAR_HALF = 48.0         # nothing on the new car is wider than the box
OLD_CAR_HALF = 62.4     # the starting car, over its servo motors
CAR_LB = 38000          # goal weight, empty
SQUASH = 1.7            # a full box pushes the car down this much on its springs
SPRING_X = 39.5         # springs stand this far each side of the middle (work/car-engineer/car.py)
CAR_FRAME_END = 246.0
LOCK_FACE = 262.0       # half the car's length, lock face to lock face
LOCK_POCKET = dict(x=(-24, 24), y=(200, 270), z=(23, 47))
RAIL_X = 29.7           # middle of each rail head, standard gauge
GROUND = -7.0           # slab top, from the line engineer's planning number

# ---------------------------------------------------------------- the box
BOX_LB, EMPTY_LB = 67200, 8800
BOX = dict(x=96.0, y=480.0, z=114.0)
HOLE_X = 48 - 89 * MM               # middle of the end hole, across
HOLE_W, HOLE_H = 51 * MM, 79.5 * MM  # hole is 51 mm wide and 79.5 mm tall, round at top and bottom
HOLE_LOW = 28.5 * MM                 # its lowest point, above the underside of the box
HOLE_Z = HOLE_LOW + HOLE_H / 2       # its middle
WALL = 20.5 * MM                     # steel around the hole
CAST = (162 * MM, 178 * MM, 118 * MM)  # corner casting: across, along, tall (hz-containers.com page)
KN = 224.809
HOLE_LIMIT_LB = 300 * KN             # design load, straight up or down, on an end or side hole

# ---------------------------------------------------------------- the port layout
GAP = 12.0                           # bare gap between the side of a passing car and the parked cart
STAGE = 100.0                        # length of each of the arm's three nested parts
AISLE_X = CAR_HALF + GAP + STAGE / 2         # middle of the aisle the carts run in
DOOR_GAP = 12.0                              # gap between a parked box and one rolling past in the aisle
STAND_X = AISLE_X + BOX["x"] / 2 + DOOR_GAP + BOX["x"] / 2   # middle of a box on its stand
WALL_X = STAND_X + BOX["x"] / 2 + 12         # face of the building
CART_RAIL_X = (AISLE_X - 44, AISLE_X + 44)   # the two rails the carts run on
CART_WHEEL_Y = (246.0, 296.0)                # wheels of the cart at the +y end
SLOT = 18.0                                  # gap past each end of a parked box where the arm goes in
LANDING = 168.0                              # platform between two stands, 14 ft, so a forklift can turn
PITCH = BOX["y"] + 2 * SLOT + LANDING        # stand to stand along the track
LOCK_TALL = 3.6                              # a box lock standing up on the car (car/model, collar plus head)
CLEAR = 1.0                                  # air left between the raised box and the car's locks
LIFT = SQUASH + LOCK_TALL + CLEAR + 0.2      # how far the arms raise the box: locks need only turn, not drop
LIFT_STROKE = 12.5                           # full travel of the lift, so it also reaches a truck chassis at 48 in off the road

# ---------------------------------------------------------------- the arm: three closed box beams, one hung under another
ARM_SIZE = {"inner": (13.0, 4.5), "middle": (16.5, 7.0), "outer": (19.5, 8.5)}   # deep, wide. The inner one is the lowest
ROLLER_GAP = 1.0                             # between one beam and the next
ARM_Y = 245.0                                # middle of all three beams with the pins in, measured from mid-car
SLIDE_IN = 3.0                               # the cart rolls this far toward the box to push its pins in
ARM_OVER_FLOOR = 7.5                         # underside of the lowest beam above the box floor line, pins in
PIN = dict(wide=1.5, tall=2.0, reach=2.15)   # reach is how far it sticks in past the box's end face
PIN_LOAD_Y = 240 - WALL / 2                  # where the box's weight sits on the pin


def arm_z(floor_line):
    """Bottom and top of each beam with the pins in the holes of a box whose underside is at floor_line."""
    z, out = floor_line + ARM_OVER_FLOOR, {}
    for k in ("inner", "middle", "outer"):
        out[k] = (z, z + ARM_SIZE[k][0])
        z += ARM_SIZE[k][0] + ROLLER_GAP
    return out


# Rule: the port picks the stand before the car stops, so a box never rolls more than this many stands along the row.
# With no such rule the slowest ordinary case is over 5 minutes (timing.py prints it).
MAX_ROLL = 1

# ---------------------------------------------------------------- speeds (all guesses, set gentle: 0.01 g with a box)
V_REACH_EMPTY, A_REACH_EMPTY = 18.0, 9.0     # in/s, in/s2
V_REACH_BOX, A_REACH_BOX = 12.0, 4.0
V_ROLL_EMPTY, A_ROLL_EMPTY = 36.0, 8.0
V_ROLL_BOX, A_ROLL_BOX = 24.0, 4.0
V_LIFT_EMPTY, V_LIFT_BOX = 1.5, 0.8

# ---------------------------------------------------------------- uncertain numbers
RANGE = {
    "end_share": ((0.50, 0.55, 0.60), "share of the load on the heavy end", "guess: the usual 60/40 loading limit"),
    "side_shift_in": ((0, 2, 4), "in, load off the middle sideways", "guess"),
    "shock": ((1.05, 1.10, 1.15), "times, bounce when the lift starts", "guess"),
    "ice_psi": ((4, 45, 104), "psi, ice stuck to steel", "guess: a search summary gave 714 kPa (104 psi) for bare steel, nature.com/articles/srep42181, but the page would not open"),
    "roller_drag": ((0.01, 0.02, 0.03), "of the load, big steel rollers", "guess"),
    "box_roller_drag": ((0.03, 0.04, 0.05), "of the load, a box's rough corners on rollers", "guess, same as the 2,000 to 3,400 lb in the brief"),
    "fill_hours": ((1.0, 1.5, 4.0), "hours to fill or empty a box", "1 to 2 h by forklift, 4 to 8 man-hours by hand: https://redstagfulfillment.com/what-is-a-floor-loaded-container/"),
    "wait_hours": ((0.25, 0.5, 1.0), "hours a box waits at its stand for people or for a car", "guess"),
}


def tri(key, rng=random):
    lo, mid, hi = RANGE[key][0]
    return rng.triangular(lo, hi, mid)


def low(key): return RANGE[key][0][0]
def likely(key): return RANGE[key][0][1]
def high(key): return RANGE[key][0][2]


def move_s(dist, v, a):
    """Seconds to move `dist` inches, speeding up and slowing down at `a`, never faster than `v`."""
    if dist <= 0:
        return 0.0
    if dist < v * v / a:
        return 2 * (dist / a) ** 0.5
    return dist / v + v / a


def corner_loads(end=None, side=None, shock=1.0, box=BOX_LB):
    """Weight on the heavy corner and on its partner at the same end."""
    end = high("end_share") if end is None else end
    side = high("side_shift_in") if side is None else side
    far = box * end * (0.5 + side / (2 * HOLE_X)) * shock
    return far, box * end * shock - far


if __name__ == "__main__":
    print("SLIDE PORT, MAIN SIZES")
    for k, v in (("End hole, middle, from the middle of the box", HOLE_X), ("End hole, middle, above the box floor line", HOLE_Z), ("Lift", LIFT),
                 ("Track middle to aisle middle", AISLE_X), ("Track middle to stand middle", STAND_X), ("Track middle to building wall", WALL_X), ("Stand to stand along the track", PITCH)):
        print(f"  {k:<48s} {v:7.2f} in  {v / 12:6.2f} ft")
    print("\nUNCERTAIN NUMBERS: low, likely, high")
    for k, (r, what, src) in RANGE.items():
        print(f"  {k:<16s} {r[0]:>6} {r[1]:>6} {r[2]:>6}  {what}. {src}")
