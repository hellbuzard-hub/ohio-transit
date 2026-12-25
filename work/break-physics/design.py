"""OLD: attacks the first car, before wave 1. Not used in report.md. Every number the attack scripts lean on, in one place. Change a number here and re-run to attack the finished design.

Two cars are attacked:
  START  today's car, read from car/model/*.part.txt, car/weigh.py and spec/numbers.json
  DRAFT  the car engineer's first settled sizes (work/car-engineer/numbers.json, first_pass.py), everything
         else carried over from START because it is not drawn yet

Units: inches, pounds (force), seconds unless a name says otherwise. "guess" marks a number with no source.
"""
import math

G_IN = 386.09          # in/s2, gravity
MPH = 17.6             # in/s in one mph
LB, FT, MPH_SI = 0.45359237, 0.3048, 0.44704

GAUGE_HALF = 59.5 / 2  # in, middle of track to where the wheel meets the rail (56.5 in gauge plus half a rail head each side)


class Car:
    def __init__(self, **k):
        self.__dict__.update(k)

    # --- weights -----------------------------------------------------------------------------------
    def total(self, box):
        return self.car_lb + box

    def sprung(self, box):
        return self.car_lb - 2 * self.unsprung_axle_lb + box

    def cg(self, box, box_cg_frac=0.5):
        """height of everything above the rail"""
        zb = self.floor + self.box_h * box_cg_frac
        return (self.car_lb * self.car_cg + box * zb) / (self.car_lb + box)

    def sprung_cg(self, box, box_cg_frac=0.5):
        u = 2 * self.unsprung_axle_lb
        body = self.car_lb - u
        zbody = (self.car_lb * self.car_cg - u * self.unsprung_cg) / body
        zb = self.floor + self.box_h * box_cg_frac
        return (body * zbody + box * zb) / (body + box)

    # --- springs -----------------------------------------------------------------------------------
    def spring_rate(self):
        """lb per in of one coil spring, steel, from its drawn size (G d^4 / 8 D^3 N)"""
        return self.spring_G * self.wire ** 4 / (8 * self.coil_d ** 3 * self.coils)

    def spring_stress(self, load):
        """psi, shear at the inside of the coil, with the Wahl factor for a tight coil"""
        c = self.coil_d / self.wire
        wahl = (4 * c - 1) / (4 * c - 4) + 0.615 / c
        return 8 * load * self.coil_d * wahl / (math.pi * self.wire ** 3)

    def spring_solid(self):
        """height with the coils touching"""
        return self.total_coils * self.wire - 2 * self.grind


START = Car(
    name="START (car/model today)",
    car_lb=45680,          # car/weigh.py with locks, bigger battery and pickup; the sheet says 44,000
    car_cg=36,             # car/weigh.py
    # one axle's unsprung weight: wheelset 4053, 2 discs 1232, 2 gears 447, 2 motor gears 60, 2 arms 1172 x 0.7,
    # 2 covers 286, 2 motors 836 x 0.85, 2 bearings+half springs 2 x 130 (car/weigh.py; the shares are a guess)
    unsprung_axle_lb=4053 + 1232 + 447 + 60 + 0.7 * 1172 + 286 + 0.85 * 836 + 260,
    unsprung_cg=23,        # guess, a little above the axle
    wheel_d=42, wheelbase=276, overhang_corner=235.93 - 138, length=524, deck_half=50,
    floor=64, box_h=114, box_w=96, box_l=480,
    spring_x=42.25,        # frame.part.txt springs_a
    wire=1.9, coil_d=7.6, coils=4.25, total_coils=5.5, free=16.2, grind=0.35, spring_G=11.5e6,  # coil_spring.part.txt
    side_area_under=43.67 * 3.5, side_z_under=42,   # ft2 and in, spec/check.py's car body area
    motor_hp=55, motor_peak=610, gear=4,
    clamp_lb=7000, disc_r=11, calipers=4,           # brake_caliper.part.txt: pads centred 11 in from the axle
)

DRAFT = Car(**{**START.__dict__,
    "name": "DRAFT (46 in floor, 33 in wheels, 38,000 lb goal)",
    "car_lb": 38000, "car_cg": 30, "wheel_d": 33, "floor": 46, "side_z_under": 28, "side_area_under": 43.67 * 2.6,
    "unsprung_axle_lb": 7000, "unsprung_cg": 18})

BOX_FULL, BOX_EMPTY = 67200, 8800   # lb, spec/numbers.json
CRUISE, CATCH = 45, 50              # mph, spec/numbers.json and docs/plan.md
