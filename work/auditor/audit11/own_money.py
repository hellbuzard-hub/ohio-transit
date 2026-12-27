"""Audit 11: the main money numbers worked again from the raw inputs, my own draws and my own functions. Nothing is imported from the project.
Run: python -B work/auditor/audit11/own_money.py      Prints and writes own_money.json beside this file. All money 2026 dollars.
Inputs are typed in here from the files named beside them (low, likely, high)."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); R = np.random.default_rng(1111); N = 120_000; OUT = {}
tri = lambda a, b, c: np.full(N, float(b)) if a == c else R.triangular(a, b, c, N)
def lin(t, w):                                   # one draw moves a whole bill together, as the project does: below .35 from low to likely, above it from likely to high
    a, b, c = t; return np.where(w < .35, a + (b - a) * w / .35, b + (c - b) * (w - .35) / .65)
annuity = lambda i, y: i / (1 - (1 + i) ** -y)
p = lambda z: [float(v) for v in np.percentile(z, (5, 50, 95))]
def say(n, z, d=0, note=""): v = p(z); OUT[n] = [round(x, d + 1) for x in v]; print(f"  {n:70s}{v[1]:12,.{d}f}   ({v[0]:,.{d}f} to {v[2]:,.{d}f})  {note}")
plus = lambda *t: tuple(sum(x) for x in zip(*t)); times = lambda t, k: tuple(x * k for x in t)
w = tri(0, .35, 1)                               # the building bill's draw
W = R.random(N)                                  # a second reading: every part moves on its own

# ---------------- the building bill, $ million
MI1, MIT, MID = 227.0, 92.7, 17.8; MIB = MIT + MID; MI = MI1 + MIB
first_track = (4522.086, 6323.0, 11175.68)       # build-planner/results.json once_I71_musd
fixes = (139.026, 196.109, 355.574)              # lead/fix3/fixes.json wave3_i71_musd
own_land = (-834.7, -924.1, -1995.1)             # fixes.json route_musd: moving off the highway
strips = (10, 23, 67)                            # fixes.json more_strips_musd
FIRST = plus(first_track, fixes, own_land, strips)
TOL = {"track": (1312, 1660, 2661), "homes": (2.8, 4.5, 31.8), "side tracks": times((5.2, 6.5, 10.1), 12), "Strongsville": (13, 23, 53)}     # route-branches/numbers.json
DAY = {"track": (225, 276, 443), "side tracks": times((5.2, 6.5, 10.1), 3)}
# cables a mile of the first line: once-only price less its track price, plus the mix's change for its own hills
line_track = (4303, 5403, 9407)                  # line-engineer/numbers.json i71_line_cost_musd
own_mix = json.load(open(os.path.join(H, "..", "..", "lead", "power_own", "numbers.json"), encoding="utf-8")); old_mix = json.load(open(os.path.join(H, "..", "..", "lead", "power_route", "numbers.json"), encoding="utf-8"))
cable = tuple((a - b + own_mix["mix_musd"][k] - old_mix["mix_musd"][k]) / MI1 for a, b, k in zip(first_track, line_track, ("low", "value", "high")))
farms = json.load(open(os.path.join(H, "..", "..", "lead", "route", "farms.json"), encoding="utf-8"))["after_resale_musd"]; rt = json.load(open(os.path.join(H, "..", "..", "lead", "route", "route.json"), encoding="utf-8"))
extra = plus(times((150, 295, 590), 1 / rt["own_miles"]), times(farms, 1 / (rt["own_miles"] + rt["farm_miles"])))
small = plus(times((1, 2, 4), 1 / 33.33), times((.045, .085, .110), 45 / 227), times((3.5, 7, 14), 1 / 66.5), times((3, 7, 14), 1 / 468))
for q, m in ((TOL, MIT), (DAY, MID)): q["cables"] = times(cable, m); q["land fights, drains"] = times(extra, m); q["small"] = times(small, m)
T_, D_ = plus(*TOL.values()), plus(*DAY.values()); BR = plus(T_, D_)
print("a mile of cables, strips, pipe", [round(x, 2) for x in cable], " extras", [round(x, 2) for x in extra], " small", [round(x, 2) for x in small])
print("Toledo", [round(x) for x in T_], " Dayton", [round(x) for x in D_], " both", [round(x) for x in BR], " first line", [round(x) for x in FIRST])
STAT = times((.35 * 1788, 1788, 2.2 * 1788), MI / 695); MORE = (50, 94, 235)
OLDSTAT = tuple(t - 4333 * c - 3620 * s for t, c, s in zip((2874, 5222, 10292), (.25, .40, .70), (.26, .47, .76)))       # build-planner's own range for stations at 10,000 a day
CARS, STANDS = 4333, 3526
bought = plus(times((.25, .40, .70), CARS), times((.26, .47, .76), STANDS), times(OLDSTAT, MI / 695), MORE, (2.17, 8.67, 21.67)); tests = plus((54.444, 106.158, 220.454), (94.85, 156.2, 262.0))
once = plus(FIRST, BR); like = once[1] + bought[1] + tests[1]
print(f"\nTHE BILL, $ million. Most likely guesses added up: line {once[1]:,.0f} + bought {bought[1]:,.0f} + tests {tests[1]:,.0f} = {like:,.0f}")
bill = lin(once, w) + lin(bought, w) + lin(tests, w); say("the whole bill", bill, 0, "theirs 14,229 (10,086 to 20,180)")
pub_t = plus(once, STAT, MORE, tests); pub = lin(pub_t, w)
print("  public part, their parts: line + stations + connections + tests, likely", round(pub_t[1])); say("line + stations + more connections + tests", pub)
pub2_t = plus(once, STAT, MORE); pub2 = lin(pub2_t, w); say("the same without the tests", pub2, 0, "theirs 10,542 (7,550 to 15,089)")
ind = sum(lin(t, tri(0, .35, 1)) for t in (FIRST, *TOL.values(), *DAY.values(), times((.25, .40, .70), CARS), times((.26, .47, .76), STANDS), times(OLDSTAT, MI / 695), MORE, tests)); say("the whole bill if every part goes its own way", ind)
OUT["likely"] = dict(line=once[1], bought=bought[1], tests=tests[1], all=like, public=pub2_t[1])

# ---------------- the tax
net = 5.23e9 * (1 - tri(.057, .25, .609)); say("the tax brings in, $ billion a year", net / 1e9, 2, "theirs 3.70 (2.57 to 4.54)"); say("years of the tax for the public part", pub2 * 1e6 / net, 2, "theirs 2.95 (1.92 to 4.71)")
say("years with the tests in", pub * 1e6 / net, 2)

# ---------------- running
u = dict(truck_mile=tri(2.34, 2.50, 2.75), empty=tri(.17, .33, .50), dwell=tri(0, 60, 120), car=tri(250e3, 400e3, 700e3) - tri(30e3, 50e3, 80e3) + tri(20e3, 30e3, 45e3), years=tri(12, 15, 20), repair=tri(.15, .25, .45), ins=tri(.03, .06, .15), kwh=tri(1.50, 1.68, 2.11), price=tri(.08, .1024, .14),
         track=tri(60e3, 120e3, 250e3), room=tri(20e3, 35e3, 80e3), share=tri(.010, .015, .025), stand=tri(.26e6, .47e6, .76e6), stand_run=tri(3.7e3, 7.8e3, 15.9e3), plain=tri(180, 258, 350), yard=tri(103, 133, 170), rate=tri(.04, .05, .06))
resc = json.load(open(os.path.join(H, "..", "..", "lead", "fix3", "fixes.json"), encoding="utf-8"))["rescue_each_musd"]; print("rescue teams, $ million each a year", [round(x, 1) for x in resc])
ROOM = tri(36.2e3, 62.05e3, 123.3e3)             # control room, safety, radio and the rescue crews, $ a mile a year (as fixes.py leaves it)
powsys = lambda mi: lin(times(tuple(a - b for a, b in zip(FIRST, plus(line_track, own_land, fixes))), 1), w) * 1e6 * mi / MI1       # cables, strips and pipe
def upkeep(mi, more=False):
    st = lin(times((.35 * 1788, 1788, 2.2 * 1788), mi / 695), w) * 1e6 + (lin(MORE, w) * 1e6 if more else 0); return (u["track"] + ROOM) * mi + u["share"] * (powsys(mi) + st)
UP, UP1, UPB = upkeep(MI, True), upkeep(MI1), upkeep(MIB); print("\nUPKEEP, $ million a year"); say("whole line", UP / 1e6, 0, "theirs 121 (87 to 162)"); say("first line", UP1 / 1e6, 0, "81"); say("branches", UPB / 1e6, 0, "40 (28 to 53)")
def truck(road, e=None): e = u["empty"] if e is None else e; return road / (1 - e) * u["truck_mile"] + u["dwell"]
def ours(L, load, net_mi=None, up=None, boxes=None, long=False):
    """dollars a box over L line miles; load: owned cars, stands, empty share, average line miles, boxes a day"""
    owned, stands, emp, Lbar, v = load; cm = L * (1 + emp); perm = v * 300 * Lbar * (1 + emp)
    cars = u["car"] * annuity(u["rate"], u["years"]) * owned / perm * cm * (1.0365 if long else 1); a = cars + (u["repair"] + u["ins"]) * cm + u["kwh"] * u["price"] * cm * (33254 / 31484 if long else 1) + u["stand_run"] * stands / (v * 300)
    ports = u["stand"] * stands * annuity(u["rate"], 25) / (v * 300) * (510 / 470 if long else 1); return a + ports + (up / (boxes * 300) if up is not None else 0)
P10 = (4333, 3526, .039, 137.43, 10000); F6 = (2333, 2240, .099, 135.1, 6000)
print("\nA BOX AT 10,000 A DAY, $"); T = truck(123.68); port = ours(137.43, P10, up=UP, boxes=10000) + .311 * u["yard"]; yard = port + .8535 * u["yard"]; plain = port + .8535 * u["plain"]
say("truck", T, 0, "530"); say("ours, a port at both doors", port, 0, "273"); say("ours, swap yards at the city ends", yard, 0, "388"); say("cheaper, swap yards, %", 100 * (1 - yard / T), 0, "27 (10 to 41)"); say("cheaper, port at both doors, %", 100 * (1 - port / T), 0, "49"); say("cheaper, ordinary truck legs, %", 100 * (1 - plain / T), 0, "6")
OUT["chance 25% cheaper or more, 10,000 a day"] = float(np.mean(1 - yard / T >= .25)); print("  chance it is 25% cheaper or more:", round(OUT["chance 25% cheaper or more, 10,000 a day"], 2))
print("\nHOW IT HANGS ON EMPTY TRUCK MILES (the whole range moved so its middle guess sits there)")
for e in (.167, .20, .25, .30, .311, .33, .40):
    t = truck(123.68, np.clip(u["empty"] - .33 + e, .02, .9)); c = 1 - yard / t; OUT[f"empty {e}"] = round(100 * float(np.median(c)), 1); print(f"   {e:.1%} empty: truck ${np.median(t):,.0f}, ours {np.median(c):.1%} cheaper; chance of 25%: {np.mean(c >= .25):.0%}")
lo, hi = .1, .6
for _ in range(40):
    m = (lo + hi) / 2; ok = np.median(1 - yard / truck(123.68, np.clip(u["empty"] - .33 + m, .02, .9))) >= .25; lo, hi = (lo, m) if ok else (m, hi)
OUT["empty needed for 25%"] = round(hi, 4); print(f"   25% needs trucks at least {hi:.1%} empty (theirs 31.1%)")
print("\nTHE SAME AT FEWER BOXES, the plan's trips"); LOADS = json.load(open(os.path.join(H, "..", "..", "lead", "legs", "plan_load.json"), encoding="utf-8"))
def at(v):
    ks = sorted(int(k) for k in LOADS); g = lambda f: float(np.interp(v, ks, [LOADS[str(k)][f] for k in ks])); ld = (g("owned"), g("stands"), g("empty"), g("line_mi"), v); t = truck(g("road_mi")); m = max(0, (v - 6500) / 3500); st = lin(times((.35 * 1788, 1788, 2.2 * 1788), MI / 695), w) * 1e6 + lin(MORE, w) * 1e6 * m
    up = (u["track"] + ROOM) * MI + u["share"] * (powsys(MI) + st); o = ours(g("line_mi"), ld, up=up, boxes=v) + (g("truck_trips_a_box") + g("city_ends_a_box")) * u["yard"]; return 100 * (1 - o / t)
for v in (5000, 5760, 6000, 7000, 7930, 8000, 10000): z = at(v); OUT[f"cheaper at {v}"] = [round(x, 1) for x in p(z)]; print(f"   {v:6,d} a day: {np.median(z):.1f}% cheaper ({np.percentile(z, 5):.0f} to {np.percentile(z, 95):.0f}); chance of 25%: {np.mean(z >= 25):.0%}")
json.dump(OUT, open(os.path.join(H, "own_money.json"), "w", encoding="utf-8", newline="\n"), indent=1)
