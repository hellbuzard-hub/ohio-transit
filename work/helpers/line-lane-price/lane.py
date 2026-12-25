"""Track or lane? Two slab tracks against two fenced, paved lanes with a rubber-tired car, per mile of I-71.

Run: python3 work/helpers/line-lane-price/lane.py        Needs nothing but Python 3. Takes about a second.

Every input comes from one of two places:
  spec/numbers.json, read through spec/check.py so the force sum is the project's own, or
  unit_prices.csv in this folder, where each row has a unit and a link to a page that was opened, or the word guess.
"Mile" means one mile of route with both directions built. "Car-mile" means one car moved one mile.
"""
import csv
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "spec"))
from check import G, MPH, R, S, force  # noqa: E402  the shared sheet and its force sum

n = lambda k: S[k]["value"]
P = {}
with open(os.path.join(HERE, "unit_prices.csv"), newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        ok = row["source"].startswith("http") or row["source"] == "guess" or row["source"].startswith("project file ")
        assert row["unit"] and ok, f"{row['key']}: needs a unit and a link, or the word guess"
        lo, mid, hi = (float(row[c]) if row[c] else None for c in ("low", "likely", "high"))
        P[row["key"]] = (mid if lo is None else lo, mid, mid if hi is None else hi)
p = lambda k, i=1: P[k][i]  # 0 low, 1 likely, 2 high
three = lambda fn: tuple(fn(i) for i in range(3))
M = 1e6
line = lambda name, t, fmt: print(f"  {name:44s}" + "".join(f"{fmt.format(x):>12s}" for x in t))
head = lambda title: print(f"\n{title}\n  {'':44s}{'low':>12s}{'likely':>12s}{'high':>12s}")

# ---------- 1. building cost, the guideway alone ----------
up = p("nhcci_since_2021")  # brings older prices up; it leaves out rises before 2021 and after 2024, so it is a floor
stone = (2 * p("stone_track"), 2 * p("stone_track_dev"), (p("blaze_single", 2) + p("blaze_second", 2)) * up)
slab = three(lambda i: stone[i] * p("slab_factor", i))
lane = (p("lane_recon4") / 2, p("lane_add2"), p("otp14_total") / p("otp14_miles") * up)
head("1. BUILDING COST, $ million per mile (guideway only: no bridges, walls, fences, power or land unless the source folds them in)")
line("two stone tracks", [x / M for x in stone], "{:.1f}")
line("two slab tracks (stone x 1.28, 1.30, 1.50)", [x / M for x in slab], "{:.1f}")
line("two paved lanes", [x / M for x in lane], "{:.1f}")
print(f"  cross-checks: new 2-lane rural highway ${p('lane_new2') / M:.1f}M (Iowa 2026); double stone track ${p('quandel_track_2') / M:.2f}M direct in 2010,")
print(f"    or ${p('quandel_track_2') * p('addons_2010') / M:.2f}M with that source's add-ons; a guided busway in England, {p('busway_cost') / 16 / M:.1f} million pounds a mile in 2013")

# ---------- 2. energy ----------
v, full, mph = n("cruise_mph") * MPH, R["full_lb"], n("cruise_mph")


def kwh_mi(crr, lb=full):
    """kWh a mile at cruise in the swarm: the same sum as spec/check.py, with the rolling number swapped."""
    kw = force(lb, v, extra=n("hill_allowance") + crr - n("rolling"), drag=n("swarm_drag")) * v / 1000
    return (kw / 0.90 + n("onboard_kw")) / mph


assert abs(kwh_mi(n("rolling")) - R["kwh_mi_swarm"]) < 1e-9, "must match spec/check.py"
e_rail, e_tire = three(lambda i: kwh_mi(p("crr_rail", i))), three(lambda i: kwh_mi(p("crr_tire", i)))
c_e_rail, c_e_tire = three(lambda i: e_rail[i] * p("power_price", i)), three(lambda i: e_tire[i] * p("power_price", i))
head(f"2. ENERGY, kWh per car-mile (full car of {full:,.0f} lb at {mph} mph in the swarm)")
line("steel wheel (rolling 0.0010, 0.0020, 0.0024)", e_rail, "{:.2f}")
line("truck tires (rolling 0.0045, 0.0060, 0.0080)", e_tire, "{:.2f}")
print(f"  tires need {e_tire[1] / e_rail[1] - 1:.0%} more energy (likely); from {e_tire[0] / e_rail[2] - 1:.0%} (best tire, worst rail) to {e_tire[2] / e_rail[0] - 1:.0%} (worst tire, best rail)")

# ---------- 3. tires and wheels ----------
box, goal, today = n("box_full_lb"), S["targets"]["car_max_lb"]["value"], p("car_today_lb")
legal = (12000 / p("esal_axle")) ** p("fourth_power") + 4 * (17000 / p("esal_axle")) ** p("fourth_power")  # an 80,000 lb five-axle truck
wear = lambda lb, axles: axles * (lb / axles / p("esal_axle")) ** p("fourth_power") / legal
print("\n3. TIRES PER CAR (fewest that carry it, in fours: two pairs an axle)")
print(f"  {'full car':30s}{'tire':30s}{'tires':>6s}{'axles':>6s}{'lb an axle':>11s}{'of rating':>10s}{'road wear, legal truck = 1':>28s}")
for who, car in (("goal car, 38,000 lb", goal), (f"sheet car, {n('car_lb'):,} lb", n("car_lb")), ("car today, 45,680 lb", today)):
    for tname, rate in (("G pair, 5,675 lb", p("tire_G")), ("G pair at 45 mph, +7%", p("tire_G") * p("tire_speed_bonus")), ("H pair at 45 mph, +7%", p("tire_H") * p("tire_speed_bonus"))):
        ax = math.ceil((car + box) / (4 * rate))
        print(f"  {who:30s}{tname:30s}{4 * ax:6d}{ax:6d}{(car + box) / ax:11,.0f}{(car + box) / (4 * ax * rate):10.0%}{wear(car + box, ax):28.1f}")
ax_lo = math.ceil((goal + box) / (4 * p("tire_H") * p("tire_speed_bonus")))
ax_mid, ax_hi = math.ceil(full / p("axle_limit")), math.ceil((today + box) / p("axle_limit"))
n_tire = (4 * ax_lo, 4 * ax_mid, 4 * ax_hi)
print(f"  used below: {n_tire[0]} (fewest that can carry the goal car), {n_tire[1]} and {n_tire[2]} (axles kept under the {p('axle_limit'):,.0f} lb Interstate limit)")
print(f"  with {n_tire[1]} tires on {ax_mid} axles the sheet car wears the road like {wear(full, ax_mid):.1f} legal trucks; on {ax_lo} axles, like {wear(full, ax_lo):.1f}")
per_tire = p("tire_cost_truck") / p("tires_per_truck")
c_tire = three(lambda i: n_tire[i] * per_tire * p("tire_cost_factor", i))
c_wheel = three(lambda i: 2 * p("wheelset_price", i) / p("wheel_life", 2 - i))

# ---------- 4. keeping the guideway up ----------
days = p("days_per_year")
car_mi = lambda boxes: boxes * n("avg_trip_mi") * (1 + n("empty_run")) * n("i71_share") / n("i71_mi") * days  # car-miles a year on each mile
avg_lb = (full + n("empty_run") * (n("car_lb") + n("box_empty_lb"))) / (1 + n("empty_run"))
mgt = lambda boxes: car_mi(boxes) / 2 * avg_lb / 2000 / M  # million tons a year over each track
resurf, rebuild, span = p("lane_resurf4") / 2, p("lane_recon4") / 2, 35.0  # 35 years: the span of Ohio's repaving schedule
keep_lane = three(lambda i: p("lane_rehab_jobs", i) * resurf / span + rebuild / p("lane_rebuild_years", 2 - i))
keep_track = lambda boxes: three(lambda i: 2 * (p("rail_renewal") * (up if i == 2 else 1) * mgt(boxes) / p("rail_life", 2 - i) + p("slab_upkeep", i)))
B = n("boxes_per_day")
mix = (wear(full, ax_mid) + n("empty_run") * wear(n("car_lb") + n("box_empty_lb"), ax_mid)) / (1 + n("empty_run")) * legal  # standard axle loads per car, full and empty mixed
print(f"\n4. TRAFFIC AT {B:,} BOXES A DAY: {car_mi(B):,.0f} car-miles a year on each mile of I-71 ({car_mi(B) / days / 2:,.0f} cars a day each way), {mgt(B):.1f} million tons a year a track")
print(f"  20 years of that on {ax_mid} axles, every loaded box at its limit, is {car_mi(B) / 2 * 20 * mix / M:.0f} million standard axle loads a lane; Ohio's manual works an example with 17.8 million")
head("   KEEPING THE GUIDEWAY UP, $ thousand per mile a year (renewal only; snow, checks and staff are not counted for either)")
line("two slab tracks: new rail, clips, grinding", [x / 1e3 for x in keep_track(B)], "{:.0f}")
line("two lanes: repave 2, 3 or 6 times, rebuild", [x / 1e3 for x in keep_lane], "{:.0f}")

# ---------- 5. running cost ----------
run_track = three(lambda i: c_e_rail[i] + c_wheel[i] + keep_track(B)[i] / car_mi(B))
run_lane = three(lambda i: c_e_tire[i] + c_tire[i] + keep_lane[i] / car_mi(B))
head(f"5. RUNNING COST, $ per car-mile at {B:,} boxes a day (only the parts that differ: energy, wheels or tires, guideway renewal)")
line("track: energy", c_e_rail, "{:.3f}")
line("track: steel wheels", c_wheel, "{:.3f}")
line("track: guideway renewal", [x / car_mi(B) for x in keep_track(B)], "{:.3f}")
line("TRACK, total", run_track, "{:.2f}")
line("lane: energy", c_e_tire, "{:.3f}")
line(f"lane: tires ({n_tire[0]}, {n_tire[1]}, {n_tire[2]} a car)", c_tire, "{:.3f}")
line("lane: guideway renewal", [x / car_mi(B) for x in keep_lane], "{:.3f}")
line("LANE, total", run_lane, "{:.2f}")
line("TRACK, $ thousand per mile a year", [x * car_mi(B) / 1e3 for x in run_track], "{:.0f}")
line("LANE, $ thousand per mile a year", [x * car_mi(B) / 1e3 for x in run_lane], "{:.0f}")

# ---------- 6. whole cost per mile a year ----------
r, y = p("loan_rate"), p("loan_years")
crf = r * (1 + r) ** y / ((1 + r) ** y - 1)
whole_t = lambda b, i=1: slab[i] * crf + keep_track(b)[i] + (c_e_rail[i] + c_wheel[i]) * car_mi(b)
whole_l = lambda b, i=1: lane[i] * crf + keep_lane[i] + (c_e_tire[i] + c_tire[i]) * car_mi(b)
print(f"\n6. WHOLE COST, $ thousand per mile a year, likely numbers (building spread at {r:.0%} over {y:.0f} years, plus running)")
print(f"  {'boxes a day':>12s}{'slab track':>12s}{'lane':>8s}{'track saves':>13s}{'running gap is worth':>22s}{'extras track can afford':>25s}{'= one new road bridge every':>29s}")
for b in (1000, 3000, B, 15000):
    worth = (whole_l(b) - lane[1] * crf - (whole_t(b) - slab[1] * crf)) / crf  # what the lane's dearer running is worth as building money
    spare = worth - (slab[1] - lane[1])  # extra work track can carry per mile, beyond what a lane needs, before the lane wins
    print(f"  {b:12,d}{whole_t(b) / 1e3:12.0f}{whole_l(b) / 1e3:8.0f}{(whole_l(b) - whole_t(b)) / 1e3:13.0f}{'$' + format(worth / M, '.1f') + 'M a mile':>22s}{'$' + format(spare / M, '.1f') + 'M a mile':>25s}{format(p('bridge_road_over') / spare, '.1f') + ' miles':>29s}")
print(f"  slab track likely costs ${(slab[1] - lane[1]) / M:.1f}M a mile more to build than a lane; its cheaper running is worth more than that at every level above")
print(f"  at {B:,} a day on all {n('i71_mi')} miles, track saves ${(whole_l(B) - whole_t(B)) * n('i71_mi') / M:.0f}M a year")
print(f"  like for like at {B:,} a day, track against lane: " + ", ".join(f"{w} ${whole_t(B, i) / 1e3:,.0f}k against ${whole_l(B, i) / 1e3:,.0f}k" for i, w in enumerate(("all low", "all likely", "all high"))))
print(f"  but the spreads overlap: a lane at its best (${whole_l(B, 0) / 1e3:,.0f}k) beats track at its worst (${whole_t(B, 2) / 1e3:,.0f}k)")
sure = c_e_tire[1] + c_tire[1] - c_e_rail[1] - c_wheel[1]  # energy and tires only: the part that rests on sourced physics and prices
print(f"  energy and tires alone cost a lane ${sure:.3f} a car-mile more, worth ${sure * car_mi(B) / crf / M:.1f}M a mile at {B:,} a day: that alone cancels the building gap; repaving decides it")
extra = n("avg_trip_mi") * (1 + n("empty_run")) * (run_lane[1] - run_track[1])
txt = open(os.path.join(ROOT, "sim", "costs_result.txt"), encoding="utf-8").read()
truck, swarm = (float(re.search(rf"^\s*{k}\s+\$\s*(\d+)", txt, re.M).group(1)) for k in ("truck", "swarm, electric"))
print(f"  a lane adds ${extra:.0f} to each box's {n('avg_trip_mi')}-mile trip: ${swarm:.0f} becomes ${swarm + extra:.0f}, so {1 - swarm / truck:.0%} cheaper than a truck becomes {1 - (swarm + extra) / truck:.0%} (target {S['targets']['cheaper_pct']['value']}%)")

# ---------- 7. grip and stopping ----------
stop = lambda g, delay, grade=0.0: (v * v / (2 * (g - grade) * G) + delay * v) / 0.3048
d0, d1 = p("brake_delay", 0), p("brake_delay", 2)
print(f"\n7. STOPPING FROM {mph} MPH, ft (braking can be no harder than the grip)")
print(f"  {'':52s}{'flat, ' + str(d0) + ' s':>14s}{'3% downhill, ' + str(d1) + ' s':>22s}")
for name, g in ((f"steel on wet rail, the sheet's {n('brake_g')} g (guess)", n("brake_g")), (f"steel on the worst rail, grip {p('rail_grip_worst')}", p("rail_grip_worst")),
                ("tire, wet road, designers' 11.2 ft/s2", p("road_decel") * 0.3048 / G),
                ("tire, dusting of wet snow, grip 0.35", p("snow_dusting")), ("tire, packed snow, grip 0.2 (guess)", p("snow_packed")), ("tire, ice, grip 0.1 (guess)", p("ice"))):
    print(f"  {name:52s}{stop(g, d0):14,.0f}{stop(g, d1, 0.03):22,.0f}")
print(f"  the law's limit for a loaded truck on a dry test road is {p('fmvss_45'):.0f} ft; rail grip is usually {p('rail_grip_usual', 0)} to {p('rail_grip_usual', 2)} and can fall to {p('rail_grip_worst')}")

# ---------- 8. one Ohio retaining wall, all its bid lines ----------
WALL_SQFT = 6517  # Ohio Turnpike project 43-18-05, bids of June 1, 2018: every "item 840" line, in dollars, for each of four bidders
WALL = {"Suburban (low bidder)": (195510, 32835, 37950, 152985, 13728, 384, 22260, 200, 5830, 3000), "J D Williamson": (195510, 43780, 16560, 205437, 11264, 120, 36570, 2000, 5830, 20000),
        "Great Lakes": (208544, 70048, 24840, 262260, 8448, 440, 41340, 2000, 5830, 20000), "Shelly & Sands": (130340, 26268, 34500, 371535, 2816, 200, 27030, 3400, 29150, 7500)}
print("\n8. RETAINING WALL, all-in (wall, digging, footing, backfill, drains, coping, testing), $ per sq ft of wall face, 2018: "
      + ", ".join(f"{k} {sum(x) / WALL_SQFT:.0f}" for k, x in WALL.items()))

print("\nPROOF (the two 'done when' lines)")
print("  BUILD $M per mile, low / likely / high:  slab track " + " / ".join(f"{x / M:.1f}" for x in slab) + "   lane " + " / ".join(f"{x / M:.1f}" for x in lane))
print("  RUN $ per car-mile, low / likely / high: slab track " + " / ".join(f"{x:.2f}" for x in run_track) + "   lane " + " / ".join(f"{x:.2f}" for x in run_lane))
