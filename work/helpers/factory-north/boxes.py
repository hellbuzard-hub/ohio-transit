"""Factory-north helper: turn what named plants make into 40 ft boxes a day between hubs.

Run from anywhere:  python3 work/helpers/factory-north/boxes.py
Needs only Python 3. Reads spec/numbers.json, sim/swarm.c and map/geo.json. Writes flows.csv, left_out.csv and
numbers.json beside itself. Changes nothing else.

The rule used here
  boxes a day = amount a year x share that runs between the two hubs / amount that fits in one box / 300 days
  A flow is "sourced" only if the amount AND both ends are on a page that was opened. Anything else is "guess".
  The columns amount_proof and route_proof show which half is proven.
  Every guess has a low, likely and high. low boxes = low amount x low share / high load, and the other way round.
  A flow is left out (left_out.csv) if it is loose bulk, if its far end is unknown or outside Ohio, or if the line
  is so far round that a truck is cheaper: line miles / road miles above truck cost / swarm cost in sim/costs_result.txt.
"""
import csv
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
DAYS = 300                                   # working days a year, as sim/costs.py uses
SHEET = json.load(open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8"))
MAX_TONS = min(29, (SHEET["box_full_lb"]["value"] - SHEET["box_empty_lb"]["value"]) / 2000)  # short tons in one box
NEAR_MI = 5                                  # guess: a plant this close to the line can have its own port

# ---- pages that were opened (date read, what the page says) ----
CLF = "https://www.clevelandcliffs.com/investors/sec-filings/all-sec-filings/content/0000764065-26-000058/clf2025formars.pdf"
CLF_COL = "https://www.clevelandcliffs.com/operations/steelmaking/columbus"
CLF_MAN = "https://www.clevelandcliffs.com/operations/steelmaking/mansfield-works"
CLF_COS = "https://www.clevelandcliffs.com/operations/steelmaking/coshocton-works"
CLF_HBI = "https://www.clevelandcliffs.com/operations/steelmaking/toledo-dr-plant"
WHR = "https://www.whirlpoolcorp.com/fair-trade"
WHR_NEW = "https://www.cleveland19.com/2026/04/10/whirlpool-open-new-factory-perrysburg/?outputType=amp"
WHR_ASM = "https://www.assemblymag.com/articles/100025-whirlpool-expands-us-manufacturing-as-ohio-plants-anchor-past-present-and-future-growth"
WHR_DC = "https://www.freightwaves.com/news/whirlpool-selects-kenco-to-run-dc"
FORD_24 = "https://www.fromtheroad.ford.com/us/en/articles/2024/ford-expands-north-american-f-series-production.html"
FORD_25 = "https://www.fromtheroad.ford.com/us/en/articles/2025/ford-reinvests-trucks-hybrids-affordable-electric-vehicles.html"
TIRE = "https://www.moderntiredealer.com/suppliers/news/55377424/goodyear-whats-left-after-fayetteville"
SOLAR = "https://firstsolar.com/Technology/Manufacturing"
ULTIUM = "https://www.just-auto.com/newsletters/ultium-cells-to-restart-production-at-ohio-battery-plant"
ILLUM = "https://www.blackridgeresearch.com/news-releases/illuminate-usa-reaches-10-gw-solar-panel-production-milestone-in-the-us"
JSW = "https://www.aist.org/jsw-steel-usa-mingo-junction-rolls-first-fully-degassed-slab"
GALV = "https://www.galvinfo.com/wp-content/uploads/sites/8/2022/07/North-American-HD-EG-Lines-In-Lb-2022-07-06.xlsx_.pdf"  # read with pdftotext -table
NOT_OPENED = "search summary only - page not opened"

MT = 1.10231                                 # short tons in one metric ton
# Cliffs' US blast-furnace steel capacity in million short tons (2025 annual report table): the guess for where iron goes
BF = {"Burns Harbor": 5.1, "Cleveland": 3.5, "Indiana Harbor": 5.2, "Middletown": 2.7}

# Each flow: amount a year (low, likely, high), share (low, likely, high), load in one box (low, likely, high).
# kind "tons": load is short tons a box. kind "pieces": load is pieces a box and piece_lb checks the weight.
# ends: (name, longitude, latitude) typed from memory = guess, good to a mile or two.
FLOWS = [
    dict(frm="Cleveland", to="Columbus South", shipper="Cleveland-Cliffs",
         plant="Cleveland Works to Cleveland-Cliffs Columbus (galvanizing line in Columbus and Obetz)",
         what="cold-rolled steel coil to be galvanized", kind="tons",
         per_year=(300e3, 400e3 * 1.10231, 400e3 * 1.10231), amount_proof="sourced",
         amount_note="the Columbus line can coat 400 thousand metric tons a year: GalvInfo table of July 2022. That is a ceiling and four years old",
         share=(.2, .5, 1), share_note="share from Cleveland: guess. factory-south gives the other half to Middletown so the two rows together fill the line",
         load=(18, 25, 29), load_note="one coil a box: guess. same as factory-south",
         route_proof="guess", route_note="Cliffs says Columbus coats cold-rolled coil from other Cliffs plants. It does not name Cleveland",
         sources=[CLF_COL, GALV, CLF], status="Both run. 2025 annual report (filed 2026): Cleveland can make 3.5 million tons of raw steel a year and Columbus is a coating plant. Union contracts at both run out in 2026",
         ends=[("Cleveland Works", -81.672, 41.473), ("Cliffs Columbus", -82.951, 39.900)], count=True),
    dict(frm="Sandusky-Norwalk", to="Columbus South", shipper="Whirlpool",
         plant="Clyde washer plant to Whirlpool Columbus distribution center (Rickenbacker West)",
         what="washing machines", kind="pieces", piece_lb=150,
         per_year=(4e6, 4e6, 4e6), amount_proof="sourced",
         amount_note="more than 4 million washers a year: Whirlpool page read December 2026",
         share=(.05, .10, .20), share_note="share sent to the Columbus center: guess",
         load=(80, 100, 120), load_note="washers in one box: guess",
         route_proof="guess", route_note="The Columbus center is on a 2008 page. No page says Clyde ships to it or that it is open in 2026",
         sources=[WHR, WHR_ASM, WHR_DC], status="Clyde runs. 300 million dollars for Clyde and Marion (Assembly magazine May 1 2026)",
         ends=[("Whirlpool Clyde", -82.975, 41.307), ("Whirlpool Columbus center", -82.94, 39.83)], count=True,
         also=f"All of Clyde's washers together would fill about {4e6 / 100 / DAYS:.0f} boxes a day"),
    dict(frm="Findlay", to="Columbus South", shipper="Whirlpool",
         plant="Findlay dishwasher plant to Whirlpool Columbus distribution center (Rickenbacker West)",
         what="dishwashers", kind="pieces", piece_lb=90,
         per_year=(2e6, 3e6, 4e6), amount_proof="guess", amount_note="dishwashers a year: guess. No page gives it",
         share=(.05, .10, .20), share_note="share sent to the Columbus center: guess",
         load=(120, 150, 180), load_note="dishwashers in one box: guess",
         route_proof="guess", route_note="The Columbus center is on a 2008 page. No page says Findlay ships to it or that it is open in 2026",
         sources=[WHR, WHR_DC], status="Findlay runs (Whirlpool page read December 2026)",
         ends=[("Whirlpool Findlay", -83.649, 41.092), ("Whirlpool Columbus center", -82.94, 39.83)], count=True),
    dict(frm="Toledo", to="Findlay", shipper="Whirlpool",
         plant="new parts plant in Perrysburg to Findlay dishwasher plant",
         what="appliance parts", kind="boxes",
         per_year=(3 * DAYS, 8 * DAYS, 15 * DAYS), amount_proof="guess",
         amount_note="3 to 15 boxes a day from a plant of 100 to 150 jobs: guess",
         share=(1, 1, 1), share_note="", load=(1, 1, 1), load_note="",
         route_proof="sourced", route_note="WTVG April 10 2026: parts will be sent to other facilities in Findlay and Marion",
         sources=[WHR_NEW], status="NOT OPEN YET. Announced April 10 2026. 60 million dollars. No opening date given",
         ends=[("Whirlpool Perrysburg", -83.64, 41.52), ("Whirlpool Findlay", -83.649, 41.092)], count=True),
    dict(frm="Cincinnati", to="Elyria-Lorain", shipper="Ford",
         plant="Sharonville Transmission Plant to Ohio Assembly Plant (Avon Lake)",
         what="truck transmissions", kind="pieces", piece_lb=400,
         per_year=(80e3, 130e3, 180e3), amount_proof="guess",
         amount_note="trucks and vans built a year at Ohio Assembly: guess. Ford gives only 200000 Super Duty in half of 2024 for Kentucky and Ohio together",
         share=(.5, .8, 1), share_note="share that gets a Sharonville transmission: guess",
         load=(40, 60, 90), load_note="transmissions in one box: guess",
         route_proof="guess", route_note="Ford says Sharonville supports Super Duty production. It does not name Ohio Assembly",
         sources=[FORD_24, FORD_25], status="Ohio Assembly runs. Electric van for 2026 was dropped. Gas and hybrid van starts 2029 (Ford December 15 2025)",
         ends=[("Ford Sharonville", -84.41, 39.27), ("Ford Ohio Assembly", -82.06, 41.497)], count=True),
    # ---- found but NOT counted ----
    dict(frm="Toledo", to="Cleveland", shipper="Cleveland-Cliffs", plant="Toledo direct reduction plant to Cleveland Works",
         what="iron briquettes (loose bulk)", kind="tons",
         per_year=(1.6e6 * MT,) * 3, amount_proof="sourced", amount_note="1.6 million metric tons made in 2025: annual report",
         share=(BF["Cleveland"] / sum(BF.values()),) * 3, share_note="Cleveland's share of Cliffs' US blast-furnace steel: guess for the split",
         load=(MAX_TONS,) * 3, load_note="full box", route_proof="guess",
         route_note="Cliffs says the iron goes to its own furnaces and to others. It names no plant",
         sources=[CLF, CLF_HBI], status="Runs", ends=[], count=False,
         why="Loose bulk like stone and coal: needs open-top or tipping boxes. Split between mills not published"),
    dict(frm="Toledo", to="Middletown", shipper="Cleveland-Cliffs", plant="Toledo direct reduction plant to Middletown Works",
         what="iron briquettes (loose bulk)", kind="tons",
         per_year=(1.6e6 * MT,) * 3, amount_proof="sourced", amount_note="1.6 million metric tons made in 2025: annual report",
         share=(BF["Middletown"] / sum(BF.values()),) * 3, share_note="Middletown's share of Cliffs' US blast-furnace steel: guess for the split",
         load=(MAX_TONS,) * 3, load_note="full box", route_proof="guess",
         route_note="Cliffs says the iron goes to its own furnaces and to others. It names no plant",
         sources=[CLF, CLF_HBI], status="Runs", ends=[], count=False,
         why="Loose bulk like stone and coal: needs open-top or tipping boxes. Split between mills not published"),
    dict(frm="Lordstown", to="Cleveland", shipper="Cleveland-Cliffs", plant="Warren coke plant to Cleveland Works",
         what="furnace coke (loose bulk)", kind="tons",
         per_year=(.5e6,) * 3, amount_proof="sourced", amount_note="0.5 million tons a year capacity: annual report",
         share=(1,) * 3, share_note="all to Cleveland: guess", load=(MAX_TONS,) * 3, load_note="full box",
         route_proof="guess", route_note="No page says which furnace the coke feeds",
         sources=[CLF], status="Runs", ends=[], count=False, why="Loose bulk like coal. Where it goes is not published"),
    dict(frm="Mansfield", to="Coshocton", shipper="Cleveland-Cliffs", plant="Mansfield Works to Coshocton Works",
         what="stainless steel coil (hot bands) for finishing", kind="tons",
         per_year=(.5e6 * .8,) * 3, amount_proof="guess", amount_note="0.5 million tons a year capacity (annual report) x 80% use (guess)",
         share=(.05, .2, .4), share_note="share finished at Coshocton: guess", load=(18, 22, 29), load_note="one coil a box: guess",
         route_proof="guess", route_note="Mansfield makes hot bands and Coshocton finishes stainless. No page links the two",
         sources=[CLF, CLF_MAN, CLF_COS], status="Both run. New 150 million dollar line at Coshocton",
         ends=[("Mansfield Works", -82.53, 40.77), ("Coshocton Works", -81.88, 40.25)], count=True),
    dict(frm="Mingo Junction", to="unknown", shipper="JSW Steel USA", plant="Mingo Junction mill",
         what="hot-rolled steel coil", kind="tons",
         per_year=(60e3 * 4,) * 3, amount_proof="guess", amount_note="60000 tons sold in one quarter of 2025 x 4: " + NOT_OPENED + " (Argus refused)",
         share=(1,) * 3, share_note="all of it", load=(18, 22, 29), load_note="one coil a box: guess",
         route_proof="guess", route_note="No page names an Ohio buyer. Slabs go to JSW in Texas (search summary only)",
         sources=[JSW], status="Runs. First degassed slab rolled July 2026", ends=[], count=False, why="Where the coil goes was not found"),
    dict(frm="Findlay", to="unknown", shipper="Goodyear (Cooper Tire)", plant="Findlay tire plant",
         what="car and light truck tires", kind="pieces", piece_lb=30,
         per_year=(23e3 * DAYS,) * 3, amount_proof="sourced", amount_note="up to 23000 tires a day at full capacity: Modern Tire Dealer May 13 2026",
         share=(1,) * 3, share_note="all of it", load=(700, 900, 1100), load_note="tires in one box: guess",
         route_proof="guess", route_note="No page says where the tires go", sources=[TIRE], status="Runs", ends=[], count=False,
         why="Where the tires go was not found"),
    dict(frm="Toledo", to="unknown", shipper="First Solar", plant="three factories in Perrysburg and Lake Township",
         what="solar panels", kind="pieces", piece_lb=80,
         per_year=(7e9 / 450,) * 3, amount_proof="guess", amount_note="about 7 GW a year in Ohio (" + NOT_OPENED + ") / 450 W a panel (guess)",
         share=(1,) * 3, share_note="all of it", load=(400, 500, 600), load_note="panels in one box: guess",
         route_proof="guess", route_note="Panels go to solar farms. No hub named", sources=[SOLAR], status="Runs: three Ohio factories on the company page",
         ends=[], count=False, why="Goes to solar farms and not to hubs"),
    dict(frm="Lordstown", to="out of state", shipper="Ultium Cells (GM and LG)", plant="Warren battery cell plant",
         what="battery cells", kind="tons",
         per_year=(35e6 * 4.5 / 907,) * 3, amount_proof="guess", amount_note="35 GWh a year capacity (just-auto August 14 2026) x 4.5 kg a kWh (guess)",
         share=(1,) * 3, share_note="all of it", load=(18, 22, 29), load_note="guess",
         route_proof="guess", route_note="The page names no plant. GM builds no cars in Ohio (guess)", sources=[ULTIUM],
         status="Shut January to August 2026. Restart planned August 2026. December state not confirmed", ends=[], count=False,
         why="Cells leave Ohio. Plant stood still for seven months of 2026"),
    dict(frm="Newark", to="unknown", shipper="Illuminate USA", plant="Pataskala solar panel plant",
         what="solar panels", kind="pieces", piece_lb=75,
         per_year=(5e9 / (10e9 / 18.5e6),) * 3, amount_proof="sourced", amount_note="5 GW a year. 18.5 million panels made 10 GW so 540 W a panel: Blackridge October 30 2026",
         share=(1,) * 3, share_note="all of it", load=(500, 620, 700), load_note="panels in one box: guess",
         route_proof="guess", route_note="Panels go to roofs and solar farms across the US", sources=[ILLUM], status="Runs. Eight lines", ends=[], count=False,
         why="No hub at the far end. Plant is about 4 miles off the line (guess)"),
    dict(frm="Cleveland", to="unknown", shipper="Port of Cleveland", plant="container dock (ships to Antwerp)",
         what="mixed goods in boxes", kind="boxes",
         per_year=(10e3 / 2,) * 3, amount_proof="guess", amount_note="just under 10000 twenty-foot boxes in 2022: " + NOT_OPENED,
         share=(1,) * 3, share_note="", load=(1,) * 3, load_note="", route_proof="guess", route_note="Inland ends not found",
         sources=[], status="Runs (2026 ship lists seen in search)", ends=[], count=False, why="Old count. Inland ends not found"),
]


def boxes(f):
    """(low, likely, high) boxes a day for one flow."""
    a, s, l = f["per_year"], f["share"], f["load"]
    return tuple(a[i] * s[i] / l[j] / DAYS for i, j in ((0, 2), (1, 1), (2, 0)))


def tons_in_box(f):
    """heaviest load this flow puts in one box, short tons"""
    if f["kind"] == "tons":
        return max(f["load"])
    if f["kind"] == "pieces":
        return max(f["load"]) * f["piece_lb"] / 2000
    return 0


def how(f, b):
    n = lambda x: f"{x:.0f}" if x >= 10 else f"{x:g}"
    if f["kind"] == "boxes":
        return f"{f['amount_note']} = {b[1]:.1f}. ROUTE {f['route_proof']}: {f['route_note']}"
    unit = "tons" if f["kind"] == "tons" else "pieces"
    return (f"{n(f['per_year'][1])} {unit} a year ({f['amount_note']}) x {f['share'][1]:.0%} ({f['share_note']}) / "
            f"{n(f['load'][1])} {unit} a box ({f['load_note']}) / {DAYS} days = {b[1]:.1f}. ROUTE {f['route_proof']}: {f['route_note']}")


# ---- hubs and legs, read from the traffic model so the names match it exactly ----
C = open(os.path.join(ROOT, "sim", "swarm.c"), encoding="utf-8").read()
HUBS = re.findall(r'"([^"]+)"', re.search(r"HUB\[HUBS\]\s*=\s*\{(.*?)\};", C, re.S).group(1))
LEGS = [(int(a), int(b), float(m)) for a, b, m in
        re.findall(r"\{(\d+),\s*(\d+),\s*([\d.]+)\}", re.search(r"LEG\[LEGS\]\s*=\s*\{(.*?)\};", C, re.S).group(1))]
D = [[0 if i == j else 1e9 for j in range(len(HUBS))] for i in range(len(HUBS))]
for a, b, m in LEGS:
    D[a][b] = D[b][a] = m
for k in range(len(HUBS)):
    for i in range(len(HUBS)):
        for j in range(len(HUBS)):
            D[i][j] = min(D[i][j], D[i][k] + D[k][j])
line_mi = lambda a, b: D[HUBS.index(a)][HUBS.index(b)]

# ---- how far a plant is from the line as drawn in map/geo.json (a rough map, so rough miles) ----
GEO = json.load(open(os.path.join(ROOT, "map", "geo.json"), encoding="utf-8"))
xy = lambda lon, lat: (lon * 69.17 * math.cos(math.radians(40.4)), lat * 69.05)
SEGS = [(xy(*p), xy(*q)) for k, v in GEO["lines"].items() if "points" in v for p, q in zip(v["points"], v["points"][1:])]


def off_line(lon, lat):
    px, py = xy(lon, lat)
    best = 1e9
    for (ax, ay), (bx, by) in SEGS:
        t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        best = min(best, math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)))
    return best


def ends_text(f):
    far = [f"{name} is about {off_line(lon, lat):.0f} miles off the line" for name, lon, lat in f["ends"] if off_line(lon, lat) > NEAR_MI]
    return ("NEEDS A SPUR OR A TRUCK LEG: " + " and ".join(far)) if far else f"both ends within {NEAR_MI} miles of the line"


# ---- the long way round: the line is a ring, so some pairs are much farther by line than by road ----
COSTS = open(os.path.join(ROOT, "sim", "costs_result.txt"), encoding="utf-8").read()
TRUCK = float(re.search(r"^\s*truck\s+\$\s*(\d+)", COSTS, re.M).group(1))            # dollars a box, 138 miles
SWARM = float(re.search(r"^\s*swarm, electric\s+\$\s*(\d+)", COSTS, re.M).group(1))  # same trip on the line, electric
MAX_ROUND = TRUCK / SWARM   # rough: the swarm may run this many times the truck's miles before it costs more
ROAD = 1.2                  # guess: road miles = straight-line miles x 1.2


def road_mi(f):
    (_, a, b), (_, c, d) = f["ends"]
    (x1, y1), (x2, y2) = xy(a, b), xy(c, d)
    return ROAD * math.hypot(x2 - x1, y2 - y1)


def long_way(f):
    """text if the line is too far round for this flow, else empty"""
    if len(f["ends"]) != 2 or f["to"] not in HUBS:
        return ""
    r = line_mi(f["frm"], f["to"]) / road_mi(f)
    return (f"The line is {line_mi(f['frm'], f['to']):.0f} miles and the road about {road_mi(f):.0f} (guess): {r:.1f} times as far. "
            f"Past {MAX_ROUND:.2f} times a truck is cheaper (sim/costs_result.txt)") if r > MAX_ROUND else ""


HEAD = ["from", "to", "boxes_per_day", "what", "source", "shipper", "plant", "basis", "how_counted",
        "amount_proof", "route_proof", "low", "high", "line_miles", "road_miles_guess", "ends", "status_december_2026"]


def row(f):
    b = boxes(f)
    assert tons_in_box(f) <= MAX_TONS + 1e-9, (f["plant"], tons_in_box(f))
    basis = "sourced" if f["amount_proof"] == f["route_proof"] == "sourced" else "guess"
    miles = f"{line_mi(f['frm'], f['to']):.0f}" if f["to"] in HUBS else ""
    r = [f["frm"], f["to"], f"{b[1]:.1f}", f["what"], " | ".join(f["sources"]) or NOT_OPENED, f["shipper"], f["plant"], basis,
         how(f, b), f["amount_proof"], f["route_proof"], f"{b[0]:.1f}", f"{b[2]:.1f}", miles,
         f"{road_mi(f):.0f}" if len(f["ends"]) == 2 else "",
         ends_text(f) if f["ends"] else "not measured", f["status"]]
    assert not any("," in x for x in r), [x for x in r if "," in x]  # no commas, so a plain split on commas reads the file
    return r


def write(name, rows, head):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(rows)


if __name__ == "__main__":
    for f in FLOWS:  # a flow that only works the long way round is left out, with the sum as the reason
        if f["count"] and long_way(f):
            f["count"], f["why"], f["grp"] = False, long_way(f) + (". " + f["also"] if f.get("also") else ""), "the long way round"
    on = [f for f in FLOWS if f["count"] and ends_text(f).startswith("both")]       # both ends near the line
    off = [f for f in FLOWS if f["count"] and not ends_text(f).startswith("both")]  # one end needs a spur or a truck
    left = [f for f in FLOWS if not f["count"]]
    write("flows.csv", [row(f) for f in on], HEAD)
    write("off_line.csv", [row(f) for f in off], HEAD)
    write("left_out.csv", [row(f) + [f["why"]] for f in left], HEAD + ["why_left_out"])

    # ---- proof: read the files back and test the three "done when" lines ----
    read = lambda name: list(csv.reader(open(os.path.join(HERE, name), encoding="utf-8")))
    total = {}
    for name in ("flows.csv", "off_line.csv"):
        head, rows = read(name)[0], read(name)[1:]
        assert head[:9] == ["from", "to", "boxes_per_day", "what", "source", "shipper", "plant", "basis", "how_counted"]
        bad = [r[:2] for r in rows if r[0] not in HUBS or r[1] not in HUBS]
        assert not bad, bad
        print(f"{name}: columns OK: {','.join(head[:9])}")
        print(f"{name}: hub names OK: {len(rows)} of {len(rows)} rows use names from sim/swarm.c")
        for r in rows:
            print(f"  {r[0]:10s} to {r[1]:14s} {float(r[2]):5.1f} a day ({float(r[11]):.1f} to {float(r[12]):.1f})  {r[7]:5s} amount {r[9]:7s} route {r[10]:7s} line {r[13]:>3s} mi road {r[14]:>3s}  {r[5]}: {r[3]}")
            print(f"      {r[15]}")
        total[name] = {k: sum(float(r[2]) for r in rows if r[7] == k) for k in ("sourced", "guess")}
        total[name]["low"] = sum(float(r[11]) for r in rows)
        total[name]["high"] = sum(float(r[12]) for r in rows)
        total[name]["rows"] = len(rows)
    print(f"box weight OK: no box over {MAX_TONS:g} tons, {DAYS} working days a year\n")
    a, b = total["flows.csv"], total["off_line.csv"]
    print(f"ON THE LINE (flows.csv): SOURCED {a['sourced']:.1f} boxes a day | GUESS {a['guess']:.1f} boxes a day (low {a['low']:.1f}, high {a['high']:.1f})")
    print(f"ONE END OFF THE LINE (off_line.csv): SOURCED {b['sourced']:.1f} boxes a day | GUESS {b['guess']:.1f} boxes a day (low {b['low']:.1f}, high {b['high']:.1f})")
    both = a["sourced"] + a["guess"] + b["sourced"] + b["guess"]
    print(f"BOTH FILES: SOURCED {a['sourced'] + b['sourced']:.1f} | GUESS {a['guess'] + b['guess']:.1f} = {100 * both / SHEET['targets']['named_boxes']['value']:.0f}% of the 1000 a day target")

    grp = lambda f: f.get("grp") or ("loose bulk" if "bulk" in f["what"] else "far end unknown or outside Ohio")
    out = sum(boxes(f)[1] for f in left)
    print(f"\nFOUND BUT NOT COUNTED (left_out.csv): {out:.0f} boxes a day if it all rode in boxes")
    for g in ("loose bulk", "the long way round", "far end unknown or outside Ohio"):
        print(f"  {g}: {sum(boxes(f)[1] for f in left if grp(f) == g):.0f} boxes a day")
        for f in left:
            if grp(f) == g:
                print(f"    {f['frm']:16s} to {f['to']:14s} {boxes(f)[1]:6.1f}  {f['shipper']}: {f['what']}. {f['why']}")

    src = "work/helpers/factory-north/"
    json.dump({
        "about": "Factory-north helper, December 25 2026. No change to spec/numbers.json is proposed. These are the eleven north hubs only, "
                 "for the factory-planner to add to the south. Written by boxes.py.",
        "north_boxes_sourced": {"value": round(a["sourced"] + b["sourced"], 1), "unit": "boxes a day",
                                "why": "no flow has both its amount and both its ends on a page that was opened", "source": src + "boxes.py"},
        "north_boxes_guess_on_line": {"value": round(a["guess"], 1), "low": round(a["low"], 1), "high": round(a["high"], 1), "unit": "boxes a day",
                                      "why": f"{a['rows']} flow with both ends within {NEAR_MI} miles of the line; its plant is not open yet", "source": src + "flows.csv"},
        "north_boxes_guess_one_end_off_line": {"value": round(b["guess"], 1), "low": round(b["low"], 1), "high": round(b["high"], 1), "unit": "boxes a day",
                                               "why": f"{b['rows']} flows where one plant is 8 to 9 miles from the line as drawn", "source": src + "off_line.csv"},
        "north_boxes_found_not_counted": {"value": round(out), "unit": "boxes a day if boxed",
                                          "why": "loose bulk, the long way round, or far end unknown or outside Ohio", "source": src + "left_out.csv"},
    }, open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8"), indent=2)
