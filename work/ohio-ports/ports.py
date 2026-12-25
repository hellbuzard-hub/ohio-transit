"""Ohio's own ports and the hub at Rickenbacker: every sum behind report.md.

Run:  python3 work/ohio-ports/ports.py      About a second. Writes ports.json and ports.geojson in this folder and changes nothing else.

Every number is (low, likely, high) with a link or the word "guess". Prices that belong to other agents are read live from their files.
Each result is worked out 4,000 times, every price landing by chance between its low and its high, most often near its likely.
Results show the middle of those and the range that holds 9 in 10 of them. $M is millions of 2026 dollars.
TEU = one 20 ft box. Our 40 ft box is 2 TEU. A lift = one box moved once by a crane.
"""
import contextlib
import csv
import functools
import io
import json
import math
import os
import random
import re
import sys

sys.dont_write_bytecode = True                       # leave no files in other agents' folders
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
at = lambda *p: os.path.join(ROOT, *p)
SHEET = json.load(open(at("spec", "numbers.json"), encoding="utf-8"))


class Draw:
    """One throw of the dice. A price keeps the same value everywhere inside one throw."""
    def __init__(self, rng):
        self.rng, self.got = rng, {}

    def pick(self, t):
        if id(t) not in self.got:
            a, b, c = tuple(t)
            self.got[id(t)] = a if a == c else self.rng.triangular(min(a, c), max(a, c), b)
        return self.got[id(t)]


class T(tuple):
    """(low, likely, high): t[0], t[1], t[2], or t[d] inside a throw d. Keep every T alive (module level or cached): a throw knows it by its id."""
    def __getitem__(self, i):
        return i.pick(self) if isinstance(i, Draw) else tuple.__getitem__(self, i)


def spread(fn, n=4000):
    """fn(i) gives a dict of numbers. Returns {name: [5 in 100, middle, 95 in 100]} and, under _straight, the same with every price at its likely."""
    rng = random.Random(7)
    rows = [fn(Draw(rng)) for _ in range(n)]
    out = {}
    for k in rows[0]:
        v = sorted(r[k] for r in rows)
        out[k] = [v[n // 20], v[n // 2], v[n - 1 - n // 20]]
        if k == "enough":                             # a yes-or-no: keep the share of throws that said yes
            out[k] = sum(v) / n
    out["_straight"] = fn(1)
    return out


@functools.lru_cache(None)
def sheet(key):
    """(low, likely, high) from the shared sheet."""
    e = SHEET[key]
    return T(float(e["value"] if e.get(k) is None else e[k]) for k in ("low", "value", "high"))


@functools.lru_cache(None)
def theirs(path, key):
    """(low, likely, high) for one price in another agent's list, read from the text so their code does not run. Takes "key": (a, b, c or KEY = (a, b, c."""
    m = re.search(r'(?:"%s":\s*\(\(?|^%s = \()([^,]+),\s*([^,]+),\s*([^,)]+)' % (re.escape(key), re.escape(key)), open(at(*path.split("/")), encoding="utf-8").read(), re.M)
    return T(float(x) for x in m.groups())


LINE, PORT, MONEY = "work/line-engineer/costs.py", "work/port-engineer/cost.py", "work/money-analyst/costs.py"
SEAWAY = "https://greatlakes-seaway.com/wp-content/uploads/2026/03/traffic_report_2025_en.pdf"
EPRI = "https://restservice.epri.com/publicdownload/000000000001018865/0/Product"
KC = "https://www.progressiverailroading.com/bnsf_railway/article/Kansas-logistics-park-offers-big-intermodal-growth-potential-for-BNSF--50535 (search summary)"
NSY = "https://www.norfolksouthern.com/en/newsroom/story-yard/next-era-of-intermodal-growth-at-rickenbacker (opened by the sea-line agent)"
CSXNB = "https://www.freightwaves.com/news/csx-opens-ohio-terminal and https://midamericafreight.org/?p=4484 (search summaries)"

# name: (low, likely, high, unit, source)
F = {
    # ---- ships
    "trips_2025": (3931, 3931, 3931, "ship trips through the Seaway's locks in 2025, both ways", SEAWAY + " (read by me)"),
    "trips_best": (8284, 8284, 8284, "ship trips in 1973, the most I found", "Canada Year Book 1974, https://www66.statcan.gc.ca/eng/1974/197406020590_p.%20590.pdf (read by me)"),
    "season_days": (296, 296, 296, "days open in 2025, March 22 to January 11", SEAWAY + " (read by me)"),
    "ship_boxes": (430, 500, 750, "40 ft boxes on the biggest box ship that fits (740 x 78 ft, 26.5 ft deep)", "860 TEU really used at Cleveland, https://www.portofcleveland.com/cleveland-europe-express/ ; 1,000 and 'up to 1,500 TEUs', https://www.maritime-executive.com/editorials/improved-prospects-for-container-ships-on-the-st-lawrence-seaway"),
    "cle_box_tonnes": (1114, 1114, 1114, "metric tons in boxes landed at Cleveland in 2025; none sent out", SEAWAY + " table C5 (read by me)"),
    "box_tonnes": (20, 14, 9, "metric tons of goods in a 40 ft box", "guess"),
    "cle_teu_2022": (10000, 10000, 10000, "TEU at Cleveland in 2022, its best year ('nearly')", "https://www.progressiverailroading.com/RailPrime/Details/Small-but-resilient-the-Port-of-Cleveland-targets-more-rail-business--68724 (search summary)"),
    "sail_montreal_h": (62, 62, 62, "hours Cleveland to Montreal with the locks", "https://greatlakes-seaway.com/en/the-seaway/facts-figures/"),
    "port_days": (1, 2, 3, "days in port for each round trip", "guess"),
    # ---- barges
    "tow_boxes": (375, 375, 375, "40 ft boxes on a 15-barge tow, 50 loaded TEU a barge", "Ingram Barge talk, https://onlinepubs.trb.org/onlinepubs/mb/Joint_Meeting/Mark_Hammond.pdf (search summary)"),
    "lock_min": (45, 45, 30, "minutes for a tow to pass one lock", "https://en.wikipedia.org/wiki/Container_on_barge (no source given there)"),
    "lockages_now": (10000, 7000, 4000, "tows a year through an Ohio River lock now", "4,000 to 10,000, https://www.nationalacademies.org/read/21763/chapter/13 (search summary); middle is a guess"),
    "barge_days": (18, 18, 18, "days, New Orleans to Cincinnati by barge", "https://forms.livingstonintl.com/services/global-forwarding/barge-freight/ (search summary)"),
    # ---- links
    "strip": (525 / 386, (525 / 386 + 1600 / 337) / 2, 1600 / 337, "$M a mile to buy a railroad strip", "low: Virginia, 386 miles for $525M, https://www.npr.org/local/2021/03/31/983044429/virginia-finalizes-3-7-billion-deal-to-acquire-tracks-from-csx ; high: Cincinnati Southern, a busy main line, 337 miles for $1.6B, https://www.railwayage.com/?p=138159 ; likely: halfway, guess (all search summaries)"),
    "tracks": (1, 4 / 3, 2, "tracks: one, one with passing places, two", "guess"),
    "street_lift": (14, 27, 38.28, "$M to take one busy street over or under a railroad in Ohio", "Hudson $14M, Salem $27M, Columbus $38.28M: https://sykes.house.gov/media/press-releases/rep-sykes-announces-over-13-million-in-federal-funding-for-railway-improvements-in-hudson , https://www.wfmj.com/story/53269248/ , https://morpc.org/2023/wp-content/uploads/2024/06/CRISI-Hilliard-Rome-Road-Project-Narrative.pdf (search summaries)"),
    "gates": (.3, .5, 1.0, "$M for gates and sensors at one street crossing", "guess"),
    "city_homes": (10, 25, 60, "$M to buy homes and shops on the 0.69 mile from I-71 to the railroad", "guess"),
    "bend": (1.1, 1.2, 1.4, "real miles for each straight mile of a new spur", "guess"),
    "dock_mill_share": (0, .5, 1, "share of Cleveland boxes whose own door is on the link, so no truck at all", "guess"),
    "cars_a_string": (5.4, 5.4, 5.4, "cars in a string on average", "spec/numbers.json, string_cars note"),
    # ---- hub
    "rush": (2.0, 2.5, 3.0, "busiest hour against the average hour", "work/port-engineer/spots.py"),
    "pair_use": (.75, .60, .60, "most of an hour a cart pair may be busy", "work/port-engineer/spots.py; low is a guess"),
    "lifts_a_box": (1.1, 1.4, 2.0, "crane lifts a box, some wait in a pile for their train", "guess"),
    "crane_year": (30 * 24 * 300 * .6, 809000 / 7, 500000 / 8, "lifts one wide crane makes a year", f"low: 30 an hour (EPRI, {EPRI}) x 24 x 300 days, 60% busy; likely: 809,000 boxes with 7 cranes at CSX North Baltimore, {CSXNB}; high: 500,000 with 8 cranes at Kansas City, {KC}"),
    "crane_2009": (5.0, 6.5, 8.0, "$M each about 2009, with $0.5M of software", f"$4.5M to $7.5M, {EPRI} (read by me); likely is the middle"),
    "crane_beam_ft": (500, 800, 1500, "$ a ft of crane rail on its concrete beam", "guess"),
    "crane_ft": (8000, 8000, 8000, "ft of working track under a line of cranes", KC),
    "cranes_a_line": (10, 10, 10, "most cranes on one 8,000 ft line", "guess"),
    "train_boxes": (600, 500, 400, "boxes a train drops and takes, added together", "guess: 250 off and 250 on; double-stacked that is about 6,600 ft of train"),
    "train_hours": (6, 8, 12, "hours a train stands under the cranes", "guess"),
    "train_bunch": (1.25, 1.5, 2.0, "busiest time for trains against the average", "guess"),
    "car_min": (5, 10, 20, "minutes one of our cars waits under the cranes", "guess"),
    "pile_hours": (6, 10, 16, "hours a box waits in the pile, when it has to", "guess"),
    "crane_line_wide": (300, 300, 300, "ft across one crane line and its roads", "cranes about 250 ft wide, https://www.progressiverailroading.com/railPrime/details/UP-is-high-on-high-tech-cranes-for-Chicago-area-intermodal-terminal--64852 ; plus 50 ft, guess"),
    "yard_extra": (1.20, 1.35, 1.60, "times the acres, for drains, roads and buildings", "guess"),
    "power_hookup": (5, 10, 20, "$M to bring in power for electric cranes", "guess"),
    "land": (35e3, 60e3, 175e3, "$ an acre, asking prices", "Circleville, Ashville Pike and Gahanna listings on crexi.com and commercialsearch.com (search summary)"),
    "lift_run": (8, 15, 30, "$ to run a lift: crew, power, repairs", "guess"),
    "quick_stay_h": (.25, .5, 1, "hours a box waits on a stand when a yard truck brings it and a car takes it", "guess"),
    "yard_truck_mi": (1.5, 2, 3, "road miles from the train yard to our port", "guess; 1.2 miles straight"),
    # ---- today at Rickenbacker
    "ns_lifts": (335607, 335607, 335607, "lifts at Norfolk Southern's Rickenbacker yard in 2025", NSY),
    "ns_room": (410000, 410000, 410000, "lifts a year it can do when its expansion is finished", NSY),
    "ns_acres": (175, 175, 175, "acres", "https://www.freightwaves.com/news/new-ohio-rail-terminal-opens and https://midamericafreight.org/?p=4512 (one gives 125, expandable to 300)"),
    "ns_cost_2008": (68.5, 68.5, 68.5, "$M in 2008, for 250,000 lifts a year", "https://www.freightwaves.com/news/new-ohio-rail-terminal-opens"),
    "warn_s": (20, 30, 40, "seconds a street's gates are down before and after a string", "guess"),
    "kwh_mile": (1.5, 2.0, 2.3, "kWh a mile, full box", "work/sea-line/sea.json, about 2.0"),
}
N = {k: T(v[:3]) for k, v in F.items()}
f = lambda name, i: N[name][i]
DAYS = 300                                            # working days a year, the project's rule
RISE = theirs(LINE, "rise_2010")                      # prices of about 2010 brought to 2026
SPUR, ROAD_BRIDGE = sheet("spur_musd_per_mile"), sheet("road_bridge_musd")
EXIT_MIDDLE, EXIT_FARM = sheet("port_exit_middle_musd"), sheet("port_exit_farmland_musd")
FLYOVER = T((15.6, 26.4, 39.0))                       # both tracks out of the middle of a highway: work/line-engineer/route.geojson, the end points
RATE, STAND, SIGHT = sheet("borrow_rate"), sheet("port_stand_cost"), sheet("freight_in_sight")
KEEP, WATCH = theirs(MONEY, "track_upkeep"), theirs(MONEY, "control_mile")       # $ a line-mile a year
TM, TE, TD = (theirs(MONEY, k) for k in ("truck_mile", "truck_empty", "truck_dwell"))
LEG_YARD = theirs(MONEY, "leg_yard")                  # $ for a short city truck leg from a swap yard
MACHINE_MIN = theirs("work/port-engineer/spots.py", "MACHINE_MIN")
EXTRAS, SETUP = theirs(LINE, "extras"), theirs(LINE, "setup")
STRETCH = {float(r["from_mile"]): r for r in csv.DictReader(open(at("work", "line-engineer", "costs.csv"), encoding="utf-8"))}
price = functools.lru_cache(None)(lambda start: T(float(STRETCH[start][k + "_musd_per_mile"]) for k in ("low", "likely", "high")))
TIGHT, RAISED_N, RAISED_S = price(231.4), price(234.3), price(0.0)


def crf(rate, years=40):
    """Yearly share of a loan."""
    return rate / (1 - (1 + rate) ** -years)


def truck(miles, i):
    """$ a box by truck over a short road trip, empty miles and the wait at the dock included."""
    return miles / (1 - TE[i]) * TM[i] + TD[i]


def yearly(cost, miles, i):
    """$M a year: the loan over 40 years, upkeep and watching."""
    return cost * crf(RATE[i]) + miles * (KEEP[i] + WATCH[i]) / 1e6


def streets(name, start=0.0):
    """Public streets a railroad crosses at street level past a given mile, with cars a day. One row for each street."""
    got = {}
    for r in csv.DictReader(open(os.path.join(HERE, "data", name), encoding="utf-8")):
        if float(r["mile"]) >= start and r["position"] == "At Grade" and r["private"] == "0" and "YARD" not in r["street"].upper():
            key = re.sub(r"\b(ROAD|RD|STREET|ST|AVENUE|AVE)\b", "", r["street"].upper()).strip()
            got[key] = max(got.get(key, 0), float(r["cars_a_day"] or 0))
    return got


def to_bridge(cars):
    """How many streets get a bridge. Low: none, gates everywhere. Likely: those with 10,000 cars a day or more. High: 5,000 or more."""
    return T((0, sum(c >= 10000 for c in cars.values()), sum(c >= 5000 for c in cars.values())))


OUT = {"facts": {k: dict(low=v[0], likely=v[1], high=v[2], unit=v[3], source=v[4]) for k, v in F.items()}}


# =============================================================== 2. what ships and barges can bring
def ships(i):
    spare = f("trips_best", i) - f("trips_2025", i)                      # one-way trips the locks have shown they can add
    more, boxes = spare / 2, f("ship_boxes", i)                          # round trips a season
    week = f("season_days", i) / 7 * 2 * boxes / DAYS
    want = 5000 * DAYS / (2 * boxes) / f("season_days", i)               # ships a day it takes for 5,000 boxes a day
    now = f("cle_box_tonnes", i) / f("box_tonnes", i)
    return dict(spare_trips=spare, more_ships_a_season=more, more_ships_a_day=more / f("season_days", i), most_boxes_a_day_all_lake_ports=more * 2 * boxes / DAYS, one_ship_a_week=week, one_ship_a_day=7 * week,
                ships_a_day_for_5000=want, more_lock_trips_for_5000=want * f("season_days", i) * 2 / f("trips_2025", i), ships_needed_to_montreal_for_5000=math.ceil(want * (2 * f("sail_montreal_h", i) / 24 + f("port_days", i))),
                days_shut=365 - f("season_days", i), cleveland_boxes_a_year_2025=now, cleveland_boxes_a_day_2025=now / DAYS, cleveland_boxes_a_day_2022=f("cle_teu_2022", i) / 2 / DAYS)


def barges(i):
    spare = 365 * 24 * 60 / f("lock_min", i) - f("lockages_now", i)
    return dict(spare_tows_a_year=spare, most_boxes_a_day=spare * f("tow_boxes", i) / DAYS, one_tow_a_week_each_way=2 * f("tow_boxes", i) * 52 / DAYS)


# =============================================================== 3 and 4. links, and whether they pay
def cleveland_share():
    """Cleveland's share of all boxes in the traffic simulation, both ways."""
    h = json.load(open(at("work", "traffic-engineer", "results.json"), encoding="utf-8"))["6000"]["hubs"]
    c = next(x for x in h if x[0] == "Cleveland")
    return (c[1] + c[2]) / 6000


SHARE = cleveland_share()
LEAVE, JOIN, TRACK_MI, HALF_MI = 234.06, 24.54, 13.36, .69                # I-71 mile where the link leaves; mile on data/cle_long_path.json where it meets the CSX track; miles from there to Clark Yard; miles between
CLE_MI = LEAVE - 231.4 + HALF_MI + TRACK_MI
CLE, CLE_ALL, CIN = streets("cle_long_streets.csv", JOIN), streets("cle_long_streets.csv"), streets("cin_b_streets.csv")
CLE_UP, CLE_ALL_UP, CIN_UP = to_bridge(CLE), to_bridge(CLE_ALL), to_bridge(CIN)


def street_bill(cars, up, i):
    n = round(up[i])
    return n * f("street_lift", i) + (len(cars) - n) * f("gates", i)


def shut(boxes, i):
    """Minutes in the busiest hour that gates are down at one street: every string closes it once, at 25 mph."""
    strings = boxes / 24 * f("rush", i) / f("cars_a_string", i)
    return strings * (f("warn_s", i) + (f("cars_a_string", i) * SHEET["length_ft"]["value"] + 60) / (25 * 5280 / 3600)) / 60


def cleveland(i):
    mid = LEAVE - 231.4
    d = {f"I-71's tight middle, mile 231.4 to {LEAVE}": TIGHT[i] * mid, "both tracks leave the middle": FLYOVER[i],
         f"{HALF_MI} mile across to the railroad: track, a bridge at Pearl Road, one at the parkway": SPUR[i] * HALF_MI + f("street_lift", i) + ROAD_BRIDGE[i], "homes and shops on that part": f("city_homes", i),
         f"buy {TRACK_MI} miles of CSX strip": f("strip", i) * TRACK_MI, "new track, fence and signals on it": SPUR[i] * TRACK_MI * f("tracks", i), f"{len(CLE)} streets: bridges or gates": street_bill(CLE, CLE_UP, i)}
    cost = sum(d.values())
    whole, last, own = truck(20.6, i), truck(4, i), f("dock_mill_share", i)          # a box saves the whole truck trip from Strongsville if its door is on the link, else that trip less a 4 mile one
    saved = whole * own + (whole - last) * (1 - own)
    need, sight = yearly(cost, CLE_MI, i) * 1e6 / DAYS / saved, SHARE * SIGHT[i]
    long = 37.91 * (f("strip", i) + 2 * SPUR[i]) + street_bill(CLE_ALL, CLE_ALL_UP, i) + FLYOVER[i]                  # the long way: old track from I-71 mile 212.1, two tracks, in place of 19.3 miles of the highway's middle
    both = cost + 13.9 * price(180.9)[i] + 5.4 * price(226.0)[i]
    return dict(d, cost=cost, saved_a_box=saved, pays_at=need, in_sight=sight, enough=float(sight >= need), whole_line_when_it_pays=need / SHARE, truck_from_strongsville=whole, truck_last_4_miles=last, raised_to_downtown=TIGHT[i] * 2.9 + RAISED_N[i] * 13.72,
                one_track_can_take=25 / (2 * 2) * 24 * .65 * f("cars_a_string", i) * 2, gates_shut_min_in_busy_hour=shut(SHARE * SIGHT[1], i), battery_share=CLE_MI * f("kwh_mile", i) / SHEET["battery_kwh"]["value"], long_way=long, short_way_and_the_highway_it_needs=both, long_way_saves=both - long)


def bridge_over_railroad(i):
    """$M: our single track up 30 ft over a railroad on earth banks at 3%, and 120 ft of bridge. Prices from the line engineer."""
    h, top = 30, 16                                                      # ft: 23 clear, 5 of beam, 2 of deck and rail; 16 ft wide on top, sides 2 to 1
    earth = 2 * (top * h ** 2 / 2 + 2 * h ** 3 / 3) / .03 / 27           # cubic yards in both ramps
    return (earth * theirs(LINE, "move_earth")[i] + 120 * 20 * theirs(LINE, "bridge_over_traffic")[i]) * (1 + SETUP[i]) * EXTRAS[i] / 1e6


TOL = list(csv.DictReader(open(os.path.join(HERE, "data", "tol_spur_roads.csv"), encoding="utf-8")))
TOL_MI, IRON = 11.66, 76.2                                                # miles; boxes a day of iron briquettes if someone boxed them: work/factory-planner/not_counted.csv
count = lambda kind: len({re.sub(r"^[NS] ", "", r["name"].split(" / ")[0]) for r in TOL if r["kind"] == kind})
TOL_MAIN, TOL_LOCAL = count("main road"), count("local road")
TOL_UP, TOL_OVER = T((TOL_MAIN, TOL_MAIN + TOL_LOCAL // 2, TOL_MAIN + TOL_LOCAL)), T((1, 2, 3))      # road bridges: state roads only, half the local ones too, all. Railroads to bridge: the busy one, two, three. The rest crossed on the level


def toledo(i):
    n = round(TOL_UP[i])
    d = {"way out of the middle of the Turnpike": EXIT_MIDDLE[i], f"{TOL_MI} miles of new single track": SPUR[i] * TOL_MI, f"road bridges, gates on the rest of {TOL_MAIN + TOL_LOCAL} roads": n * ROAD_BRIDGE[i] + (TOL_MAIN + TOL_LOCAL - n) * f("gates", i),
         "bridges over railroads, Norfolk Southern's Chicago line first": round(TOL_OVER[i]) * bridge_over_railroad(i)}
    cost = sum(d.values())
    return dict(d, cost=cost, road_bridges=n, truck_a_box=truck(11.6, i), pays_at=yearly(cost, TOL_MI, i) * 1e6 / DAYS / truck(11.6, i), a_box_with_the_iron_alone=yearly(cost, TOL_MI, i) * 1e6 / DAYS / IRON)


GAP = math.hypot((84.35499 - 84.24945) * 69.172 * math.cos(math.radians(39.33)), (39.37136 - 39.28243) * 69.0)      # straight miles from the line's end at Mason to the start of the quiet track
RAISED_PART = T((0, .5, 1))                                               # share of that gap that must be raised through the suburbs, guess


def cincinnati(i):
    gap = GAP * (RAISED_PART[i] * RAISED_S[i] + (1 - RAISED_PART[i]) * (SPUR[i] + 2 * ROAD_BRIDGE[i]))              # on the ground, two road bridges a mile (guess)
    old = 20.41 * (f("strip", i) + SPUR[i] * f("tracks", i)) + street_bill(CIN, CIN_UP, i) + gap
    return dict(truck_a_box=truck(28.5, i), raised=25.4 * RAISED_S[i] + 1.1 * price(25.4)[i], old_track=old, old_track_pays_at=yearly(old, 20.41 + GAP, i) * 1e6 / DAYS / truck(28.5, i))


SMALL = {"Sandusky": 7.3, "Lorain": 6.7, "Fairport Harbor": 35.6, "Ashtabula": 50.9, "Conneaut": 57.6, "Portsmouth and Wheelersburg": 71.8, "Mid-Ohio Valley": 57.9}      # straight miles to the nearest planned track, measured on map/geo.json (a rough map, good to a mile or so)


def small(mi, i):
    miles = mi * f("bend", i)                                             # road bridges a mile as counted at Toledo
    return dict(miles=miles, cost=EXIT_MIDDLE[i] + miles * (SPUR[i] + TOL_UP[i] / TOL_MI * ROAD_BRIDGE[i]), truck_a_box=truck(miles, i))


# =============================================================== 5. the hub
def swap_seconds():
    """One box straight from car to car, timed with the port engineer's own code: his 'off' steps up to drawing the box in, then his 'put on' steps, then a roll to the next car."""
    sys.path.insert(0, at("work", "port-engineer"))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            import design as d
            import timing as t
        c, rows = dict(t.CALM), []
        for r in t.off(c, 0):
            rows.append(r)
            if r[0].startswith("Draw the box in"):
                break
        steps = [r for r in rows + list(t.put_on(c)) if not r[0].startswith("Car rolls")]
        return sum(r[1] for r in steps) + d.move_s(SHEET["length_ft"]["value"] * 12, d.V_ROLL_EMPTY, d.A_ROLL_EMPTY)
    finally:
        sys.path.pop(0)


PARK_ACRES = 671                                      # Rickenbacker South Industrial Rail Park, https://www.ajot.com/news/rickenbacker-south-industrial-rail-park-receives-csx-select-site-platinum-designation
PER_ACRE = {"Norfolk Southern Rickenbacker, 2025": 335607 / 175, "BNSF Kansas City at opening": 500000 / 440, "BNSF Kansas City when full": 1500000 / 440, "CSX North Baltimore, best year": 809000 / 500}      # lifts an acre a year; sources in F
PARK, NEAR = (-82.96685, 39.78397), (-82.95723, 39.79139)                 # middle of the park; the corner nearest the runway if the park were square
SWAP_S = swap_seconds()
SWAP_MIN = T((SWAP_S / 60, SWAP_S / 60, MACHINE_MIN[2]))                  # high: the port engineer's slowest machine time
ROW = {k: T(v) for k, v in json.load(open(at("work", "port-engineer", "cost_result.json"), encoding="utf-8"))["parts"].items()}
ROW_WIDE = T((60, 75, 100))                                               # ft across a row of stands with its truck lane, guess
TURN = SHEET["boxes_per_day"]["value"] / SHEET["port_stands"]["value"]    # boxes a stand a day, as the state plan uses them
PORT_P = {k: theirs(PORT, k) for k in ("extra", "posts", "track_ft", "concrete_cy", "switch")}


def link(i):
    """$M from our line to the hub: farmland exit, two tracks, two road bridges."""
    return EXIT_FARM[i] + 2 * HUB_MI * SPUR[i] + 2 * ROAD_BRIDGE[i]


def hub(n, i):
    """Three ways to move n boxes a day, both ways added."""
    hour = n / 24 * f("rush", i)
    # (a) the plain way: every box waits on a stand
    st = math.ceil(n / TURN)
    a = dict(stand_count=st, stand_carts=math.ceil(st / 8), stand_acres=st / 8 * 456 * ROW_WIDE[i] / 43560, stand_cost=st * STAND[i] / 1e6)
    # (b) car to car: the same carts, with a second track where the stands were. Two stands a pair stay for boxes that must wait
    pairs = math.ceil(hour * SWAP_MIN[i] / 60 / f("pair_use", i))
    one = (ROW["Machine: two carts with arms"][i] + ROW["Slab, with steel"][i] * 340 / 224 + ROW["Cart rails"][i] + 2 * ROW["Siding track and two switches"][i] + 2 * PORT_P["posts"][i] + ROW["Fence and gates"][i]) * (1 + PORT_P["extra"][i]) / 1e6
    b = dict(swap_pairs=pairs, swap_stands=2 * pairs, swap_aisle_ft=pairs * 456, swap_acres=pairs * 456 * 48 * 1.5 / 43560, swap_cost=pairs * one)
    # (c) wide cranes over train tracks and our tracks
    lifts = n * DAYS * f("lifts_a_box", i)
    cranes = max(2, math.ceil(lifts / f("crane_year", i)))
    rows, trains = math.ceil(cranes / f("cranes_a_line", i)), n / f("train_boxes", i)
    under, ours = max(2, math.ceil(trains * f("train_hours", i) / 24 * f("train_bunch", i))), 2 * rows
    works = (cranes * f("crane_2009", i) * RISE[i] + (rows * 2 * 8000 * f("crane_beam_ft", i) + (under * 18000 + ours * 8000) * PORT_P["track_ft"][i] + rows * 60 * 8000 / 27 * PORT_P["concrete_cy"][i]
             + 4 * (2 * under + ours) * PORT_P["switch"][i]) / 1e6 + f("power_hookup", i)) * (1 + SETUP[i]) * EXTRAS[i]          # 60 ft of paving a line; 4 switches a track; trains wait on as many tracks 10,000 ft long (guesses)
    acres = (rows * f("crane_ft", i) * f("crane_line_wide", i) + under * 10000 * 15) / 43560 * f("yard_extra", i)
    cost = works + PARK_ACRES * f("land", i) / 1e6 + link(i)                                                              # the whole park is bought at the start
    a_box = cost * 1e6 * crf(RATE[i]) / (n * DAYS) + f("lifts_a_box", i) * f("lift_run", i)
    ours_door = SHEET["swarm_cost_box"]["value"] - SHEET["port_each"]["value"] + a_box + LEG_YARD[i]       # one slide at a stand swapped for the hub, and a truck leg at the city end
    c = dict(lifts=lifts, cranes=cranes, crane_lines=rows, trains_a_day=trains, train_tracks=under, waiting_tracks=under, our_tracks=ours, our_cars_at_once=hour * f("car_min", i) / 60, pile=n * (f("lifts_a_box", i) - 1) * f("pile_hours", i) / 24 * f("train_bunch", i),
             acres=acres, lifts_an_acre=lifts / acres, works=works, cost=cost, a_box=a_box, door_to_door=ours_door, under_a_truck=SHEET["truck_cost_box"]["value"] - ours_door)
    return dict(a, **b, **c)


def first_step(i):
    """The train yard next door still has room. A yard truck carries its boxes to our own port."""
    spare = (f("ns_room", i) - f("ns_lifts", i)) / DAYS
    st = 8 * math.ceil(spare / 24 * f("rush", i) * f("quick_stay_h", i) / .85 / 8)                 # whole rows of 8; 85% of stands in use, work/port-engineer/spots.py
    yard = truck(f("yard_truck_mi", i), i)
    return dict(lifts_a_day_now=f("ns_lifts", i) / DAYS, spare_a_day=spare, stands=st, cost=st * STAND[i] / 1e6, yard_truck_a_box=yard, under_a_truck=SHEET["truck_cost_box"]["value"] - (SHEET["swarm_cost_box"]["value"] + yard + LEG_YARD[i]))


# =============================================================== airport heights, 14 CFR 77.9 and 77.19
FIELD = 744.0                                         # ft above sea level, https://www.airnav.com/airport/KLCK
RUNWAYS = {"5R": ((-82.94198, 39.80107, 734.8), (-82.91136, 39.82444)), "5L": ((-82.94405, 39.80336, 734.8), (-82.91393, 39.82634))}      # southwest end with its height, then the far end: FAA runway map; 5L's height taken as 5R's


def ceiling(lon, lat):
    """The lowest FAA surface over a point southwest of the field, ft above sea level, and the height above which the FAA must be told."""
    xy = lambda p: ((p[0] + 82.95) * 365228 * math.cos(math.radians(39.8)), (p[1] - 39.8) * 364320)
    px, py = xy((lon, lat))
    caps, tell, far = [], [], []
    for name, (near, end) in RUNWAYS.items():
        (ax, ay), (bx, by) = xy(near), xy(end)
        size = math.hypot(ax - bx, ay - by)
        ux, uy = (ax - bx) / size, (ay - by) / size
        along, off = (px - ax) * ux + (py - ay) * uy, abs((px - ax) * uy - (py - ay) * ux)
        s = max(0, along - 200)
        slope = near[2] + (s / 50 if s <= 10000 else 200 + (s - 10000) / 40)
        half = 500 + 7500 * s / 50000
        caps.append((slope + max(0, off - half) / 7, f"runway {name}'s landing slope" if off <= half else f"the side slope of runway {name}"))
        far.append(math.hypot(px - (ax + 200 * ux), py - (ay + 200 * uy)))
        tell.append(near[2] + math.hypot(px - ax, py - ay) / 100)
    out = min(far)
    caps.append((FIELD + 150 + max(0, out - 10000) / 20, "the flat ceiling"))
    top = min(caps)
    return dict(ft_from_runway=out, ceiling_ft=top[0], set_by=top[1], tell_faa_above_ft=min(tell))


def heights():
    out = {}
    for name, (lon, lat), ground in (("middle of the rail park", PARK, 709.0), ("the corner nearest the runway", NEAR, 718.4)):      # ground: USGS, https://epqs.nationalmap.gov ; the corner uses the reading at 39.785,-82.9572
        c = ceiling(lon, lat)
        for tall in (75, 90):                                            # 75 ft: Union Pacific's cranes at Joliet, link in F; 90 with lights and masts, guess
            c[f"spare_ft_over_a_{tall}_ft_crane"] = c["ceiling_ft"] - ground - tall
            c[f"tell_the_faa_{tall}_ft"] = ground + tall > c["tell_faa_above_ft"]
        out[name] = dict(ground_ft=ground, tallest_ft=c["ceiling_ft"] - ground, **c)
    return out


# =============================================================== the map
def path(name):
    return json.load(open(os.path.join(HERE, "data", name), encoding="utf-8"))["points"]


def nearest(line, p):
    """Miles from p to a line, the nearest point on it, the part from there on, and the part up to there."""
    k, best = math.cos(math.radians(p[1])), None
    for i, (a, b) in enumerate(zip(line, line[1:])):
        dx, dy = (b[0] - a[0]) * k, b[1] - a[1]
        t = max(0, min(1, ((p[0] - a[0]) * k * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-12)))
        q = [round(a[0] + t * (b[0] - a[0]), 5), round(a[1] + t * (b[1] - a[1]), 5)]
        d = math.hypot((q[0] - p[0]) * k, q[1] - p[1])
        if best is None or d < best[0]:
            best = (d, i, q)
    return best[0] * 69, best[2], [best[2]] + line[best[1] + 1:], line[:best[1] + 1] + [best[2]]


def stretch(where):
    g = json.load(open(at("work", "line-engineer", "route.geojson"), encoding="utf-8"))
    return next(x["geometry"]["coordinates"] for x in g["features"] if where(x["properties"]))


FARM = stretch(lambda p: p.get("cross_section") == "farmland")
HUB_MI, HUB_OFF, _, _ = nearest(FARM, PARK)
STATE = "https://www.clevelandmetroparks.com/getmedia/efb2c4ee-c08a-4247-99be-d854ff525e94/OMPInfographic.pdf"
AIR = "https://flycolumbus.com/wp-content/uploads/2026/01/December-2025-Monthly-Stats-Report.pdf (its months add to 82.2 million, its own year total says 77.5; no unit printed, taken as pounds)"


def table(sh, ba, cle, tol, sml, first):
    """One row a port: what it handles, link, cost, boxes a day, verdict."""
    zero, week = [0, 0, 0], sh["_straight"]["one_ship_a_week"]
    rows = [
        dict(port="Rickenbacker", at=[-82.957, 39.785], handles="335,607 train lifts in 2025; about 41,000 tons by air", goods="mixed goods in boxes", boxes_a_year=335607, source=NSY + " ; air: " + AIR, link="yard truck, 2 miles, to our own port; crane hub later", miles=2, cost=first["cost"], boxes=[0, first["spare_a_day"][1], first["lifts_a_day_now"][1]], build="yes, first"),
        dict(port="Cleveland", at=[-81.7020, 41.5040], handles="9.2 million tons (2022); 1,114 metric tons of it in boxes (2025)", goods="iron ore, stone, salt, cement; the lake's only box dock", boxes_a_year=sh["cleveland_boxes_a_year_2025"][1], source=STATE + " ; " + SEAWAY,
             link="I-71 to mile 234.06, then quiet CSX track to Clark Yard; truck the last 4 miles to the docks", miles=CLE_MI, cost=cle["cost"], boxes=[sh["cleveland_boxes_a_day_2025"][0], sh["cleveland_boxes_a_day_2025"][1], week], boxes_on_the_link=cle["_straight"]["in_sight"], build="second, when about 1,000 boxes a day go to Cleveland. For the docks alone, no"),
        dict(port="Toledo", at=[-83.4593, 41.6592], handles="10.2 million tons (2022); no boxes", goods="iron ore, coal, grain", boxes_a_year=0, source=STATE, link="new spur north from the Turnpike, once the loop is there", miles=TOL_MI, cost=tol["cost"], boxes=[0, 0, week], build="wait"),
        dict(port="Cincinnati", at=[-84.5410, 39.0960], handles="13.5 million tons on the Ohio side (2022); no boxes", goods="coal, stone, chemicals, by barge", boxes_a_year=0, source=STATE + " ; Ohio DOT port profile CNKY_071425.pdf", link="truck from Mason", miles=28.5, cost=zero, boxes=[0, 0, ba["one_tow_a_week_each_way"][1]], build="no track; truck"),
    ]
    info = {"Conneaut": ([-80.5500, 41.9700], "iron ore, scrap", "2.9 million tons (2022)"), "Sandusky": ([-82.7140, 41.4560], "coal", "1.8 million tons (2022)"), "Fairport Harbor": ([-81.2790, 41.7570], "limestone, salt", "about 1.5 million tons (2022)"),
            "Ashtabula": ([-80.7970, 41.9080], "stone, coal", "1.1 million tons (2022)"), "Lorain": ([-82.1850, 41.4690], "stone, sand", "0.9 million tons (2022)"), "Mid-Ohio Valley": ([-81.4550, 39.4100], "coal, stone, sand", "13 million tons on the Ohio side (2022)"),
            "Portsmouth and Wheelersburg": ([-82.8700, 38.7330], "coal, stone", "no count of its own; its county is in both the Cincinnati and the Huntington port areas")}
    for n, (p, goods, handles) in info.items():
        rows.append(dict(port=n, at=p, handles=handles + "; no boxes", goods=goods, boxes_a_year=0, source="https://www.dvidshub.net/news/498374 (search summary)" if n.startswith("Fair") else STATE, link="new spur to the nearest planned track", miles=sml[n]["miles"][1], cost=sml[n]["cost"], boxes=zero, build="no"))
    return rows


def geo(rows, cle, tol, hublink):
    pt = lambda c, **p: {"type": "Feature", "properties": p, "geometry": {"type": "Point", "coordinates": c}}
    ln = lambda c, **p: {"type": "Feature", "properties": p, "geometry": {"type": "LineString", "coordinates": c}}
    money = lambda t: dict(cost_low_musd=round(t[0], 1), cost_likely_musd=round(t[1], 1), cost_high_musd=round(t[2], 1))
    feats = [pt(r["at"], layer="port", name=r["port"], goods=r["goods"], handles_now=r["handles"], boxes_a_day_low=round(r["boxes"][0], 1), boxes_a_day_likely=round(r["boxes"][1], 1), boxes_a_day_high=round(r["boxes"][2], 1), build=r["build"], place="approximate") for r in rows]
    feats.append(pt(list(PARK), layer="hub", name="Hub site: Rickenbacker South Industrial Rail Park", what="671 acres listed for sale; not confirmed as free", build="yes, in steps", place="approximate"))
    feats.append(ln([HUB_OFF, list(PARK)], layer="link", name="Rickenbacker hub link", follows="open ground west of the CSX main line", miles=round(HUB_MI, 1), **money(hublink["cost"]), boxes_a_day=1000, build="with the crane hub", place="a straight sketch, not surveyed"))
    _, _, _, upto = nearest(stretch(lambda p: p.get("from_i71_mile") == 231.4), (-81.81846, 41.35284))
    _, _, onward, _ = nearest(path("cle_long_path.json"), (-81.82952, 41.35837))
    feats.append(ln(upto + onward, layer="link", name="Cleveland link", follows="middle of I-71 to mile 234.06, 0.69 mile west, then CSX's quiet Cleveland track and river track to Clark Yard", miles=round(CLE_MI, 1), **money(cle["cost"]), boxes_a_day=round(cle["_straight"]["in_sight"]), build="second, when about 1,000 boxes a day go to Cleveland", place="the 0.69 mile is a straight sketch"))
    feats.append(ln([[-83.418, 41.5125], [-83.418, 41.648], [-83.4484, 41.6535], [-83.4593, 41.6592]], layer="link", name="Toledo spur", follows="farmland north from the Turnpike, east of Pearson Metropark, then beside Norfolk Southern's dock track", miles=TOL_MI, **money(tol["cost"]), boxes_a_day=0, build="wait", place="a straight sketch, not surveyed"))
    return {"type": "FeatureCollection", "note": "Points are [longitude, latitude]. Costs in millions of 2026 dollars: 5 in 100, middle, 95 in 100. A plan on paper: no railroad, port or landowner has agreed to anything.", "features": feats}


def main():
    sh, ba, cle, tol, cin = (spread(g) for g in (ships, barges, cleveland, toledo, cincinnati))
    sml = {k: spread(functools.partial(small, mi)) for k, mi in SMALL.items()}
    first, high, hublink = spread(first_step), heights(), spread(lambda i: dict(cost=link(i), drive_through=2 * FLYOVER[i]))       # drive_through: if the sea line runs our own cars, a junction with two flyovers and no lifts
    hubs = {str(n): spread(functools.partial(hub, n), 2500) for n in (1000, 3000, 5000)}
    rows = table(sh, ba, cle, tol, sml, first)
    OUT.update(how_to_read="Three numbers in a row are the 5-in-100 low, the middle and the 95-in-100 high of 4,000 random draws (2,500 for the hub). _straight is the sum with every price at its likely.", ships=sh, barges=ba,
               links=dict(cleveland=dict(cle, miles=CLE_MI, streets=CLE, share_of_all_boxes=SHARE, streets_bridged=list(CLE_UP), long_way_streets=[len(CLE_ALL), list(CLE_ALL_UP)]), toledo=dict(tol, miles=TOL_MI, roads=TOL_MAIN + TOL_LOCAL), cincinnati=dict(cin, gap_miles=GAP, streets=[len(CIN), list(CIN_UP)]), small_ports=sml),
               rickenbacker_first_step=first, hub=hubs, hub_link=dict(hublink, miles=HUB_MI), box_car_to_car_s=SWAP_S, airport_heights=high, lifts_an_acre_real_yards=PER_ACRE, acres_as_roomy_as_real_yards={n: {k: h["lifts"][1] / v for k, v in PER_ACRE.items()} for n, h in hubs.items()}, table=rows)
    json.dump(OUT, open(os.path.join(HERE, "ports.json"), "w", encoding="utf-8"), indent=1)
    json.dump(geo(rows, cle, tol, hublink), open(os.path.join(HERE, "ports.geojson"), "w", encoding="utf-8"), indent=1)

    def show(title, d):
        print("\n" + title)
        for k, v in d.items():
            if isinstance(v, list) and k != "_straight":
                print("  %-88s %9s %9s %9s   straight %s" % (k, *(("%.2f" % x if abs(x) < 10 else "%.0f" % x) for x in v), "%.2f" % d["_straight"][k]))
    show("SHIPS (5 in 100, middle, 95 in 100)", sh)
    show("BARGES", ba)
    show("CLEVELAND LINK, %.1f miles, $M; %d streets; %.1f%% of all boxes" % (CLE_MI, len(CLE), 100 * SHARE), cle)
    print("  chance the boxes in sight are enough: %d in 100" % (100 * cle["enough"]))
    show("TOLEDO SPUR, %.1f miles, $M" % TOL_MI, tol)
    show("CINCINNATI, gap %.1f miles" % GAP, cin)
    for n, v in sml.items():
        show("SMALL PORT " + n, v)
    show("RICKENBACKER, FIRST STEP", first)
    show("HUB LINK, %.2f miles; box car to car %.1f s" % (HUB_MI, SWAP_S), hublink)
    for n, h in hubs.items():
        show("HUB AT %s A DAY" % n, h)
    print("\nAcres if as roomy as real yards:", {n: {k: round(v) for k, v in x.items()} for n, x in OUT["acres_as_roomy_as_real_yards"].items()})
    print("Check: Norfolk Southern paid $68.5M in 2008 for 250,000 lifts a year. At 2026 prices and the lifts of our 1,000-a-day hub: $M %d" % (68.5 * RISE[1] * hubs["1000"]["lifts"][1] / 250000))
    for n, v in high.items():
        print("AIRPORT %-30s %d ft out, ceiling %d ft up (%s), ground %d, so %d ft tall fits; 75 ft crane %d spare, 90 ft %d; tell the FAA: %s, %s" % (n, v["ft_from_runway"], v["ceiling_ft"], v["set_by"], v["ground_ft"], v["tallest_ft"], v["spare_ft_over_a_75_ft_crane"], v["spare_ft_over_a_90_ft_crane"], v["tell_the_faa_75_ft"], v["tell_the_faa_90_ft"]))


if __name__ == "__main__":
    main()
