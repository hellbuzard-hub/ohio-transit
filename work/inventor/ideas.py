"""Ten ideas, each with the one number that could kill it. Run: python3 work/inventor/ideas.py
Prices marked guess are mine unless a source is named. Truck and car prices are read from sim/costs.py."""
import ast, csv, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "spec"))
from check import R, S
n = lambda k: S[k]["value"]
src = open(os.path.join(ROOT, "sim", "costs.py"), encoding="utf8").read()
G = next(ast.literal_eval(x.value) for x in ast.parse(src).body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "GUESS")
rng = np.random.default_rng(3); N = 100_000
tri = lambda t: rng.triangular(*t, N)
q = lambda x: [float(v) for v in np.percentile(x, (5, 50, 95))]
show = lambda x, d=0: "{:,.{d}f} ({:,.{d}f} to {:,.{d}f})".format(q(x)[1], q(x)[0], q(x)[2], d=d)
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)
ten = json.load(open(os.path.join(ROOT, "work", "lead", "ten", "load.json")))["10000"]
out = {}

# ---- shared prices, the same way sim/costs.py builds them
mile = tri(G["truck_mile"]); slide = tri(G["port_each"]) + tri(G["port_each"])
kwh = R["kwh_mi_swarm"]
car_mi = tri(G["car_price"]) * crf(.05, 12) / tri(G["car_miles_year"]) + tri(G["car_repairs"]) + tri(G["track_upkeep"]) \
    + tri(G["control_room_insurance"]) + tri(G["power_kwh"]) * tri((kwh * .85, kwh, kwh * 1.35))
MI = n("avg_trip_mi")
truck = MI * mile / (1 - tri(G["truck_empty"]))
robot = truck / mile * (mile - tri(G["driver_mile"]) + tri(G["robot_mile"]))
swarm = MI * car_mi / (1 - tri(G["car_empty"])) + slide
print(f"check against sim/costs.py: truck ${np.median(truck):.0f}, driverless ${np.median(robot):.0f}, swarm electric ${np.median(swarm):.0f}")

# ---- 1. swap yard at the edge of the city
hour = tri((80, 95, 110))                 # $/truck hour: ATRI $2.336 a mile x about 40 mph (guess)
def turn(mi=(8, 12, 20), mph=(22, 28, 35), yard=(6, 10, 20), dock=(10, 15, 30)):
    return 2 * tri(mi) / tri(mph) + (tri(yard) + tri(dock)) / 60    # hours, all guesses
back = tri((.2, .5, .8))                  # share of returning boxes that are full (guess)
chassis = 35.55 * tri((.5, 1, 2))         # $/day, DCLI Midwest rate; days held is a guess
h = turn(); leg = h * hour / (1 + back) + chassis
old = tri(G["local_truck"])
print("\n1 SWAP YARD")
print(f"  one turn, hours: {show(h, 2)};  cost a full box: ${show(leg)}; old guess ${show(old)}")
a, b = swarm + old, swarm + leg
for k, v in (("old truck leg", a), ("swap yard", b), ("swap yards at both ends", b + turn() * hour / (1 + back) + chassis)):
    print(f"  {k:24s} ${np.median(v):.0f} a box, {1 - np.median(v) / np.median(truck):+.0%} against a truck, {1 - np.median(v) / np.median(robot):+.0%} against a driverless truck, beats a truck {np.mean(v < truck):.0%} of the time")
room = np.median(truck) - np.median(swarm)
kill = (room - np.median(chassis)) * 1.5 / 95
print(f"  KILL NUMBER: a turn longer than {kill:.1f} hours (room for the truck leg is ${room:.0f})")
out["swap"] = dict(leg=q(leg), turn_h=q(h), saving=float(1 - np.median(b) / np.median(truck)), kill_h=float(kill))
def rail(m): return m * car_mi / (1 - tri(G["car_empty"])) + slide
def road(m): return m * mile / (1 - tri(G["truck_empty"]))
for legs in (1, 2):
    m0 = next(m for m in range(20, 600) if np.median(rail(m) + legs * leg) < np.median(road(m)))
    out["swap"][f"breakeven_{legs}_yards_mi"] = m0
    print(f"  with {legs} swap yard(s) a trip pays past {m0} miles; Cincinnati to Cleveland is {n('i71_mi'):.0f}: {1 - np.median(rail(n('i71_mi')) + legs * leg) / np.median(road(n('i71_mi'))):+.0%}")
for load in ("10000", "15000"):
    e = json.load(open(os.path.join(ROOT, "work", "lead", "ten", "load.json")))[load]["ends"]
    turns = sum(e.values()); stand_n = 2 * turns / 24 * 2 * .75        # peak hour twice the average, 45 min a box (guesses)
    trucks = turns * 2 / 24 * float(np.median(h)); share = 2 * turns / (2 * int(load))
    old_st = json.load(open(os.path.join(ROOT, "work", "lead", "ten", "load.json")))[load]["stands"] * share
    sc = n("port_stand_cost") / 1e6
    print(f"  {load} a day: {e} turns, {trucks:.0f} trucks out at the peak hour, {stand_n:.0f} yard stands ${stand_n * sc:.0f}M; "
          f"replaces about {old_st:.0f} stands at city plants (${old_st * sc:.0f}M); Cleveland peak {e['Cleveland'] / 12:.0f} trucks an hour each way")
    out["yard" + load] = dict(turns=e, trucks=trucks, stands=stand_n, yard_musd=stand_n * sc, replaced=old_st)

# ---- 2. handoff port and the 53 ft box
rows = [r for r in csv.DictReader(open(os.path.join(ROOT, "work", "line-engineer", "data", "i71_road_C.csv"), encoding="utf8")) if r["ADT_TRUCK_NBR"]]
mid = [(int(r["ADT_TRUCK_NBR"]), float(r["SEGMENT_LENGTH_NBR"])) for r in rows if r["COUNTY_CD"] in "CLI GRE FAY MAD PIC DEL MRW RIC ASD WAY".split()]
low = min(t for t, _ in mid); avg = sum(t * m for t, m in mid) / sum(m for _, m in mid)
on71 = 10000 * n("i71_share") * ten["line_mi"] / n("i71_mi")
print("\n2 HANDOFF PORT WITH A 53 FT BOX")
print(f"  trucks a day on I-71 between the cities, both ways, 2025: thinnest {low:,}, average {avg:,.0f}")
print(f"  10,000 boxes a day puts {on71:,.0f} on an average mile of I-71 = {on71 / avg:.0%} of all trucks there today")
print(f"  of big trucks hauling box-type freight (70% x 60%, guesses) that is {on71 / (avg * .42):.0%}; at 15,000 a day {1.5 * on71 / (avg * .42):.0%}")
heavy, thru, boxy = tri((.6, .7, .8)), tri((.10, .25, .45)), tri((.45, .6, .7))
pool = low * heavy * thru * boxy
print(f"  most that could switch, end to end: {show(pool)} a day; at a fifth switching {np.median(pool) * .2:.0f}")
LINE, ROAD = n("i71_mi"), 231.4 - 26.5
stop = 2 * (tri((.2, .3, .5)) * hour)     # each end: turn off, swap, back on (guess)
def hand(line, road):
    t = road * mile / (1 - tri((.05, .12, .20)))
    return t, line * car_mi * 1.06 / (1 - tri((.05, .10, .20))) + slide + stop      # 6% more a mile for a 53 ft car (guess)
t, s = hand(LINE, ROAD)
print(f"  end to end, {ROAD:.0f} road miles: truck ${np.median(t):.0f}, handoff ${np.median(s):.0f}, {1 - np.median(s) / np.median(t):+.0%}, wins {np.mean(s < t):.0%} of the time")
be = next(m for m in range(20, 400) if (lambda x: np.median(x[1]) < np.median(x[0]))(hand(m * LINE / ROAD, m)))
print(f"  KILL NUMBER: a handoff pays only past {be} road miles of the {ROAD:.0f} we have")
p40, p53 = 20, 26                         # pallets, RXO
for name, box, extra in (("40 ft box", p40, 1.0), ("53 ft box", p53, 1.06)):
    c = (np.median(swarm) - np.median(slide)) * extra + np.median(slide)
    print(f"  light goods, {MI} miles, {name}: ${c / box:.1f} a pallet against ${np.median(truck) / p53:.1f} by truck = {1 - (c / box) / (np.median(truck) / p53):+.0%}")
out["handoff"] = dict(trucks_min=low, trucks_avg=avg, on71=on71, share=on71 / avg, pool=q(pool), breakeven_mi=be, saving=float(1 - np.median(s) / np.median(t)))

print("  what it costs to build (exits from the shared sheet; car $440,000, 6 h a trip, 30% spare, all guesses):")
for v in (np.median(pool) * .2, np.median(pool)):
    st = 2 * v / 24 * 2 * .75; cars = v * 6 / 24 * 1.3
    print(f"    {v:,.0f} a day: 2 exits ${2 * n('port_exit_middle_musd'):.0f}M + {st:.0f} stands ${st * sc:.0f}M + {cars:.0f} cars ${cars * .44:.0f}M = ${2 * n('port_exit_middle_musd') + st * sc + cars * .44:.0f}M")
print(f"\nFIRST TESTS (guesses): 1: 2 trucks x 10 days x 10 h x $95 + 10 chassis x 10 days x $35.55 = ${2 * 10 * 10 * 95 + 10 * 10 * 35.55:,.0f}")
print(f"  2: 20 nights x 2 trucks x 205 mi x $2.58 + 20 swaps x $300 crane = ${20 * 2 * 205 * 2.58 + 20 * 300:,.0f}")

# ---- the eight that died
print("\nTHE EIGHT")
yr = 10000 * 300
w = 4 * 60 / 5 * 10
print(f"3 Ride the Cleveland Rapid at night: 4 h x a 10-car string every 5 min (guess) = {w:.0f} cars each way, {w / ten['ends']['Cleveland']:.0%} of the {ten['ends']['Cleveland']:,} needed")
salt = 630e3 / 29 / 300
print(f"4 State ships its own road salt: 630,000 tons (guess) / 29 / 300 days = {salt:.0f} boxes a day, about {salt / 2:.0f} far enough (half, guess)")
owned = ten["owned"]; mw = owned * .060 / 4; rev = mw * .58 * 333.44 * 365
print(f"5 Rent the batteries to the grid: {owned:,} cars x 60 kWh over 4 h = {mw:.0f} MW, ${rev / 1e6:.1f}M a year = ${rev / yr:.2f} a box")
clear = n("bridge_clear_ft") - n("rail_to_ground_in") / 12; floor = n("box_floor_in") / 12
print(f"6 One long load across several locked cars: {clear - floor - .5:.1f} ft tall at most; at 5 loads a day (guess) and $2,000 saved each (guess) ${5 * 300 * 2000 / 1e6:.0f}M a year = ${5 * 300 * 2000 / yr:.0f} a box")
print(f"7 Box that bakes, cures or cools as it rides: {MI / 45:.1f} h aboard; a $50,000 oven box over 10 years at 2 trips a day (guesses) spares ${50000 / 10 / 600:.0f} a trip")
print(f"8 Carry whole road trailers, no box: 13.5 ft trailer under {clear:.1f} ft leaves the floor {(clear - 13.5 - .5) * 12:.0f} in above the rail; ours is {n('box_floor_in')}")
debt = n("i71_line_cost_musd") * crf(.04, 40)
print(f"9 Rent the empty pipe for data cable: {LINE:.0f} mi x $10,000 a mile a year (guess) = ${LINE * .01:.1f}M against ${debt:.0f}M a year owed on the track = {LINE * .01 / debt:.1%}")
gap = 45 * 10 / 60 / 2
print(f"10 One track in place of two: groups every 10 min meet every {gap:.2f} mi, so {LINE / gap:.0f} passing places; saves about ${.25 * n('i71_line_cost_musd') / 1000:.1f}B (a quarter, guess); one stuck car stops 100% of the line")
print(f"\nTrack debt alone: ${debt * 1e6 / yr:.0f} a box at 10,000 a day, ${debt * 1e6 / yr / 1.5:.0f} at 15,000 (I-71 only, all boxes paying)")
json.dump(out, open(os.path.join(HERE, "ideas_result.json"), "w"), indent=1)
