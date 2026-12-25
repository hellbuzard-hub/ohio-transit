"""Boxes a day from named shippers at the nine southern hubs.

Run: python3 work/helpers/factory-south/flows.py        Needs nothing but Python 3.
Writes flows.csv, off_line.csv and plants.csv beside this file, then prints the totals and the checks.

The sum for every row:
    boxes a day = amount a year x share that runs on this hub pair / amount one box carries / 300 days
300 working days is what sim/costs.py uses. One box carries no more than 29 tons.

A row is "sourced" only when all three parts stand on a page that was opened:
    1. the amount a year, 2. both ends of the trip, 3. what one box carries (or the 29 ton cap).
Anything else is "guess". Every guess has a low, a likely and a high.

flows.csv   = both ends are named sites within about 6 miles of the line. The traffic model may read it as is.
off_line.csv = one end is far from the line, or is not a named site. Do not count these without a spur or a new leg.
"""
import csv
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
DAYS = 300        # working days a year, as in sim/costs.py
MAX_TONS = 29     # most cargo in one box, tons (2,000 lb each)

# ---------------------------------------------------------------- facts: every one from a page that was opened
F = {
    "anna_engines":     (1_180_000, "engines a year, capacity", "https://hondanews.com/releases/digital-factbook-north-america-manufacturing"),
    "marysville_cars":  (220_000, "cars a year, capacity", "https://hondanews.com/releases/digital-factbook-north-america-manufacturing"),
    "east_liberty_cars": (240_000, "cars a year, capacity", "https://hondanews.com/releases/digital-factbook-north-america-manufacturing"),
    "new_honda_cars":   (240_000, "cars a year, planned for 2029", "https://global.honda/en/newsroom/news/2026/c261110beng.html"),
    "middletown_steel": (3_000_000, "net tons of raw steel a year", "https://www.steelorbis.com/steel-news/latest-news/cleveland-cliffs-to-invest-1-billion-in-middletown-works-blast-furnace-upgrade-with-doe-backing-1472656.htm"),
    "rick_lifts":       (250_000, "lifts a year, capacity today", "https://www.progressiverailroading.com/intermodal/article/Intermodal-The-positives-keep-coming-for-container-traffic--78099"),
    "rick_lifts_next":  (410_000, "lifts a year, capacity when the work is done", "https://www.progressiverailroading.com/intermodal/article/Intermodal-The-positives-keep-coming-for-container-traffic--78099"),
    "fury":             (150, "aircraft a year, capacity", "https://www.militarytimes.com/industry/techwatch/2026/07/28/first-anduril-yfq-44a-rolls-off-production-line-for-us-cca-program/"),
    "barrel_gal":       (31, "US gallons in a beer barrel", "https://www.law.cornell.edu/cfr/text/27/25.11"),
    "fuyao_sets":       (4_000_000, "car sets of glass a year, capacity in 2016", "https://prnewswire.com/news-releases/fuyao-glass-america-celebrates-grand-opening-of-worlds-largest-automotive-glass-facility-300341075.html"),
}
f = lambda k: F[k][0]

# ---------------------------------------------------------------- guesses: low, likely, high. None has a page behind it.
G = {
    "cliffs_columbus_tons": (300_000, 450_000, 500_000),  # tons a year coated at Cliffs Columbus. 450,000 is remembered from the old owner's fact sheet, not opened
    "from_middletown":      (.25, .5, 1.0),               # share of those coils that come from Middletown. Cliffs only says "other Cleveland-Cliffs facilities"
    "coil_tons_box":        (18, 22, 29),                 # one steel coil in a box on a cradle. Same guess as work/helpers/factory-north, so the two rows add up
    "pg_loads_day":         (80, 150, 300),               # truckloads of finished goods leaving P&G Lima a day. No public number was found
    "pg_to_union":          (.05, .2, .4),                # share of those that go to P&G's Union warehouse by Dayton
    "loads_per_box":        (1, 1, 1),                    # one truckload of bottled detergent fills one 40 ft box (the floor fills before 29 tons)
    "honda_running":        (.6, .85, 1.0),               # share of capacity the two Ohio car plants really build
    "engines_box":          (36, 48, 72),                 # engines in one box, on racks
    "hybrid_lb_car":        (40, 70, 120),                # lb of battery cells in one hybrid car
    "rick_used":            (.4, .7, 1.0),                # share of the rail yard's capacity in use. No volume is published
    "rick_40ft":            (.3, .5, .7),                 # share of lifts that are 40 ft boxes. The 53 ft kind does not fit the car
    "rick_to_hubs":         (.05, .2, .4),                # share that goes to or from one of our other hubs, not a warehouse near the yard
    "ab_barrels":           (4e6, 6e6, 9e6),              # barrels a year brewed in Columbus. "Capable of 10 million" was seen in a search summary only
    "beer_lb_gal":          (8.3, 8.4, 8.6),              # weight of beer, close to water. Cans, bottles and pallets are left out
}
RICK_SPLIT = {"Dayton": .35, "Columbus North": .30, "Cincinnati": .15, "Springfield": .10, "Middletown": .10}  # guess
AB_SPLIT = {"Cleveland": .07, "Cincinnati": .07, "Dayton": .027, "Toledo": .02}   # guess: each city's share of the brewery's beer


def tri(amount, share, per_box):
    """(low, likely, high) boxes a day. Low uses the low amount, low share and fullest box. High is the other way round."""
    return tuple(a * s / p / DAYS for a, s, p in ((amount[0], share[0], per_box[2]), (amount[1], share[1], per_box[1]), (amount[2], share[2], per_box[0])))


same = lambda x: (x, x, x)
mul = lambda a, b: tuple(x * y for x, y in zip(a, b))
ROWS = []


def row(frm, to, what, shipper, plant, boxes, source, how, proven, guessed, on_line, where, status,
        amount_ok=False, route_ok=False, load_ok=False):
    ROWS.append(dict(frm=frm, to=to, what=what, shipper=shipper, plant=plant, boxes=boxes, source=source, how=how,
                     proven=proven, guessed=guessed, on_line=on_line, where=where, status=status,
                     basis="sourced" if (amount_ok and route_ok and load_ok) else "guess"))


# 1. Steel coil, Cliffs Middletown to Cliffs Columbus
assert max(G["coil_tons_box"]) <= MAX_TONS
row("Middletown", "Columbus South", "cold-rolled steel coil, one coil in a box", "Cleveland-Cliffs", "Middletown Works to Cliffs Columbus coating line",
    tri(G["cliffs_columbus_tons"], G["from_middletown"], G["coil_tons_box"]),
    "https://www.clevelandcliffs.com/operations/steelmaking/columbus (proves the coils come from other Cliffs plants; tons and the Middletown share: guess)",
    "450,000 tons a year coated at Columbus (guess) x 0.5 from Middletown (guess) / 22 tons a box (guess) / 300 days",
    "Columbus coats cold-rolled coils 'supplied by other Cleveland-Cliffs facilities'. Middletown makes cold-rolled coil and about 3 million tons of raw steel a year.",
    "Tons coated at Columbus. That Middletown is the plant that sends them. That a coil rides in a box (today coils ride flat cars and flatbed trucks). Factory-north gives the other half of the same 450,000 tons to Cleveland: the two shares must add to 1.",
    True, "Both plants about 2 to 4 miles from the line (guess). Each needs its own port.",
    "Both open. Middletown: $1 billion furnace rebuild to 2030, mill keeps running (August 24, 2026).")

# 2. Detergent, P&G Lima to P&G's Union warehouse by Dayton
row("Lima", "Dayton", "bottled laundry soap and softener (Tide, Gain, Downy)", "Procter & Gamble", "Lima plant to P&G Union distribution center",
    tuple(a * s / b for a, s, b in zip(G["pg_loads_day"], G["pg_to_union"], G["loads_per_box"])),   # loads are per day already
    "https://local12.com/news/local/procter-gamble-501-million-expansion-ohio-plant-add-120-jobs-lima-fabric-care-employment (proves what Lima makes; loads and route: guess)",
    "150 truckloads a day out of Lima (guess) x 0.2 to the Union warehouse (guess) x 1 box a truckload (guess). Already per day, so 300 days is not used",
    "Lima makes Tide, Gain and Downy; $501 million expansion done June 2026, shipping room up 40%. P&G built the Union warehouse 'to serve its Midwest customers' (2014).",
    "How much Lima ships. That any of it goes to Union. The Union warehouse was not re-checked for 2026.",
    True, "Lima plant about 2 miles from I-75, Union warehouse about 5 miles west of I-75 (guess). Each needs a spur.",
    "Lima open and just expanded (June 2026).")

# 3. Honda engines, Anna to the two Ohio car plants. Route proven, far end is not on the line.
cars = f("marysville_cars") + f("east_liberty_cars")
row("Sidney-Anna", "Columbus North", "car engines on racks, one for each car built", "Honda", "Anna Engine Plant to Marysville and East Liberty Auto Plants",
    tri(mul(same(cars), G["honda_running"]), same(1), G["engines_box"]),
    "https://hondanews.com/releases/digital-factbook-north-america-manufacturing ; https://www.automotivemanufacturingsolutions.com/editors-pick/hondas-ohio-anna-engine-plant-turns-40-with-ev-ambitions/646435",
    "(220,000 + 240,000 cars a year, capacity) x 0.85 really built (guess) / 48 engines a box (guess) / 300 days",
    "Capacity of both car plants. Anna's engines go in Accord, CR-V, Integra and MDX, and those are the cars the two plants build.",
    "How many cars are really built. Engines in a box.",
    False, "NOT ON THE LINE. The car plants are about 34 and 40 miles from the Columbus North hub (guess). By road Anna to Marysville is about 45 miles (guess); by our line it is 38 + 26 + 44 + 16 = 124 miles (sim/swarm.c) plus that truck trip.",
    "All open. A third car plant, 240,000 a year, opens between them in 2029 (November 9, 2026).", amount_ok=True, route_ok=True)

# 4. Hybrid battery cells, L-H Battery to Honda's car plants
row("Jeffersonville", "Columbus North", "hybrid car battery cells", "L-H Battery (Honda and LG)", "Jeffersonville plant to Marysville and East Liberty Auto Plants",
    tri(mul(mul(same(cars), G["honda_running"]), tuple(x / 2000 for x in G["hybrid_lb_car"])), same(1), same(MAX_TONS)),
    "https://www.just-auto.com/news/l-h-battery-begins-ess-battery-production-at-its-ohio-plant/ (proves it makes hybrid cells; buyer, amount and route: guess)",
    "460,000 cars x 0.85 (guess) x 70 lb of cells a car (guess) / 2,000 / 29 tons a box / 300 days, as if every car were a hybrid",
    "The plant makes grid-storage cells (since July 2026) and hybrid car cells.",
    "That Honda's Ohio plants take the hybrid cells. Weight of cells in a car.",
    False, "NOT ON THE LINE at the Honda end, as above. The battery plant itself sits about 1 mile from I-71 (guess).",
    "Open. Electric-car plan dropped; grid-storage cells go out through LG Energy Solution Vertech, no Ohio buyer named.")

# 5. Boxes off the train at Rickenbacker, on to our other hubs and back
total = mul(mul(same(f("rick_lifts")), G["rick_used"]), G["rick_40ft"])
for hub, part in RICK_SPLIT.items():
    b = tuple(x * part / 2 for x in tri(total, G["rick_to_hubs"], same(1)))
    for frm, to in (("Columbus South", hub), (hub, "Columbus South")):
        row(frm, to, "40 ft boxes off or onto the train, any goods" + ("" if frm == "Columbus South" else " (many go back empty)"),
            "Norfolk Southern", "Rickenbacker Intermodal Terminal", b,
            F["rick_lifts"][2] + " (proves room for 250,000 lifts a year; use, box size and where they go: guess)",
            f"250,000 lifts a year (capacity) x 0.7 in use (guess) x 0.5 are 40 ft boxes (guess) x 0.2 to our other hubs (guess) x {part} to this hub (guess) / 2 directions / 300 days",
            "Room for 250,000 lifts a year, going to 410,000 (November 2026). A lift is one box on or off a train.",
            "How full the yard is. How many boxes are 40 ft. Where they go.",
            False, "FAR END NOT NAMED. The yard is about 4 miles from the Columbus South hub (guess), but the boxes go to many warehouses, each a truck trip.",
            "Open, being enlarged.")

# 6. Beer, Anheuser-Busch Columbus to wholesalers
tons = tuple(b * f("barrel_gal") * lb / 2000 for b, lb in zip(G["ab_barrels"], G["beer_lb_gal"]))
for hub, part in AB_SPLIT.items():
    row("Columbus North", hub, "beer in cans and bottles", "Anheuser-Busch", "Columbus brewery to the " + hub + " wholesaler",
        tri(tons, (part * .5, part, part * 1.5), same(MAX_TONS)),
        "https://www.ohiomfg.com/our-communities/anheuser-busch-builds-skills-capacity-in-columbus/ (proves the brewery is open and growing; barrels and route: guess)",
        f"6 million barrels a year (guess) x 31 gallons x 8.4 lb (guess) / 2,000 = tons; x {part} to this city (guess) / 29 tons a box / 300 days",
        "The brewery is open; $5 million more in May 2026 for Michelob Ultra. A beer barrel is 31 gallons.",
        "Barrels brewed. Each city's share. Where the wholesaler is.",
        False, "FAR END NOT CHECKED. Brewery about 1 mile from I-71 (guess). Each wholesaler's warehouse would need a port.",
        "Open.")

# ---------------------------------------------------------------- plants: is it open, what does it make, the most it could fill
P = [  # shipper, plant, hub, open in December 2026, what and how much, source, most boxes a day to ALL places (a ceiling, not a flow)
    ("Intel", "Ohio One, New Albany", "Columbus North", "no, not before 2030", "0 chips. First plant finished 2030, running 2030 or 2031; second 2031 and 2032. Site is about 9 miles east of the hub (guess).",
     "https://www.enr.com/articles/60389-intel-delays-completion-of-first-ohio-plant-to-2030 (March 4, 2025). An October 22, 2026 Axios piece would not open; its search summary reports no new delay.", 0),
    ("Anduril", "Arsenal-1, beside Rickenbacker", "Columbus South", "yes, since March 2026", "Fury drone aircraft, room for 150 a year. First one finished July 27, 2026. About 140 workers then. A plane does not ride in a box; parts come from 'multiple vendors', no place or tons given.",
     F["fury"][2] + " ; https://www.wosu.org/2026-07-27/anduril-industries-shows-off-first-ohio-built-autonomous-drone", 0),
    ("Norfolk Southern", "Rickenbacker Intermodal Terminal", "Columbus South", "yes", "Room for 250,000 lifts a year, 410,000 when the work is done. Real volume is not published.",
     F["rick_lifts"][2], f("rick_lifts") / DAYS),
    ("Honda", "Anna Engine Plant", "Sidney-Anna", "yes", "1,180,000 engines a year, capacity. Being retooled for a new hybrid engine.",
     F["anna_engines"][2], f("anna_engines") / G["engines_box"][1] / DAYS),
    ("Honda", "Marysville and East Liberty Auto Plants", "none: about 34 and 40 miles off the line (guess)", "yes", "220,000 and 240,000 cars a year, capacity. A third plant, 240,000, in 2029.",
     F["marysville_cars"][2] + " ; " + F["new_honda_cars"][2], None),
    ("L-H Battery (Honda and LG)", "Jeffersonville", "Jeffersonville", "yes", "Grid-storage cells since July 2026, and hybrid car cells. Output not public. Buyers out of state or not named.",
     "https://www.just-auto.com/news/l-h-battery-begins-ess-battery-production-at-its-ohio-plant/ (July 6, 2026)", None),
    ("Cleveland-Cliffs", "Middletown Works", "Middletown", "yes", "About 3,000,000 net tons of raw steel a year. Ore, coke and stone coming in are loose bulk and do not fit a box.",
     F["middletown_steel"][2] + " (August 24, 2026)", f("middletown_steel") / MAX_TONS / DAYS),
    ("Cleveland-Cliffs", "Columbus coating line", "Columbus South", "yes", "Coats cold-rolled coils from other Cliffs plants. Tons not published on its page.",
     "https://www.clevelandcliffs.com/operations/steelmaking/columbus", None),
    ("GE Aerospace", "Evendale", "Cincinnati", "yes", "Jet engines. 11,000 workers across Ohio. No tons or engine count found. New $350 million engine plant at Washington Court House, about 9 miles from the Jeffersonville hub (guess), early 2030s.",
     "https://www.airframer.com/news/release/ge-aerospace-to-invest-350-million-in-new-southwest-ohio-facility", None),
    ("Procter & Gamble", "Lima", "Lima", "yes", "Tide, Gain, Downy. $501 million expansion done June 2026, shipping room up 40%. Output not public.",
     "https://local12.com/news/local/procter-gamble-501-million-expansion-ohio-plant-add-120-jobs-lima-fabric-care-employment", None),
    ("Procter & Gamble", "Union distribution center", "Dayton", "not re-checked", "1 million sq ft planned in 2014 'to serve its Midwest customers'. Which plants feed it is not stated.",
     "https://www.wvxu.org/post/pg-building-distribution-center-montgomery-county (May 15, 2014)", None),
    ("Anheuser-Busch", "Columbus brewery", "Columbus North", "yes", "Beer. $5 million more in May 2026. Barrels a year not on any page that opened.",
     "https://www.ohiomfg.com/our-communities/anheuser-busch-builds-skills-capacity-in-columbus/ (May 15, 2026)", None),
    ("International, now Roshel", "Springfield Assembly", "Springfield", "no: truck work was due to end September 30, 2026", "Sale to Roshel was due to close October 2, 2026, with 1,341 jobs cut (reported August 6, 2026). Roshel has not said when it starts. Count 0.",
     "https://www.freightwaves.com/news/truck-manufacturer-exits-ohio-location-eliminates-1341-jobs (August 6, 2026)", 0),
    ("Fuyao Glass America", "Moraine", "Dayton", "not re-checked", "Car glass, 4,000,000 car sets a year in 2016. Buyers include GM, Ford and Honda; which plants is not stated.",
     F["fuyao_sets"][2] + " (October 7, 2016)", None),
    ("Ford", "Lima Engine and Sharonville Transmission", "Lima, Cincinnati", "not checked", "Could not find engines or gearboxes a year, or which plants get them.", "none found", None),
]

# ---------------------------------------------------------------- write the files
HEAD = ["from", "to", "boxes_per_day", "what", "source", "shipper", "plant", "basis", "how_counted",
        "boxes_low", "boxes_high", "proven", "guessed", "where_the_ends_are", "status_dec_2026"]


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(HEAD)
        for r in rows:
            lo, mid, hi = r["boxes"]
            w.writerow([r["frm"], r["to"], f"{mid:.1f}", r["what"], r["source"], r["shipper"], r["plant"], r["basis"], r["how"],
                        f"{lo:.1f}", f"{hi:.1f}", r["proven"], r["guessed"], r["where"], r["status"]])


on = [r for r in ROWS if r["on_line"]]
off = [r for r in ROWS if not r["on_line"]]
write("flows.csv", on)
write("off_line.csv", off)
with open(os.path.join(HERE, "plants.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["shipper", "plant", "hub", "open_dec_2026", "what_and_how_much", "source", "most_boxes_per_day_to_all_places"])
    for p in P:
        w.writerow(list(p[:6]) + ["" if p[6] is None else f"{p[6]:.0f}"])

# ---------------------------------------------------------------- checks and totals
hubs = re.search(r'HUB\[HUBS\]\s*=\s*\{(.*?)\};', open(os.path.join(ROOT, "sim", "swarm.c"), encoding="utf-8").read(), re.S)
HUBS = re.findall(r'"([^"]+)"', hubs.group(1))
SOUTH = ["Columbus North", "Columbus South", "Jeffersonville", "Cincinnati", "Middletown", "Dayton", "Springfield", "Sidney-Anna", "Lima"]


def tot(rows, basis, i=1):
    return sum(r["boxes"][i] for r in rows if r["basis"] == basis)


if __name__ == "__main__":
    print("BOXES A DAY, NINE SOUTHERN HUBS (300 working days, no more than 29 tons a box)\n")
    for label, rows in (("flows.csv: both ends are named sites near the line", on), ("off_line.csv: one end is off the line or not named", off)):
        print(label)
        for r in rows:
            lo, mid, hi = r["boxes"]
            print(f"  {r['frm']:15s} -> {r['to']:15s} {mid:6.1f}  ({lo:5.1f} to {hi:6.1f})  {r['basis']:7s} {r['shipper']}: {r['what'][:44]}")
        print()
    for name, rows in (("flows.csv", on), ("off_line.csv", off)):
        for fr in csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8")):
            assert fr["from"] in HUBS and fr["to"] in HUBS, (name, fr["from"], fr["to"])
            assert fr["basis"] in ("sourced", "guess")
            assert fr["from"] in SOUTH or fr["to"] in SOUTH
    first = next(csv.reader(open(os.path.join(HERE, "flows.csv"), encoding="utf-8")))
    assert first[:9] == ["from", "to", "boxes_per_day", "what", "source", "shipper", "plant", "basis", "how_counted"]
    print(f"CHECK columns: PASS, flows.csv starts with {','.join(first[:9])}")
    print(f"CHECK hub names: PASS, all {len(on) + len(off)} rows use names from the {len(HUBS)} in sim/swarm.c")
    heaviest = max(max(G["coil_tons_box"]), MAX_TONS, 22 * max(G["loads_per_box"]))   # coil, beer and cells at the cap, one 22 ton truckload
    assert heaviest <= MAX_TONS
    print(f"CHECK box weight: PASS, the heaviest box in any row is {heaviest} tons, the cap is {MAX_TONS}")
    print()
    print(f"TOTAL on the line (flows.csv):   sourced {tot(on, 'sourced'):6.1f} boxes a day   guess {tot(on, 'guess'):6.1f} boxes a day (low {tot(on, 'guess', 0):.0f}, high {tot(on, 'guess', 2):.0f} if every guess is low or high at once)")
    print(f"TOTAL off the line (off_line.csv): sourced {tot(off, 'sourced'):6.1f} boxes a day   guess {tot(off, 'guess'):6.1f} boxes a day (low {tot(off, 'guess', 0):.0f}, high {tot(off, 'guess', 2):.0f})")
    print(f"Target for the whole state is 1,000 a day from named shippers. Proven, hub to hub, from these nine hubs: {tot(on, 'sourced'):.0f}.")
    print()
    print("MOST A PLANT COULD FILL, ALL PLACES, IF EVERY TON RODE IN A BOX (a ceiling, not a flow)")
    for p in P:
        if p[6]:
            print(f"  {p[0]:17s} {p[1]:34s} {p[6]:5.0f} a day")
    hy = [r for r in off if r["shipper"] == "Honda"][0]["boxes"]
    print(f"\nHonda engines, Anna to Marysville and East Liberty: {hy[1]:.0f} boxes a day (low {hy[0]:.0f}, high {hy[2]:.0f}), and {f('new_honda_cars') * G['honda_running'][1] / G['engines_box'][1] / DAYS:.0f} more from 2029. The line misses both car plants.")
