"""Running cost of one box, truck against swarm, plus what the track would cost.

First-cut estimates with a spread on every guess (low, likely, high). Track building is NOT in the running cost.
Run: python3 sim/costs.py      Needs nothing but Python 3.
"""
import json
import os
import random
import statistics as st
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spec"))
from check import R, S  # the shared number sheet

random.seed(3)
N = 200_000
n = lambda k: S[k]["value"]
MI = n("avg_trip_mi")
tri = lambda lo, mid, hi: random.triangular(lo, hi, mid)
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)

GUESS = {  # dollars per mile unless noted: low, likely, high
    "truck_mile": (2.34, 2.58, 2.80),        # ATRI 2025 average is 2.336; December 2026 diesel is dearer
    "truck_empty": (.17, .33, .50),          # share of truck miles run empty on short in-state trips
    "driver_mile": (1.00, 1.028, 1.06),      # ATRI 2025 wages and benefits
    "robot_mile": (.10, .25, .50),           # driverless kit, remote staff, extra insurance
    "car_price": (250e3, 400e3, 700e3),      # dollars per swarm car
    "car_miles_year": (90e3, 150e3, 190e3),
    "car_repairs": (.18, .30, .55),
    "track_upkeep": (.12, .25, .50),
    "control_room_insurance": (.12, .25, .50),
    "diesel_gal": (4.2, 5.4, 6.2),           # dollars a gallon
    "power_kwh": (.07, .10, .15),            # dollars a kWh
    "car_empty": (.10, .20, .35),            # share of car miles run empty
    "port_each": (20, 50, 100),              # dollars per slide on or off
    "local_truck": (180, 250, 350),          # dollars for one short truck leg
}
g = lambda k: tri(*GUESS[k])
mpg, kwh = R["mpg_swarm"], R["kwh_mi_swarm"]
rows = {k: [] for k in ("truck", "driverless truck", "swarm, diesel", "swarm, electric", "swarm, diesel, one local truck leg", "swarm, electric, one local truck leg")}
for _ in range(N):
    empty, mile = g("truck_empty"), g("truck_mile")
    rows["truck"].append(MI / (1 - empty) * mile)
    rows["driverless truck"].append(MI / (1 - empty) * (mile - g("driver_mile") + g("robot_mile")))
    fixed = g("car_price") * crf(.05, 12) / g("car_miles_year") + g("car_repairs") + g("track_upkeep") + g("control_room_insurance")
    load, ports, leg = 1 - g("car_empty"), g("port_each") + g("port_each"), g("local_truck")
    d = MI * (fixed + g("diesel_gal") / tri(mpg * .84, mpg, mpg * 1.2)) / load + ports
    e = MI * (fixed + g("power_kwh") * tri(kwh * .85, kwh, kwh * 1.35)) / load + ports
    for k, x in (("swarm, diesel", d), ("swarm, electric", e), ("swarm, diesel, one local truck leg", d + leg), ("swarm, electric, one local truck leg", e + leg)):
        rows[k].append(x)
med = {k: st.median(v) for k, v in rows.items()}
TRUCK_TONS, SWARM_TONS = 22, (n("box_full_lb") - n("box_empty_lb")) / 2000

if __name__ == "__main__":
    print(f"ONE BOX, {MI} MILES, RUNNING COST")
    for k, v in rows.items():
        v = sorted(v)
        tons = TRUCK_TONS if "truck" in k and "swarm" not in k else SWARM_TONS
        win = sum(a < b for a, b in zip(rows[k], rows["truck"])) / N
        cut = 1 - med[k] / med["truck"]
        versus = "the benchmark" if k == "truck" else f"{abs(cut):.0%} {'cheaper' if cut > 0 else 'dearer'} than a truck, beats it {win:.0%} of the time"
        print(f"  {k:38s} ${med[k]:4.0f}  (5% to 95%: ${v[N//20]:.0f} to ${v[-N//20]:.0f})  {versus} | full of heavy freight: ${med[k] / tons:.1f} a ton")
    print(f"  heavy freight: a road truck is held to about {TRUCK_TONS} tons by the 80,000 lb limit, a swarm car can take {SWARM_TONS:.0f}")
    print("\nSAVED A YEAR, BEFORE TRACK (300 days)")
    for v in (1000, 3000, 6000, 15000):
        print(f"  {v:6,d} boxes a day: ${(med['truck'] - med['swarm, diesel']) * v * 300 / 1e6:4.0f}M diesel, ${(med['truck'] - med['swarm, electric']) * v * 300 / 1e6:4.0f}M electric")
    mi, spine = n("new_line_mi"), n("i71_mi")
    print("\nBUILDING IT")
    print(f"  track, {mi} miles at $10-25M a mile: ${mi * 10 / 1e3:.1f}B to ${mi * 25 / 1e3:.1f}B; I-71 alone ${spine * 10 / 1e3:.1f}B to ${spine * 25 / 1e3:.1f}B; the other {mi - spine} miles ${(mi - spine) * 10 / 1e3:.1f}B to ${(mi - spine) * 25 / 1e3:.1f}B")
    print(f"  cable on I-71 at an ordinary buried line's 2026 price, $6B for 339 miles: ${6 * spine / 339:.1f}B")
    for b in (7, 12, 17):
        y = b * 1e9 * crf(.04, 40)
        print(f"  ${b}B of track, 4% over 40 years: ${y / 1e6:.0f}M a year = ${y / (6000 * 300):.0f} a box at 6,000 a day, ${y / (15000 * 300):.0f} at 15,000")
