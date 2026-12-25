"""Build plan sums: stages, dates, money, materials, workers. Run: python3 build.py   (writes schedule.csv, supply.csv, jobs.csv, scale.csv, results.json)
Borrowed numbers come from other folders and are read, never changed. "guess" marks mine.
Triples are (low, likely, high)."""
import csv, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H)
sys.path.insert(0, os.path.join(W, "line-engineer"))
import corridor as C, costs as K, bridges as B, farmland as F
J = lambda p: json.load(open(os.path.join(W, p), encoding="utf-8"))
S = json.load(open(os.path.join(W, "..", "spec", "numbers.json"), encoding="utf-8"))
v3 = lambda k: (S[k].get("low", S[k]["value"]), S[k]["value"], S[k].get("high", S[k]["value"]))
mul = lambda t, x: tuple(a * x for a in t)
add = lambda *ts: tuple(sum(x) for x in zip(*ts))
def write(name, rows):
    with open(os.path.join(H, name), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
f0 = lambda t, d=0: " / ".join(f"{x:,.{d}f}" for x in t)
TODAY = 2026.98
R = {}

# ---------------------------------------------------------------- 1. stage 1 budget, $ million
CARS1 = 12                                              # one full string of 10, plus a pair to join it
team = (25, 40, 60); team_cost = (.17, .20, .23)        # people; $ million a person a year, all in (guess)
yrs1 = (4.0, 4.5, 6.0)                                  # 2027 to mid 2031: 3.0 years to leave to test, then 1.5 of runs (guess)
stand = tuple(x / 1e6 for x in v3("port_stand_cost"))
PARTS = [  # name, low/likely/high $M, share spent in 1a, 1b, 1c, how
 ("People: design, software, test crew", tuple(a*b*c for a, b, c in zip(team, team_cost, yrs1)), (.10, .50, .40), "guess: 25/40/60 people, $170/200/230 thousand each a year, 4/4.5/6 years"),
 ("First 2 cars, hand built", (3, 6, 12), (.15, .85, 0), "guess: 7 to 15 times the $0.4 million price in sim/costs.py"),
 ("Next 10 cars", (6, 12, 21), (0, .8, .2), "guess: 2.4 to 3 times that price"),
 ("Test siding, 2 miles, fenced", mul(v3("spur_musd_per_mile"), 2), (0, 1, 0), "spur price, work/line-engineer/costs.py"),
 ("4 loading stands in 2 ports", mul(stand, 4 * 2), (0, 1, 0), "work/port-engineer/cost.py price, doubled for first ones (guess)"),
 ("Half-mile power strip and one station", (2, 4.7, 13.5), (0, 1, 0), "half of one strip-mile and one 5 MW station, work/power-engineer/results/costs.csv"),
 ("Rigs: lock, brakes, cold room, radio, spares", (2, 4, 8), (.45, .45, .10), "guess"),
 ("Outside safety check, permits, law, insurance", (2.5, 5, 10), (.12, .48, .40), "guess"),
 ("Track access, flaggers, small repairs", (.5, 2, 5), (0, .2, .8), "guess: the railroad's price is unknown"),
]
sub = add(*[p[1] for p in PARTS]); spare = tuple(x * .3 for x in sub); tot1 = add(sub, spare)
phase = [tuple(1.3 * sum(p[1][i] * p[2][k] for p in PARTS) for i in range(3)) for k in range(3)]
R["stage1_musd"] = tot1; R["stage1_phases_musd"] = phase

# ---------------------------------------------------------------- 2. what the tests can prove
rule3 = lambda n: 3 / n                                 # none bad in n tries: 95% sure the true rate is under 3/n
JOINS, MILES1 = 3000, 120_000                           # 12 cars x 100 miles x 100 nights
cm_day = 10_000 * 135.1 * 1.11                          # car-miles a day at 10,000, work/lead/ten/load.json
R["car_miles_day_10000"] = cm_day
R["dead_cars_a_day"] = {m: cm_day / m for m in (20_000, 100_000, 500_000)}

# ---------------------------------------------------------------- 3. dates
law = {"first test": (2.2, 3.0, 3.9), "I-71": (6.6, 7.8, 9.2), "nobody aboard": (5.9, 7.6, 9.6)}   # work/law-and-permits/report.md, mostly guesses
rate = (30, 20, 12)                                     # finished route-miles a year for one work front (guess)
I71, LOOP, ENDS = S["i71_mi"]["value"], 443, 25         # ENDS: two cities, 12.5 miles each beside an existing railroad (law engineer, 10 to 15)
d_test = tuple(TODAY + x for x in law["first test"])
s1_end = tuple(a + b for a, b in zip(d_test, (1.0, 1.5, 2.5)))
free = tuple(TODAY + x for x in law["nobody aboard"])
b3 = tuple(TODAY + x for x in law["I-71"])
dur3 = tuple(I71 / (3 * r) + t for r, t in zip(rate, (.5, .75, 1.5)))       # 3 fronts, then a trial run (guess)
o3 = tuple(max(a + b, f) for a, b, f in zip(b3, dur3, free))
b4 = tuple(max(a + g, o + .25) for a, o, g in zip(b3, o3, (1, 2, 4)))       # leave for the loop 1 to 4 years after I-71's (guess), and 90 days of real traffic on I-71 first (stop rule 4)
dur4 = tuple((LOOP + ENDS) / (4 * r) + t for r, t in zip(rate, (.5, .75, 1.5)))
o4 = tuple(a + b for a, b in zip(b4, dur4))
R["dates"] = {"first test": d_test, "stage 1 ends": s1_end, "nobody aboard": free, "I-71 starts": b3, "I-71 opens": o3, "loop starts": b4, "loop opens, 10,000 a day possible": o4}

# ---------------------------------------------------------------- 4. money: built once, or added with freight, $ million
LV = [1000, 3000, 6000, 10000, 15000]
ten = J("build-planner/data/load_frozen_dec25_1010.json")   # copy of work/lead/ten/load.json, December 25, 10:10, under swarm control's rules
cars = {1000: 420, 6000: ten["6000"]["owned"], 10000: ten["10000"]["owned"], 15000: ten["15000"]["owned"]}      # 420: work/traffic-engineer/numbers.json
cars[3000] = round(420 + (cars[6000] - 420) * .4)       # straight line between (guess)
st = {k: ten[str(k)]["stands"] for k in (6000, 10000, 15000)}
slope = (st[10000] - st[6000]) / 4000; st[1000], st[3000] = [round(st[6000] - slope * (6000 - x)) for x in (1000, 3000)]   # straight line (guess)
drag = {1000: .85, 3000: .75, **{k: ten[str(k)]["drag"] for k in (6000, 10000, 15000)}}    # first two guess, rest from the same file
pull = lambda d: 1319 + 8 * d * 242.8                   # newtons a car: rolling and hills, then air, from spec/numbers.json
load = {k: k / 10000 * pull(drag[k]) / pull(drag[10000]) for k in LV}                    # power against the 10,000 design
grid71 = {k: max(4, math.ceil(10 * load[k] - .05)) for k in LV}                          # 10 of 50 MW at 10,000: the lead's test design, work/lead/state.md 10:14, still running. The rest scaled (guess)
half = {k: max(1, math.ceil(4 * load[k] - .05)) for k in LV}                             # 2.5 MW blocks in a strip station: 4 at 10,000 (same design)
STRIPS = 43
P = {r["piece"]: tuple(float(r[c]) for c in ("low_each_million_usd_2026", "likely_each", "high_each")) for r in csv.DictReader(open(os.path.join(W, "power-engineer/results/costs.csv"), encoding="utf-8"))}
g = lambda s: next(v for k, v in P.items() if k.startswith(s))
per = (I71 + LOOP + ENDS) / I71                         # the rest of the line scaled from I-71 by length (guess)
once_power71 = mul(add(mul(g("Power strips"), 4 * STRIPS * 243 / I71), mul(g("Two buried"), 486), mul(g("Empty pipe"), 486)), I71 / 243)
once_power = mul(once_power71, (I71 + LOOP + ENDS) / I71)
line71 = v3("i71_line_cost_musd"); loop = mul(v3("line_cost_musd_per_mile"), LOOP); ends = mul(v3("line_cost_musd_per_mile"), ENDS)
carp = (.25, .40, .70)                                  # $ million a car, sim/costs.py, guess
ONCE = add(line71, loop, ends, once_power)
scale = []
for k in LV:
    feed = mul(add(mul(g("Grid"), grid71[k] * 50 / 30), mul(g("Buried 138"), 5.8 * grid71[k] / 8), mul(g("Strip stations"), STRIPS * half[k] / 2)), per)
    c, s = mul(carp, cars[k]), mul(stand, st[k])
    late = add(feed, c, s)
    scale.append({"boxes_a_day": k, "cars_owned": cars[k], "loading_stands": st[k], "grid_connections_I71": grid71[k], "MW_per_strip_station": 2.5 * half[k],
                  "built_once_musd": round(ONCE[1]), "cars_musd": round(c[1]), "stands_musd": round(s[1]), "stations_and_grid_musd": round(feed[1]), "added_with_freight_musd": round(late[1]),
                  "added_low": round(late[0]), "added_high": round(late[2]), "total_musd": round(ONCE[1] + late[1]), "total_low": round(ONCE[0] + late[0]), "total_high": round(ONCE[2] + late[2])})
write("scale.csv", scale); R["once_musd"] = ONCE; R["once_I71_musd"] = add(line71, once_power71); R["scale"] = scale

# boxes a day that pay the track back. Saving a box: 31% of a $532 truck trip (sheet; work/auditor/start2.md). It leaves out port and power stations changes.
crf = lambda r, y: 1 / y if r == 0 else r * (1 + r) ** y / ((1 + r) ** y - 1)
SAVE = .31 * 532
need = lambda cost, r: cost * 1e6 * crf(r, 50) / 365 / SAVE
R["break_even"] = {n: [need(c, r) for r in (0, .035)] for n, c in (("I-71", R["once_I71_musd"][1]), ("whole line", ONCE[1]))}

# smallest first piece of the line: Jeffersonville (mile 67) to Intel, by Rickenbacker
stretch = {s[0]: K.stretch_cost(s, K.V[1]) / 1e6 for s in C.STRETCHES if s[3]}
A_MI = 94.8 - 67 + C.bypass_miles()
A_LINE = stretch[61.5] * (71.1 - 67) / (71.1 - 61.5) + stretch[71.1] + stretch[80.0] + stretch[91.1] + K.farm_cost(K.V[1]) / 1e6 + (2 * K.all_in(K.flyover(K.V[1]), K.V[1]) + K.all_in(K.exit_ramp(K.V[1]), K.V[1]) + 2 * K.all_in(K.farm_exit(K.V[1]), K.V[1], False)) / 1e6
A_ALL = A_LINE + once_power71[1] * A_MI / I71
A_SAVE = SAVE * (A_MI - 55) / (135 - 55)                 # a trip pays after 55 miles (work/log.md); straight line up to 135 (guess)
R["first_piece"] = {"miles": A_MI, "musd": A_ALL, "saving_a_box": A_SAVE, "boxes_a_day_no_interest": A_ALL * 1e6 / 50 / 365 / A_SAVE}

# ---------------------------------------------------------------- 5. materials
MI = 5280
wall_cy = 2 * 57 * (12 + 23) / 2 / 144 * MI / 27        # two walls, work/line-engineer/corridor.py TROUGH
slab_cy = 2 * 10.5 * 1.0 * MI / 27                      # two slabs 10.5 ft wide, 1 ft thick (guess)
tie_cy = 2 * MI / 2 * 800 / 4000                        # concrete ties every 2 ft, 800 lb (guess)
rail_t = 4 * 1760 * 136 / 2000 * 1.08                   # 136 lb a yard rail, 8% for switches and sidings (guess)
REBAR = {"slab": 150, "wall": 100, "bridge": 200}       # lb a cubic yard (guess)
kinds = {}
for a, b, kind, base, _ in C.STRETCHES:
    if base: kinds[kind] = kinds.get(kind, 0) + b - a
farm = C.bypass_miles(); trough = sum(m for k, m in kinds.items() if "middle" in k); other = sum(kinds.values()) - trough
own = [u for u in B.under() if u["kind"] == "bridge" and any(s[3] and s[0] <= u["i71_mile"] < s[1] and s[2] != "river bridge" for s in C.STRETCHES)]
V = K.V[1]; fi = K.farm_items(V)
nover = sum(r["what"] == "road" and r["fix"] == "road over" for r in F.crossings())
deck = sum(u["length_ft"] for u in own) * 36 + 2252 * 36 + 4 * 400 * 40 + (fi["line over roads"] + fi["line over railroads"]) / V["bridge_over_traffic"] + (fi["stream bridges"] + fi["long bridges"]) / V["bridge"] + nover * 200 * 40
br_cy, br_steel = deck * .10, deck * 45 / 2000          # cubic yards and lb a square foot of deck (guess)
conc71 = trough * (slab_cy + wall_cy) + other * slab_cy + farm * tie_cy + br_cy
rebar71 = (trough * (slab_cy * REBAR["slab"] + wall_cy * REBAR["wall"]) + other * slab_cy * REBAR["slab"] + br_cy * REBAR["bridge"]) / 2000
steel71 = {"rail": I71 * rail_t, "rebar": rebar71, "bridge steel": br_steel}
al_t = 486 / 243 * 3 * MI * .3048 * 506.7e-6 * 2700 / 907.2      # tons a route-mile: two circuits, three 1,000 kcmil aluminum wires each (size is a guess)
rest = (LOOP + ENDS) / I71
rows = list(csv.DictReader(open(os.path.join(W, "car-engineer/weights.csv"), encoding="utf-8")))
def lb(*keys, grp=None): return sum(float(r["lb_total"]) for r in rows if (grp and r["group"] == grp) or any(k in r["part"] for k in keys))
CAR = {"plate and tube": lb(grp="Frame") - lb("Drip pan"), "wheels": lb("Wheels, 33"), "axles": lb("Axles, 7"), "iron castings": lb("Bearing arms", "Gear cases", "Brake discs"), "motors": lb("Servo motors"), "generator": lb("Generator, "), "battery": lb("Battery, 60"), "engine": lb("Engine, Cat")}
N = cars[10000]
R["car_lb"] = CAR
port_cy, port_t = st[10000] * 80, st[10000] * 8         # concrete and steel a stand (guess)
conc = conc71 * (1 + rest) + port_cy; rebar = rebar71 * (1 + rest) + port_cy * 100 / 2000
R.update(concrete_cy_I71=conc71, concrete_cy=conc, steel_tons_I71=sum(steel71.values()), cement_tons=conc * 564 / 2000)
rail_all = I71 * rail_t * (1 + rest); bridge_all = br_steel * (1 + rest); plate_all = N * CAR["plate and tube"] / 2000
steel_all = rail_all + rebar + bridge_all + N * 31616 / 2000 * .75 + port_t       # about 75% of a car is steel or iron (guess, from weights.csv)
R["steel_tons"] = steel_all; R["rebar_tons"] = rebar; R["rail_tons"] = rail_all
yr3, yr4 = dur3[1] - .75, dur4[1] - .75
rate_cars = 750                                         # a year: 3 a workday (choice). FreightCar America delivered 4,125 in 2025
rebar_peak = max(rebar71 / yr3, rebar71 * rest / yr4)
SUP = [
 ("Car frames: plate and tube", plate_all, "tons", rate_cars * CAR["plate and tube"] / 2000, "North Star BlueScope, Delta", "Its expansion adds about 950,000 tons a year of hot rolled coil. The page does not show plate over coil thickness, or tube", "https://www.steelmarketupdate.com/2022/08/15/bluescope-cranking-up-north-star-hrc-expansion-eyeing-cr-and-coated", "yes, for coil"),
 ("Rebar", rebar, "tons", rebar_peak, "Nucor, Marion", "Makes rebar, over 400,000 tons a year (2017)", "https://www.steelorbis.com/steel-news/latest-news/nucor-announces-85-million-modernization-of-ohio-bar-mill-977848.htm", "yes"),
 ("Rail", rail_all, "tons", max(I71 / yr3, (LOOP + ENDS) / yr4) * rail_t, "None. Steel Dynamics, Columbia City, Indiana", "US heavy rail now comes from two firms, Steel Dynamics and Orion (Colorado). No tons given", "https://www.freightwaves.com/news/just-two-u-s-makers-of-critical-railroad-material-left-after-plant-closure", "no"),
 ("Bridge steel", bridge_all, "tons", max(br_steel / yr3, br_steel * rest / yr4), "not found", "", "", "not checked"),
 ("Concrete", conc, "cubic yards", max(conc71 / yr3, conc71 * rest / yr4) + port_cy / 6, "Local ready-mix; cement from Paulding, Xenia, Middlebranch", "Three cement plants and their towns. No tons given", "https://www.cement.org/wp-content/uploads/2025/11/ACA_Ohio_One-Sheet_11-05-25_v3.pdf", "likely, not proven"),
 ("Wheels, 33 in", 4 * N, "wheels", 4 * rate_cars, "Amsted Rail Griffin, Groveport", "Was hiring furnace workers for railroad wheels in April 2026. No output given", "https://www.career.com/job/amsted-rail-griffin-wheel/eaf-operator/j202604291250023256495", "likely, not proven"),
 ("Axles", 2 * N, "axles", 2 * rate_cars, "not found", "", "", "not checked"),
 ("Wheel motors, 127 hp", 4 * N * 1.1, "motors, with 10% spares", 4.4 * rate_cars, "Dayton-Phoenix, Dayton (repair and electrical parts); Schaeffler, Wooster and Dover (electric axles)", "Dayton-Phoenix makes locomotive electrical parts, 223 jobs kept and 115 to add (2024). Neither page shows this motor", "https://www.jobsohio.com/newsroom/news-press/world-class-supplier-of-locomotive-and-mining-solutions-to-expand-in-dayton ; https://content.govdelivery.com/accounts/OHIOGOVERNOR/bulletins/38d49a1", "no: the motor on the drawing is Cascadia's"),
 ("Batteries, 60 kWh titanate", N * 60 / 1000, "MWh", rate_cars * .06, "L-H Battery, Jeffersonville", "Makes cells since July 2026, of another kind. The kind we need is not shown", "https://www.wgyates.com/news/l-h-battery-company-begins-mass-production-of-ess-battery-cells-in-fayette-county-ohio/", "no"),
 ("Strip-station transformers", round(STRIPS * per * half[10000] * 2.5), "MW", STRIPS * per * half[10000] * 2.5 / 6, "Westrafo, Trotwood", "Medium-voltage transformers, 12,000 MW a year expected by 2027, about 230 jobs", "https://www.jobsohio.com/newsroom/news-press/italian-energy-industry-leader-westrafo-opens-its-new-manufacturing-facility-in-the-united-states", "yes"),
 ("Buried cable, aluminum", al_t * (I71 + LOOP + ENDS), "tons of wire", al_t * (LOOP + ENDS) / yr4, "not found", "", "", "not checked"),
]
write("supply.csv", [{"item": a, "for_the_10000_stage": round(b), "unit": u, "busiest_year": round(p), "ohio_plant": o, "what_its_page_proves": w, "link": l, "can_ohio_supply": y, "basis": "work/build-planner/build.py; sizes marked guess there"} for a, b, u, p, o, w, l, y in SUP])

# ---------------------------------------------------------------- 6. workers
ON_SITE = (1700, 2500, 3300)                            # jobs for a year for each $1,000 million of building: 20/30/40% of cost is pay, at $120 thousand each (guess)
def site(musd, years): return tuple(musd / 1000 / years * j for j in ON_SITE)
jobs3 = site(R["once_I71_musd"][1], yr3); jobs4 = site((ONCE[1] - R["once_I71_musd"][1]), yr4)
out_per_job = 10096.905 / 22.2                          # $ thousand a job in US rail car making, 2025, BLS through FRED (IPUEN336510T and W)
plant = tuple(rate_cars * c * 1000 / out_per_job for c in carp)
run = {"Car mechanics, 1 for 12 cars": N / 12, "Track and power crews, 0.4 a mile": .4 * (I71 + LOOP + ENDS), "Port keepers, 1 for 30 stands, 4.5 shifts": st[10000] / 30 * 4.5, "Control room, 15 seats, 5 shifts": 75, "Safety, planning, office": 150}   # guess
R.update(jobs_I71=jobs3, jobs_loop=jobs4, jobs_plant=plant, jobs_run=run)
TR = {"Laborers": .24, "Machine operators": .20, "Electricians and line workers": .14, "Track layers": .12, "Carpenters and concrete finishers": .13, "Ironworkers": .09, "Truck drivers": .08}
job = [{"stage": "1. Prove it", "years": f"2027 to {s1_end[1]:.0f}", "trade": "Engineers, software, test crew", "low": 25, "likely": 40, "high": 60, "trained_where": "Ohio State, Dayton, Cleveland State, Toledo (guess)", "basis": "guess"}]
for nm, y, t in (("3. Build I-71", (b3[1], o3[1]), jobs3), ("4. Close the loop", (b4[1], o4[1]), jobs4)):
    job += [{"stage": nm, "years": f"{y[0]:.0f} to {y[1]:.0f}", "trade": k, "low": round(t[0] * s), "likely": round(t[1] * s), "high": round(t[2] * s), "trained_where": "union and contractor apprenticeships; sites not checked", "basis": "guess: 30% of cost is pay; split is a guess"} for k, s in {**TR, "All on site": 1.0}.items()]
job.append({"stage": "Car plant at 750 a year", "years": f"{o3[1]-1:.0f} on", "trade": "Welders, machinists, electrical assemblers", "low": round(plant[0]), "likely": round(plant[1]), "high": round(plant[2]), "trained_where": "Springfield has 1,341 laid-off truck plant workers (October 2026)", "basis": "BLS output per job; car price is a guess"})
job += [{"stage": "Running 10,000 a day", "years": f"{o4[1]:.0f} on", "trade": k, "low": round(x * .6), "likely": round(x), "high": round(x * 1.6), "trained_where": "", "basis": "guess"} for k, x in run.items()]
write("jobs.csv", job)

# ---------------------------------------------------------------- 7. room to work beside open lanes
W0 = C.TROUGH["width_ft"]
R["work_strip_ft"] = {m: (m - W0) / 2 for m in (84, 60, 57, 54)}; R["miles_by_kind"] = {**kinds, "farmland": farm}

# ---------------------------------------------------------------- 8. schedule
s2 = add((53 * .25, 53 * .5, 53 * .8), mul(stand, 60), mul(v3("spur_musd_per_mile"), 15), (15, 40, 90))    # 53 cars for named freight (traffic), 60 stands, 15 miles of passing track, repairs and signals (guess)
R["stage2_musd"] = s2
m1 = phase[0][1]
Y1 = [("2027-01", "Name the lead agency and one person in charge. Lawyer starts on the ten questions", "Your yes to contact the Rail Commission", .02),
 ("2027-02", "Rail Commission asks the short line for talks. Check the federal BUILD grant date (February 28, unchecked)", "Meeting held", .03),
 ("2027-03", "Walk Conesville and two other sites. Measure track, slopes, fence line", "Three sites scored", .04),
 ("2027-04", "Freeze the car, lock and brake drawings for rigs", "Drawings signed by an outside engineer", .06),
 ("2027-05", "Order lock and brake rigs, two motors, one battery", "Orders placed", .13),
 ("2027-06", "Wheel and track brake grip test on wet, oily rail", "Wheel brakes at or over 0.10 g; safety floor 0.045 g with one failure", .09),
 ("2027-07", "Lock rig: 1,000 joins, warm", "1,000 of 1,000 lock; none over 3 seconds", .10),
 ("2027-08", "Lock rig in the cold room at 20 below, with ice", "1,000 of 1,000 lock", .10),
 ("2027-09", "First meeting with the Federal Railroad Administration. Draft the test request", "Written list of what it wants", .08),
 ("2027-10", "Site choice. Draft siding plan and land lease", "Written terms from the short line", .09),
 ("2027-11", "Two motors, gear, battery and computer pull a full load on a bench for 200 hours", "No stop longer than 1 hour", .13),
 ("2027-12", "Gate A: go or stop. Outside review of every number", "All of Gate A met", .13)]
sch = [{"when": a, "stage": "1a", "what": b, "done_when": c, "likely_musd": round(m1 * s, 2), "low_date": "", "high_date": ""} for a, b, c, s in Y1]
d = lambda x: f"{int(x)}-{int((x % 1) * 12) + 1:02d}"
def st_row(s, what, when, dates, m): sch.append({"when": d(dates[1]), "stage": s, "what": what, "done_when": when, "likely_musd": "" if m is None else round(m, 1), "low_date": d(dates[0]), "high_date": d(dates[2])})
st_row("1b", "Leave to test arrives. Siding and 12 cars built by now; first runs on the siding", "Leave in hand", d_test, None); st_row("1b", "Siding tests end", "Gate B", tuple(a + b for a, b in zip(d_test, (.3, .5, .8))), phase[1][1]); st_row("1c", "Runs on the state line between regular trains", "Gate C", s1_end, phase[2][1])
st_row("2", "Real freight with nobody aboard, on borrowed track: start", "Stage 2 rules in stops.csv", free, s2[1])
st_row("3", "I-71 and farmland, 227 miles: start", "Leave to build and signed freight", b3, None); st_row("3", "I-71 opens", "Stage 4 rules in stops.csv met before the loop starts", o3, R["once_I71_musd"][1])
st_row("4", "Loop, 443 miles, and two city ends: start", "Stage 4 rules in stops.csv", b4, None); st_row("4", "Whole line open: can carry 10,000 a day", "10,000 a day run for one day", o4, ONCE[1] - R["once_I71_musd"][1])
write("schedule.csv", sch); R["year1_musd"] = phase[0]

BE = R["break_even"]; up = lambda x, n: math.ceil(x / n) * n
STOP = [("1a", "Money spent by the end of 2027", up(phase[0][2], 1), "$ million, most", "high case above"),
 ("1a", "Joins that fail in 2,000 on the rig, half of them at 20 below zero", 0, "joins", "choice; none bad means under 1.5 in 1,000 (95% sure)"),
 ("1a", "Wheel brakes on wet rail, with one failure", .045, "g, least", "work/swarm-control/numbers.json"),
 ("1a", "Signed track or land agreements by December 31, 2027", 1, "agreement, least", "choice"),
 ("1b", "Joins over 1 mph in 3,000, one failure put into each", 0, "joins", "choice; under 1 in 1,000 (95% sure)"),
 ("1b", "Longest stop from 45 mph, full box, wet, flat", 750, "ft, most", "spec/numbers.json"),
 ("1b", "Car weight on the scale", 38000, "lb, most", "spec/numbers.json"),
 ("1c", "Breakdowns that block the track in 120,000 car-miles", 6, "breakdowns, most", "choice: about 1 in 20,000 miles"),
 ("1c", "All of stage 1", up(tot1[2], 10), "$ million, most", "high case above"),
 ("2", "Boxes a day under signed contract before any spending", 100, "boxes a day, least", "choice; we can name 92, none proven"),
 ("2", "Breakdowns that block the track", 1, "per 100,000 car-miles, most", "choice: 15 a day at 10,000 boxes"),
 ("3", "Boxes a day under signed contract before digging", up(BE["I-71"][0], 100), "boxes a day, least", "pays the track back in 50 years with no interest"),
 ("3", "Same, if the money is borrowed at 3.5%", up(BE["I-71"][1], 100), "boxes a day, least", "same sum"),
 ("3", "Firm bids for the first 10 miles", 41.4, "$ million a mile, most", "high case, spec/numbers.json"),
 ("4", "Boxes a day riding on I-71 for 90 days, before digging", up(BE["I-71"][0], 100), "boxes a day, least", "the same count, now real"),
 ("4", "Boxes a day riding plus signed for the whole line", up(BE["whole line"][0], 100), "boxes a day, least", "pays the whole track back in 50 years with no interest"),
 ("Cars, stands, power stations", "Share of the last batch in use before the next is ordered", 80, "%, least", "choice")]
write("stops.csv", [{"stage": a, "measure": b, "go_number": c, "unit": u, "why": w, "if_missed": "stop, fix it or shut the stage"} for a, b, c, u, w in STOP])

if __name__ == "__main__":
    print("FIRST PIECE", {k: round(x) for k, x in R["first_piece"].items()})
    print("STAGE 1, $ million, low / likely / high")
    for n, t, _, how in PARTS: print(f"  {n:48}{f0(t,1):>22}   {how}")
    print(f"  {'Spare, 30%':48}{f0(spare,1):>22}\n  {'ALL':48}{f0(tot1,1):>22}")
    for n, t in zip(("1a first year", "1b fenced siding", "1c state line"), phase): print(f"  {n:20}{f0(t,1)}")
    print(f"STAGE 2, $ million {f0(s2)}")
    for k, t in R["dates"].items(): print(f"DATE {k:36}{f0(t,1).replace(',','')}")
    print(f"PROOF {JOINS} joins, none over 1 mph: under {rule3(JOINS)*1000:.1f} in 1,000. {MILES1:,} car-miles, no breakdown: under 1 in {MILES1/3:,.0f}")
    print(f"CAR-MILES a day at 10,000: {cm_day:,.0f}; dead cars a day at one failure per 20,000/100,000/500,000 miles: {f0(R['dead_cars_a_day'].values(),0)}")
    print("ONCE, $ million", f0(ONCE), "| I-71 only", f0(R["once_I71_musd"]))
    for r in scale: print("LEVEL", r)
    print("BREAK-EVEN boxes a day, no interest / 3.5%:", {k: [round(x) for x in t] for k, t in R["break_even"].items()})
    print(f"CONCRETE cu yd I-71 {conc71:,.0f}, all {conc:,.0f}; cement tons {conc*564/2000:,.0f}; deck sq ft {deck:,.0f}; per trough mile {slab_cy+wall_cy:,.0f}")
    print(f"STEEL tons I-71 { {k: round(x) for k, x in steel71.items()} }, 10,000 stage {steel_all:,.0f}")
    for s in SUP: print(f"  SUPPLY {s[0]:32}{s[1]:>12,.0f} {s[2]:26} busiest year {s[3]:>10,.0f}  {s[7]}")
    print("JOBS on site I-71", f0(jobs3), "| loop", f0(jobs4), "| plant", f0(plant), "| running", round(sum(run.values())))
    print("ROOM each side of the trough, ft:", {k: round(x, 1) for k, x in R["work_strip_ft"].items()}, {k: round(x, 1) for k, x in R["miles_by_kind"].items()})

    json.dump(R, open(os.path.join(H, "results.json"), "w"), indent=1, default=str)
