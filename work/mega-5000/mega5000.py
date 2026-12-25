"""Can new mega projects in Ohio bring the line to 5,000 boxes a day? Every sum behind report.md.

Run: python work/mega-5000/mega5000.py     (about 3 seconds, no internet)
Writes mega5000.json, flows.csv and sites.geojson in this folder, and nothing anywhere else.

A plan on paper: no company here has agreed to anything, and none of this counts as a named shipper.
(low, likely, high). "guess" = no page behind it. Tons are short tons, 2,000 lb. A working year is 300 days.
"opened" = I read the page. "search text" = I saw the number in search results only.
"""
import csv, heapq, json, math, os, sys
sys.dont_write_bytecode = True                                       # leave no cache files in other folders
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); ROOT = os.path.join(W, "..")
sys.path.insert(0, os.path.join(W, "factory-planner"))
from line import LEGS, people                                        # noqa: E402  read only: the traffic model's legs, the 2020 census
from breakeven import cheaper, break_even, D as DRAWS                # noqa: E402  read only: the planner's truck test
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
R = {}
DAYS, BOX_T, AVG = 300, 58400 / 2000, 135                            # days a year; tons in a full 40 ft box; the lead's average trip, miles
SHEET = J("spec/numbers.json"); NEED = SHEET["break_even_i71"]["value"]; NEED_YARDS = SHEET["break_even_i71_yards"]["value"]
tri = lambda f: tuple(f(i) for i in range(3))
def say(k, v, unit=""):
    R[k] = v; r = lambda x: round(x, 1 if abs(x) >= 1 else 3) if isinstance(x, float) and abs(x) < 20 else (round(x) if isinstance(x, (int, float)) else x)
    print(f"  {k}: {tuple(map(r, v)) if isinstance(v, (tuple, list)) else r(v)} {unit}"); return v

# ---------------------------------------------------------------- 1. where a site sits on the first line
def stretches():
    f = [x for x in J("work/line-engineer/route.geojson")["features"] if x["properties"]["layer"] == "stretch" and x["properties"]["base_plan"]]
    f.sort(key=lambda x: (x["properties"]["from_i71_mile"], x["properties"]["cross_section"] == "farmland")); return f
PATH, at = [], 0.0
for f in stretches():
    c, mi = f["geometry"]["coordinates"], f["properties"]["miles"]
    seg = [math.hypot((b[0] - a[0]) * 69.172 * math.cos(math.radians(a[1])), (b[1] - a[1]) * 69.0) for a, b in zip(c, c[1:])]; k = mi / sum(seg)
    for (a, b), s in zip(zip(c, c[1:]), seg): PATH.append((at, s * k, a, b)); at += s * k
FIRST = at
def where(lon, lat):
    """(miles from the south end, straight miles off the line)"""
    best = (1e9, 0); kx = 69.172 * math.cos(math.radians(lat))
    for s0, s, a, b in PATH:
        ax, ay, dx, dy = (a[0] - lon) * kx, (a[1] - lat) * 69.0, (b[0] - a[0]) * kx, (b[1] - a[1]) * 69.0
        t = max(0, min(1, -(ax * dx + ay * dy) / (dx * dx + dy * dy + 1e-12))); d = math.hypot(ax + t * dx, ay + t * dy)
        if d < best[0]: best = (d, s0 + t * s)
    return best[1], best[0]

print("THE FIRST LINE"); say("first_line_miles", FIRST, "miles, from Mason (I-71 mile 26.5) to North Royalton (mile 231.4)")
pt = {tuple(f["properties"]["name"].split(",")[0].split(" ")[:1])[0]: f["geometry"]["coordinates"] for f in J("work/line-engineer/route.geojson")["features"] if f["properties"]["layer"] == "point"}
STOP = {"Cincinnati": 0.0, "Jeffersonville": where(*pt["Jeffersonville"])[0], "Columbus South": where(*pt["Rickenbacker"])[0], "Columbus North": where(*pt["Intel"])[0], "Mansfield": where(*pt["Mansfield"])[0], "Cleveland": FIRST}
R["stops_miles_from_south_end"] = {k: round(v, 1) for k, v in STOP.items()}; print("  stops:", R["stops_miles_from_south_end"])
SPINE = {frozenset(x) for x in (("Cleveland", "Mansfield"), ("Mansfield", "Columbus North"), ("Columbus North", "Columbus South"), ("Columbus South", "Jeffersonville"), ("Jeffersonville", "Cincinnati"))}
LOOP = [l for l in LEGS if frozenset(l[:2]) not in SPINE]             # the traffic model's own loop legs and miles

def miles(a, b):
    """(first-line miles, loop miles) by the shortest way. A place is a stop's name, or (miles from the south end, spur miles)."""
    pos = dict(STOP); pos.update({n: p[0] for n, p in (("A", a), ("B", b)) if isinstance(p, tuple)})
    s, e = "A" if isinstance(a, tuple) else a, "B" if isinstance(b, tuple) else b
    on = sorted(pos, key=pos.get); G = {}
    for x, y in zip(on, on[1:]): G.setdefault(x, []).append((y, pos[y] - pos[x], 0)); G.setdefault(y, []).append((x, pos[y] - pos[x], 0))
    for x, y, m in LOOP: G.setdefault(x, []).append((y, 0, m)); G.setdefault(y, []).append((x, 0, m))
    seen, q = set(), [(0, 0, 0, s)]
    while q:
        d, f, l, n = heapq.heappop(q)
        if n == e: return f, l + sum(p[1] for p in (a, b) if isinstance(p, tuple))
        if n in seen: continue
        seen.add(n)
        for m, x, y in G.get(n, []): heapq.heappush(q, (d + x + y, f + x, l + y, m))
    raise ValueError((a, b))

ROADS = json.load(open(os.path.join(H, "raw", "roads", "road_miles.json"), encoding="utf-8"))["miles"]        # router.project-osrm.org, December 25, 2026
road = lambda a, b: min(ROADS[a][b], ROADS[b][a])                     # the shorter way round: a point beside a highway can snap to the wrong side and add a U-turn
def test(first, loop, road, kind, legs):
    """Share cheaper than a truck, by the planner's own model. A 53 ft box takes one truckload, so light goods in it count as ordinary."""
    m = first + loop; return cheaper(m, heavy=kind == "heavy", legs=legs, road_ratio=m / road)
say("break_even_miles", (break_even(), break_even(heavy=True), break_even(legs=1), break_even(heavy=True, legs=1)), "ordinary, heavy, ordinary with one truck leg, heavy with one truck leg")

# ---------------------------------------------------------------- 2. what the lead already counts, 300-day year
print("\nIN SIGHT ALREADY (not new)")
KIND = {"steel": "heavy", "chips": "ordinary"}; base = []
ROADNAME = {"Columbus South": "Rickenbacker", "Columbus North": "New Albany", "Cleveland": "North end", "Cincinnati": "South end", "Sandusky-Norwalk": "Clyde"}
rn = lambda h: ROADNAME.get(h, h)
for r in csv.DictReader(open(os.path.join(W, "factory-planner", "mega_flows.csv"), encoding="utf-8")):
    f, l = miles(r["from"], r["to"]); base.append(dict(group="steel mill" if r["project"] == "steel" else "chips", a=r["from"], b=r["to"], n=float(r["boxes_per_day"]) * 350 / DAYS, what=r["what"], f=f, l=l, save=test(f, l, road(rn(r["from"]), rn(r["to"])), KIND[r["project"]], 0)))
for r in csv.DictReader(open(os.path.join(W, "factory-planner", "demand.csv"), encoding="utf-8")):
    f, l = miles(r["from"], r["to"]); base.append(dict(group="named", a=r["from"], b=r["to"], n=float(r["boxes_per_day"]), what=r["what"], f=f, l=l, save=.2))
M2 = J("work/lead/mega2.json"); AVG_F = SHEET["avg_trip_mi"]["value"] * SHEET["i71_share"]["value"]             # no from and to given: use the sheet's average trip and I-71's share of it
for g, n in (("Whirlpool washers out", M2["washer_boxes"]["53 ft"]), ("Whirlpool parts in", M2["washer_in"]), ("motors", M2["motor_boxes"]), ("other goods, Clyde", M2["goods_boxes"][1]), ("Amazon", M2["amazon_boxes"][1]), ("today's freight that could ride", 1240)):
    base.append(dict(group=g, a="", b="", n=float(n), what=g, f=AVG_F, l=0, save=None))
BASE = sum(x["n"] for x in base); trips = lambda rows, k="n": sum(x[k] * x["f"] for x in rows) / AVG
groups = {}
for x in base: groups[x["group"]] = groups.get(x["group"], 0) + x["n"]
for g, n in groups.items(): print(f"  {g:34s} {n:6.0f}")
say("in_sight", BASE, "boxes a day (the sheet says 3,090)"); say("in_sight_i71_trips", trips(base), "average trips on I-71; flows with no from and to get the sheet's average, 71.6 first-line miles")
bad = [x for x in base if x["save"] is not None and x["save"] < 0]
R["in_sight_flows"] = [dict(frm=x["a"], to=x["b"], what=x["what"], boxes=round(x["n"], 1), first_line_miles=round(x["f"], 1), loop_miles=round(x["l"], 1), road_miles=road(rn(x["a"]), rn(x["b"])) if x["group"] in ("steel mill", "chips") else None, cheaper_than_truck_pct=round(100 * x["save"]) if x["group"] in ("steel mill", "chips") else None) for x in base if x["a"]]
print("  In that count, but dearer than a truck because the line goes the long way round:")
for x in bad: print(f"    {x['a']} to {x['b']}: {x['n']:.0f} a day, {x['f'] + x['l']:.0f} line miles against {road(rn(x['a']), rn(x['b'])):.0f} by road, {x['save']:+.0%}")
say("in_sight_long_way_round", sum(x["n"] for x in bad), "boxes a day")
f, l = miles("Sandusky-Norwalk", "Columbus South"); w = test(f, l, road("Clyde", "Rickenbacker"), "ordinary", 0)
print(f"    Clyde to Rickenbacker, washers in 53 ft boxes: {f + l:.0f} line miles against {road('Clyde', 'Rickenbacker'):.0f} by road, {w:+.0%}")
CLYDE = ("Whirlpool washers out", "Whirlpool parts in", "motors", "other goods, Clyde"); far_clyde = sum(x["n"] * (f - x["f"]) / AVG for x in base if x["group"] in CLYDE)
say("in_sight_i71_trips_if_all_clyde_runs_to_rickenbacker", trips(base) + far_clyde, f"average trips: every Clyde box going by way of Cleveland, {f:.0f} miles of it on the first line")
OHIO, US = 11799448, 331449281                                        # 2020 census; https://www.census.gov/quickfacts/fact/table/OH,US
FAR, TRAIN = .58, (.08, .15, .25)                                     # share of Americans over 600 miles from Ohio; share of that freight that goes by train: guesses
wash = M2["washer_boxes"]["53 ft"]; stay = wash * (OHIO / US + FAR * TRAIN[1]); say("washers_with_two_ends", stay, f"of {wash} washer boxes a day have both ends on the line: Ohio is {OHIO / US:.1%} of US buyers, and {FAR * TRAIN[1]:.0%} could leave by train from Rickenbacker (guess)")
STRICT = BASE - sum(x["n"] for x in bad) - (wash - stay)
say("in_sight_strict", STRICT, "boxes a day after taking those two out"); strict_trips = trips([x for x in base if x not in bad]) - (wash - stay) * AVG_F / AVG; R["in_sight_strict_i71_trips"] = strict_trips

# ---------------------------------------------------------------- 3. the new projects
print("\nPEOPLE CLOSEST TO EACH STOP OF THE FIRST LINE (2020 census)")
spots = {"Cincinnati": pt["South"], "Jeffersonville": pt["Jeffersonville"], "Columbus South": pt["Rickenbacker"], "Columbus North": pt["Intel"], "Mansfield": pt["Mansfield"], "Cleveland": pt["North"]}; NEAR = dict.fromkeys(spots, 0)
for lon, lat, n in people():
    kx = math.cos(math.radians(lat)); NEAR[min(spots, key=lambda s: ((lon - spots[s][0]) * kx) ** 2 + (lat - spots[s][1]) ** 2)] += n
say("people_north_end", NEAR["Cleveland"]); say("people_south_end", NEAR["Cincinnati"]); R["people_near"] = NEAR
NORTH, COLUMBUS, SOUTH = NEAR["Cleveland"] + NEAR["Mansfield"] / 2, NEAR["Columbus South"] + NEAR["Columbus North"] + NEAR["Mansfield"] / 2, NEAR["Cincinnati"] + NEAR["Jeffersonville"]     # Mansfield's people served half from each side: guess

SITE = {   # name: lon, lat, acres, who lists it, listing link or page, road name
    "Republic Steel's idle mill, Lorain": (-82.137, 41.4497, 435, "idle; its owner was in talks with steelmakers in November 2025; acres: https://www.recyclingtoday.com/news/republic-steels-idled-lorain-ohio-mills-could-see-international-investment (search text)", "https://www.news5cleveland.com/news/local-news/city-of-lorain-touts-promising-talks-for-major-steel-plant-investment", "Lorain"),
    "Jeffersonville steel mill (already planned)": (-83.60, 39.605, 4500, "planned in work/factory-planner/mega.md; farms, not listed", "", "Jeffersonville"),
    "Commerce Park 71, Lodi": (-81.9965, 41.00495, 165, "JLL, for sale or lease, October 9, 2026", "https://www.jll.com/en-us/newsroom/jll-to-lead-leasing-at-165-acre-commerce-park-71-in-ohio", "Lodi"),
    "5669 Greenwich Road, Seville": (-81.89274, 41.02398, 105, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/2F617A60-660E-4ED7-94B2-F7C563920F8E", "Seville"),
    "North Nelson Avenue, Wilmington": (-83.85274, 39.45831, 501, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/A254A8B9-FB80-474C-BB16-A8435E4BAF9D", "Wilmington"),
    "Tolliver Fields, Wilmington": (-83.81907, 39.42897, 281, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/65140D9E-2B01-446A-BA11-1EEA1C57EC54", "Tolliver"),
    "North Royalton 118 acres": (-81.76971, 41.32286, 118, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/FE0A9B73-D85C-4EF2-A1D4-90DE40996B55", "North Royalton site"),
    "350 Center Street, Seville": (-81.8592, 41.03043, 96, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/56B869A7-9D46-4C56-8007-E67138324F1C", "Seville"),
    "Mason Research Park North": (-84.2814, 39.39953, 150, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/8E86916B-B595-4041-A1BE-1B9E212F2DB5", "South end"),
    "220 Tappan Drive North, Mansfield": (-82.61718, 40.75479, 110, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/A671A277-ECA8-43E1-9521-250B0CF475DC", "Ontario"),
    "Mason Farm, Lebanon": (-84.25127, 39.3718, 61, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/531FE1DB-1F32-460D-95B7-6467401436DF", "South end"),
    "Kingsview Drive, Lebanon": (-84.23191, 39.38992, 80.5, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/2066E03C-40E4-4E7F-A46F-852345FE065F", "Kingsview"),
    "Rickenbacker South Industrial Rail Park": (-82.96685, 39.78397, 671, "state site list; Newmark", "https://properties.zoomprospector.com/OHIO/property/site/B528B82F-FE2B-41A9-807F-DE6F7049E863", "Rickenbacker South"),
    "Ontario Commerce Park, Mansfield": (-82.60493, 40.77158, 175, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/F57DB60E-E68B-4C0B-86DA-9C97DA7AA915", "Ontario"),
    "58.64 acre site, Ashland": (-82.26306, 40.8561, 58.6, "state site list", "https://properties.zoomprospector.com/OHIO/property/site/FEBEC654-244E-4B0B-B1EE-B678C621A0C9", "Ashland"),
    "SoftBank's plant, Lordstown": (-80.884, 41.146, None, "in use", "https://www.yahoo.com/news/articles/foxconn-reveals-plans-lordstown-plant-123431236.html", "Lordstown"),
    "Intel and data centers, New Albany": (-82.712, 40.1149, None, "in use", "", "New Albany"),
}
HUBSITE = {"Republic Steel's idle mill, Lorain": ("Elyria-Lorain", 8), "SoftBank's plant, Lordstown": ("Lordstown", 0)}     # on the loop, not the first line; spur miles, guess
AT_STOP = {"Jeffersonville steel mill (already planned)": "Jeffersonville", "Intel and data centers, New Albany": "Columbus North"}
def spur(s): return HUBSITE[s][1] if s in HUBSITE else 0 if s in AT_STOP else where(*SITE[s][:2])[1] * 1.2                      # 1.2 times the straight distance: guess
def place(s):
    if s in AT_STOP: return AT_STOP[s]
    if s in HUBSITE: return HUBSITE[s][0]
    p, off = where(*SITE[s][:2]); return (p, spur(s) if off > 1 else 0.0)

IRON, SCRAP = J("work/factory-planner/mega_out.json")["steel_iron_mt"] * 1e6, J("work/factory-planner/mega_out.json")["steel_scrap_mt"] * 1e6
per = lambda tons, load=BOX_T: tons / load / DAYS
print("\nHOW BIG EACH PROJECT IS (low, likely, high)")
iron_t = say("iron_tons", (1.9e6 * 1.1023 * .4, 1.9e6 * 1.1023, IRON), "tons a year; likely = the size of the Toledo plant, high = all the mill eats, low = 40% rides")
park_t = say("steel_park_tons", (250e3, 900e3, 1.5e6), "tons of coil a year; one Nucor-size tube mill, three and a rack plant, five (guess)")
LOADS = 117 / .85 * 245 / 152400                                      # truckloads a car: 117 full loads a day are 85% of the volume, 152,400 cars in 2012; 245 working days: guess
say("truckloads_a_car", LOADS); parts = say("car_parts", tri(lambda i: (200e3, 300e3, 400e3)[i] * LOADS / DAYS * (.25, .40, .60)[i]), "boxes a day; cars a year times the share of parts made up the line (25, 40, 60%: guess)")
EACH = 28079201 / 2 / US; say("import_boxes_a_person", EACH, "40 ft boxes a year")
say("ohio_import_boxes", EACH * OHIO / DAYS, "a day for all of Ohio, if Ohioans buy what others do")
SH = (.04, .10, .30); imp = {k: tri(lambda i: NEAR[k] * EACH / DAYS * SH[i]) for k in ("Cleveland", "Cincinnati")}
BACK = (.10, .30, .50); LB = (47.3 + 34.8) * 8.34 * 1.05; say("drink_lb_a_person", LB, "a year: bottled water and soft drinks, with 5% for the pack (guess)")
say("campus_people", NORTH + COLUMBUS, "people near the north end, Columbus and Mansfield"); DR = (.10, .20, .35); drink = {k: tri(lambda i: n * LB / 58400 / DAYS * DR[i]) for k, n in (("N", NORTH), ("C", COLUMBUS))}
FD = tri(lambda i: (.7, 1, 1.3)[i] * (.03, .06, .12)[i]); food = {k: tri(lambda i: n * FD[i] / 20 / DAYS) for k, n in (("N", NORTH), ("C", COLUMBUS))}
OCC = 33e6 * OHIO / US; say("ohio_old_boxes_tons", OCC, "tons of old cardboard recycled a year"); take = say("paper_mill_tons", tri(lambda i: OCC * (.10, .25, .40)[i]), "tons a year taken from cities on the line (guess)")
city = {"Cleveland": NEAR["Cleveland"], "Columbus South": NEAR["Columbus South"] + NEAR["Columbus North"], "Cincinnati": NEAR["Cincinnati"] + NEAR["Jeffersonville"]}; cs = sum(city.values())
REACH = say("ohio_scrap_tons", tri(lambda i: 65e6 * (.036, .048, .060)[i]), "tons a year: Ohio's share of 65 million, between its share of people and of factories (guess)")
have = sum(x["n"] for x in base if "scrap" in x["what"] and x["group"] == "steel mill"); more = say("more_scrap", tri(lambda i: max(0, per(REACH[i] * (.30, .45, .65)[i]) - have)), f"boxes a day on top of the {have:.0f} already counted; the mill wins 30, 45, 65% (guess)")
PL = tri(lambda i: (1, 2, 3)[i] * 90); far = tri(lambda i: FAR * TRAIN[i])          # plants at each end times 90 truckloads a day each

NIAG = "https://patch.com/pennsylvania/uppermacungie/planners-table-niagara-bottling-driveway-improvements"
S = {"iron": "size: Cleveland-Cliffs 10-K, 1.9 million metric tons, https://www.sec.gov/Archives/edgar/data/764065/000076406523000032/clf-20221231.htm (search text); the mill's need: work/factory-planner/mega.py",
     "scrap": "65 million tons in the US: https://www.recycledmaterials.org/wp-content/uploads/9820-ReMA-Yearbook_2025_V7_FINAL_Digital.pdf (search text); Ohio's share and what the mill wins: guess",
     "park": "one tube mill is 250,000 tons, 70 jobs, $164 million: https://nucor.com/news-release/nucor-to-build-tube-mill-in-the-midwest-122682 (search text); how many: guess",
     "car": "117 full truckloads a day, 85% of the volume, 152,400 cars: https://www.automotivelogistics.media/vw-growing-plants-with-strong-routes-in-north-america/8151.article (opened); share from up the line: guess",
     "import": "28,079,201 twenty-foot units into the US in 2025, Descartes, https://container-news.com/u-s-container-imports-rise-slightly-in-december-2025-ends-below-2024 (search text) times people; share: guess",
     "export": "Ohio grew about 258 million bushels of soybeans in 2025 and a third goes abroad: https://spectrumnews1.com/oh/columbus/news/2026/04/16/oda-returns-from-agricultural-trade-mission-in-vietnam--japan (search text); share of boxes filled: guess",
     "drink": "gallons a person: https://www.beveragemarketing.com/shop/assets/PDFs/BtlWaterUS2025.pdf (search text); share: guess. A real plant peaks at 315 to 410 trucks a day: " + NIAG + " (opened)",
     "food": "guess", "gear": "guess",
     "paper": "33 million tons of cardboard recycled in 2025: https://www.afandpa.org/news/2026/paper-industry-announces-2025-us-paper-recycling-rates (search text); share: guess",
     "maker": "guess: 90 truckloads a plant a day, the size of a roofing plant in Pennsylvania (a lead, not opened)"}
flows = []
def add(project, a, b, what, n, kind, back, src, legs=0, ft=40):
    ra, rb = (SITE[x][5] if x in SITE else rn(x) for x in (a, b)); f, l = miles(place(a) if a in SITE else a, place(b) if b in SITE else b)
    if a in HUBSITE: l += HUBSITE[a][1]
    flows.append(dict(project=project, a=a, b=b, what=what, n=n, f=f, l=l, road=road(ra, rb), legs=legs, kind=kind, back=back, src=src, ft=ft, save=test(f, l, road(ra, rb), kind, legs)))
split = lambda n, s: tri(lambda i: n[i] * s)
MILL, LORAIN, LODI, WILM, TOLL, NR, MF, KV, RS, ONT, ASH, SEV, CTR, MRP, TAP = "Jeffersonville steel mill (already planned)", "Republic Steel's idle mill, Lorain", "Commerce Park 71, Lodi", "North Nelson Avenue, Wilmington", "Tolliver Fields, Wilmington", "North Royalton 118 acres", "Mason Farm, Lebanon", "Kingsview Drive, Lebanon", "Rickenbacker South Industrial Rail Park", "Ontario Commerce Park, Mansfield", "58.64 acre site, Ashland", "5669 Greenwich Road, Seville", "350 Center Street, Seville", "Mason Research Park North", "220 Tappan Drive North, Mansfield"
add("Lake iron plant", LORAIN, MILL, "iron briquettes in open-top boxes with a cover", tri(lambda i: per(iron_t[i])), "heavy", "steel coil going north", S["iron"])
for a, s in ((CTR, .45), (RS, .25), (MF, .30)): add("Scrap yards at the ports", a, MILL, "steel scrap in open-top boxes", split(more, s), "heavy", "steel coil going out", S["scrap"])
add("Steel users' park", MILL, LODI, "steel coil for tube, racks and frames", tri(lambda i: per(park_t[i])), "heavy", "iron and scrap going south", S["park"])
add("Car plant and its parts makers", SEV, WILM, "car parts, 53 ft boxes", parts, "light", "empty parts racks (not counted), drinks and food going north", S["car"], ft=53)
add("Import warehouses at both ends", RS, NR, "imported goods off the train, still in their sea boxes", imp["Cleveland"], "ordinary", "3 in 10 come back with export goods, the rest empty", S["import"])
add("Import warehouses at both ends", RS, MRP, "imported goods off the train, still in their sea boxes", imp["Cincinnati"], "ordinary", "3 in 10 come back with export goods, the rest empty", S["import"])
add("Farm goods in the boxes going back", ASH, RS, "soybeans, lumber and other exports", tri(lambda i: imp["Cleveland"][i] * BACK[i]), "heavy", "it is the way back for imports", S["export"])
add("Farm goods in the boxes going back", MF, RS, "soybeans and other exports", tri(lambda i: imp["Cincinnati"][i] * BACK[i]), "heavy", "it is the way back for imports", S["export"])
for k, b in (("N", NR), ("C", RS)):
    add("Food and drinks campus", TOLL, b, "bottled water and soft drinks", drink[k], "heavy", "car parts going south" if k == "N" else "imports going south", S["drink"])
    add("Food and drinks campus", TOLL, b, "packaged food and household goods", food[k], "ordinary", "car parts going south" if k == "N" else "imports going south", S["food"])
for c, a in (("Cleveland", NR), ("Columbus South", RS), ("Cincinnati", MRP)): add("Recycled paper mill", a, ONT, "old cardboard in bales", tri(lambda i, c=c: per(take[i] * city[c] / cs, 22)), "ordinary", "rolls of new board, 3 in 10", S["paper"])
for b in (NR, MRP): add("Recycled paper mill", ONT, b, "rolls of board to box plants", tri(lambda i: per(take[i] * .9 * .35 / 2, 25)), "ordinary", "old cardboard", S["paper"])
add("Four makers of bulky goods", TAP, RS, "heating units, furniture, roofing: far sales go on by train, the rest to Columbus", tri(lambda i: PL[i] * (far[i] + COLUMBUS / US)), "light", "imports going out from Rickenbacker", S["maker"], ft=53)
add("Four makers of bulky goods", TAP, MRP, "the same goods, for Cincinnati and Dayton", tri(lambda i: PL[i] * SOUTH / US), "light", "the other two plants' goods", S["maker"], ft=53)
add("Four makers of bulky goods", KV, NR, "the same goods, for Cleveland and Akron", tri(lambda i: PL[i] * NORTH / US), "light", "the other two plants' goods", S["maker"], ft=53)
add("Four makers of bulky goods", KV, RS, "the same goods, for Columbus", tri(lambda i: PL[i] * COLUMBUS / US), "light", "imports going out from Rickenbacker", S["maker"], ft=53)
add("Data center gear", "SoftBank's plant, Lordstown", "Intel and data centers, New Albany", "server racks, power and cooling units", (5, 20, 60), "light", "none found: it comes back empty", S["gear"], ft=53)

print("\nEVERY NEW FLOW: boxes a day (low, likely, high), miles on the first line + loop, road miles, saving against a truck")
kept = [x for x in flows if x["save"] >= 0]; lost = [x for x in flows if x["save"] < 0]
for x in flows: print(f"  {'' if x in kept else 'FAILS '}{x['project']:36s} {x['n'][0]:4.0f} {x['n'][1]:4.0f} {x['n'][2]:4.0f}  {x['f']:4.0f} + {x['l']:3.0f}, road {x['road']:4.0f}, {x['save']:+4.0%}  {x['a'].split(',')[0][:26]} > {x['b'].split(',')[0][:26]}: {x['what'][:40]}")
R["flows_that_fail_the_truck_test"] = [f"{x['a']} to {x['b']}: {x['what']}, {x['n'][1]:.0f} a day" for x in lost]

# ---------------------------------------------------------------- 4. the two totals
print("\nBY PROJECT"); P = {}
for x in kept:
    p = P.setdefault(x["project"], dict(boxes=[0, 0, 0], trips=[0, 0, 0]))
    for i in range(3): p["boxes"][i] += x["n"][i]; p["trips"][i] += x["n"][i] * x["f"] / AVG
for k, p in sorted(P.items(), key=lambda z: -z[1]["boxes"][1]): print(f"  {k:36s} {p['boxes'][1]:5.0f} ({p['boxes'][0]:.0f} to {p['boxes'][2]:.0f})   average trips on I-71 {p['trips'][1]:5.0f}")
R["projects"] = {k: dict(boxes=[round(v) for v in p["boxes"]], i71_average_trips=[round(v) for v in p["trips"]]) for k, p in P.items()}
NEW = tri(lambda i: sum(p["boxes"][i] for p in P.values())); NEWT = tri(lambda i: sum(p["trips"][i] for p in P.values()))
print("\nTHE TWO TOTALS"); say("new_boxes", NEW, "a day"); say("new_i71_trips", NEWT, "average trips on I-71")
lo, hi = SHEET["freight_in_sight"]["low"], SHEET["freight_in_sight"]["high"]
TOT = say("all_boxes", (lo + NEW[0], BASE + NEW[1], hi + NEW[2]), "boxes a day, on the lead's count of what is in sight"); TT = say("all_i71_trips", (R["in_sight_i71_trips"] * lo / BASE + NEWT[0], R["in_sight_i71_trips"] + NEWT[1], R["in_sight_i71_trips"] * hi / BASE + NEWT[2]), f"average trips on I-71; it pays back at {NEED:,} (a port at both doors), {NEED_YARDS:,} with truck legs")
say("all_boxes_strict", STRICT + NEW[1], "boxes a day, likely, with the washers and the long way round taken out"); say("all_i71_trips_strict", strict_trips + NEWT[1], "average trips on I-71, likely, the same way")
say("short_of_5000", 5000 - TOT[1], "boxes a day, likely"); say("share_of_payback", TT[1] / NEED * 100, "% of what I-71 needs"); UPKEEP, BUILT = 814, SHEET["i71_built_musd"]["value"]                  # boxes a day that pay I-71's upkeep, a port at both doors: work/lead/money5/money5.txt
say("times_upkeep", TT[1] / UPKEEP, "times I-71's upkeep (814 a day)")
paid = (TT[1] - UPKEEP) / (NEED - UPKEEP); say("share_of_track_paid_pct", 100 * paid, f"% of I-71's ${BUILT:,.0f} million that the likely freight could pay back, so about ${BUILT * paid:,.0f} million; the public would carry about ${BUILT * (1 - paid):,.0f} million. Rough: the lead runs the money")
MILLFED = ("Lake iron plant", "Scrap yards at the ports", "Steel users' park"); hang = groups["steel mill"] + sum(P[k]["boxes"][1] for k in MILLFED)
say("hang_on_the_mill", (hang, 100 * hang / TOT[1], sum(P[k]["boxes"][1] for k in MILLFED) / NEW[1] * 100), "boxes a day that vanish without the steel mill; % of everything; % of what is new")

print("\nHOW BIG A SHARE OF THE MARKET EACH ONE NEEDS (likely)")
STEEL_US = J("work/factory-planner/mega_out.json")["us_steel_use_mt"] * 1e6          # tons a year: work/factory-planner/mega.py
CARS_US = 16.2e6                                                     # sold in 2025: https://www.nada.org/nada/nada-headlines/december-2025-market-beat-new-light-vehicle-sales-totaled-162-million-units (search text)
served = (NORTH + COLUMBUS) / US; beans = P["Farm goods in the boxes going back"]["boxes"][1] * BOX_T * DAYS / (258e6 * 60 / 2000)
SHARE = {"Lake iron plant": f"one buyer: {iron_t[1] / IRON:.0%} of the iron the mill eats", "Scrap yards at the ports": f"{(more[1] + have) * BOX_T * DAYS / 65e6:.1%} of US scrap, with the {have:.0f} boxes already counted", "Steel users' park": f"{park_t[1] / STEEL_US:.1%} of the steel the US uses",
         "Car plant and its parts makers": f"{300e3 / CARS_US:.1%} of US car and light truck sales", "Import warehouses at both ends": f"{sum(v[1] for v in imp.values()) * DAYS * 2 / 28079201:.1%} of US box imports", "Food and drinks campus": f"{DR[1] * served:.1%} of US bottled water and soft drinks, {FD[1] * served:.2%} of food and household goods",
         "Recycled paper mill": f"{take[1] / 33e6:.1%} of US old cardboard", "Four makers of bulky goods": "1 to 3% each (guess)", "Data center gear": "not known", "Farm goods in the boxes going back": f"{beans:.0%} of Ohio's soybeans"}
for k, v in SHARE.items(): print(f"  {k}: {v}")
R["share_of_us_market"] = SHARE
say("iron_train", (per(iron_t[1], 100), 100 / per(iron_t[1], 100)), "rail cars a day at 100 tons a car (guess); working days between 100-car trains"); say("pratt_share_of_ohio_old_boxes_pct", 425e3 / OCC * 100, "% if its 425,000 tons a year were all Ohio's")

print("\nWHAT THE NEW FLOWS LEAN ON")
one = [x for x in kept if test(x["f"], x["l"], x["road"], x["kind"], 1) < 0]; say("lost_if_a_truck_does_one_end", (sum(x["n"][1] for x in one), sum(x["n"][1] * x["f"] for x in one) / AVG), "boxes a day, average trips on I-71, dearer than a truck if a truck has to do one end")
long53 = [x for x in kept if x["ft"] == 53]; short = [x for x in long53 if cheaper(x["f"] + x["l"], light=True, road_ratio=(x["f"] + x["l"]) / x["road"]) < 0]
say("needs_the_53_ft_box", (sum(x["n"][1] for x in long53), sum(x["n"][1] for x in short)), "boxes a day ride in 53 ft boxes; of those, dearer than a truck if only 40 ft boxes can be moved")
LEG = next(m for a, b, m in LOOP if {a, b} == {"Cleveland", "Elyria-Lorain"}); say("loop_leg_to_lorain", (LEG, LEG * BUILT / FIRST), "miles of the loop the iron plant needs built early, and $ million at I-71's price a mile (guess), before its 8 mile spur")

print("\nLOOKED AT AND LEFT OUT (boxes a day, first-line miles)")
SALT = (547181 + 594859 + 955483) / 3; salt = per(SALT * 2 * .40 * .25); f_s = miles("Cleveland", "Columbus South")[0]
say("road_salt", (salt, salt * f_s / AVG, 100 * test(f_s, 0, road("North end", "Rickenbacker"), "heavy", 1)), "boxes a day, average trips on I-71, % cheaper than a truck with one truck leg from the lakefront: the state highway agency spread 699,174 tons a year in 2016 to 2018 (https://www.daytondailynews.com/local/cities-counties-ready-for-weekend-snow-get-budget-help-from-milder-winters/F2GHUK5XTBG5TPOW3L5HQ7UAV4/, search text), towns as much again, 40% from Columbus south, a quarter rides (guesses). Cleveland's mine is not on the line")
f_t, l_t = miles((FIRST, 0.0), place(ONT)); trash = 1020735.61 * .60 / 25 / DAYS; pel = 1.5e6 * 1.1023 * .47 / 27 / DAYS; alu = 650e3 * 1.1023 / 25 / DAYS
say("trash", (trash, trash * f_t / AVG), "boxes a day, average trips on I-71: 60% (guess) of the 1,020,736 tons Cuyahoga's trash stations sent out in 2025 (Ohio EPA, opened), 25 tons a box (guess), to a recovery plant at Mansfield. Comes back empty, and Columbus shut its trash burner in 1994")
say("pellets", (pel, 0), "boxes a day, average trips on I-71: a 1.5 million tonne plant in Belmont County (guess), 47% sold abroad (US share in 2024, search text). A truck to Mingo Junction, then the state-owned line: none of it touches I-71")
say("aluminum", (alu, alu * (far[1] + .15)), "boxes a day from a mill the size of the new one in Mississippi (650,000 tonnes, search text); the part with both ends on the line, if 15% is sold in Ohio (guess)")
say("one_national_plant", 90 * (far[1] + (NORTH + COLUMBUS + SOUTH) / US), "boxes a day on the line from a plant that ships 90 truckloads a day to the whole country")
say("likely_with_trash_and_pellets", (TOT[1] + trash + pel, TT[1] + trash * f_t / AVG), "boxes a day, average trips on I-71: still short")

print("\nWHAT IT WOULD TAKE")
HALF = .50                                                           # share of Ohio's import boxes coming through Rickenbacker: a stretch, guess. work/sea-line/ finds 283 sea boxes a day on the New Jersey lane now
half = [(NEAR["Cleveland"], miles("Columbus South", "Cleveland")[0], SH[1]), (NEAR["Cincinnati"], miles("Columbus South", "Cincinnati")[0], SH[1]), (NEAR["Mansfield"], miles("Columbus South", "Mansfield")[0], 0)]
sb = sum(n * EACH / DAYS * (HALF - s) for n, _, s in half) * (1 + BACK[1]); st = sum(n * EACH / DAYS * (HALF - s) * f for n, f, s in half) * (1 + BACK[1]) / AVG
say("half_the_imports_adds", (sb, st), "boxes a day, average trips on I-71: half of the import boxes for the people near the north end, Mansfield and the south end, 3 in 10 going back full")
coil = sum(x["n"] for x in base if "coil" in x["what"] and x["group"] == "steel mill"); ct = trips([x for x in base if "coil" in x["what"] and x["group"] == "steel mill"])
full_iron, full_scrap = per(IRON) - per(iron_t[1]), per(SCRAP * .30) - have - more[1]; m_iron = [x for x in flows if x["project"] == "Lake iron plant"][0]["f"]; m_scrap = sum(x["n"][1] * x["f"] for x in flows if x["project"].startswith("Scrap")) / max(1e-9, more[1])
more_coil = coil * .70 / .40 - coil - P["Steel users' park"]["boxes"][1]          # the park's coil is already inside the 70%
mb = more_coil + full_iron + full_scrap; mt = more_coil * ct / coil + full_iron * m_iron / AVG + full_scrap * m_scrap / AVG
say("mill_at_its_top_adds", (mb, mt), "boxes a day, average trips: 70% of its coil by box (now 40%), 30% of its scrap, all its iron. 70% and 30% are the planner's high guesses")
BOTH = say("with_both", (TOT[1] + sb + mb, TT[1] + st + mt, 100 * (TT[1] + st + mt) / NEED), "boxes a day, average trips on I-71, % of what I-71 needs")
say("box_miles_needed", NEED * AVG, "box-miles a day on I-71 to pay it back"); say("end_to_end_boxes_needed", (NEED - TT[1]) * AVG / FIRST, "more boxes a day riding end to end, 227 miles, on top of the likely case")
D = lambda legs, leg, empty: sorted((1 - (s * FIRST + p + legs * leg) / (2.5 / (1 - empty) * road("South end", "North end"))) for _, s, p, _ in DRAWS)[len(DRAWS) // 2]
say("trucks_passing_through", tuple(round(100 * D(2, 133, e)) for e in (.167, .33)), "% cheaper than a truck for a box that needs a swap yard at both ends of I-71 ($133 a leg, work/inventor), if trucks run 1/6 or 1/3 empty. About 10,000 tractor-trailers a day use rural I-71")

print("\nDOES THE CAR COME BACK FULL? Box-miles a day on I-71, likely, north and south, new flows and the mill's own")
def heading(x):
    q = lambda s: 1e3 if s in HUBSITE else STOP[AT_STOP.get(s, s)] if AT_STOP.get(s, s) in STOP else where(*SITE[s][:2])[0]
    return q(x["b"]) - q(x["a"])
rows = [(x["n"][1] * x["f"], heading(x) > 0, x["kind"] == "heavy" and ("steel" in x["what"] or "iron" in x["what"])) for x in kept] + [(x["n"] * x["f"], heading(x) > 0, True) for x in base if x["group"] == "steel mill" and x["a"] in STOP and x["b"] in STOP]
for name, steel in (("steel_boxes", True), ("closed_boxes", False)):
    u, d = (sum(m for m, n, k in rows if k == steel and n == up) for up in (True, False)); say(name + "_north_south_empty_pct", (u, d, 100 * abs(u - d) / (2 * max(u, d))), "north, south, % of car-miles that run empty")

print("\nTHE TRAIN YARD AT RICKENBACKER"); spare = (410000 - 335607) / DAYS
lifts = 2 * sum(v[1] for v in imp.values()) + 2 * PL[1] * far[1]; say("yard_spare_lifts", spare, "a working day: 410,000 a year of room after the next two stages, less 335,607 in 2025 (Norfolk Southern, opened)"); say("yard_lifts_needed", lifts, "a working day, likely: two for each box"); say("yard_lifts_in_the_stretch_case", (lifts + 2 * sb / (1 + BACK[1]), (lifts + 2 * sb / (1 + BACK[1])) / spare), "a working day if half of Ohio's import boxes came this way; times the spare room")

# ---------------------------------------------------------------- 5. people, power, water, money
print("\nWHAT THE PROJECTS NEED (likely; low and high in sites.geojson)")
CAP = [  # project, main site, more sites, workers, MW, water million gallons a day, cost $ million, what stops it, where the numbers come from
    ("Lake iron plant", LORAIN, [], (160, 200, 350), (17, 24, 40), (1, 2, 4), (1000, 1300, 2200), "A railroad. If the mill gets a main-line track, a 100-car train every day and a half may do this job for less. It also needs the steel mill, 24 miles of the loop, an ore dock and gas at Lorain, and an owner who today wants a steelmaker there", "workers and $1 billion: Toledo, https://www.yahoo.com/news/gov-dewine-officials-praise-cleveland-040100102.html (opened); 72 kWh a metric ton is the best on record (Midrex, search text); water and the rest guess"),
    ("Scrap yards at the ports", CTR, [RS, MF], (80, 150, 250), (8, 15, 25), (.05, .1, .2), (90, 150, 250), "Ohio's own steel mills, which used 7.8 million tons of scrap in 2014 (search text) and will bid for it", "guess"),
    ("Steel users' park", LODI, [SEV], (150, 600, 1200), (10, 30, 60), (.1, .3, .6), (250, 700, 1300), "The steel mill must come first, and tube makers must choose to come", "tube mill: Nucor, search text; the rest guess. The park lists 20 MW today and room for 200 more"),
    ("Car plant and its parts makers", WILM, [SEV], (3500, 6000, 9000), (40, 70, 120), (.5, 1, 2), (2000, 2900, 4500), "A car maker willing to come. Wilmington's neighbors are in court over data centers (https://www.wyso.org/news/2026-07-24/federal-judge-wilmington-has-to-redo-key-steps-to-consider-amazon-data-center-proposal, opened). 501 acres is tight: Mazda and Toyota took 2,400 (search text)", "300,000 cars, $2.311 billion, up to 4,000 jobs: https://pressroom.toyota.com/10-things-to-know-about-mazda-toyota-manufacturing/ (opened); parts makers, power, water guess"),
    ("Import warehouses at both ends", NR, [MRP, RS], (400, 1000, 1500), (4, 8, 15), (.05, .1, .2), (150, 250, 450), "Cleveland and Cincinnati have train yards of their own (https://dam.assets.ohio.gov/image/upload/rail.ohio.gov/publications/intermodal/Ohio-Intermodal-Rail-Terminals.pdf, search text), and Rickenbacker has room for only so much more", "guess"),
    ("Food and drinks campus", TOLL, [NR, RS], (900, 2100, 3500), (15, 38, 70), (1, 2.5, 5), (500, 1160, 2000), "Water is bottled close to the buyer. Niagara opened a $141 million plant across the river in Kentucky this fall (https://www.foodprocessing.com/business-of-food-beverage/capital-spending/news/55414067/niagara-bottling-opens-141-million-facility-in-northern-kentucky, search text)", "drinks plant $160 million and 70 jobs: https://www.governor.ny.gov/news/governor-hochul-announces-niagara-bottling-selects-new-york-state-new-160-million (search text); food guess"),
    ("Recycled paper mill", ONT, [NR, RS, MRP], (120, 220, 350), (14, 25, 40), (.8, 1.5, 3), (300, 500, 800), "Pratt's mill at Wapakoneta already takes about 425,000 tons a year (https://www.voith.com/corp-en/news-room/press-releases-111793.html, search text)", "$500 million: Pratt, https://www.waste360.com/paper/a-new-paper-mill-in-ohio (search text); the rest guess"),
    ("Four makers of bulky goods", TAP, [KV], (1500, 3600, 6000), (15, 40, 80), (.2, .5, 1), (500, 1000, 1800), "Most of what they make leaves Ohio by road, so the line is no reason to come", "guess"),
    ("Data center gear", "SoftBank's plant, Lordstown", [], (500, 1000, 2000), (0, 0, 0), (0, 0, 0), (0, 0, 0), "The gear may go out of state (guess)", "plant standing today; boxes and workers guess"),
    ("Farm goods in the boxes going back", ASH, [MF], (20, 40, 80), (.5, 1, 2), (0, 0, 0), (15, 30, 60), "Barges and grain trains are cheaper where they run (guess), and trade fights", "guess")]
need = {n: say(n, tri(lambda i, j=j: sum(c[j][i] for c in CAP)), u) for n, j, u in (("workers", 3, "people"), ("power_mw", 4, "MW"), ("water_mgd", 5, "million gallons a day"), ("cost_musd", 6, "$ million"))}
LEFT = 3351 - 2539; PLAN = 16000 + 2700 + 9000 + 2400; say("power_left_mw", LEFT, "MW from four reactors with one down, after the mill, the chips and the line"); say("workers_with_the_plan", need["workers"][1] + PLAN, "people, with chips, steel, reactors and 9,000 more at Whirlpool")
OUT = 5882400 - 5673500; say("share_of_unemployed_pct", 100 * (need["workers"][1] + PLAN) / OUT, f"% of the {OUT:,} Ohioans out of work in June 2026 (https://www.bls.gov/EAG/eag.oh.htm, search text)")

# ---------------------------------------------------------------- 6. files
with open(os.path.join(H, "flows.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow("site,from,to,what,boxes_low,boxes_likely,boxes_high,first_line_miles,loop_miles,road_miles,city_ends,weight_class,back_haul,project,box_ft,cheaper_than_truck_pct,source".split(","))
    for x in kept: w.writerow([x["a"] if "already planned" not in x["a"] else x["b"], x["a"], x["b"], x["what"]] + [round(v, 1) for v in x["n"]] + [round(x["f"], 1), round(x["l"], 1), x["road"], x["legs"], x["kind"], x["back"], x["project"], x["ft"], round(100 * x["save"]), x["src"]])
work = {n: dict(jobs=j, mw=m, water=wt, cost=c, share=SHARE[n], stops=st_, src=sr) for n, _, _, j, m, wt, c, st_, sr in CAP}; home = {n: m for n, m, *_ in CAP}; planner = {}
for q in J("work/factory-planner/sites.geojson")["features"]:
    if q["properties"].get("layer") == "new site": planner[tuple(round(v, 2) for v in q["geometry"]["coordinates"])] = q["properties"]
SP = SHEET["spur_musd_per_mile"]; SPUR = [spur(s) for s in SITE if any(s in (x["a"], x["b"]) for x in kept)]; say("spurs", (sum(SPUR), sum(SPUR) * SP["value"]), "miles for all the sites, $ million before bridges (work/line-engineer/costs.py)")
feats, g = [], lambda v: dict(zip(("low", "likely", "high"), (round(z, 1) for z in v)))
for s, (lon, lat, ac, who, link, _) in SITE.items():
    mine = [x for x in kept if s in (x["a"], x["b"])]
    if s in (MILL, "Intel and data centers, New Albany") or not mine: continue
    pj = sorted({x["project"] for x in mine}, key=lambda n: (home[n] != s, n)); own = [n for n in pj if home[n] == s]; p, off = where(lon, lat); q = planner.get((round(lon, 2), round(lat, 2)), {}); tot3 = lambda k: g(tri(lambda i: sum(work[n][k][i] for n in own))) if own else None
    feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": {"name": s, "project": "; ".join(pj), "main_site_of": "; ".join(own) or None, "acres": ac, "who_lists_it": who, "listing": link, "miles_off_the_line": HUBSITE[s][1] if s in HUBSITE else round(off, 1), "spur_miles": round(spur(s), 1), "spur_cost_musd_before_bridges": g(tuple(spur(s) * SP[k] for k in ("low", "value", "high"))), "stop": "loop, " + HUBSITE[s][0] if s in HUBSITE else f"first line, {p:.0f} miles from the south end",
        "boxes_out": g(tri(lambda i: sum(x["n"][i] for x in mine if x["a"] == s))), "boxes_in": g(tri(lambda i: sum(x["n"][i] for x in mine if x["b"] == s))), "line_miles": [{"other_end": x["b"] if x["a"] == s else x["a"], "way": "out" if x["a"] == s else "in", "what": x["what"], "first_line": round(x["f"]), "loop_and_spur": round(x["l"])} for x in mine],
        "power_mw": tot3("mw"), "water_mgd": tot3("water"), "jobs": tot3("jobs"), "cost_musd": tot3("cost"), "listing_says_power": q.get("power"), "listing_says_water": q.get("water_sewer"), "workers_within_45_min": q.get("workers_45min"),
        "first_boxes_year": {"low": 2039, "likely": 2046, "high": 2055} if s in HUBSITE else {"low": 2034, "likely": 2039, "high": 2044}, "share_of_us_market": {n: work[n]["share"] for n in pj}, "most_likely_to_stop_it": {n: work[n]["stops"] for n in pj}, "sources": {n: work[n]["src"] for n in pj}, "status": "idea on paper; nobody has agreed"}})
json.dump({"type": "FeatureCollection", "about": "Ideas on paper, not shippers. Boxes are for a 300-day year. A box shows once as out and once as in, so don't add the two. Power, water, jobs and cost sit on each project's main site only. Years follow the line's own dates in spec/numbers.json.", "features": feats}, open(os.path.join(H, "sites.geojson"), "w", encoding="utf-8"), indent=1)
R["flows_kept"], R["sites"] = len(kept), len(feats)
json.dump(R, open(os.path.join(H, "mega5000.json"), "w", encoding="utf-8"), indent=1)
print(f"\nwrote flows.csv ({len(kept)} flows), sites.geojson ({len(feats)} points), mega5000.json")
