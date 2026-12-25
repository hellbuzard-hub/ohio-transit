"""OLD: attacks the first car, before wave 1. Not used in report.md. First-cut sums, one per attack, to see which ones bite. The careful versions are in the other scripts here.
Run: python3 work/break-physics/first_cut.py      (under a second, almost no memory)
"""
import math

from design import BOX_EMPTY, BOX_FULL, CRUISE, DRAFT, FT, GAUGE_HALF, LB, MPH_SI, START

for c in (START, DRAFT):
    print("\n==", c.name)
    k = c.spring_rate()
    print(f"spring {k:,.0f} lb/in, solid at {c.spring_solid():.2f} in")
    for what, bx in (("no box", 0), ("empty box", BOX_EMPTY), ("full box", BOX_FULL)):
        per = c.sprung(bx) / 4
        wheel = c.total(bx) / 4
        twist = k * (c.spring_x / GAUGE_HALF) ** 2 / 4      # lb off one wheel for each inch of track twist, stiff frame
        print(f"  {what:10s} wheel {wheel:7,.0f} lb  spring {per:7,.0f} lb squeezed {per / k:.2f} in, stress {c.spring_stress(per) / 1000:5.0f} ksi"
              f"  twist takes {twist:,.0f} lb/in, lifts a wheel at {wheel / twist:.2f} in")
    # brakes: springs only, both pads of four calipers
    for mu in (0.30, 0.35, 0.40):
        f = c.calipers * 2 * mu * c.clamp_lb * c.disc_r / (c.wheel_d / 2)
        print(f"  pad grip {mu}: spring brakes {f:,.0f} lb = {f / c.total(BOX_FULL):.3f} g full, {f / c.total(BOX_EMPTY):.3f} g empty box, {f / c.total(0):.3f} g no box")
    # tipping sideways in g with the box off centre
    for off in (0, 4, 8):
        bx = BOX_FULL
        h = c.cg(bx)
        e = off * bx / c.total(bx)
        print(f"  full box {off} in off centre: tips at {(GAUGE_HALF - e) / h:.3f} g sideways before the springs lean")

v = CRUISE * MPH_SI
print("\nEnd beam 9 x 6.4 x 1/2 in, 80 in between the deck beams (90 in centre to centre), pulled at the middle:")
i = (6.4 * 9 ** 3 - 5.4 * 8 ** 3) / 12
for p in (50000, 100000):
    print(f"  {p:,} lb: {p * 90 / 4 / (i / 4.5) / 1000:.0f} ksi if the ends turn freely, {p * 90 / 8 / (i / 4.5) / 1000:.0f} ksi if fully fixed (steel gives at 50)")
print("Two cars, same spring clamp, one empty box and one full, brakes on together at 45 mph:")
f = START.calipers * 2 * 0.35 * START.clamp_lb * START.disc_r / 21
al, ah = (f / START.total(b) * 9.81 for b in (BOX_EMPTY, BOX_FULL))
t = v / al
gap = v * t - 0.5 * ah * t * t - v * v / (2 * al)
print(f"  empty stops in {v * v / 2 / al / FT:.0f} ft, full in {v * v / 2 / ah / FT:.0f} ft; worst hit {(v - ah * t) / MPH_SI:.0f} mph when they start {gap / FT:.0f} ft apart")
