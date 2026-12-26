"""Fetches what a line beside I-71 has to miss: towns, built-up areas, lakes and reservoirs, parks, airports, scenic rivers, and every building within 2.6 miles.

The line engineer's map data (work/line-engineer/data/bypass_base.json) stops round Columbus. This gets the same kinds of data, from the same public servers, for the 147 miles beside I-71.
Run: python3 work/route-own/fetch_map.py [towns lakes parks air homes roads streams]      then: homes north farm      Needs a network. Two to four minutes. Saves each part; run again to fill what is missing.
Sources, all public, read only:
  towns, urban, rails, scenic, airports   Ohio DOT, https://tims.dot.state.oh.us/ags/rest/services/ (Boundaries, Assets, Environmental)
  lakes      US Geological Survey, National Hydrography Dataset, https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/12
  streams    the same dataset, layer 6: every stream with a name
  parks      US Geological Survey, Protected Areas Database 4.1, https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0
  roads      Ohio DOT road inventory, https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0 (the file work/line-engineer/bypass.py used)
  buildings  Oak Ridge National Laboratory and FEMA, USA Structures, https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/USA_Structures_View/FeatureServer/0 (place, use and size only; no addresses are asked for)
Writes: data/map_base.json, data/roads.json, data/streams.json, data/homes.npz (lon, lat, home yes or no, square feet)
"""
import json, math, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from shapely.geometry import LineString
H = os.path.dirname(os.path.abspath(__file__)); LE = os.path.join(H, "..", "line-engineer"); D = lambda n: os.path.join(H, "data", n); os.makedirs(os.path.join(H, "data"), exist_ok=True)
T = "https://tims.dot.state.oh.us/ags/rest/services/"; NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/"; PAD = "https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0"; ORNL = "https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/USA_Structures_View/FeatureServer/0"
BOX = "-84.40,39.28,-81.60,41.45"; KX, KY = 69.172 * math.cos(math.radians(40.2)), 69.0            # miles per degree
S = np.array(json.load(open(os.path.join(LE, "data", "i71_shape.json"))))                             # mile, lon, lat of I-71
import base as _b
JOINTS = {(-66, -75): (66.0, 75.0), (-126, -137): (126.0, 137.0)}                                     # where the line meets the farmland route: route miles, not I-71 miles
ADD = False; PARTS = [(26.0, 38.0), (38.0, 52.0), (52.0, 66.0), (66.0, 80.0), (80.0, 96.5), (137.5, 150.0), (150.0, 163.0), (163.0, 176.0), (176.0, 190.0), (190.0, 204.0), (204.0, 219.5)] + list(JOINTS)
def ask(url, q, tries=4):
    for k in range(tries):
        try:
            d = json.load(urllib.request.urlopen(url + "/query", data=urllib.parse.urlencode({**q, "f": "json"}).encode(), timeout=120))
            if "error" not in d: return d
            print("  server says", str(d["error"])[:120], flush=True)
        except Exception as e: print("  try again:", str(e)[:80], flush=True)
        time.sleep(3 * (k + 1))
    raise SystemExit("gave up on " + url)
def corridor(a, b, wide=2.6):
    if a < 0: wide = 2.6 if (a, b) in JOINTS else 1.1; lo, la = _b.ll(np.arange(-a, -b + .01, .25), 0.0); xy = np.column_stack([lo * KX, la * KY])
    else: m = np.arange(a, b + .01, .25); xy = np.column_stack([np.interp(m, S[:, 0], S[:, 1]) * KX, np.interp(m, S[:, 0], S[:, 2]) * KY])
    p = LineString(xy).buffer(wide, cap_style="flat").simplify(.08); p = max(getattr(p, "geoms", [p]), key=lambda g: g.area)
    return {"rings": [[[round(x / KX, 5), round(y / KY, 5)] for x, y in p.exterior.coords[::-1]]], "spatialReference": {"wkid": 4326}}
def shapes(url, fields, geom=None, where="1=1", offset=.0002, page=1000):
    out, start = [], 0
    q0 = {"where": where, "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": fields, "returnGeometry": "true", "maxAllowableOffset": offset, "geometryPrecision": 5, "resultRecordCount": page}
    q0.update({"geometry": BOX, "geometryType": "esriGeometryEnvelope"} if geom is None else {"geometry": json.dumps(geom), "geometryType": "esriGeometryPolygon"})
    while True:
        d = ask(url, {**q0, "resultOffset": start}); out += [{**f["attributes"], **{k: v for k, v in f["geometry"].items() if k in ("rings", "paths", "x", "y")}} for f in d["features"] if f.get("geometry")]
        start += len(d["features"])
        if not d.get("exceededTransferLimit") or not d["features"]: return out
def homes():
    LL = []
    for a, b in PARTS:
        g = corridor(a, b); q = {"where": "1=1", "geometry": json.dumps(g), "geometryType": "esriGeometryPolygon", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects"}; n = ask(ORNL, {**q, "returnCountOnly": "true"})["count"]
        get = lambda s: [[f["attributes"][k] for k in ("OBJECTID", "LONGITUDE", "LATITUDE", "OCC_CLS", "SQFEET")] for f in ask(ORNL, {**q, "outFields": "OBJECTID,LONGITUDE,LATITUDE,OCC_CLS,SQFEET", "returnGeometry": "false", "orderByFields": "OBJECTID", "resultOffset": s, "resultRecordCount": 2000})["features"]]
        with ThreadPoolExecutor(3) as ex: rows = [r for part in ex.map(get, range(0, n, 2000)) for r in part]
        LL += rows; print(f"  I-71 mile {a:g} to {b:g}: {n:,} buildings, {len(rows):,} read", flush=True)
    seen = {r[0]: r for r in LL if r[1] and r[2]}
    if ADD: z = np.load(D("homes.npz")); seen.update({int(i): [int(i), a, b, k, q] for i, a, b, k, q in zip(z["id"], z["lon"], z["lat"], z["kind"], z["sqft"]) if int(i) not in seen})         # add them to what is there
    r = list(seen.values()); np.savez_compressed(D("homes.npz"), id=np.array([x[0] for x in r]), lon=np.array([float(x[1]) for x in r]), lat=np.array([float(x[2]) for x in r]), home=np.array([str(x[3] or "").lower().startswith("res") for x in r]), sqft=np.array([float(x[4] or 0) for x in r], dtype=np.float32), kind=np.array([str(x[3] or "") for x in r]))
    print(len(r), "buildings kept")
if __name__ == "__main__":
    ADD = "north" in sys.argv or "farm" in sys.argv                                                  # the last stretch, and 1.1 miles each side of the old farmland route (its route miles, written with a minus); homes are added to homes.npz, the rest goes to files ending in _farm
    if ADD: PARTS = ([(219.5, 232.0)] if "north" in sys.argv else []) + ([(-75, -100), (-100, -126)] if "farm" in sys.argv else [])
    want = [x for x in sys.argv[1:] if x not in ("north", "farm")] or ["towns", "lakes", "parks", "air", "homes", "roads", "streams"]; FM = "_farm" if ADD else ""; P = D(f"map_base{FM}.json"); B = json.load(open(P)) if os.path.exists(P) else {}; t0 = time.time()
    save = lambda: json.dump(B, open(P, "w"), separators=(",", ":"))
    if "towns" in want:
        B["towns"] = shapes(T + "Boundaries/Cities_and_Villages/MapServer/0", "CORPORATION_NAME,POP_2020"); B["urban"] = shapes(T + "Boundaries/Census_Urban_Areas/MapServer/0", "NAME20"); B["rails"] = shapes(T + "Assets/Rail_Lines/MapServer/0", "PRIMARY_OPERATOR,RR_SUBDIVISION,LINE_TYPE", offset=.0001)
        B["scenic"] = shapes(T + "Environmental/Scenic_Rivers/MapServer/0", "RIVER_NAME", offset=.0001); B["places"] = shapes(T + "Boundaries/Place/MapServer/0", "PLACE_NAME,COUNTY,SOURCE"); save(); print("towns, urban areas, railroads, scenic rivers, places:", *(len(B[k]) for k in ("towns", "urban", "rails", "scenic", "places")), f"{time.time() - t0:.0f} s", flush=True)
    if "air" in want: B["air"] = shapes(T + "Assets/Aviation_Facilities/MapServer/0", "AIRPORT_NAME,AIRPORT_USE,FAA_CLASSIFICATION"); save(); print("airports", len(B["air"]), f"{time.time() - t0:.0f} s", flush=True)
    if "lakes" in want:
        L = {}
        for a, b in PARTS:
            for r in shapes(NHD + "12", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE,AREASQKM", corridor(a, b), "AREASQKM > 0.008", .0001): L[r["PERMANENT_IDENTIFIER"]] = r
        B["lakes"] = list(L.values()); save(); print("lakes, ponds and swamps over 2 acres:", len(L), f"{time.time() - t0:.0f} s", flush=True)
    if "parks" in want:
        L = {}
        for a, b in PARTS:
            for r in shapes(PAD, "OBJECTID,Unit_Nm,Loc_Nm,Mang_Type,Own_Type,Des_Tp,Category,GIS_Acres", corridor(a, b)): L[r["OBJECTID"]] = r
        B["parks"] = list(L.values()); save(); print("parks and protected land:", len(L), f"{time.time() - t0:.0f} s", flush=True)
    if "roads" in want:
        L = {}
        for a, b in PARTS:
            got = shapes(T + "Roadway_Information/Road_Inventory/MapServer/0", "OBJECTID,NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD", corridor(a, b), offset=.00008, page=2000)
            for r in got: L[r["OBJECTID"]] = [r["NLF_ID"], r["ROUTE_TYPE"], str(r["ROUTE_NBR"] or "").lstrip("0"), r["STREET_NAME"], r["LANES_NBR"], r["ADT_TOTAL_NBR"], r["CARDINALITY_CD"], [[p[:2] for p in q] for q in r["paths"]]]
            print(f"  I-71 mile {a:g} to {b:g}: {len(got):,} pieces of road", flush=True)
        json.dump(list(L.values()), open(D(f"roads{FM}.json"), "w"), separators=(",", ":")); print("roads:", len(L), f"{time.time() - t0:.0f} s", flush=True)
    if "streams" in want:
        L = {}
        for a, b in PARTS:
            for r in shapes(NHD + "6", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE", corridor(a, b), "GNIS_NAME IS NOT NULL", .00008): r = {k.lower(): v for k, v in r.items()}; L[r["permanent_identifier"]] = [r["gnis_name"], [[p[:2] for p in q] for q in r["paths"]]]
            print(f"  I-71 mile {a:g} to {b:g}: {len(L):,} pieces of named stream so far", flush=True)
        json.dump(list(L.values()), open(D(f"streams{FM}.json"), "w"), separators=(",", ":")); print("streams:", len(L), f"{time.time() - t0:.0f} s", flush=True)
    if "homes" in want: homes(); print(f"{time.time() - t0:.0f} s")
