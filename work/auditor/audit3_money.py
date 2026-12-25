"""Auditor's own money sums for the sea line and the new flows, in fresh code. It borrows only prices (each project input is a guess or a source in work/money-analyst/costs.py
and work/lead/fix3/fixes.py), never their formulas. Run: python3 work/auditor/audit3_money.py    Writes audit3_money.json here."""
import csv, json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); rng = np.random.default_rng(2026); N = 200_000; OUT = {}
T = lambda a, b, c: rng.triangular(a, b, c, N) if c > a else np.full(N, float(a))
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1); med = lambda z: float(np.percentile(z, 50)); band = lambda z: [round(float(v)) for v in np.percentile(z, (5, 50, 95))]
u = T(0, .35, 1); spread = lambda t: np.where(u < .35, t[0] + (t[1] - t[0]) * u / .35, t[1] + (t[2] - t[1]) * (u - .35) / .65)          # one draw moves the whole bill, as the money engineer does
def say(k, z, f="{:,.0f}"): v = [float(x) for x in np.percentile(z, (5, 50, 95))] if hasattr(z, "__len__") else [float(z)] * 3; OUT[k] = [round(x, 3) for x in v]; print(f"  {k:72s} {f.format(v[1])}  ({f.format(v[0])} to {f.format(v[2])})")

# ---- inputs, $ (2026); low, likely, high
rate = T(.04, .05, .06); truck_mile = T(2.34, 2.50, 2.75); dwell = T(0, 60, 120); driver = T(1.02, 1.05, 1.08); robot = T(.10, .25, .50)
car = T(250e3, 400e3, 700e3) + T(500, 2000, 5000) - T(30e3, 50e3, 80e3) + T(20e3, 30e3, 45e3); life = T(12, 15, 20); repair = T(.15, .25, .45); insure = T(.03, .06, .15); kwh = T(1.50, 1.68, 2.11); price = T(.08, .1024, .14)
track = T(60e3, 120e3, 250e3); control = T(20e3, 35e3, 80e3); rescue = 27050 * T(.6, 1, 1.6); pw_up = T(.010, .015, .025); stand = T(.26e6, .47e6, .76e6); stand_run = T(3.7e3, 7.8e3, 15.9e3)
L = json.load(open(os.path.join(W, "lead", "ten", "load.json"), encoding="utf-8")); SEA = json.load(open(os.path.join(W, "sea-line", "sea.json"), encoding="utf-8"))["routes"]["nj_i70_i76_i78"]; M = SEA["money"]
MI, ROAD, HRS = SEA["miles"], SEA["road_miles"], (SEA["car"]["hours_east"] + SEA["car"]["hours_west"]) / 2
port10 = (stand * crf(rate, 25) + stand_run) * L["10000"]["stands"] / (10000 * 300)

print("THE SEA LINE"); bill = spread(M["total_musd"]) * 1e6; power = spread(M["power_musd"]) * 1e6
fixed = lambda once, control_twice=0: once * crf(rate, 40) + (track + control + rescue * (1 + control_twice)) * MI + pw_up * power
truck = ROAD / (1 - T(.10, .17, .30)) * truck_mile + dwell
use, wait = T(.60, .80, .90), T(3, 4, 6); car_year = 300 * 24 * use / (HRS + wait) * MI
ours = (car * crf(rate, life) / car_year + repair + insure + kwh * SEA["car"]["kwh_mile_full"] / 1.68 * price) * MI * (1 + T(.05, .08, .15)) + port10
gain = truck - ours; need = lambda f, g=gain: np.where(g > 0, f / 300 / np.maximum(g, 1e-9), 1e9)
say("bill, $ million", bill / 1e6); say("must earn, $ million a year, rescue crew counted once", fixed(bill) / 1e6); say("must earn with the rescue crew counted twice, as sea_money.py does", fixed(bill, 1) / 1e6)
say("a truck, $", truck); say("ours without the line, $", ours); say("BOXES A DAY to match a truck", need(fixed(bill))); say("  the same, crew counted twice", need(fixed(bill, 1)))
say("  with interest while it is built, 4 years, as the shared sheet does for I-71", need(fixed(bill * (1 + rate) ** 2))); say("  with interest while it is built, 8 years (guess)", need(fixed(bill * (1 + rate) ** 4)))
rail = T(500, 742, 1000); say("BOXES A DAY to match the train at $742 (500 to 1,000)", need(fixed(bill), rail - ours)); g = float(np.mean(rail > ours)); OUT["train beats our running cost, share of draws"] = 1 - g; print(f"    in {1 - g:.0%} of draws the train is cheaper than our running cost alone, so no count is enough")
wage = ROAD / (1 - .17) * (truck_mile - driver + robot) + .6 * dwell; say("BOXES A DAY to match a driverless truck at a $0.25 fee", need(fixed(bill), wage - ours))
R = json.load(open(os.path.join(W, "sea-line", "sea.json"), encoding="utf-8"))["riders"]; full = R["full_length"][1]; count = R["total"][1]
say(f"price a box if only the likely riders come ({full} full trips a day)", ours + fixed(bill) / 300 / full)
OUT["riders likely, boxes"] = count; OUT["riders likely, full-length trips"] = full; print(f"  the report's 'about 420' riders are boxes; as end-to-end trips, the unit of the 3,900, they are {full}")

print("\nWHAT WORKS SOONER: train to Rickenbacker, then 60 miles on our line, $ a box")
LINE71 = (4661.0, 6518.9, 11531.0); ST71 = [1788 * k * 227 / 695 for k in (.35, 1, 2.2)]; POW71 = (358.0, 1115.9, 2124.0)                         # $ million, printed by the lead's model (dbg, my copy)
def our_trip(miles, a_day):
    """All-in price of a trip on I-71 with a_day average trips a day on the line."""
    boxes = a_day * 300; cars_mile = car * crf(rate, life) * L["6000"]["owned"] / (6000 * 300 * L["6000"]["line_mi"] * (1 + L["6000"]["empty"]))
    run = (cars_mile + repair + insure + kwh * price) * miles * (1 + L["6000"]["empty"]); ports = (stand * crf(rate, 25) + stand_run) * L["6000"]["stands"] / (6000 * 300)
    keep = (track + control + rescue) * 227 + pw_up * (spread(POW71) + spread(ST71)) * 1e6; pay = (spread(LINE71) + spread(ST71)) * 1e6 * crf(rate, 40)
    return run + ports, (keep + pay) / boxes * miles / L["6000"]["line_mi"]
far = 591 / (1 - T(.10, .17, .30)) * truck_mile + dwell; say("truck all the way, 591 miles, trucker's own cost", far)
for a_day in (6000, 3000, 1700):
    run, line = our_trip(60, a_day); say(f"train at $742 (500 to 1,000) plus our 60 miles, {a_day:,} average trips a day on I-71", rail + run + line)
chi = 2220.92 / 808; lane = chi * T(540, 600, 660)                                                              # Chicago to Elizabeth: contract, door to door, fuel included (SONAR's definition), $ a rail mile, October 2026; Columbus to Elizabeth rail miles: guess
legs2 = 2 * T(180, 258, 350); railonly = lane - legs2; say("rail part of that lane's price, two truck legs ($180 to $350 each) taken out", railonly)
for a_day in (6000, 1700):
    run, line = our_trip(60, a_day); say(f"train at that price, our 60 miles, {a_day:,} average trips a day on I-71", railonly + run + line)
mkt = 3.58 * 591; say("truck all the way at the same page's contract rate, $3.58 a mile", mkt)

print("\nTHE NEW FLOWS on I-71: what they earn the first line a year")
def left(line, road, loads, legs=0):
    x = L["6000"]; cars_mile = car * crf(rate, life) * x["owned"] / (6000 * 300 * x["line_mi"] * (1 + x["empty"]))
    own = road / (1 - T(.17, .33, .50)) * truck_mile + dwell; me = (cars_mile + repair + insure + kwh * price) * line * (1 + x["empty"]) + (stand * crf(rate, 25) + stand_run) * x["stands"] / (6000 * 300)
    return own * loads - me - legs * T(103, 133, 170)
flows = [q for q in csv.DictReader(open(os.path.join(W, "mega-5000", "flows.csv"), encoding="utf-8"))]
must71 = ((track + control + rescue) * 227 + pw_up * (spread(POW71) + spread(ST71)) * 1e6 + (spread(LINE71) + spread(ST71)) * 1e6 * crf(rate, 40)) / 1e6; say("I-71 must earn, $ million a year", must71)
def earn(heavy=29.2 / 22, coil=None, skip=()):
    tot, by = 0, {}
    for q in flows:
        if q["project"] in skip: continue
        f, l, r, n = float(q["first_line_miles"]), float(q["loop_miles"]), float(q["road_miles"]), float(q["boxes_likely"]); k = (coil if coil and "coil" in q["what"] else heavy) if q["weight_class"] == "heavy" else 1.0 if q["box_ft"] == "53" else 1 / 1.42 if q["weight_class"] == "light" else 1.0
        v = med(left(f + l, r, k, float(q["city_ends"]))) * n * 300 * f / (f + l) / 1e6; by[q["project"]] = by.get(q["project"], 0) + v; tot += v
    return tot, by
t0, by0 = earn(); say("new flows, as flows.py counts them, $ million a year", t0); print("   ", {k: round(v, 1) for k, v in sorted(by0.items(), key=lambda z: -z[1])})
t1, _ = earn(heavy=29.2 / 24.5); say("  heavy box = 1.19 truckloads (24.5 tons on an open trailer, 80,000 lb)", t1)
t2, by2 = earn(heavy=29.2 / 24.5, coil=29.2 / 39 * 1.15); say("  and steel coil against a 120,000 lb coil permit truck, 39 tons, 15% dearer a mile (guess)", t2)
leg = 24 * 6518.9e6 / 227; lorain = (24 * (120e3 + 35e3 + 27050) + leg * crf(.05, 40)) / 1e6; iron = by0["Lake iron plant"]; f_iron = [q for q in flows if q["project"] == "Lake iron plant"][0]; loop_share = iron * float(f_iron["loop_miles"]) / float(f_iron["first_line_miles"])
say("  the iron plant's own 24 miles of loop to Lorain cost, $ million a year", lorain); say("  its boxes earn the first line, and the loop, $ million a year", iron); OUT["iron plant's own loop part of the earnings"] = loop_share
t3, _ = earn(heavy=29.2 / 24.5, coil=29.2 / 39 * 1.15, skip=("Lake iron plant",)); say("  new flows with both corrections and no iron plant", t3); say("  share of what I-71 must earn, as flows.py and corrected", 100 * t0 / med(must71)); say("  share corrected", 100 * t3 / med(must71))
print("\nTHE SEA LINE AGAINST THE TRAIN AT A REAL LANE PRICE (Chicago to Elizabeth, October 2026, per rail mile; Columbus to Elizabeth rail miles and truck legs: guess)")
say("BOXES A DAY to match the train at that price, two truck legs taken out", need(fixed(bill), railonly - ours))
print("\nTHE BILL'S PARTS, from the table in work/sea-line/report.md, $ million")
STRETCH = dict(yard=261, ohio=2946, wheeling=854, west_pa=1305, mountains=3586, harrisburg=1113, east_pa=1608, new_jersey=1493, port=4575); extras = M["total_musd"][1] - sum(STRETCH.values())
print(f"  the nine stretches add to {sum(STRETCH.values()):,}; rescue tracks, stops and power are the rest of {M['total_musd'][1]:,}: {extras:,} (the report says 3,200, which is the power alone: {M['power_musd'][1]:,})")
TUN, OURS = 290, 2.75; theirs = (6070 + 5326 + 4727 + 4339) / 5280; hill = (STRETCH["mountains"] - OURS * TUN) / (152 - OURS)
print(f"  mountains without the tunnels: ${hill:.1f} million a mile. The Turnpike's own 3.8 mile bypass there: ${300 / 3.8:.0f} to ${500 / 3.8:.0f} million a mile ($300M, 2026 press; $400M to $500M, 2023 press). Each $10 million a mile more adds ${10 * (152 - OURS):,.0f} million, {10 * (152 - OURS) / 23440:.0%} of the bill")
print(f"  the Turnpike's own four tunnels add to {theirs:.2f} miles, ours {OURS}; at $290 million a mile the difference is ${(theirs - OURS) * TUN:,.0f} million")
json.dump(OUT, open(os.path.join(H, "audit3_money.json"), "w"), indent=1)
