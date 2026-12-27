"""Money model for the Ohio Swarm Line. Run: python3 costs.py   Writes result.txt, results.json, break_even.csv, cases.csv
Every input is (low, likely, high), 2026 dollars, with a source or the word guess. Medians and 5%-95% ranges come from random draws.
(a) running: cars, repairs, power, upkeep, control room, port upkeep. The state gives line, power system and ports, like a road.
(a+) = (a) with the ports paid back.   (b) = everything paid back by the boxes.
"""
import csv, json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, "..")
J = lambda p: json.load(open(os.path.join(W, p), encoding="utf-8"))
rng = np.random.default_rng(3); N = 60_000
crf = lambda r, y: r * (1 + r) ** y / ((1 + r) ** y - 1)
RL = .05
DAYS = 300                                                        # working days a year, sim/costs.py, guess
IN = {
 # --- the truck
 "atri_2025":     (2.336, 2.336, 2.336, "$/mile, truck's own cost, 2025", "https://truckingresearch.org/2026/07/new-atri-report-details-accelerating-costs-and-low-profitability-despite-cuts/"),
 "truck_mile":    (2.34, 2.50, 2.75, "$/mile, December 2026", "guess: ATRI $1.854 without fuel up 2%, plus $0.48 of fuel scaled from $3.67 to $4.60 a gallon (Midwest, https://www.eia.gov/petroleum/gasdiesel/)"),
 "truck_empty":   (.17, .33, .50, "share of truck miles run empty, short in-state trips", "guess, sim/costs.py"),
 "truck_dwell":   (0, 60, 120, "$/trip, driver and truck time at docks beyond the average in ATRI", "guess"),
 "driver_mile":   (1.02, 1.05, 1.08, "$/mile, wages and benefits", "81.8 + 21 cents in 2025, https://truckinginfo.com/news/trucking-fleets-faced-record-operating-costs-during-third-year-of-freight-recession, up 2% (guess)"),
 "robot_today":   (.85, .85, 1.00, "$/mile, driverless service fee from 2027", "'$0.85 or more', https://www.investing.com/news/transcripts/aurora-at-goldman-sachs-conference-driverless-trucking-shifts-to-scale-93CH-4897020"),
 "robot_later":   (.10, .25, .50, "$/mile, driverless fee once it is common", "guess, sim/costs.py"),
 # --- the car
 "car_with_engine": (250e3, 400e3, 700e3, "$/car", "guess, sim/costs.py"),
 "engine_out":    (30e3, 50e3, 80e3, "$/car taken off", "guess, lead"),
 "battery_in":    (20e3, 30e3, 45e3, "$/car, second 60 kWh battery", "work/power-engineer, range a guess"),
 "car_years":     (12, 15, 20, "years a car lasts", "guess; was 12"),
 "car_repairs":   (.15, .25, .45, "$/car-mile, with one battery change; no engine", "guess; a truck's repairs and tires are $0.265 (ATRI)"),
 "insurance":     (.03, .06, .15, "$/car-mile", "guess; a truck's is $0.106 (https://www.freightwaves.com/news/trucking-costs-outpaced-consumer-inflation-in-25-atri)"),
 "kwh_mile":      (1.50, 1.68, 2.11, "kWh/car-mile from the strips", "work/lead/power_route; high is the coldest day"),
 "kwh_price":     (.08, .1024, .14, "$/kWh", "Ohio industrial, 2026 to October, https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_06_b; range guess"),
 # --- the line, a year for each mile of line (two tracks)
 "track_upkeep":  (60e3, 120e3, 250e3, "$/line-mile/year", "guess; US freight railroads spend about $25 billion a year on 134,000 miles, $187,000 a mile, on upkeep AND rebuilding, https://www.aar.org/wp-content/uploads/2023/06/AAR-Investments-Fact-Sheet.pdf"),
 "control_mile":  (20e3, 35e3, 80e3, "$/line-mile/year, control room, safety, radio", "guess: 225 people (build-planner) at $100,000"),
 "power_upkeep":  (.010, .015, .025, "share of the power system's price a year", "guess, power-engineer"),
 # --- ports
 "port_stand":    (.26e6, .47e6, .76e6, "$/stand", "work/port-engineer/cost.py"),
 "stand_run":     (3.7e3, 7.8e3, 15.9e3, "$/stand/year, upkeep and watching", "worked out from work/port-engineer/cost.py: machine x 3-5% + $20-80k, over 8 stands"),
 # --- truck legs at a city end, $ each
 "leg_plain":     (180, 258, 350, "$/short truck leg", "guess, sim/costs.py and work/inventor"),
 "leg_yard":      (103, 133, 170, "$/leg with a swap yard", "guess, work/inventor/report.md"),
 # --- borrowing
 "rate":          (.04, .05, .06, "interest a year", "top-rated state bonds on December 24, 2026: 4.70% for 20 years, 5.10% for 30, https://www.hennionandwalsh.com/other-investments/municipal-market-yields/; range guess. The rest of the project uses 4%"),
}
def draw(v): return np.full(N, float(v[1])) if v[0] == v[2] else rng.triangular(v[0], v[1], v[2], N) if v[0] < v[1] < v[2] else rng.triangular(v[0], v[1], v[2], N)
MORE = [  # numbers used outside IN
 ("truck price, 25-50 / 50-100 / 100-200 miles", "365 / 504 / 712", "428 / 641 / 848", "558 / 740 / 1,000", "$/trip, container bids at Columbus, Dec 2025 to Dec 2026, chassis extra", "https://drayrates.gatewaylines.com/port/columbus"),
 ("truck price, grain, 25 / 100 / 200 miles", "", "7.26 / 4.67 / 3.66", "", "$/mile per truckload, North Central, Q2 2026", "https://ams-prod.azureedge.us/sites/default/files/media/GTOR2ndQtr2026.pdf"),
 ("miles a truck runs a year", "", 86000, "", "miles", "https://www.fleetowner.com/perspectives/ideaxchange/blog/55395622/three-takeaways-from-atris-2026-trucking-cost-analysis-for-fleet-operators"),
 ("pavement / crash / jams and noise, 80,000 lb truck, rural interstate", "", "12.7 / 0.88 / 2.42", "", "cents/mile, year 2000", "https://rosap.ntl.bts.gov/view/dot/13475/dot_13475_DS1.pdf table ES-6"),
 ("Ohio diesel tax", "", 0.47, "", "$/gallon, on holiday to January 2, 2027", "https://content.govdelivery.com/accounts/OHTAX/bulletins/42d9a3d (search summary only)"),
 ("Ohioans", "", 11901242, "", "people, July 2026", "https://www.agc.org/sites/default/files/users/user21902/state%20population%20estimates%20&%20rankings%202026_V2.pdf (search summary only)"),
 ("Ohio debt payments against the 5% limit", "", 2.23, 5, "% of general fund and lottery, FY2026", "https://www.ohiotreasurerbonds.com/the-state-of-ohio/i630 ; https://codes.ohio.gov/ohio-constitution/section-8.17"),
 ("Ohio general fund, FY2026", "", 46.07, "", "$ billion", "https://www.lsc.ohio.gov/assets/organizations/legislative-service-commission/files/infographics-grf-budget-july-2026.pdf (figure from work/chatgpt/mega_funding.answer.md)"),
 ("May 2025 voter-approved bonds", "", 2.5, "", "$ billion over 10 years, 67.8% yes", "https://ballotpedia.org/Ohio_Local_Public_Infrastructure_Bond_Amendment_(May_2025) (search summary only)"),
 ("Brent Spence Bridge federal grants", "", 1.635, "", "$ billion: 1.385 bridge program, 0.25 Mega", "https://enotrans.org/article/biden-administration-gives-1-6-billion-for-bridge-project-sought-by-mcconnell-portman/"),
 ("Hudson tunnel federal money", "", 12, "", "$ billion, 6.88 of it one transit grant, some of it loans", "https://www.cbsnews.com/newyork/news/gateway-tunnel-project-funding ; loan part from work/chatgpt/mega_funding.answer.md"),
 ("Mega grants", "", 60, 80, "% of cost from Mega, % federal in all; freight rail and states fit", "https://www.law.cornell.edu/uscode/text/49/6701"),
 ("RRIF rail loans", "", 35, "", "$ billion limit for the whole country, states may borrow, rate at least the Treasury's", "https://www.law.cornell.edu/uscode/text/49/22402"),
 ("BUILD grants, FY2027", "", 145, "", "$ million for the whole country, $25 million most for one, due February 28, 2027", "https://www.hdrinc.com/node/11694"),
 ("federal transport programs extended", "", "", "", "to March 19, 2027", "https://www.govinfo.gov/content/pkg/BILLS-119hr1520enr/html/BILLS-119hr1520enr.htm division F"),
 ("cuts to Mega, CRISI and others", 50, "", 100, "% below the 2021 law's level", "https://www.hklaw.com/en/insights/publications/2026/12/the-36-billion-cliff-push-restore-transportation-funding"),
]
D = {k: draw(v) for k, v in IN.items()}
LIKE = {k: np.array([float(v[1])]) for k, v in IN.items()}
B = J("build-planner/results.json"); L = J("lead/ten/load.json")
sys.path.insert(0, os.path.join(W, "lead", "legs")); import plan as PL     # the plan since December 26, 2026: the first line and two branches. Its miles, the price of the branches and what the traffic program says about it
ONCE71 = [a - t for a, t in zip(B["once_I71_musd"], PL.TAIL_LINE)]; ONCE = [a + b for a, b in zip(ONCE71, PL.LINE_BR)]; MI, MI71, WAS = PL.ALL_MI, PL.FIRST_MI, PL.WAS_MI      # "whole" is the first line and its branches. WAS: the old 695 miles, only to take the build planner's price of power stations apart by the mile
SC = {r["boxes_a_day"]: r for r in B["scale"]}
u = rng.triangular(0, .35, 1, N)                                   # one draw moves the whole building bill together
def spread(t, like): return np.array([float(t[1])]) if like else np.where(u < .35, t[0] + (t[1] - t[0]) * u / .35, t[1] + (t[2] - t[1]) * (u - .35) / .65)
LINE71 = [J("line-engineer/numbers.json")["i71_line_cost_musd"][k] - t for k, t in zip(("low", "value", "high"), PL.TAIL_TRACK)]     # the first line ends at Cleveland's yard; the last 7.6 miles are in the price of the branch to Toledo (work/lead/legs/plan.py)
# Cleveland's yard stands 7.6 miles before the Turnpike, so a box with an end in Cleveland goes that much farther by truck, there and back, shared with the box it brings home. $ an hour and full returns: work/inventor/ideas.py; miles an hour on I-71: guess. Its own draws, so no other number moves
_r9 = np.random.default_rng(219); _h, _v, _b = (_r9.triangular(*z, N) for z in ((80, 95, 110), (40, 50, 60), (.2, .5, .8))); D["far_truck"] = 2 * PL.TAIL_MI / _v * _h / (1 + _b); LIKE["far_truck"] = np.array([2 * PL.TAIL_MI / 50 * 95 / 1.5]); _E = L["10000"]["ends"]; CLE_ = _E["Cleveland"] / (_E["Cleveland"] + _E["Cincinnati"])
POW71 = tuple(a - b for a, b in zip(ONCE71, LINE71)); POWONCE = tuple(x * MI / MI71 for x in POW71)   # cables, strips and pipe inside 'once', $M
def vol(v, net="whole"):
    """cars, stands, empties and miles by volume. The whole line from 5,000 a day up: work/lead/legs/plan_load.json, the plan's traffic program on the first line and its branches. The first line: load.json, as before the branches, so its own money stays as it was. 1,000 from the build plan, 92 from its stage 2.
    line: miles a box, counted to the Turnpike for a box with an end in Cleveland, as in load.json, so that ours and the truck's price are for the same trip. When a truck takes it from Cleveland's yard instead, swarm() takes those 7.6 miles off again (far_cle).
    ends: how many ends a box has in Cleveland or Cincinnati; cle: how many of them in Cleveland; far: how many in Dayton or Toledo, where a truck does the last stretch. station: the build planner's price for the OLD 695 miles; a mile is a 695th of it. more: more grid connections on the first line, once the branches feed it, $ million"""
    if net == "whole" and str(v) in PL.LOAD:
        x = PL.LOAD[str(v)]; return dict(cars=x["owned"], stands=x["stands"], empty=x["empty"], line=x["line_mi"] + PL.TAIL_MI * x["cleveland_ends_a_box"], road=x["road_mi"], ends=x["city_ends_a_box"], cle=x["cleveland_ends_a_box"], far=x["truck_trips_a_box"], station=SC[v]["stations_and_grid_musd"] if v in SC else None, more=PL.more_power(v))
    if str(v) in L:
        x = L[str(v)]; return dict(cars=x["owned"], stands=x["stands"], empty=x["empty"], line=x["line_mi"], road=x["road_mi"], ends=2 * (x["ends"]["Cleveland"] + x["ends"]["Cincinnati"]) / v, cle=2 * x["ends"]["Cleveland"] / v, far=0, station=SC[v]["stations_and_grid_musd"])
    if v == 1000: return dict(cars=420, stands=515, empty=.11, line=135.1, road=121.7, ends=.63, cle=.63 * CLE_, far=0, station=SC[1000]["stations_and_grid_musd"])
    return dict(cars=53, stands=60, empty=.15, line=135.1, road=121.7, ends=.63, cle=.63 * CLE_, far=0, station=SC[1000]["stations_and_grid_musd"] / 2)
def swarm(v, P, net="whole", line=None, supercon=False):
    like = P is LIKE; x = vol(v, net); far = 0 if line else x["far"]; line = line or x["line"]; f = line / x["line"]; boxes = v * DAYS
    miles = boxes * x["line"] * (1 + x["empty"]); mi = MI if net == "whole" else MI71; share = mi / WAS
    once = spread(ONCE if net == "whole" else ONCE71, like) * 1e6
    station = spread([x["station"] * k for k in (.35, 1, 2.2)], like) * 1e6 * share + (spread(x["more"], like) * 1e6 if "more" in x else 0)
    power = spread(POWONCE if net == "whole" else POW71, like) * 1e6 + station
    extra = spread([a * mi / MI71 for a in (3636, 6813, 13894)], like) * 1e6 if supercon else 0   # superconducting all the way less the mix, work/lead/power_route
    price = P["car_with_engine"] - P["engine_out"] + P["battery_in"]; r = P["rate"]
    cb = line * (1 + x["empty"])                                       # car-miles a box
    out = {"cars": price * crf(r, P["car_years"]) * x["cars"] / miles * cb, "repairs": P["car_repairs"] * cb, "power": P["kwh_mile"] * P["kwh_price"] * cb, "insurance": P["insurance"] * cb,
           "line and power upkeep, control room": ((P["track_upkeep"] + P["control_mile"]) * mi + P["power_upkeep"] * power) / boxes * f, "ports, running": P["stand_run"] * x["stands"] / boxes}
    if far: out["a truck for the last stretch at Dayton and Toledo"] = P["leg_yard"] * far            # their ports stop 15.6 and 10.4 miles short of downtown. The price of a short swap-yard trip
    a = sum(out.values()); ports = P["port_stand"] * x["stands"] * crf(r, 25) / boxes
    pay = (once + station + extra) * crf(r, 40) / boxes * f
    far_cle = P["far_truck"] - PL.TAIL_MI * sum(out[k] for k in ("cars", "repairs", "power", "insurance")) / line      # the longer truck trip to Cleveland's yard, less what our own car no longer drives
    return dict(parts=out, a=a, ap=a + ports, b=a + ports + pay, ports=ports, pay=pay, ends=x["ends"], cle=x["cle"], far_cle=far_cle, yards=P["leg_yard"] * x["ends"] + far_cle * x["cle"], plains=P["leg_plain"] * x["ends"] + far_cle * x["cle"])      # yards, plains: what the trucks at the city ends cost an average box
def usda(mi): return np.interp(mi, (25, 100, 200), (7.26, 4.67, 3.66)) * mi          # USDA North Central, Q2 2026, $/mile per truckload
def gate(mi, j): return np.interp(mi, (25, 37.5, 75, 150, 300), [(296, 365, 504, 712, 1244), (336, 428, 641, 848, 1296), (425, 558, 740, 1000, 1532)][j])  # Gateway bids at Columbus, band middles
def truck(road, P):
    like = P is LIKE; m = road / (1 - P["truck_empty"]); own = m * P["truck_mile"] + P["truck_dwell"]
    lo, hi = sorted((usda(road), gate(road, 2))); mid = (usda(road) + gate(road, 1)) / 2          # the likely price is halfway between two real markets (guess)
    price = np.array([mid]) if like else rng.triangular(min(lo, gate(road, 0)), mid, hi, N)
    robot = lambda fee: m * (P["truck_mile"] - P["driver_mile"] + P[fee]) + .6 * P["truck_dwell"]   # dock time worth 60% with no driver (guess)
    return dict(own=own, price=price, robot_today=robot("robot_today"), robot_later=robot("robot_later"))
q = lambda x: [float(z) for z in np.percentile(x, (5, 50, 95))]
m0 = lambda x: f"${q(x)[1]:,.0f} ({q(x)[0]:,.0f} to {q(x)[2]:,.0f})"
cheap = lambda s, t: q(1 - s / t)
OUT = {}; lines = []
def p(*a): lines.append(" ".join(str(x) for x in a)); print(lines[-1])
def main():
    X10 = vol(10000); RW = X10["road"]; T = truck(RW, D); T71 = truck(121.7, D)
    p(f"TRUCK, one box, {RW:.1f} road miles, December 2026: middle (5% to 95%)")
    for k, n in (("own", "trucker's own cost"), ("price", "price a shipper pays"), ("robot_today", "driverless, $0.85 fee"), ("robot_later", "driverless, $0.25 fee")): p(f"  {n:28s} {m0(T[k])}")
    p(f"\nSWARM, one box, {X10['line']:.1f} line miles, a port at both doors, the first line and its two branches ({MI:.0f} miles)")
    p(f"  {'boxes a day':>11s} {'(a) running':>24s} {'(a+) and ports':>24s} {'(b) all paid back':>28s}   (a),(a+),(b) against the trucker's own cost")
    rows = []
    for net, vs in (("whole", (92, 1000, 6000, 10000, 15000)), ("I-71", (92, 1000, 6000))):
        if net == "I-71": p(f"  I-71 only, {MI71:.0f} miles")
        for v in vs:
            Tn = T if net == "whole" and str(v) in PL.LOAD else T71; s = swarm(v, D, net); c = [cheap(s[k], Tn["own"])[1] for k in ("a", "ap", "b")]
            p(f"  {v:11,d} {m0(s['a']):>24s} {m0(s['ap']):>24s} {m0(s['b']):>28s}   " + ", ".join(f"{abs(z):.0%} {'cheaper' if z > 0 else 'dearer'}" if z > -2 else f"{1 - z:,.0f} times" for z in c))
            rows.append([net, v] + [round(z) for k in ("a", "ap", "b") for z in q(s[k])] + [round(z) for k in ("own", "price", "robot_today", "robot_later") for z in q(Tn[k])])
    with open(os.path.join(H, "cases.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["line", "boxes_a_day"] + [f"{k}_{z}" for k in ("a", "a_plus", "b", "truck_own", "truck_price", "driverless_85c", "driverless_25c") for z in ("p5", "p50", "p95")]); w.writerows(rows)
    s = swarm(10000, D); p("\nWHERE (a) GOES at 10,000 a day: " + ", ".join(f"{k} ${np.median(z):.0f}" for k, z in s["parts"].items()) + f"; ports paid back ${np.median(s['ports']):.0f}; line and power paid back ${np.median(s['pay']):.0f}")
    p("\nDOOR TO DOOR at 10,000 a day, (a+), when a trip ends inside Cleveland or Cincinnati: port at both doors " + m0(s["ap"]) + "; last leg by swap yard " + m0(s["ap"] + D["leg_yard"]) + "; by ordinary truck " + m0(s["ap"] + D["leg_plain"]) + f". Averaged over all trips ({s['ends']:.2f} city legs a box): {m0(s['ap'] + s['yards'])} and {m0(s['ap'] + s['plains'])}, with {PL.TAIL_MI} miles more by truck for each box to or from Cleveland")
    p("\nCHEAPER THAN A TRUCK at 10,000 a day, percent: low, likely, high (5%, 50%, 95%). Minus = dearer")
    y, pl = s["yards"], s["plains"]
    cases = [("(a) port at both doors, average trip", s["a"], T["own"]), ("(a) same, against a shipper's price", s["a"], T["price"]), ("(a+) ports paid back too", s["ap"], T["own"]),
             ("(a+) and city ends by truck, swap yards", s["ap"] + y, T["own"]), ("(a+) and city ends by ordinary truck", s["ap"] + pl, T["own"]), ("(a+) and every box has one truck leg", s["ap"] + D["leg_plain"], T["own"]),
             ("(b) boxes pay back everything", s["b"], T["own"]), ("(b) same, against a shipper's price", s["b"], T["price"]),
             ("(a+) against a driverless truck, $0.85 fee", s["ap"], T["robot_today"]), ("(a+) against a driverless truck, $0.25 fee", s["ap"], T["robot_later"]), ("(b) against a driverless truck, $0.25 fee", s["b"], T["robot_later"]), ("(a+) and swap yards, against driverless, $0.25", s["ap"] + y, T["robot_later"]), ("(a+) and one plain truck leg, against driverless, $0.25", s["ap"] + D["leg_plain"], T["robot_later"]),
             ("(a+) a pallet: our 20 against a truck's 26", s["ap"] / 20, T["own"] / 26)]
    import net as NT; dm = NT.ways(); fl = [(float(r["boxes_per_day"]), float(dm[NT.ix[r["from"]], NT.ix[r["to"]]]), NT.road(r["from"], r["to"])) for r in csv.DictReader(open(os.path.join(W, "factory-planner/demand.csv"), encoding="utf-8")) if dm[NT.ix[r["from"]], NT.ix[r["to"]]] < 1e8]      # only the named loads with our track at both ends
    tot = sum(f[0] for f in fl); fa = sum(f[0] * swarm(10000, D, line=f[1])["a"] for f in fl) / tot; fap = sum(f[0] * swarm(10000, D, line=f[1])["ap"] for f in fl) / tot
    m = sum(f[0] * f[2] for f in fl) / tot; To = sum(f[0] * truck(f[2], D)["own"] for f in fl) / tot
    cases += [(f"(a) the {len(fl)} named flows with track, {sum(f[0] * f[1] for f in fl) / tot:.0f} line miles, {m:.0f} by road", fa, To), (f"(a+) the {len(fl)} named flows with track", fap, To), ("(a+) named flows, one truck leg each", fap + D["leg_plain"], To)]
    for n, a, t in cases:
        c = cheap(a, t); OUT[n] = [round(100 * z) for z in c]; p(f"  {n:55s} {c[0]*100:5.0f} {c[1]*100:5.0f} {c[2]*100:5.0f}   25% or better in {np.mean(1 - a / t >= .25):.0%} of draws")
    p("\nSHORT TRIPS, (a+) at 10,000: " + ", ".join(f"{d} mi {100 * cheap(swarm(10000, D, line=d * 1.11)['ap'], truck(d, D)['own'])[1]:.0f}%" for d in (30, 50, 75, 100, 150, 200)) + " cheaper than the trucker's own cost")
    sc = swarm(10000, D, supercon=True); p(f"SUPERCONDUCTING ALL THE WAY on {MI:.0f} miles adds ${np.median(sc['b'] - s['b']):.0f} a box at 10,000, before its cooling power")
    gross = lambda v: (np.median((T if str(v) in PL.LOAD else T71)["own"]) - np.median(swarm(v, D)["ap"])) * v * DAYS / 1e6
    p("SAVED A YEAR against the trucker's cost, (a+), $M: " + ", ".join(f"{v:,} a day {gross(v):,.0f}" for v in (1000, 6000, 10000, 15000)))
    # --- break-even: boxes a day where the truck's money covers ours
    p("\nBREAK-EVEN, boxes a day, likely values [cheap build to dear build]"); be = []
    def need(net, t, debt, k, cut=0, ports=False):
        P = LIKE; x = vol(10000, net); base = swarm(10000, P, net); mi = MI if net == "whole" else MI71
        once = (ONCE if net == "whole" else ONCE71)[k] * 1e6; station = x["station"] * 1e6 * mi / WAS + (x["more"][1] * 1e6 if "more" in x else 0)
        var = sum(z for n, z in base["parts"].items() if "upkeep" not in n) + (base["ports"] if debt or ports else 0) + (station * crf(RL, 40) / (10000 * DAYS) if debt and net == "whole" else station * crf(RL, 40) / (6000 * DAYS) if debt else 0)
        power = (POWONCE if net == "whole" else POW71)[k] * 1e6 + station
        fixed = (155e3 * mi + .015 * power) + (once * crf(RL, 40) * debt)
        gain = float((truck(x["road"], P)[t] * (1 - cut) - var)[0]); return fixed / gain / DAYS if gain > 0 else float("inf")
    show = lambda z: "never" if z == float("inf") else f"{z:,.0f}"
    for net, nm in (("I-71", f"I-71 base plan, {MI71:.0f} miles"), ("whole", f"whole line, {MI:.0f} miles")):
        for t, tn in (("own", "trucker's own cost"), ("price", "shipper's price"), ("robot_today", "driverless, $0.85 fee"), ("robot_later", "driverless, $0.25 fee")):
            r = [need(net, t, 0, 1), need(net, t, .5, 1)] + [need(net, t, 1, k) for k in (1, 0, 2)]
            be.append([nm, tn] + [show(z).replace(",", "") for z in r]); p(f"  {nm:26s} against {tn:24s} upkeep only {show(r[0]):>6s} | half paid by grants {show(r[1]):>7s} | all paid back {show(r[2]):>7s} [{show(r[3])} to {show(r[4])}]")
    p(f"  boxes a day to be 25% cheaper than the trucker's cost, line given, ports paid back (a+): I-71 {show(need('I-71', 'own', 0, 1, .25, True))}, whole line {show(need('whole', 'own', 0, 1, .25, True))}")
    global RL; keep_r = RL
    for rr in (.03, .04, .05):
        RL = rr; LIKE["rate"] = np.array([rr]); p(f"  at {rr:.0%} interest, all paid back, trucker's own cost: I-71 {show(need('I-71', 'own', 1, 1))}, whole line {show(need('whole', 'own', 1, 1))}; (b) at 10,000 a day ${float(swarm(10000, LIKE)['b'][0]):,.0f}")
    RL = keep_r; LIKE["rate"] = np.array([RL])
    # stage 2: 53 cars, borrowed track, diesel, no strips
    s2 = B["stage2_musd"]; gal = 1.68 / 13.5
    def stage2(k):
        cap = (s2[k] - 53 * (.25, .5, .8)[k]) * 1e6 * crf((.04, .05, .06)[k], 25); keep = (.4e6, 1.0e6, 2.5e6)[k]      # crew and upkeep a year, guess
        cm = (.25 + .10 + gal * 4.60 + .06 + (.3, .6, 1.2)[k]) + 5e5 * crf(RL, 15) / 90e3                                # repairs with engine, diesel, insurance, track fee (guess), test-car price
        return cap + keep, cm
    for t in ("own", "price"):
        z = []
        for k in (1, 0, 2):
            F, cm = stage2(k); g = float(truck(90, LIKE)[t][0]) - cm * 94 * 1.15 - 7.8e3 / 300; z.append(F / g / DAYS if g > 0 else float("inf"))
        be.append(["stage 2, 53 cars on borrowed track", t, "", "", show(z[0]), show(z[1]), show(z[2])]); p(f"  stage 2, borrowed track, 94 mile trips, against the {t}: {show(z[0])} [{show(z[1])} to {show(z[2])}]; named today 92")
    be.append(["stage 1, 12 test cars, $106M", "any", "", "", "never", "never", "never"]); p("  stage 1, 12 test cars on 2 miles of siding, $106M (54 to 220): never, it carries no paid freight. It is a test")
    with open(os.path.join(H, "break_even.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["stage", "against", "upkeep_only", "half_grant", "all_paid_back", "all_cheap_build", "all_dear_build"]); w.writerows(be)
    p("\nSMALLEST NEW LINE: one track between two plants, run on two batteries, charged at the ports, no strips. $4.1M a mile (3.4 to 5.6) plus a $5.3M road bridge every 2 miles, and $2M a year of staff (guesses)")
    for d in (15, 25, 35, 45):
        r = []
        for t in ("own", "price"):
            F = d * (4.1e6 + 5.3e6 / 2) * crf(RL, 40) + d * (60e3 + 35e3) + 2e6 + 2 * 1.5e6 * crf(RL, 25); s_ = swarm(10000, LIKE, line=d)
            var = sum(z for n, z in s_["parts"].items() if "upkeep" not in n) + s_["ports"] + .10 * d; r.append(F / float((truck(d, LIKE)[t] - var)[0]) / DAYS)
        p(f"  {d} miles: ${d * 6.75:,.0f}M of track; pays back at {r[0]:,.0f} boxes a day against the trucker's cost, {r[1]:,.0f} against the shipper's price")
    # --- the bill and who pays
    LATE = PL.bought(X10["cars"], X10["stands"]); test = [B["stage1_musd"][k] + s2[k] for k in range(3)]; bill = [ONCE[0] + LATE[0] + test[0], ONCE[1] + LATE[1] + test[1], ONCE[2] + LATE[2] + test[2]]; POP = 11.90e6
    p(f"\nTHE BILL to 10,000 a day, tests included: ${bill[1]/1e3:.1f}B ({bill[0]/1e3:.1f} to {bill[2]/1e3:.1f}). That is ${bill[1]*1e6/POP:,.0f} for each of {POP/1e6:.1f} million Ohioans")
    pub = [b - c * X10["cars"] - s_ * X10["stands"] for b, c, s_ in zip(bill, (.25, .40, .70), (.26, .47, .76))]; p(f"  less cars and ports, which the box price (a+) pays back: ${pub[1]/1e3:.1f}B ({pub[0]/1e3:.1f} to {pub[2]/1e3:.1f})")
    p("  WHO PAYS that part. Bonds at 5% over 30 years. Upkeep is in the box price")
    pays = {}
    for n, share in (("no federal grant", 0), ("$1.6B, as Brent Spence got", 1.635e3 / pub[1]), ("half federal", .5), ("$12B, as the Hudson tunnel got", 12e3 / pub[1]), ("80% federal", .8)):
        st = [b * (1 - share) for b in pub]; yr = [s_ * 1e6 * crf(RL, 30) / POP for s_ in st]; pays[n] = [round(z) for z in yr]
        p(f"  {n:42s} federal ${pub[1]*share/1e3:5.1f}B ({share:.0%}), state bonds ${st[1]/1e3:5.1f}B, ${st[1]*crf(RL,30):,.0f}M a year, ${yr[1]:.0f} an Ohioan a year ({yr[0]:.0f} to {yr[2]:.0f})")
    fx = float(swarm(10000, LIKE)["pay"][0]) * 10000
    p("\nMEGA PROJECTS, a hypothetical plan, never named shippers: 548 boxes a day (147 to 1,124, guess) on top of 10,000 move the all-paid-back price " + ", ".join(f"-${fx/10000 - fx/(10000+x):.0f}" for x in (147, 548, 1124)) + " a box")
    ann = pub[1] * crf(RL, 40); p(f"\nIS IT WORTH IT AT 10,000 A DAY? Saved ${gross(10000):,.0f}M a year against the trucker's cost. The public part costs ${ann:,.0f}M a year at 5% over 40 years. Savings cover {gross(10000)/ann:.0%}; at 15,000 a day about {gross(15000)/((pub[1]+894*MI/WAS)*crf(RL,40)):.0%}")
    room = (.05 - .0223) * 46070; p(f"  Ohio's own debt limit: debt payments may take 5% of the general fund and lottery money; they take 2.23% now. Room left: ${room:,.0f}M a year of about $46.1B. Half-federal bonds would use {pub[1]*.5*crf(RL,30)/room:.0%} of it, no federal grant {pub[1]*crf(RL,30)/room:.0%}")
    # --- beyond freight
    tm = 10000 * DAYS * RW / (1 - .33); p(f"\nBEYOND FREIGHT at 10,000 a day: {tm/1e6:,.0f} million truck-miles a year off the roads; pavement wear at 12.7 cents a mile on rural interstate, 2000 dollars: ${tm*.127/1e6:.0f}M; crashes 0.88 cents: ${tm*.0088/1e6:.0f}M; noise and jams 2.42 cents: ${tm*.0242/1e6:.0f}M")
    p(f"  lost to the road fund: ${tm/6.5*.47/1e6:.0f}M a year of Ohio diesel tax (6.5 miles a gallon, guess; 47 cents). Truck-driving jobs at stake: about {tm/86000:,.0f} (86,000 miles a truck a year), against {PL.jobs(X10['cars'], X10['stands']):,.0f} to run the line")
    # --- which guess matters most
    base = float((swarm(10000, LIKE)["ap"] / truck(RW, LIKE)["own"])[0]); sw = []
    for k, v in IN.items():
        if v[0] == v[2]: continue
        z = []
        for j in (0, 2):
            P2 = dict(LIKE); P2[k] = np.array([float(v[j])]); like = LIKE.copy()
            LIKE.update(P2); z.append(100 * (1 - float((swarm(10000, LIKE)["ap"] / truck(RW, LIKE)["own"])[0]))); LIKE.update(like)
        sw.append((abs(z[1] - z[0]), k, z))
    p(f"\nWHICH GUESS MATTERS MOST, (a+) percent cheaper, one guess moved at a time from {100*(1-base):.0f}%: " + "; ".join(f"{k} {z[0]:.0f} to {z[1]:.0f}" for _, k, z in sorted(sw, reverse=True)[:7]))
    with open(os.path.join(H, "sources.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["number", "low", "likely", "high", "unit", "source or guess"]); w.writerows([[k, *v] for k, v in IN.items()]); w.writerows(MORE)
    json.dump({"cheaper_pct": OUT, "bill_musd": bill, "public_part_musd": pub, "per_ohioan_usd": pays}, open(os.path.join(H, "results.json"), "w"), indent=1)
    open(os.path.join(H, "result.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
main()
