"""Sums behind maglev.md and first_mile.md.

Run:  python3 work/helpers/power-maglev-and-test/sums.py
Needs nothing but Python 3 and no network. Reads spec/numbers.json through spec/check.py. Changes nothing.
Every input is tagged with the page it came from (see SRC) or with the word guess.
The two files in data/ are copies taken December 25, 2026 from work/power-engineer/data/i71_mileposts.csv
and work/line-engineer/data/median_measured.csv (both still drafts).
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "spec"))
from check import G, LB, MPH, R, S  # the shared number sheet and its worked results

n = lambda k: S[k]["value"]
KM = 1.609344  # km in a mile
MILE_M = 1609.344
M = 1e6
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)  # yearly payment per dollar borrowed, as in sim/costs.py

SRC = {  # every page here was opened on December 24 or 25, 2026
    "jr": "https://global.jr-central.co.jp/en/news/_pdf/2025/0008.pdf",
    "chuo_km": "https://en.wikipedia.org/wiki/Ch%C5%AB%C5%8D_Shinkansen",
    "transrapid": "https://en.wikipedia.org/wiki/Transrapid",
    "shanghai": "https://en.wikipedia.org/wiki/Shanghai_maglev_train",
    "changsha": "https://railwaygazette.com/changsha-maglev-starts-trial-running/41864.article",
    "wtop": "https://wtop.com/maryland/2025/08/marylands-high-speed-maglev-train-project-is-not-happening",
    "fox": "https://foxbaltimore.com/news/local/trump-administration-cancels-maglev-funding-baltimore-washington-dc",
    "laist": "https://laist.com/news/npr-news/l-a-ports-eye-maglev-trains-to-cut-pollution",
    "scmaglev": "https://en.wikipedia.org/wiki/SCMaglev",
    "essen": "https://www.tdworld.com/overhead-distribution/article/20964180/the-ampacity-project",
    "columbus": "https://www.energy.gov/oe/articles/columbus-hts-power-cable",
    "copper": "https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity",
    "nitrogen": "https://en.wikipedia.org/wiki/Liquid_nitrogen",
    "honda": "https://global.honda/en/newsroom/news/2023/c230113beng.html",
    "cells_20_40": "https://www.ffb.fraunhofer.de/en/press/news/nature_study_energy_consumption_of_battery_cell_factories.html",
    "cells_50_65": "https://research.chalmers.se/en/publication/524468",
    "osm": "https://nominatim.openstreetmap.org (plant positions, searched by name)",
}

# ---------------------------------------------------------------- 1. what real maglev lines cost
YEN, YUAN = 150.0, 6.5  # per dollar. Both guess (late 2025, and 2015).
TRACK_LO, TRACK_HI = 10e6, 25e6  # our steel track, dollars a mile: the guess printed by sim/costs.py
LINES = [  # name, kind, dollars in all, miles, source keys
    ("Changsha, China", "ordinary magnets, 75 mph top, trial runs 2015", 195e6 * 18.5 / YUAN, 18.5 / KM, "changsha"),
    ("Shanghai, China", "ordinary magnets, fast, built 2001-03", 43.6e6 * 30.5, 30.5 / KM, "transrapid"),
    ("Los Angeles ports, freight", "quote, 2007: 'more than $100 million a mile'", 100e6, 1.0, "laist"),
    ("Tokyo to Nagoya, Japan", "superconducting, October 2025 forecast", 11.0e12 / YEN, 285.6 / KM, "jr chuo_km"),
    ("Baltimore to Washington", "superconducting, quote, cancelled August 2025", 20e9, 26.6, "wtop fox"),
]

# ---------------------------------------------------------------- 2. energy at 45 mph, same car, same box
kg = R["full_lb"] * LB
v = n("cruise_mph") * MPH
roll_N, hill_N = kg * G * n("rolling"), kg * G * n("hill_allowance")
air_N = 0.5 * 1.2 * n("cda_m2") * n("swarm_drag") * v * v
FLOAT_KW_PER_TONNE = 1.7   # Transrapid, floating and steering: SRC transrapid
LINEAR_MOTOR_EFF = 0.85    # Transrapid at speed: SRC transrapid. Kind to maglev at 45 mph (guess that it holds)
RUBBER_ROLL = 0.007        # rubber tyre on concrete: guess. Japan's kind rolls on rubber below 93 mph: SRC scmaglev


def kwh_mile(push_N, eff=0.90, extra_kw=0.0):
    """kWh from the battery per car-mile, the same way spec/check.py does it."""
    return (push_N * v / 1000 / eff + n("onboard_kw") + extra_kw) / n("cruise_mph")


CASES = [
    ("Steel wheels (today's design)", kwh_mile(roll_N + hill_N + air_N)),
    ("Floating for free (cannot be beaten)", kwh_mile(hill_N + air_N)),
    ("Ordinary magnets, Shanghai kind", kwh_mile(hill_N + air_N, LINEAR_MOTOR_EFF, FLOAT_KW_PER_TONNE * kg / 1000)),
    ("Superconducting, Japan's kind (on rubber at 45)", kwh_mile(kg * G * RUBBER_ROLL + hill_N + air_N)),
]
assert abs(CASES[0][1] - R["kwh_mi_swarm"]) < 1e-9, "steel case must match spec/check.py"
FREIGHT_TONS = (n("box_full_lb") - n("box_empty_lb")) / 2000   # short tons of goods in a full box
GROSS_TONS = R["full_lb"] / 2000

# ---------------------------------------------------------------- 3. is floating worth it here
car_miles_year = n("boxes_per_day") * n("avg_trip_mi") * (1 + n("empty_run")) * 365
best_saving_kwh = (CASES[0][1] - CASES[1][1]) * car_miles_year
POWER_PRICE = (0.07, 0.10, 0.15)  # dollars a kWh: the guess in sim/costs.py
cheapest = min(c / m for _, _, c, m, _ in LINES)
extra_lo, extra_hi = (cheapest - TRACK_HI) * n("new_line_mi"), (cheapest - TRACK_LO) * n("new_line_mi")

# ---------------------------------------------------------------- 4. the first mile of superconducting line
amps = R["feeder_ka"] * 1000          # all grid connections on
amps_hard = 2 * amps                  # beside a dead grid connection (work/power-engineer/READ_FIRST.md)
volts = n("feeder_volts")
LEAK = {"sheet": n("cable_heat_w_per_m"), "pass": 1.5, "worst seen": 1.9}   # W per m per pipe. 1.3 to 1.9: power engineer's draft
COOL = {"sheet": n("cooling_w_per_w"), "pass": 20, "worst seen": 22}       # W at the plug per W of heat. 22: power engineer's draft
END_W_PER_KA = 45                     # heat down each of the 4 copper end leads, W per 1,000 A: guess
PIPE_BORE_MM, CORE_MM = 60, 35        # room for liquid nitrogen in one pipe: guess
LN2_KG_L = 0.81                       # weight of liquid nitrogen: guess (textbook, not opened)
LN2_KJ_KG_K = (1.04, 2.04)            # heat it soaks up per K: 1.04 is on SRC nitrogen, 2.04 is the textbook liquid value (guess)
LN2_BOIL_KJ_KG = 200                  # SRC nitrogen
WARM_K = 10                           # 67 K in, 77 K is boiling: guess for the working range
COPPER_OHM_M, COPPER_MM2 = 1.68e-8, 2000   # SRC copper; and a very thick cable each way, guess
STATION_MILES, PUMP_BAR = 25, 15      # cooling stations this far apart, and what a pump can push: both guess

USD_M_PER_KM = 17.5                   # Essen, 1 km, 2014, all in (13.5 million euros): SRC essen
TO_2026 = 1.35                        # US prices 2014 to 2026: guess
COST = {"low": (0.8, 10), "likely": (1.0, 22), "high": (1.5, 40)}  # (cable part as a share of Essen's price a mile, all the rest in $M). All guess.
BUILD_MONTHS, RUN_MONTHS = 18, 24     # build: guess. Run: Essen's test was set at "at least two years": SRC essen

# ---------------------------------------------------------------- 5. where to put it
CELL_GWH, CELL_KWH_PER_KWH = 40, (20, 65)   # SRC honda; SRC cells_20_40 (all energy) and cells_50_65 (electricity)
SITES = [  # name, lat, lon (SRC osm), making goods in 2026?, grid feed published?, power it draws
    ("L-H Battery (Honda), Jeffersonville", 39.62504, -83.57156, True, True, "not published; two 345 kV lines, two transformers"),
    ("Ford Cleveland Engine No. 1, Brook Park", 41.41574, -81.82204, True, False, "not found"),
    ("Anheuser-Busch brewery, Columbus", 40.10462, -82.99216, True, False, "not found"),
    ("Cleveland-Cliffs Mansfield Works", 40.78883, -82.52471, True, False, "not found; two electric steel furnaces"),
    ("Intel Ohio One, New Albany", 40.11959, -82.72238, False, True, "up to 500 MW when it runs, 2030 or later"),
]
NEAR_MI, ROOM_FT = 1.0, 58   # screens: within a mile of I-71, and the line engineer's draft 'just fits' width


def load(name):
    return list(csv.DictReader(open(os.path.join(HERE, "data", name))))


def place(lat, lon):
    """Mile marker of the nearest point on I-71, miles to it, and the room between the yellow lines there (ft)."""
    posts = sorted({(float(r["mile"]), float(r["lat"]), float(r["lon"])) for r in load("i71_mileposts_copy.csv")})
    kx, ky = 69.17 * math.cos(math.radians(lat)), 69.05  # miles per degree here: flat-map shortcut, fine over a few miles
    best = (1e9, 0.0)
    for (m1, la1, lo1), (m2, la2, lo2) in zip(posts, posts[1:]):
        ax, ay, bx, by = (lo1 - lon) * kx, (la1 - lat) * ky, (lo2 - lon) * kx, (la2 - lat) * ky
        seg = (bx - ax) ** 2 + (by - ay) ** 2
        t = 0.0 if seg == 0 else max(0.0, min(1.0, -(ax * (bx - ax) + ay * (by - ay)) / seg))
        best = min(best, (math.hypot(ax + t * (bx - ax), ay + t * (by - ay)), m1 + t * (m2 - m1)))
    d, mile = best
    seen = [(abs(float(r["mile"]) - mile), float(r["yellow_to_yellow_ft"])) for r in load("median_measured_copy.csv") if r["yellow_to_yellow_ft"]]
    gap, room = min(seen)
    return mile, d, (room if gap <= 2 else None)


if __name__ == "__main__":
    print("1. WHAT REAL MAGLEV LINES COST (prices of their day, not raised for inflation)")
    for name, kind, cost, miles, _ in LINES:
        per = cost / miles
        print(f"  {name:30s} ${per / M:5.0f}M a mile = {per / TRACK_HI:4.1f} to {per / TRACK_LO:4.1f} times our track   ({kind})")
    print(f"  Our steel track guess: ${TRACK_LO / M:.0f}M to ${TRACK_HI / M:.0f}M a mile (sim/costs.py)")

    print(f"\n2. ENERGY AT {n('cruise_mph')} MPH, ONE FULL CAR IN THE SWARM ({R['full_lb']:,.0f} lb, {FREIGHT_TONS:.1f} tons of goods)")
    base = CASES[0][1]
    for name, k in CASES:
        print(f"  {name:48s} {k:5.2f} kWh a car-mile = {k / FREIGHT_TONS:.3f} kWh a ton-mile of goods ({k / GROSS_TONS:.3f} per ton of everything), {k / base - 1:+.0%}")
    print(f"  Push at the wheel: rolling {roll_N:,.0f} N, hills {hill_N:,.0f} N, air {air_N:,.0f} N. Rolling is {roll_N / (roll_N + hill_N + air_N):.0%} of it.")
    print(f"  Floating by ordinary magnets draws {FLOAT_KW_PER_TONNE * kg / 1000:.0f} kW a car. Rolling on steel takes {roll_N * v / 1000 / 0.9:.0f} kW of a car's {base * n('cruise_mph'):.0f} kW.")

    print("\n3. IS FLOATING WORTH IT HERE")
    print(f"  Car-miles a year at {n('boxes_per_day'):,} boxes a day: {car_miles_year / M:.0f} million")
    print(f"  Power saved if floating cost nothing: {best_saving_kwh / 1e6:.0f} GWh a year = " + ", ".join(f"${best_saving_kwh * p / M:.0f}M at {p * 100:.0f} cents" for p in POWER_PRICE))
    print(f"  Extra to build, cheapest real maglev (${cheapest / M:.0f}M a mile) over our track, {n('new_line_mi')} miles: ${extra_lo / 1e9:.0f}B to ${extra_hi / 1e9:.0f}B")
    pay_lo, pay_hi = extra_lo * crf(.04, 40), extra_hi * crf(.04, 40)
    print(f"  That debt at 4% over 40 years: ${pay_lo / M:,.0f}M to ${pay_hi / M:,.0f}M a year, {pay_lo / (best_saving_kwh * POWER_PRICE[2]):.0f} to {pay_hi / (best_saving_kwh * POWER_PRICE[0]):.0f} times the most power it could save")

    print("\n4. THE FIRST MILE OF SUPERCONDUCTING LINE")
    print(f"  Current: {amps:,.0f} A in normal running, {amps_hard:,.0f} A beside a dead grid connection, at {volts:,} V DC")
    print(f"  Power through the test line: {amps * volts / M:.1f} MW and {amps_hard * volts / M:.1f} MW")
    ends = 4 * END_W_PER_KA * amps_hard / 1000
    for tag in LEAK:
        heat = 2 * MILE_M * LEAK[tag] + ends
        per_m = 2 * LEAK[tag] * COOL[tag]
        i71_mw = per_m * n("i71_mi") * MILE_M / M
        print(f"  {tag:10s}: {LEAK[tag]:.1f} W/m a pipe, {COOL[tag]:.0f} W/W: heat {heat / 1000:.1f} kW, plug {heat * COOL[tag] / 1000:.0f} kW for the mile, {per_m:.0f} W a metre of line, {i71_mw:.0f} MW for I-71 = ${i71_mw * 8760 * 1000 * POWER_PRICE[1] / M:.0f}M a year")
    heat_pass = 2 * MILE_M * LEAK["pass"] + ends
    ln2_kg_m = math.pi / 4 * ((PIPE_BORE_MM / 1000) ** 2 - (CORE_MM / 1000) ** 2) * 1000 * LN2_KG_L
    hold = [ln2_kg_m * c * 1000 * WARM_K / LEAK["pass"] / 3600 for c in LN2_KJ_KG_K]
    print(f"  Cooler off: {ln2_kg_m:.1f} kg of liquid nitrogen a metre warms {WARM_K} K in {hold[0]:.1f} to {hold[1]:.1f} hours at {LEAK['pass']} W/m (pipe size is a guess)")
    week_kg = heat_pass * 7 * 86400 / (LN2_BOIL_KJ_KG * 1000)
    print(f"  A week with no cooler: boil off {week_kg:,.0f} kg = {week_kg / LN2_KG_L / 3.785:,.0f} gallons of liquid nitrogen for the mile")
    flow = LEAK["pass"] * STATION_MILES / 2 * MILE_M / (LN2_KJ_KG_K[1] * 1000 * WARM_K)
    print(f"  Stations {STATION_MILES} miles apart: each pipe needs {flow:.2f} kg/s = {flow / LN2_KG_L * 60:.0f} L a minute, so no more than {PUMP_BAR / (STATION_MILES / 2):.1f} bar lost a mile")
    ohm = 2 * COPPER_OHM_M * MILE_M / (COPPER_MM2 / 1e6)
    print(f"  Copper instead, {COPPER_MM2:,} mm2 each way: loses {amps * ohm:.0f} V of {volts:,} and {amps ** 2 * ohm / 1000:.0f} kW in one mile at {amps:,.0f} A")
    print(f"  Essen: ${USD_M_PER_KM}M a km in 2014 = ${USD_M_PER_KM * KM:.1f}M a mile, about ${USD_M_PER_KM * KM * TO_2026:.0f}M in 2026 dollars")
    print(f"  Columbus, 2006: $11.8M for 200 m = ${11.8e6 / 200:,.0f} a metre. Essen: ${USD_M_PER_KM * M / 1000:,.0f} a metre")
    for tag, (share, rest) in COST.items():
        cable = share * USD_M_PER_KM * KM * TO_2026
        print(f"  Test cost, {tag:6s}: cable and cooling ${cable:.0f}M + power supply, strip, tests and two years of running ${rest}M = ${cable + rest:.0f}M")
    print(f"  Time: about {BUILD_MONTHS} months to build, {RUN_MONTHS} months running = {(BUILD_MONTHS + RUN_MONTHS) / 12:.1f} years")

    print(f"\n5. SITE PICK (screens: within {NEAR_MI:.0f} mile of I-71, {ROOM_FT} ft of room in the middle, making goods now, grid feed known)")
    best = []
    for name, lat, lon, running, feed, power in SITES:
        mile, d, room = place(lat, lon)
        tests = (d <= NEAR_MI, room is not None and room >= ROOM_FT, running, feed)
        best += [name] if all(tests) else []
        print(f"  {name:40s} mile {mile:5.1f}, {d:4.1f} mi off, room {room if room is not None else 'none measured'} ft, {''.join('Y' if t else 'n' for t in tests)}  power: {power}")
    lo, hi = (CELL_GWH * 1e6 * k / 8760 / 1000 for k in CELL_KWH_PER_KWH)
    print(f"  L-H Battery flat out: {CELL_GWH} GWh of cells a year at {CELL_KWH_PER_KWH[0]} to {CELL_KWH_PER_KWH[1]} kWh per kWh = {lo:.0f} to {hi:.0f} MW (a sum, not a meter reading; part may be gas heat)")
    print(f"  PICK: {', '.join(best) if best else 'none passes all four screens'}")
