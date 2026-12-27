"""Fetches what the two branches have to miss: towns, built-up areas, lakes, parks, airports, scenic rivers, roads, streams and every building within about 2.6 miles.
The same public servers, questions and file layouts as work/route-own/fetch_map.py, on the ground beside the Turnpike and US-35. Saves each area as it goes; run again to fill what is missing.
Run: python3 work/route-branches/fetch_map.py towns air lakes parks      then: roads streams      and side by side: homes       then: join (puts the pieces into the final files)
Sources, all public, read only (place, use and size only; no names or addresses are asked for):
  towns, urban, rails, scenic, airports, roads   Ohio DOT, https://tims.dot.state.oh.us/ags/rest/services/ (Boundaries, Assets, Environmental, Roadway_Information)
  lakes, streams   US Geological Survey, National Hydrography Dataset, https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/ (12 and 6)
  parks            US Geological Survey, Protected Areas Database 4.1, https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0
  buildings        Oak Ridge National Laboratory and FEMA, USA Structures, https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/USA_Structures_View/FeatureServer/0
Writes: data/map_base.json, data/roads.json, data/streams.json, data/homes.npz (id, lon, lat, home yes or no, square feet, kind)"""
import math, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from shapely.geometry import LineString, Polygon, box
from net import *
HW = {k: np.array(v) for k, v in json.load(open(D("highway_lines.json"))).items()}; PARTS_DIR = os.path.join(H, "data", "parts"); os.makedirs(PARTS_DIR, exist_ok=True)
def band(q, wide):
    k = math.cos(math.radians(q[:, 1].mean())) * 69.172; p = LineString(np.column_stack([q[:, 0] * k, q[:, 1] * 69.0])).buffer(wide, cap_style="flat").simplify(.08); p = max(getattr(p, "geoms", [p]), key=lambda g: g.area); return Polygon([(x / k, y / 69.0) for x, y in p.exterior.coords])
TP, U35 = HW["Turnpike"], HW["US-35"]; AREAS = {}
# the wedge between the first line and the Turnpike, for every place the Cleveland branch could leave the first line
WEDGE = Polygon([(-81.755, 41.06), (-81.755, 41.36), (-81.90, 41.42), (-82.15, 41.44), (-82.40, 41.385), (-82.45, 41.375), (-82.45, 41.27), (-82.30, 41.21), (-82.05, 41.07), (-81.93, 41.00), (-81.80, 41.02)])
for i, (a, b) in enumerate(((-81.755, -81.95), (-81.95, -82.13), (-82.13, -82.45))): AREAS[f"wedge{i}"] = WEDGE.intersection(box(b, 40.9, a, 41.5))
cut = TP[(TP[:, 0] < -82.40)]
for i, (a, b) in enumerate(((-82.44, -82.78), (-82.78, -83.10), (-83.10, -83.40), (-83.40, -83.70))): AREAS[f"pike{i}"] = band(TP[(TP[:, 0] <= a + .02) & (TP[:, 0] >= b - .02)], 2.7)
for i, (a, b) in enumerate(((-83.48, -83.80), (-83.80, -83.99))): AREAS[f"us35_{i}"] = band(U35[(U35[:, 0] <= a + .02) & (U35[:, 0] >= b - .02)], 3.0)
AREAS["wedge3"] = Polygon([(-82.07, 40.93), (-81.93, 41.00), (-82.05, 41.07), (-82.30, 41.21), (-82.45, 41.27), (-82.66, 41.29), (-82.66, 41.22), (-82.40, 41.08), (-82.20, 40.95)])          # farm country further south, for leaving the first line earlier
AREAS["us35_2"] = Polygon([(-83.97, 39.60), (-83.97, 39.76), (-84.10, 39.80), (-84.16, 39.79), (-84.16, 39.64), (-84.10, 39.60)])          # Xenia to the edge of Dayton
AREAS["us35_3"] = Polygon([(-84.155, 39.64), (-84.155, 39.79), (-84.23, 39.79), (-84.23, 39.64)])          # on into Dayton along US-35, to count what stands there
AREAS["us35_4"] = box(-83.985, 39.55, -83.57, 39.655)                                             # farm country south of US-35: the Dayton branch turned out to want it
for i, b in enumerate(((-82.83, 41.272, -82.70, 41.315), (-83.085, 41.312, -82.935, 41.357), (-82.605, 41.258, -82.44, 41.296))): AREAS[f"edge{i}"] = box(*b)          # so that the map reaches 1.5 miles to each side of the Toledo branch
json.dump({k: [[round(x, 5), round(y, 5)] for x, y in p.exterior.coords] for k, p in AREAS.items()}, open(D("areas.json"), "w"))
def ring(p): return {"rings": [[[round(x, 5), round(y, 5)] for x, y in p.exterior.coords[::-1]]], "spatialReference": {"wkid": 4326}}
have = lambda n: os.path.exists(os.path.join(PARTS_DIR, n + ".json")); put = lambda n, v: json.dump(v, open(os.path.join(PARTS_DIR, n + ".json"), "w"), separators=(",", ":")); get = lambda n: json.load(open(os.path.join(PARTS_DIR, n + ".json")))
BOXES = ("-83.75,40.95,-81.70,41.75", "-84.35,39.50,-83.40,39.90")
def by_box(name, url, fields, offset=.0002):
    if not have(name): put(name, [r for b in BOXES for r in shapes(url, fields, b, offset=offset)])
    print(f"  {name}: {len(get(name))}, {time.time() - t0:.0f} s", flush=True)
def by_area(name, url, fields, where="1=1", offset=.0001, page=1000):
    for a, p in AREAS.items():
        if not have(f"{name}_{a}"): r = shapes(url, fields, ring(p), where, offset, page); put(f"{name}_{a}", r); print(f"  {name} {a}: {len(r):,}, {time.time() - t0:.0f} s", flush=True)
def homes():
    for a, p in AREAS.items():
        if have(f"homes_{a}"): continue
        q = {"where": "1=1", "geometry": json.dumps(ring(p)), "geometryType": "esriGeometryPolygon", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects"}; n = ask(ORNL + "/query", {**q, "returnCountOnly": "true"})["count"]
        g = lambda s: [[f["attributes"][k] for k in ("OBJECTID", "LONGITUDE", "LATITUDE", "OCC_CLS", "SQFEET")] for f in ask(ORNL + "/query", {**q, "outFields": "OBJECTID,LONGITUDE,LATITUDE,OCC_CLS,SQFEET", "returnGeometry": "false", "orderByFields": "OBJECTID", "resultOffset": s, "resultRecordCount": 2000})["features"]]
        with ThreadPoolExecutor(3) as ex: rows = [r for part in ex.map(g, range(0, n, 2000)) for r in part]
        put(f"homes_{a}", rows); print(f"  homes {a}: {n:,} buildings, {len(rows):,} read, {time.time() - t0:.0f} s", flush=True)
def join():
    B = {k: get(k) for k in ("towns", "urban", "rails", "scenic", "places", "air")}
    for k, i in (("lakes", "PERMANENT_IDENTIFIER"), ("parks", "OBJECTID")): L = {r[i]: r for a in AREAS for r in get(f"{k}_{a}")}; B[k] = list(L.values())
    json.dump(B, open(D("map_base.json"), "w"), separators=(",", ":")); L = {}
    for a in AREAS:
        for r in get(f"roads_{a}"): L[r["OBJECTID"]] = [r["NLF_ID"], r["ROUTE_TYPE"], str(r["ROUTE_NBR"] or "").lstrip("0"), r["STREET_NAME"], r["LANES_NBR"], r["ADT_TOTAL_NBR"], r["CARDINALITY_CD"], [[p[:2] for p in q] for q in r["paths"]]]
    json.dump(list(L.values()), open(D("roads.json"), "w"), separators=(",", ":")); S = {}
    for a in AREAS:
        for r in get(f"streams_{a}"): r = {k.lower(): v for k, v in r.items()}; S[r["permanent_identifier"]] = [r["gnis_name"], [[p[:2] for p in q] for q in r["paths"]]]
    json.dump(list(S.values()), open(D("streams.json"), "w"), separators=(",", ":")); seen = {r[0]: r for a in AREAS for r in get(f"homes_{a}") if r[1] and r[2]}; r = list(seen.values())
    np.savez_compressed(D("homes.npz"), id=np.array([x[0] for x in r]), lon=np.array([float(x[1]) for x in r]), lat=np.array([float(x[2]) for x in r]), home=np.array([str(x[3] or "").lower().startswith("res") for x in r]), sqft=np.array([float(x[4] or 0) for x in r], dtype=np.float32), kind=np.array([str(x[3] or "") for x in r]))
    print({k: len(v) for k, v in B.items()}, len(L), "pieces of road,", len(S), "pieces of named stream,", len(r), "buildings,", int(sum(str(x[3] or "").lower().startswith("res") for x in r)), "of them homes")
if __name__ == "__main__":
    t0 = time.time(); want = sys.argv[1:]
    if "towns" in want:
        by_box("towns", T + "Boundaries/Cities_and_Villages/MapServer/0", "CORPORATION_NAME,POP_2020"); by_box("urban", T + "Boundaries/Census_Urban_Areas/MapServer/0", "NAME20"); by_box("rails", T + "Assets/Rail_Lines/MapServer/0", "PRIMARY_OPERATOR,RR_SUBDIVISION,LINE_TYPE", .0001); by_box("scenic", T + "Environmental/Scenic_Rivers/MapServer/0", "RIVER_NAME", .0001); by_box("places", T + "Boundaries/Place/MapServer/0", "PLACE_NAME,COUNTY,SOURCE")
    if "air" in want: by_box("air", T + "Assets/Aviation_Facilities/MapServer/0", "AIRPORT_NAME,AIRPORT_USE,FAA_CLASSIFICATION")
    if "lakes" in want: by_area("lakes", NHD + "12", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE,AREASQKM", "AREASQKM > 0.008")
    if "parks" in want: by_area("parks", PAD, "OBJECTID,Unit_Nm,Loc_Nm,Mang_Type,Own_Type,Des_Tp,Category,GIS_Acres", offset=.0002)
    if "roads" in want: by_area("roads", T + "Roadway_Information/Road_Inventory/MapServer/0", "OBJECTID,NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD", offset=.00008, page=2000)
    if "streams" in want: by_area("streams", NHD + "6", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE", "GNIS_NAME IS NOT NULL", .00008)
    if "homes" in want: homes()
    if "join" in want: join()
    print(f"done in {time.time() - t0:.0f} s")
