"""Builds sites.geojson for the map: the 25 plants to connect first, the three for day one, and the 20 new sites on I-71.

Run: python3 work/factory-planner/make_sites.py        (no internet needed, about 2 seconds)
Also writes plants.csv. The 20 new sites come from work/helpers/factory-sites/sites.geojson; this script measures them again.
Plant positions: street addresses looked up with the U.S. Census address finder (geocoding.geo.census.gov). The addresses
themselves were typed from memory, so each is a guess until someone checks it. Three plants had no match and are marked.
"""
import csv
import json
import os

from line import HUBS, marker, nearest

HERE = os.path.dirname(os.path.abspath(__file__))
HELPER = os.path.join(HERE, "..", "helpers", "factory-sites", "sites.geojson")
CLF = "https://www.clevelandcliffs.com/operations/steelmaking/"
wapak = list(marker("I-75", 111))
# name, owner, hub, [lon, lat], how placed, what it makes, status December 2026, source, first freight on the line, day one
P = [
    ("Cleveland Works", "Cleveland-Cliffs", "Cleveland", [-81.6670, 41.4639], "address", "steel coil",
     "open", CLF + "cleveland", "coil to Columbus", True),
    ("Columbus Works (coating line)", "Cleveland-Cliffs", "Columbus South", [-82.9461, 39.9043], "address", "coated steel sheet",
     "open", CLF + "columbus", "coil in from Cleveland and Middletown", True),
    ("Columbus brewery", "Anheuser-Busch", "Columbus North", [-82.9932, 40.1022], "address", "beer",
     "open, $5 million more announced May 2026", "https://www.ohiomfg.com/our-communities/anheuser-busch-builds-skills-capacity-in-columbus/",
     "beer to Cleveland", True),
    ("House of LaRose warehouse, Brecksville", "Columbus & Delmar Distributing (sale agreed August 2024)", "Cleveland", [-81.6341, 41.2841], "address",
     "beer distribution", "not re-checked for 2026", "https://www.gray.com/project/house-of-larose", "beer in from Columbus", False),
    ("Middletown Works", "Cleveland-Cliffs", "Middletown", [-84.3922, 39.5007], "address", "steel coil",
     "open, $1 billion upgrade announced August 2026",
     CLF + "middletown-works ; https://www.steelorbis.com/steel-news/latest-news/cleveland-cliffs-to-invest-1-billion-in-middletown-works-blast-furnace-upgrade-with-doe-backing-1472656.htm", "coil to Columbus", False),
    ("Lima plant", "Procter & Gamble", "Lima", [-84.0327, 40.7457], "address", "laundry soap and softener",
     "open, $501 million expansion done June 2026",
     "https://local12.com/news/local/procter-gamble-501-million-expansion-ohio-plant-add-120-jobs-lima-fabric-care-employment", "soap to Dayton", False),
    ("Union distribution center", "Procter & Gamble", "Dayton", [-84.2616, 39.8989], "address", "warehouse for P&G goods",
     "not re-checked for 2026", "https://www.wvxu.org/post/pg-building-distribution-center-montgomery-county", "soap in from Lima", False),
    ("Recycling & Resource Center", "Rumpke", "Columbus South", [-82.9919, 39.9894], "address", "baled paper, metal, plastic",
     "open, 170,000 tons in 2024", "https://www.rumpke.com/blog/rrrc-celebrates-one-year-milestone", "paper to Wapakoneta, metal to Dayton", False),
    ("Wapakoneta paper mill", "Pratt Industries", "Sidney-Anna", wapak, "placed at I-75 exit 111, a guess", "recycled paper for boxes",
     "open since 2019", "https://www.swaco.org/wp-content/uploads/2026/07/SWACO_Pratt-Industries-Profile-Updated-1.19.231.pdf",
     "paper in; rolls out to box plants (ask)", False),
    ("Medina roofing plant", "Owens Corning", "Cleveland", [-81.8886, 41.1361], "address", "roofing shingles",
     "open (2023 page; upgrade due online 2025)",
     "https://www.rooferscoffeeshop.com/post/owens-corning-announces-continued-investment-in-production-capability-with-medina-ohio-plant-capacity-expansion",
     "ask: heavy shingles down I-71", False),
    ("Milan roofing plant (Avery)", "CertainTeed", "Sandusky-Norwalk", [-82.6086, 41.3136], "address", "roofing shingles",
     "open (2018 page)", "https://www.rooferscoffeeshop.com/post/certainteed-corporation-expands-erie-county", "ask: heavy shingles", False),
    ("Findlay tire plant", "Goodyear (Cooper)", "Findlay", [-83.6599, 41.0276], "address", "car and light truck tires",
     "open, up to 23,000 tires a day", "https://www.moderntiredealer.com/suppliers/news/55377424/goodyear-whats-left-after-fayetteville", "ask: tires", False),
    ("Findlay dishwasher plant", "Whirlpool", "Findlay", [-83.6498, 41.0952], "address", "dishwashers",
     "open (undated page)", "https://www.whirlpoolcorp.com/fair-trade", "ask: dishwashers south to Cincinnati", False),
    ("Clyde washer plant", "Whirlpool", "Sandusky-Norwalk", [-82.9815, 41.3087], "address", "washing machines",
     "open, more than 4 million a year",
     "https://www.assemblymag.com/articles/100025-whirlpool-expands-us-manufacturing-as-ohio-plants-anchor-past-present-and-future-growth",
     "ask: washers to Cleveland and Cincinnati", False),
    ("Perrysburg factories", "First Solar", "Toledo", [-83.5515, 41.5585], "address", "glass solar panels",
     "open: three factories in Ohio", "https://firstsolar.com/Technology/Manufacturing", "ask: panels for Ohio solar farms", False),
    ("Anna Engine Plant", "Honda", "Sidney-Anna", [-84.1905, 40.3804], "address", "car engines",
     "open, 1,180,000 engines a year of room", "https://hondanews.com/releases/digital-factbook-north-america-manufacturing",
     "ask: parts in from the south", False),
    ("L-H Battery plant", "Honda and LG", "Jeffersonville", [-83.5794, 39.6216], "placed at its park, from the site listing", "grid-storage and hybrid cells",
     "open, making grid cells (July 2026 page)", "https://www.just-auto.com/news/l-h-battery-begins-ess-battery-production-at-its-ohio-plant/",
     "ask: heavy cells to battery makers", False),
    ("Evendale engine plant", "GE Aerospace", "Cincinnati", [-84.4464, 39.2467], "address", "jet engine parts",
     "open (March 2025 page)", "https://www.wosu.org/2025-03-12/ge-aerospace-investing-113-million-cincinnati", "ask: parts and test gear", False),
    ("Sharonville Transmission", "Ford", "Cincinnati", [-84.4249, 39.2691], "address", "transmissions for big pickups",
     "open (July 2024 page: $24 million more)", "https://www.fromtheroad.ford.com/us/en/articles/2024/ford-expands-north-american-f-series-production.html ; https://www.worktruckonline.com/news/fords-sharonville-plant-to-build-new-2011-super-duty-transmission",
     "ask: parts in. Its transmissions mostly leave for Kentucky", False),
    ("Moraine glass plant", "Fuyao Glass America", "Dayton", [-84.2187, 39.6973], "address", "car glass",
     "open (2016 page)", "https://prnewswire.com/news-releases/fuyao-glass-america-celebrates-grand-opening-of-worlds-largest-automotive-glass-facility-300341075.html",
     "ask: glass to car plants", False),
    ("Cleveland Engine Plant", "Ford", "Cleveland", [-81.8192, 41.4185], "address", "car and truck engines",
     "open (December 2023 page)", "https://www.assemblymag.com/articles/98186-laid-off-employees-at-fords-cleveland-engine-plant-return-to-work",
     "ask: castings in from Ohio", False),
    ("Mansfield Works", "Cleveland-Cliffs", "Mansfield", [-82.5237, 40.7848], "address", "stainless steel coil",
     "open", CLF + "mansfield-works", "coil to Coshocton once a shorter leg exists", False),
    ("Coshocton Works", "Cleveland-Cliffs", "Coshocton", [-81.8851, 40.2072], "address", "finished stainless steel",
     "open", CLF + "coshocton-works", "coil in; finished steel out", False),
    ("Mingo Junction mill", "JSW Steel USA", "Mingo Junction", [-80.6147, 40.3145], "address", "steel slab, rolled on site",
     "open", "https://www.aist.org/jsw-steel-usa-mingo-junction-rolls-first-fully-degassed-slab", "ask: coil to Columbus, on the 2027 test line", False),
    ("Warren battery cell plant", "Ultium Cells", "Lordstown", [-80.87, 41.17], "placed at the Lordstown hub, a guess", "battery cells",
     "shut January 2026, restart planned August 2026; not confirmed since",
     "https://www.just-auto.com/newsletters/ultium-cells-to-restart-production-at-ohio-battery-plant", "ask: heavy cells", False),
]
NOT = "Left off on purpose: Intel (no chips before 2030, 9 to 12 miles off), Anduril Arsenal-1 (planes don't ride in boxes), Jeep Toledo (7.5 miles past the Toledo end), Marysville and East Liberty (34 to 40 miles off)."


# Where the middle of I-71 has no room for the line, in miles: the line-engineer's rough draft of December 25, 2026, from aerial photos.
FULL = ((0, 19), (100.5, 122), (234.5, 248))
room = lambda mile: "full: the line needs another way in" if any(a <= mile <= b for a, b in FULL) else "open"


def main():
    feats, rows, far = [], [], 0.0
    for i, (name, owner, hub, at, placed, makes, status, src, first, day) in enumerate(P, 1):
        assert hub in HUBS, hub
        off, road, mile = nearest(*at)
        far = max(far, off)
        where = road if mile is None else f"{road} mile {mile:.0f}"
        rows.append({"order": i, "day_one": "yes" if day else "", "plant": name, "owner": owner, "hub": hub, "nearest_line": where,
                     "miles_off": off, "makes": makes, "status_december_2026": status, "first_freight": first, "source": src,
                     "position": placed, "lon": at[0], "lat": at[1]})
        prop = {"layer": "plant", "order": i, "day_one": day, "name": name, "owner": owner, "hub": hub, "makes": makes, "status": status,
                "first_freight": first, "nearest_line": where, "miles_off": off, "source": src, "position": placed}
        off71, _, mile71 = nearest(*at, only="I-71")
        if off71 <= 5:          # along I-71, even if another leg passes closer
            prop["i71_mile"], prop["miles_from_i71"], prop["middle_of_i71"] = mile71, off71, room(mile71)
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(at[0], 5), round(at[1], 5)]}, "properties": prop})
    helper = json.load(open(HELPER, encoding="utf-8"))["features"]
    keep = ("rank", "score", "name", "county", "acres", "kind", "i71_mile", "miles_from_i71", "port", "spur_cost_usd_million_low_high",
            "power", "water_sewer", "workers_45min", "make", "make_why", "nearest_hub", "listing_changed", "sources")
    gap, ready, tight = 0.0, [], []
    yes = lambda v: str(v).strip().lower().startswith("yes")
    for f in sorted(helper, key=lambda f: f["properties"]["rank"]):
        p, (lon, lat) = f["properties"], f["geometry"]["coordinates"]
        off = nearest(lon, lat, only="I-71")
        gap = max(gap, abs(off[0] - p["miles_from_i71"]))
        if all(yes(p[k]) for k in ("power_at_site", "water_at_site", "sewer_at_site")):
            ready.append(p["rank"])
        if room(p["i71_mile"]) != "open":
            tight.append(p["rank"])
        extra = {"power_water_sewer_listed": p["rank"] in ready, "middle_of_i71": room(p["i71_mile"])}
        feats.append({"type": "Feature", "geometry": f["geometry"], "properties": {"layer": "new site", **{k: p[k] for k in keep if k in p}, **extra}})
    json.dump({"type": "FeatureCollection", "about": "Points are [longitude, latitude]. layer = plant or new site; day_one = true for three plants. " + NOT,
               "features": feats}, open(os.path.join(HERE, "sites.geojson"), "w", encoding="utf-8"), indent=1)
    with open(os.path.join(HERE, "plants.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    days = [r["plant"] for r in rows if r["day_one"]]
    print(f"PROOF plants: {len(P)}, farthest {far} miles off the line; day one: {len(days)} ({'; '.join(days)})")
    print(f"PROOF new sites on I-71: {len(helper)}; my distances match the helper's within {gap:.2f} miles; "
          f"{len(ready)} list power, water and sewer at the site (ranks {', '.join(map(str, ready))})")
    print(f"PROOF where the middle of I-71 is full: new sites ranked {', '.join(map(str, tight))}; "
          f"and day-one plants: " + "; ".join(f"{q['name']} (I-71 mile {q['i71_mile']:.0f}, {q['miles_from_i71']} miles off, {q['middle_of_i71'].split(':')[0]})"
                                              for q in (f["properties"] for f in feats) if q.get("day_one")))
    print("PROOF sites.geojson:", len(feats), "points. " + NOT)


if __name__ == "__main__":
    main()
