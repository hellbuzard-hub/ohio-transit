"""Step 3. Build sites.geojson (20 factory sites along I-71), score them and print the proof lines.

Run: python3 build_sites.py          No internet needed: it reads what the fetch scripts saved in raw/.
Writes sites.geojson and sites_table.csv.
Every fact on every site carries a link to the page it came from, or the word "guess".
"""
import csv, glob, html, json, os, re
from geo import ROOT, inside, load_i71, miles, nearest_on_i71, ohio_outline

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
TOOL = "https://properties.zoomprospector.com/OHIO"
ODOT = "https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/State_Milepost/MapServer/0"
HIFLD = "https://services1.arcgis.com/Hp6G80Pky0om7QvQ/arcgis/rest/services/Electric_Power_Transmission_Lines/FeatureServer/0"
OSM = "https://www.openstreetmap.org/#map=15/{lat}/{lon}"
CENSUS = "https://www2.census.gov/geo/docs/reference/cenpop2020/tract/"

# Cost of new line per mile, from docs/plan.md: 243 miles on I-71 for $2.4 to $6.1 billion. A first guess there, so a guess here.
SPUR_LOW, SPUR_HIGH = 2400 / 243, 6100 / 243                     # $ million per mile
RADIUS_MI = 30                                                    # guess: a 45-minute drive as a straight-line circle
COUNTY = {"MAD": "Madison", "MRW": "Morrow", "RIC": "Richland"}  # Ohio DOT county codes on the mile markers

# What each site should make: my pick (a guess). The goods and their import numbers are in goods.csv.
MAKE = {
    "cin-river": ("Parts for farm and construction machines, moved between river barge and the line", "river dock and heavy-industry land"),
    "mason-farm": ("Medicines", "largest labor pool on the route; a clean, light plant fits 61 acres"),
    "kingsview": ("Heating, cooling and refrigeration equipment", "80 acres with city power, water and sewer"),
    "lebanon-cc": ("Industrial machinery", "light-industry park with spare water and sewer on record"),
    "wilm-73": ("General machinery: pumps, valves, bearings", "right at the exit, but water and sewer are not there yet"),
    "wilm-nelson": ("Farm and construction machinery", "501 acres is room for a large assembly plant"),
    "jeff-outlets": ("Motor vehicle parts: battery cases and electric drive parts", "across US-35 from the Honda and LG battery plant, says the listing"),
    "jeff-m2c2": ("Motor vehicle parts: battery modules and materials", "the battery plant is inside this park, says the listing"),
    "mtsterling-84": ("General machinery: pumps, valves, bearings", "fills the 35-mile gap between Jeffersonville and Columbus"),
    "rathmell": ("Heating, cooling and refrigeration equipment", "174 acres on the south edge of Columbus"),
    "braun-farm": ("Medicines", "small clean site with two power feeds and city water"),
    "sunbury-blayney": ("Industrial machinery, the group that covers chip-making tools", "374 acres in fast-growing Delaware County"),
    "marengo-140": ("General machinery: pumps, valves, bearings", "fills the gap north of Columbus"),
    "mtgilead-151": ("Metalworking machines: machine tools, dies and molds", "fills the gap north of Columbus"),
    "mansfield-173": ("General machinery: pumps, valves, bearings", "Mansfield is a hub in the traffic model"),
    "ashland-186": ("Heating, cooling and refrigeration equipment", "58 acres zoned for industry beside the exit"),
    "lodi-cp71": ("Motor vehicle parts", "125 acres zoned for industry half a mile from the line"),
    "seville-greenwich": ("Motor vehicle parts", "105 acres a third of a mile from the line"),
    "n-royalton": ("Metalworking machines: machine tools, dies and molds", "118 acres zoned general industrial in Greater Cleveland"),
    "cle-valley": ("Heavy steel parts for farm and construction machines", "heavy-industry zoning, rail and a river dock in Cleveland's steel valley"),
}
# Where the listing's own words give a better size than its "largest lot" box. Same page, so the same link.
ACRES = {"cin-river": (12.5, "three open lots of 2, 4 and 6.5 acres inside a 40-acre river terminal, says the listing"),
         "wilm-73": (49.0, "four lots that do not touch, 1 to 49 acres, 73.5 in all, says the listing"),
         "jeff-outlets": (1843.0, "the listing shows 1,843 acres and little else: check it before leaning on it"),
         "jeff-m2c2": (1228.0, "two open blocks of 679 and 549 acres, says the listing"),
         "lodi-cp71": (125.0, "125 buildable acres of 165, says the listing"),
         "lebanon-cc": (48.0, "lots of 5 to 45 acres in a 552-acre park, says the listing"),
         "braun-farm": (32.0, "32.4 acres; a neighbor's 7.5 acres is also for sale, says the listing")}
NAMES = {"mtsterling-84": "I-71 exit 84 at State Route 56, near Mount Sterling", "marengo-140": "I-71 exit 140 at State Route 61, Marengo",
         "mtgilead-151": "I-71 exit 151 at State Route 95, near Mount Gilead", "mansfield-173": "I-71 exit 173 at State Route 39, Mansfield"}
# Hubs on the I-71 spine. sim/swarm.c names on the left, the map file's names on the right (my reading: a guess).
HUBS = {"Cincinnati": "Cincinnati", "Jeffersonville": "Jeffersonville", "Columbus South": "Columbus", "Columbus North": "New Albany",
        "Mansfield": "Mansfield", "Cleveland": "Cleveland"}


def clean(v):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(v or "")))).strip()


def load(name):
    path = os.path.join(RAW, name)
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def num(text):
    m = re.search(r"[\d,]+(?:\.\d+)?", str(text or ""))
    return float(m.group(0).replace(",", "")) if m else None


line = load_i71()
outline = ohio_outline()
picks = {r["key"]: r for r in csv.DictReader(open(os.path.join(HERE, "sites_pick.csv"), encoding="utf-8"))}
points = {r["key"]: r for r in csv.DictReader(open(os.path.join(RAW, "points.csv"), encoding="utf-8"))}
near = {r["site_id"]: r for r in csv.DictReader(open(os.path.join(RAW, "near_i71.csv"), encoding="utf-8"))}
exits = load("exit_points.json")
posts = {round(float(r["mile"])): r for r in csv.DictReader(open(os.path.join(HERE, "i71_mileposts.csv"), encoding="utf-8"))}
tracts = []
for fn in glob.glob(os.path.join(RAW, "CenPop2020_Mean_TR*.txt")):
    for r in csv.DictReader(open(fn, encoding="utf-8-sig")):
        tracts.append((float(r["LONGITUDE"]), float(r["LATITUDE"]), int(r["POPULATION"])))
geo = json.load(open(os.path.join(ROOT, "map", "geo.json"), encoding="utf-8"))
hub_mile = {sim: nearest_on_i71(line, h["lon"], h["lat"])[0] for sim, mapname in HUBS.items() for h in geo["hubs"] if h["name"] == mapname}

sites = []
for key, p in points.items():
    if picks[key]["pick"] != "yes":
        continue
    lat, lon = float(p["lat"]), float(p["lon"])
    mile, off = nearest_on_i71(line, lon, lat)
    L, labor, jobs, power = load(f"listing_{key}.json"), load(f"labor_{key}.json"), load(f"jobs_{key}.json"), load(f"power_{key}.json")
    src, s = {}, {"key": key}
    if L:                                                          # a real listing in the state's database
        A = {a["name"]: clean(a["label"] or a["value"]) + ((" " + a["suffix"]) if a["suffix"] else "") for a in L["attributes"]}
        link, det, row = L["link"], L["details"], near[p["site_id"]]
        s["name"] = clean(det["name"]) or clean(det["street1"])
        s["kind"] = "listed by the state"
        s["address"], s["city"], s["county"] = clean(det["street1"]), det["cityName"], det["countyName"].replace(" County", "")
        s["acres"] = float(row["max_acres"])
        s["acres_note"] = f"largest lot in the listing; smallest {row['min_acres']} acres"
        if key in ACRES:
            s["acres"], s["acres_note"] = ACRES[key]
        s["zoning"] = A.get("Zoning", "not stated")
        s["listing_changed"] = str(det["dateModified"])[:10]
        src["name"] = src["county"] = src["acres"] = link
        def at_site(box, distance, size):
            """The listing's yes/no box if filled in; else yes when it puts a line on the site or gives its size."""
            if box in A:
                return A[box]
            d = A.get(distance, "").lower()
            if d.startswith(("on", "0 ")) or d == "0":
                return "Yes (line on the site)"
            return "Yes (line size given)" if size in A else "not stated"

        s["power_at_site"] = at_site("Electric at Site", "Distance to Nearest Distribution Electric Line (<69KV)", "Nearest Distribution Electric Line Size (KVA)")
        s["power_company"] = A.get("Electric Provider") or "not stated"
        water = [f"{n.replace(' at Site', '').lower()}: {A[n]}" for n in ("Water at Site", "Water Provider", "Water Line Size", "Excess Water Capacity at Site") if n in A]
        sewer = [f"{n.replace(' at Site', '').lower()}: {A[n]}" for n in ("Sewer at Site", "Sewer Provider", "Sewer Line Size", "Excess Sewer Capacity at Site") if n in A]
        s["water_at_site"] = at_site("Water at Site", "Distance to water", "Water Line Size")
        s["sewer_at_site"] = at_site("Sewer at Site", "Distance to Sewer Line", "Sewer Line Size")
        said = "all utilities" in clean(det["description"]).lower()
        if water or sewer:
            s["water_sewer"] = "; ".join(water + sewer)
            src["water_sewer"] = link
        elif said:
            s["water_sewer"] = "the listing says all utilities are at the site, with no sizes"
            src["water_sewer"] = link
        else:
            s["water_sewer"] = "guess: the listing does not say; ask the owner"
            src["water_sewer"] = "guess: not in the listing"
        s["rail_at_site"] = A.get("Rail at Property", "not stated")
        src["lon_lat"] = link
    else:                                                          # nothing listed: a spot on the cross road by the exit
        e = exits[key]
        s["name"] = NAMES[key]
        s["kind"] = "guess: nothing listed here in the state's database"
        s["address"], s["city"] = f"on {e['road']} by exit {'/'.join(e['exits_found'])}", NAMES[key].split(",")[-1].replace("near", "").strip()
        s["county"] = COUNTY[posts[round(mile)]["county"]]
        s["acres"], s["acres_note"] = 100.0, "guess: farmland to be bought and joined up; private sellers list 15 to 40 acres at some of these exits, pages would not open"
        s["zoning"], s["listing_changed"] = "guess: farm zoning today", ""
        s["power_at_site"], s["power_company"] = "guess: farm-level service only", "not found"
        s["water_at_site"] = s["sewer_at_site"] = "guess: no"
        s["water_sewer"] = "guess: none at the site; needs lines from the nearest town"
        s["rail_at_site"] = "guess: no"
        src["name"] = "guess: my own name for the place; exit number from " + OSM.format(lat=lat, lon=lon)
        src["county"] = ODOT
        src["acres"] = "guess: no listing"
        src["water_sewer"] = "guess: no listing"
        src["lon_lat"] = OSM.format(lat=lat, lon=lon)
    s["lon"], s["lat"] = lon, lat
    s["i71_mile"], s["miles_from_i71"] = round(mile, 1), round(off, 2)
    src["i71_mile"] = ODOT
    spur = max(off, 0.1)
    s["port"] = f"own slide port on a spur of about {spur:.1f} miles from the line"
    s["spur_cost_usd_million_low_high"] = [round(spur * SPUR_LOW, 1), round(spur * SPUR_HIGH, 1)]
    src["port"] = "guess: straight-line distance times the plan's cost per mile (docs/plan.md)"
    big = [x for x in power["lines"] if x["status"] == "IN SERVICE"] if power else []
    if big:
        s["power_line_miles"], s["power_line_kv"] = big[0]["miles"], big[0]["kv"]
        linetext = f"nearest high-voltage line {big[0]['kv']:.0f} kV, {big[0]['miles']} miles away"
    else:
        s["power_line_miles"], s["power_line_kv"] = None, None
        linetext = "no high-voltage line within 5 miles on the federal map"
    s["power"] = f"power company: {s['power_company']}; at the site: {s['power_at_site']}; {linetext}"
    src["power"] = HIFLD + (" and " + L["link"] if L else "")
    s["workers_45min"] = labor["LBFCYLBF2"]
    s["people_45min"] = labor["POPCY"]
    s["factory_jobs_45min"] = jobs["EMPCYMANUF"] if jobs else None
    src["workers"] = TOOL + " (labor report for a 45-minute drive, Applied Geographic Solutions 2026; fetch_facts.py)"
    s["people_30mi_census2020"] = sum(n for x, y, n in tracts if abs(y - lat) < 0.6 and miles(lon, lat, x, y) <= RADIUS_MI)
    src["people_30mi_census2020"] = CENSUS + " (my sum over tract centers; the 30 miles is a guess)"
    s["make"], s["make_why"] = MAKE[key]
    src["make"] = "guess: my pick; the import numbers behind it are in goods.csv"
    hub = min(hub_mile, key=lambda h: abs(hub_mile[h] - mile))
    s["nearest_hub"], s["miles_to_hub_along_i71"] = hub, round(abs(hub_mile[hub] - mile), 1)
    src["nearest_hub"] = "guess: hub spots read from map/geo.json"
    s["in_ohio"] = inside(outline, lon, lat)
    s["sources"] = src
    sites.append(s)

# ---- score: five things, each from 0 to 1. The weights are my judgment (a guess); change them here.
W = {"on the line": 0.30, "acres": 0.20, "workers": 0.20, "power, water, sewer ready": 0.20, "proof": 0.10}
for s in sites:
    yes = lambda v: str(v).lower().startswith("yes")
    parts = {
        "on the line": max(0.0, 1 - s["miles_from_i71"] / 3.0),                  # 0 miles = 1, 3 miles or more = 0
        "acres": min(s["acres"], 500) / 500,                                    # 500 acres or more = 1
        "workers": min(s["workers_45min"], 1_400_000) / 1_400_000,              # 1.4 million or more = 1
        "power, water, sewer ready": (yes(s["power_at_site"]) + yes(s["water_at_site"]) + yes(s["sewer_at_site"])
                                      + (s["power_line_miles"] is not None and s["power_line_miles"] <= 1.0)) / 4,
        "proof": 1.0 if s["kind"] == "listed by the state" else 0.0,
    }
    s["score_parts"] = {k: round(v, 2) for k, v in parts.items()}
    s["score"] = round(100 * sum(W[k] * parts[k] for k in W), 1)
for rank, s in enumerate(sorted(sites, key=lambda s: -s["score"]), 1):
    s["rank"] = rank
sites.sort(key=lambda s: s["i71_mile"])

FACTS = ["name", "county", "i71_mile", "lon_lat", "acres", "power", "water_sewer", "workers", "make"]
features = [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
             "properties": {k: v for k, v in s.items() if k not in ("lon", "lat")}} for s in sites]
doc = {"type": "FeatureCollection",
       "about": "20 new factory sites along I-71 for the Ohio Swarm Line. Points are [longitude, latitude]. i71_mile is the Ohio DOT mile marker, "
                "0 at the Ohio River. Each fact has a link or the word guess in properties.sources. Made by build_sites.py on December 25, 2026.",
       "score_weights": W, "features": features}
with open(os.path.join(HERE, "sites.geojson"), "w", encoding="utf-8") as h:
    json.dump(doc, h, indent=1)
cols = ["rank", "score", "key", "name", "county", "i71_mile", "miles_from_i71", "lon", "lat", "acres", "kind", "power", "water_sewer",
        "workers_45min", "people_30mi_census2020", "factory_jobs_45min", "make", "nearest_hub", "listing_changed"]
with open(os.path.join(HERE, "sites_table.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    w.writerows(sites)

# ---- proof lines
ok_src = all(str(s["sources"].get(f, "")).startswith(("http", "guess")) for s in sites for f in FACTS)
listed = [s for s in sites if s["kind"] == "listed by the state"]
print(f"{'mile':>6} {'off':>4} {'acres':>6} {'workers':>9} {'score':>5} rank  site")
for s in sites:
    print(f"{s['i71_mile']:6.1f} {s['miles_from_i71']:4.1f} {s['acres']:6.0f} {s['workers_45min']:9,} {s['score']:5.1f} {s['rank']:>4}  {s['name']} ({s['county']})"
          + ("" if s in listed else "  [guess site]"))
gaps = [round(b["i71_mile"] - a["i71_mile"], 1) for a, b in zip(sites, sites[1:])]
print(f"PROOF sites: {len(sites)} points; {sum(s['in_ohio'] for s in sites)} inside Ohio; farthest from I-71 {max(s['miles_from_i71'] for s in sites)} miles; "
      f"{sum(s['miles_from_i71'] <= 1 for s in sites)} within 1 mile; every fact has a link or the word guess: {ok_src}")
print(f"PROOF mix: {len(listed)} from state listings, {len(sites) - len(listed)} guess sites; listed acres {sum(s['acres'] for s in listed):,.0f}; "
      f"longest gap between sites {max(gaps)} miles; spur cost for all 20 ${sum(s['spur_cost_usd_million_low_high'][0] for s in sites):,.0f} to "
      f"${sum(s['spur_cost_usd_million_low_high'][1] for s in sites):,.0f} million (guess)")
print("PROOF best five: " + "; ".join(f"{s['rank']}. {s['name']} ({s['score']})" for s in sorted(sites, key=lambda s: s["rank"])[:5]))
