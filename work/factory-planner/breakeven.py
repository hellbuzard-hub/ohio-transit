"""How far must a box ride before the swarm beats a truck? Same prices and spreads as sim/costs.py.

Run: python3 work/factory-planner/breakeven.py     (about 5 seconds, needs only Python 3)
Three kinds of load:
  ordinary   one truckload fits one box (compare dollars a box)
  heavy      a truck is held to 22 tons and a car takes 29 (compare dollars a ton)
  light      fills a 53 ft trailer by volume, so it needs 1.42 of our 40 ft boxes. A 53 ft box holds 42% more:
             https://transportgeography.org/contents/chapter5/intermodal-transportation-containerization/container-carrying-capacity/
"""
import os
import random
import statistics as st
import sys

sys.dont_write_bytecode = True      # leave no cache files in sim/ or spec/
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "sim"))
sys.path.insert(0, os.path.join(ROOT, "spec"))
from costs import GUESS, crf, kwh, tri, TRUCK_TONS, SWARM_TONS  # noqa: E402  (runs costs.py once, prints nothing)

random.seed(7)
g = lambda k: tri(*GUESS[k])


def draws(n=20000):
    out = []
    for _ in range(n):
        fixed = g("car_price") * crf(.05, 12) / g("car_miles_year") + g("car_repairs") + g("track_upkeep") + g("control_room_insurance")
        per_mile = (fixed + g("power_kwh") * tri(kwh * .85, kwh, kwh * 1.35)) / (1 - g("car_empty"))
        out.append((g("truck_mile") / (1 - g("truck_empty")), per_mile, g("port_each") + g("port_each"), g("local_truck")))
    return out


D = draws()


LIGHT = 1.42


def cheaper(miles, heavy=False, legs=0, road_ratio=1.0, light=False):
    """Median saving, as a share of the truck's cost. road_ratio = line miles / truck road miles."""
    s = []
    for truck_mi, swarm_mi, ports, leg in D:
        t, w = truck_mi * miles / road_ratio, swarm_mi * miles + ports + legs * leg
        if heavy:
            t, w = t / TRUCK_TONS, w / SWARM_TONS
        if light:
            w *= LIGHT
        s.append(1 - w / t)
    return st.median(s)


def break_even(**k):
    lo, hi = 1.0, 2000.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cheaper(mid, **k) < 0 else (lo, mid)
    return hi


def needed_for(share, **k):
    lo, hi = 1.0, 5000.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cheaper(mid, **k) < share else (lo, mid)
    return hi


if __name__ == "__main__":
    print("LINE MILES BEFORE THE ELECTRIC SWARM IS CHEAPER THAN A TRUCK (running cost only, no track)")
    for name, k in (("ordinary load, both ends on the line", {}),
                    ("heavy load, both ends on the line", {"heavy": True}),
                    ("light, bulky load, both ends on the line", {"light": True}),
                    ("ordinary load, one truck trip at one end", {"legs": 1}),
                    ("heavy load, one truck trip at one end", {"heavy": True, "legs": 1})):
        be, q = break_even(**k), needed_for(0.25, **k)
        print(f"  {name:45s} breaks even at {be:4.0f} mi | 25% cheaper at {'%4.0f mi' % q if q < 4999 else 'never'}")
    print("SAVING BY TRIP LENGTH (ordinary load / heavy load)")
    for m in (24, 45, 57, 72, 94, 127, 143, 243):
        print(f"  {m:3d} mi  {cheaper(m):+5.0%}  / {cheaper(m, heavy=True):+5.0%}")
