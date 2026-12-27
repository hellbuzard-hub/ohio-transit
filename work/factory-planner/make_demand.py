"""Builds the demand table, adds it up, and says plainly whether 1,000 boxes a day from named shippers is met.

Run: python3 work/factory-planner/make_demand.py        (no internet needed, about 10 seconds)
Writes demand.csv      flows that count: both ends within 5 miles of the line as it was drawn with the loop, and cheaper than a truck.
                       The loop was dropped on December 26, 2026. The last PROOF line on shippers says how much still has track at both ends
       not_counted.csv flows found but left out, with the reason and the sum
A flow is "sourced" only if a page I opened proves BOTH how much moves AND both of its ends. Everything else is "guess".
"""
import csv
import os

import boxable
import breakeven
from line import HUBS, line_miles, people_within

HERE = os.path.dirname(os.path.abspath(__file__))
DAYS = 300                     # shipping days a year, same as sim/costs.py
CLIFFS_COL = "https://www.clevelandcliffs.com/operations/steelmaking/columbus"
CLIFFS_CLE = "https://www.clevelandcliffs.com/operations/steelmaking/cleveland"
CLIFFS_MID = "https://www.clevelandcliffs.com/operations/steelmaking/middletown-works"
GALV = "https://www.galvinfo.com/wp-content/uploads/sites/8/2022/07/North-American-HD-EG-Lines-SI-2022-07-06.xlsx_.pdf"
LIMA = "https://local12.com/news/local/procter-gamble-501-million-expansion-ohio-plant-add-120-jobs-lima-fabric-care-employment"
UNION = "https://www.wvxu.org/post/pg-building-distribution-center-montgomery-county"
AB = "https://www.ohiomfg.com/our-communities/anheuser-busch-builds-skills-capacity-in-columbus/"
LAROSE = "https://www.gray.com/project/house-of-larose"
RUMPKE_YEAR = "https://www.rumpke.com/blog/rrrc-celebrates-one-year-milestone"
RUMPKE_WHERE = "https://www.rumpke.com/blog/columbus-oh-recycling-guide"
FDR = "https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/34/document/general/2025-Facility-Data-Report.pdf"
PEOPLE = "https://www2.census.gov/geo/docs/reference/cenpop2020/tract/CenPop2020_Mean_TR39.txt"
BEER_CROWD = people_within(-81.6341, 41.2841, 30)      # people within 30 miles of the Brecksville beer warehouse, 2020 census

# Each sum gives (low, likely, high) boxes a day. A name ending in (g) in the notes is a guess.
coil = lambda share: tuple(441_000 * run * s / t / DAYS for run, s, t in ((.6, share[0], 25), (.8, share[1], 22), (1.0, share[2], 20)))
soap = (15 * 22 / 29 * .2, 150 * .2 * 22 / 27, 400 * .3 * 22 / 24)
beer = tuple(BEER_CROWD * cases * ab * here * 20.5 / 2000 / t / DAYS for cases, ab, here, t in
             ((6, .25, .5, 29), (8, .36, .8, 27), (9, .45, 1.0, 24)))
paper = tuple(109_533 * t * s / box / DAYS for t, s, box in ((.55, .3, 27), (.7, .6, 25), (.85, .9, 22)))
metal = tuple(170_000 * m * s / box / DAYS for m, s, box in ((.02, .5, 27), (.04, .9, 25), (.06, 1.0, 22)))

FLOWS = [
    dict(amount_proven=False, ends_proven=False, frm="Cleveland", to="Columbus South", sum=coil((.2, .5, .8)), heavy=False, road=140,
         what="cold-rolled steel coil to be coated, one coil in a box",
         source=f"{GALV} (the coating line's rated tons) ; {CLIFFS_COL} (its coils come from other Cliffs plants) ; {CLIFFS_CLE} (Cleveland makes cold-rolled coil)",
         shipper="Cleveland-Cliffs", from_plant="Cleveland Works", to_plant="Columbus Works",
         how="441,000 short tons a year rated (table dated July 2022) x 80% run (g) x 50% from Cleveland (g) / 22 tons a coil (g) / 300 days",
         proven="Both plants are open. Columbus coats coil 'supplied by other Cleveland-Cliffs facilities', and Cleveland makes cold-rolled coil.",
         guessed="That Cleveland is a sender, its share, how hard the line runs, that a coil rides in a box, and that it goes by truck today. If it goes by rail, the saving is not real.",
         note="The mill is 1.4 miles from I-71 mile 247. The traffic model's miles reach about mile 245, but the map drawn today stops at 236. The line has to go all the way."),
    dict(amount_proven=False, ends_proven=False, frm="Middletown", to="Columbus South", sum=coil((.2, .5, .8)), heavy=False, road=92,
         what="cold-rolled steel coil to be coated, one coil in a box",
         source=f"{GALV} ; {CLIFFS_COL} ; {CLIFFS_MID} (Middletown makes cold-rolled coil)",
         shipper="Cleveland-Cliffs", from_plant="Middletown Works", to_plant="Columbus Works",
         how="the other half of the same 441,000 tons: the two shares must add to 1",
         proven="Both plants are open. Middletown makes cold-rolled coil.",
         guessed="That Middletown is a sender, its share, and that the coil goes by truck today.",
         note="Each mill needs its own port. Middletown is 3.7 miles from I-75."),
    dict(amount_proven=False, ends_proven=False, frm="Lima", to="Dayton", sum=soap, heavy=True, road=70,
         what="bottled laundry soap and softener",
         source=f"{LIMA} (what Lima makes) ; {UNION} (the Union warehouse, planned 2014)",
         shipper="Procter & Gamble", from_plant="Lima plant", to_plant="Union distribution center, near Dayton",
         how="150 truckloads a day out of Lima (g) x 20% to Union (g) x 22 tons a truck / 27 tons a box (g)",
         proven="Lima makes Tide, Gain and Downy, with $501 million more invested by June 2026. P&G built the Union warehouse 'to serve its Midwest customers'.",
         guessed="How much Lima ships, and that any of it goes to Union. Union was not re-checked for 2026.",
         note="Lima is 2.2 miles from I-75. Union is 3.8 miles from where the line crosses I-70 near Dayton."),
    dict(amount_proven=False, ends_proven=False, frm="Columbus North", to="Cleveland", sum=beer, heavy=True, road=130,
         what="beer in cans and bottles",
         source=f"{AB} (the brewery, May 2026) ; {LAROSE} (its distributor's Brecksville warehouse) ; {PEOPLE} (people within 30 miles)",
         shipper="Anheuser-Busch", from_plant="Columbus brewery", to_plant="House of LaRose, Brecksville",
         how=f"{BEER_CROWD / 1e6:.1f} million people within 30 miles x 8 cases a person a year (g) x 36% Anheuser-Busch (g) x 80% from Columbus (g) x 20.5 lb a case (g) / 27 tons a box (g)",
         proven="The brewery is open and growing. House of LaRose is the 'Anheuser Busch distributor for the Cleveland and Akron areas', based in Brecksville.",
         guessed="Every number in the sum. Whether the warehouse stays open after its August 2024 sale to Columbus & Delmar Distributing.",
         note="The brewery is 0.5 miles from I-71. Brecksville is 0.6 miles from the Turnpike, 10 miles east of I-71. No track goes there since the loop was dropped, so it takes a truck trip."),
    dict(amount_proven=False, ends_proven=True, frm="Columbus South", to="Sidney-Anna", sum=paper, heavy=True, road=85,
         what="baled paper and cardboard for recycling",
         source=f"{RUMPKE_YEAR} (109,533 paper bales in a year) ; {RUMPKE_WHERE} ('paper mill partners in Wapakoneta, OH, and Maysville, KY')",
         shipper="Rumpke", from_plant="Rumpke Recycling & Resource Center, Columbus", to_plant="Pratt Industries paper mill, Wapakoneta",
         how="109,533 paper bales a year (all buyers) x 0.7 tons a bale (g) x 60% to Wapakoneta (g) / 25 tons a box (g) / 300 days",
         proven="The bales made, and that Wapakoneta is one of two named buyers.",
         guessed="The weight of a bale, and how the paper splits between Wapakoneta and Maysville.",
         note="The line goes 108 miles around by Dayton. The road, US-33, is about 85 (g). It still pays, because bales are heavy."),
    dict(amount_proven=False, ends_proven=False, frm="Columbus South", to="Dayton", sum=metal, heavy=True, road=72,
         what="baled steel and aluminum cans",
         source=f"{RUMPKE_YEAR} (170,000 tons in 2024) ; {RUMPKE_WHERE} ('Steel and aluminum are sent to Dayton, OH, and Muscle Shoals, AL')",
         shipper="Rumpke", from_plant="Rumpke Recycling & Resource Center, Columbus", to_plant="metal buyer in Dayton (not named)",
         how="170,000 tons a year in x 4% metal (g) x 90% to Dayton (g) / 25 tons a box (g) / 300 days",
         proven="The tons that came in, and that metal goes to Dayton.",
         guessed="The metal share and Dayton's share. The Dayton buyer's name.", note=""),
]

W = lambda tons, days=DAYS, t=25: round(tons / t / days, 1)      # loose waste at 25 tons a box (guess)
LEFT = [
    ("Dayton", "Cincinnati", W(380_049), "household and business waste", "Montgomery County", FDR,
     "One end 8.1 miles off, and too short: 57 line miles plus a truck. Official tons: Rumpke's landfill logged 380,049 from Montgomery County in 2025. "
     "The county's own transfer station logged 669,661 to Rumpke. The two do not match.", dict(miles=57, heavy=True, legs=1)),
    ("Cleveland", "Mansfield", W(202_723.91 + 181_837.79), "waste, two Rumpke transfer stations to Noble Road Landfill", "Rumpke", FDR,
     "The landfill is 13 miles off I-71. Official tons (2025): 202,724 and 181,838.", dict(miles=67, heavy=True, legs=1)),
    ("Cleveland", "Elyria-Lorain", W(191_792.90), "waste, Cleveland Ridge Road station to Lorain County II Landfill", "City of Cleveland", FDR,
     "Too short, about 30 line miles, and the landfill is 6.2 miles off. Official tons (2025).", dict(miles=30, heavy=True, legs=1)),
    ("Mansfield", "Mansfield", W(160_116.23), "waste, Medina County to Noble Road Landfill", "Medina County", FDR,
     "Too short: 29 line miles, then 13 by truck. Official tons (2025).", dict(miles=29, heavy=True, legs=1)),
    ("Cincinnati", "Elyria-Lorain", 5.8, "truck transmissions, Sharonville to Ohio Assembly", "Ford",
     "https://www.fromtheroad.ford.com/us/en/articles/2024/ford-expands-north-american-f-series-production.html",
     "Avon Lake is 8 miles off the line, and Ford says these parts normally go to Kentucky Truck Plant, out of state (https://www.at.ford.com/us/en/home/news-media/news/2023/10/strike-impact-sharonville0.html). The boxes a day are factory-north's guess.", dict(miles=267, road=250, legs=1)),
    ("Sidney-Anna", "Columbus North", 27.2, "car engines, Anna to the Marysville and East Liberty car plants", "Honda",
     "https://hondanews.com/releases/digital-factbook-north-america-manufacturing",
     "The car plants are 34 to 40 miles off the line (factory-south, guess). Even a new leg along US-33 would be about 45 miles, too short for engines.",
     dict(miles=45)),
    ("Toledo", "Findlay", 8.0, "washer and dryer parts, Perrysburg to Findlay", "Whirlpool",
     "https://www.cleveland19.com/2026/04/10/whirlpool-open-new-factory-perrysburg/?outputType=amp",
     "Too short, and not open yet.", dict(miles=45)),
    ("Sandusky-Norwalk", "Columbus South", 13.3, "washers, Clyde to Columbus warehouse", "Whirlpool",
     "https://www.whirlpoolcorp.com/fair-trade", "The line goes the long way round, by Cleveland: 199 miles against about 122 by road (guess).",
     dict(miles=199, road=122)),
    ("Findlay", "Columbus South", 6.7, "dishwashers, Findlay to Columbus warehouse", "Whirlpool", "https://www.whirlpoolcorp.com/fair-trade",
     "Long way round, by Dayton: 175 miles against about 114 by road (guess).", dict(miles=175, road=114)),
    ("Mansfield", "Coshocton", 12.1, "stainless coil", "Cleveland-Cliffs", "https://www.clevelandcliffs.com/operations/steelmaking/mansfield-works",
     "Long way round, by Columbus: 140 miles against about 60 by road (guess).", dict(miles=140, road=60, heavy=True)),
    ("Columbus North", "Cincinnati", 4.0, "beer", "Anheuser-Busch",
     "https://spectrumnews1.com/oh/columbus/news/2025/07/10/beer-distributor-west-chester",
     "The far end is gone: the distributor in West Chester agreed to sell in 2025 and let its staff go. Where the beer goes now was not found.", None),
    ("Columbus South", "five hubs", 58.0, "boxes on and off trains", "Norfolk Southern customers",
     "https://www.progressiverailroading.com/intermodal/article/Intermodal-The-positives-keep-coming-for-container-traffic--78099",
     "No page names the customers, the box sizes or the far ends. But this freight already rides in boxes, so it is one of the first places to ask.", None),
    ("Toledo", "Cleveland and Middletown", 76.2, "iron briquettes", "Cleveland-Cliffs", CLIFFS_CLE, "Loose bulk: needs open or tipping boxes.", None),
    ("Lordstown", "Cleveland", 57.5, "furnace coke", "Cleveland-Cliffs", CLIFFS_CLE, "Loose bulk.", None),
    ("several", "unknown", 258.0, "solar panels, JSW coil, tires, battery cells, boxes at the Port of Cleveland", "First Solar, Illuminate, JSW, Goodyear, Ultium, Port of Cleveland",
     "work/helpers/factory-north/left_out.csv", "Far end out of state or not public.", None),
]


def saving(k):
    return breakeven.cheaper(k["miles"], heavy=k.get("heavy", False), legs=k.get("legs", 0), road_ratio=k["miles"] / k.get("road", k["miles"]))


def main():
    rows, tot = [], {"sourced": [0, 0, 0], "guess": [0, 0, 0]}
    for f in FLOWS:
        assert f["frm"] in HUBS and f["to"] in HUBS, (f["frm"], f["to"])
        lo, mid, hi = f["sum"]
        mi = line_miles(f["frm"], f["to"])
        s = saving(dict(miles=mi, heavy=f["heavy"], road=f["road"]))
        assert s > 0, f"{f['frm']} to {f['to']} is dearer than a truck"
        basis = "sourced" if f["amount_proven"] and f["ends_proven"] else "guess"
        for i, v in enumerate((lo, mid, hi)):
            tot[basis][i] += v
        rows.append({"from": f["frm"], "to": f["to"], "boxes_per_day": round(mid, 1), "what": f["what"], "source": f["source"],
                     "shipper": f["shipper"], "plant": f"{f['from_plant']} to {f['to_plant']}", "basis": basis, "boxes_low": round(lo, 1),
                     "boxes_high": round(hi, 1), "amount_proven": f["amount_proven"], "ends_proven": f["ends_proven"], "line_miles": mi, "truck_road_miles_guess": f["road"], "cheaper_than_truck_pct": round(100 * s),
                     "how_counted": f["how"], "proven": f["proven"], "guessed": f["guessed"], "note": f["note"]})
    write("demand.csv", rows)
    left = [{"from": a, "to": b, "boxes_per_day": n, "what": w, "shipper": who, "source": src, "why_not": why,
             "cheaper_than_truck_pct": "" if k is None else round(100 * saving(k))} for a, b, n, w, who, src, why, k in LEFT]
    write("not_counted.csv", left)

    print("DEMAND TABLE (both ends within 5 miles of the line as drawn with the loop, and cheaper than a truck)")
    for r in rows:
        print(f"  {r['from']:15s} to {r['to']:15s} {r['boxes_per_day']:5.1f} a day ({r['boxes_low']} to {r['boxes_high']})  "
              f"{r['line_miles']:3.0f} mi  {r['cheaper_than_truck_pct']:+3d}% vs truck  {r['shipper']}: {r['what']}")
    names = sorted({r["shipper"] for r in rows})
    s, g = tot["sourced"], tot["guess"]
    avg = sum(r["boxes_per_day"] * r["line_miles"] for r in rows) / sum(r["boxes_per_day"] for r in rows)
    print(f"PROOF demand.csv columns: {', '.join(list(rows[0])[:5])}; all {len(rows)} rows use hub names from sim/swarm.c")
    print(f"PROOF boxes a day resting on a source: {s[1]:.0f}")
    print(f"PROOF boxes a day resting on a guess:  {g[1]:.0f} (all lows {g[0]:.0f}, all highs {g[2]:.0f}), from {len(names)} named shippers: {', '.join(names)}")
    print(f"PROOF 1,000 boxes a day from named shippers: NOT MET (sourced {s[1]:.0f}, with guesses {s[1] + g[1]:.0f})")
    towns = {" ".join(l.split()[4:]) for l in open(os.path.join(HERE, "..", "lead", "legs", "nets", "plan_10000.net"), encoding="utf-8") if l.startswith("H ")}      # the plan's own network
    print(f"PROOF with track at both ends on the first line and its two branches: {sum(r['boxes_per_day'] for r in rows if {r['from'], r['to']} <= towns):.0f}. None in {', '.join(sorted({t for r in rows for t in (r['from'], r['to'])} - towns))}")
    truck_mi = sorted(d[0] for d in breakeven.D)[len(breakeven.D) // 2]         # dollars a loaded mile, half above, half below
    saved = sum(r["boxes_per_day"] * DAYS * r["cheaper_than_truck_pct"] / 100 * truck_mi * r["truck_road_miles_guess"] *
                (breakeven.SWARM_TONS / breakeven.TRUCK_TONS if f["heavy"] else 1) for r, f in zip(rows, FLOWS))
    print(f"PROOF shippers would save about ${saved / 1e6:.1f} million a year in running cost on these flows (before any track)")
    print(f"PROOF average trip in the table: {avg:.0f} line miles; an ordinary load that far is {breakeven.cheaper(avg):.0%} cheaper than a truck")
    print(f"\nPROOF found but left out: {sum(r['boxes_per_day'] for r in left):.0f} boxes a day, {len(left)} rows in not_counted.csv, each with the reason")
    for r in left:
        print(f"  {r['from']:16s} to {r['to']:24s} {r['boxes_per_day']:5.1f} a day  {str(r['cheaper_than_truck_pct']) + '% vs truck' if r['cheaper_than_truck_pct'] != '' else '':14s} {r['shipper']}: {r['why_not'][:90]}")

    first = [r for r in rows if r["to"] in ("Columbus South", "Cleveland") and r["from"] in ("Cleveland", "Columbus North")]
    trucked = breakeven.cheaper(115, heavy=True, legs=1, road_ratio=115 / 130)
    print(f"\nPROOF day one, Cleveland to Columbus: {sum(r['boxes_per_day'] for r in first):.0f} boxes a day (guess). "
          f"Beer saves {first[-1]['cheaper_than_truck_pct']}% with a port at each end, {trucked:.0%} if the last 10 miles go by truck")
    (lo, mid, hi), _ = boxable.market()          # the sum and its sources are in boxable.py
    have = s[1] + g[1]
    print(f"\nPROOF freight inside Ohio that could ride today: about {mid:,.0f} boxes a day ({lo:,.0f} to {hi:,.0f}), a guess. "
          f"We can name shippers for {have / mid:.0%} of it")
    print(f"PROOF to reach 1,000, each of the 20 new sites would have to put {(1000 - have) / 20:.0f} boxes a day on the line")


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
