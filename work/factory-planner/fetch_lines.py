"""Gets the real shape of the routes, the truck counts and the freight terminals from Ohio DOT's public map server.

Run:  python3 work/factory-planner/fetch_lines.py        (needs the internet, about 30 seconds, under 100 MB)
Writes into work/factory-planner/data/ :
  mileposts.csv      mile markers on I-71, I-75, I-70 and I-80 (the Turnpike is I-80 from mile 64 to mile 218)
  state_line.json    the state-owned railroad, Columbus to Mingo Junction, as lines of [longitude, latitude]
  state_line_leads.csv  the side tracks on that railroad that carry a customer's name
  truck_counts.csv   Ohio DOT's counting stations on those four interstates: trucks a day
  terminals.csv      Ohio DOT's list of freight terminals (rail yards for boxes, docks)
The other scripts only read these files, so they run without the internet.

Source: Ohio Department of Transportation, TIMS map services, https://tims.dot.state.oh.us/ags/rest/services
  Roadway_Information/State_Milepost, Roadway_Information/Traffic_Count_Stations, Assets/Rail_Lines, Assets/Intermodal_Facilities
"""
import csv
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE = "https://tims.dot.state.oh.us/ags/rest/services/"
ROADS = ("00071", "00075", "00070", "00080")


def ask(layer, where, fields="*", geometry=True):
    """All rows that match, a page at a time (the server hands out at most 1,000 or so)."""
    rows, start = [], 0
    while True:
        q = {"f": "json", "where": where, "outFields": fields, "returnGeometry": str(geometry).lower(), "outSR": 4326,
             "resultOffset": start, "resultRecordCount": 1000, "orderByFields": "OBJECTID"}
        with urllib.request.urlopen(BASE + layer + "/query", data=urllib.parse.urlencode(q).encode(), timeout=120) as r:
            d = json.load(r)
        if "error" in d:
            raise SystemExit(f"{layer}: {d['error']}")
        rows += d["features"]
        if not d.get("exceededTransferLimit") or not d["features"]:
            return rows
        start += len(d["features"])


def save(name, head, rows):
    with open(os.path.join(DATA, name), "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(head)
        w.writerows(rows)
    print(f"{name:22s} {len(rows):5d} rows")


os.makedirs(DATA, exist_ok=True)

# 1. mile markers. One marker per mile and road; where the two directions each have one, take the middle.
got = {}
for f in ask("Roadway_Information/State_Milepost/MapServer/0", "ROUTE_CODE='IR' AND RTE_NUMBER IN ('" + "','".join(ROADS) + "')"):
    a, g = f["attributes"], f["geometry"]
    x, y = (g["points"][0][:2] if "points" in g else (g["x"], g["y"]))
    got.setdefault((a["RTE_NUMBER"], round(a["MILEPOST"], 1)), []).append((x, y, a["COUNTY"]))
rows = []
for (road, mile), pts in sorted(got.items()):
    rows.append([f"I-{int(road)}", mile, round(sum(p[0] for p in pts) / len(pts), 6), round(sum(p[1] for p in pts) / len(pts), 6), pts[0][2]])
save("mileposts.csv", ["road", "mile", "lon", "lat", "county"], rows)

# 2. the state-owned railroad: main track of the two parts the state owns, Columbus to Newark and Newark to Mingo Junction
feats = ask("Assets/Rail_Lines/MapServer/0", "RR_MARK='CUOH'",
            "LINE_NAME,RR_SUBDIVISION,LINE_TYPE,ROW_OWNER1,ROW_OWNER_ENTITY,OPERATIONAL_STATUS,COUNTY,TRAINS_PER_DAY,FREIGHT_VOLUME")
main, leads = [], []
for f in feats:
    a, paths = f["attributes"], f["geometry"].get("paths", [])
    state = (a["ROW_OWNER1"] or "").startswith("Ohio Rail Development")
    if a["LINE_TYPE"] == "Main" and state and a["RR_SUBDIVISION"] in ("Pan Subdivision", "C&N Subdivision"):
        for p in paths:
            main.append({"part": a["RR_SUBDIVISION"], "county": a["COUNTY"], "trains_per_day": a["TRAINS_PER_DAY"], "freight_volume": a["FREIGHT_VOLUME"],
                         "points": [[round(x, 6), round(y, 6)] for x, y, *_ in p]})
    elif a["RR_SUBDIVISION"] in ("Pan Subdivision", "C&N Subdivision") and a["LINE_NAME"] and "Unknown" not in a["LINE_NAME"] and a["LINE_TYPE"] in ("Spur", "Industrial Track", "Siding"):
        x, y = paths[0][0][:2]
        leads.append([a["LINE_NAME"], a["RR_SUBDIVISION"], a["LINE_TYPE"], a["OPERATIONAL_STATUS"], a["COUNTY"], round(x, 5), round(y, 5)])
json.dump({"source": BASE + "Assets/Rail_Lines/MapServer/0", "what": "Columbus & Ohio River Railroad main track on land owned by the Ohio Rail Development Commission",
           "lines": main}, open(os.path.join(DATA, "state_line.json"), "w", encoding="utf-8"))
print(f"{'state_line.json':22s} {len(main):5d} lines, {sum(len(m['points']) for m in main)} points")
save("state_line_leads.csv", ["name_on_odot_map", "part", "type", "status", "county", "lon", "lat"], sorted(leads))

# 3. truck counts on the four interstates
rows = []
for f in ask("Roadway_Information/Traffic_Count_Stations/MapServer/0", "ROUTE_TYPE='IR' AND ROUTE_NBR IN ('" + "','".join(ROADS) + "')",
             "STATION_ID_NBR,NLFID,COUNTY_CD,ROUTE_NBR,AADT_YEAR,AADT,AADT_TRUCKS,AADT_SINGLE_TRUCKS,AADT_COMBO_TRUCKS,CTL_BEGIN_NBR"):
    a, g = f["attributes"], f["geometry"]
    if a["AADT_COMBO_TRUCKS"] is None or "**C" not in (a["NLFID"] or ""):  # keep the main road, drop ramps and stations with no truck split
        continue
    rows.append([f"I-{int(a['ROUTE_NBR'])}", a["STATION_ID_NBR"], a["COUNTY_CD"], a["AADT_YEAR"], a["AADT"], a["AADT_TRUCKS"], a["AADT_COMBO_TRUCKS"],
                 round(g["x"], 5), round(g["y"], 5)])
save("truck_counts.csv", ["road", "station", "county", "year", "vehicles_per_day", "trucks_per_day", "tractor_trailers_per_day", "lon", "lat"], sorted(rows))

# 4. freight terminals
rows = []
for f in ask("Assets/Intermodal_Facilities/MapServer/0", "TYPE_ IN ('Truck/Rail Facility','Port Terminal','Bulk Commodity Terminal','Airport')",
             "FACILITY,TYPE_,ADDRESS,CITY,COUNTY,LATITUDE,LONGITUDE", geometry=False):
    a = f["attributes"]
    rows.append([a["FACILITY"], a["TYPE_"], a["ADDRESS"], a["CITY"], a["COUNTY"], a["LONGITUDE"], a["LATITUDE"]])
save("terminals.csv", ["name", "type", "address", "city", "county", "lon", "lat"], sorted(rows))
