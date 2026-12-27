"""Roads, streams and buildings for the last 12 miles, where our line runs in the middle of I-71. The route study didn't need them; the 3D picture does.
Same public servers as work/route-own/fetch_map.py (Ohio DOT road inventory, US Geological Survey streams, USA Structures). Run: python3 work/lead/world/fetch_north.py    About a minute. Writes data/north.json"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "route-own")); import fetch_map as F
P = [(218.5, 222.0), (222.0, 225.5), (225.5, 229.0), (229.0, 232.5)]; t0 = time.time()
def roads(p): return [[r["NLF_ID"], r["ROUTE_TYPE"], str(r["ROUTE_NBR"] or "").lstrip("0"), r["STREET_NAME"], r["LANES_NBR"], r["ADT_TOTAL_NBR"], r["CARDINALITY_CD"], [[q[:2] for q in s] for s in r["paths"]], r["OBJECTID"]] for r in F.shapes(F.T + "Roadway_Information/Road_Inventory/MapServer/0", "OBJECTID,NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD", F.corridor(*p, 1.6), offset=.00008, page=2000)]
def streams(p): return [[r["gnis_name"], [[q[:2] for q in s] for s in r["paths"]], r["permanent_identifier"]] for r in ({k.lower(): v for k, v in x.items()} for x in F.shapes(F.NHD + "6", "PERMANENT_IDENTIFIER,GNIS_NAME,FTYPE", F.corridor(*p, 1.6), "GNIS_NAME IS NOT NULL", .00008))]
def homes(p):
    q = {"where": "1=1", "geometry": json.dumps(F.corridor(*p, 1.6)), "geometryType": "esriGeometryPolygon", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "OBJECTID,LONGITUDE,LATITUDE,OCC_CLS,SQFEET", "returnGeometry": "false", "orderByFields": "OBJECTID", "resultRecordCount": 2000}; out, s = [], 0
    while True:
        d = F.ask(F.ORNL, {**q, "resultOffset": s}); f = d["features"]; out += [[a["OBJECTID"], a["LONGITUDE"], a["LATITUDE"], a["OCC_CLS"], a["SQFEET"]] for a in (x["attributes"] for x in f)]; s += len(f)
        if len(f) < 2000: return out
with ThreadPoolExecutor(4) as ex: R, S, B = ([r for part in ex.map(f, P) for r in part] for f in (roads, streams, homes))
R = list({r[8]: r[:8] for r in R}.values()); S = list({r[2]: r[:2] for r in S}.values()); B = [b for b in {b[0]: b for b in B}.values() if b[1] and b[2]]
json.dump(dict(roads=R, streams=S, homes=B), open(os.path.join(H, "data", "north.json"), "w"), separators=(",", ":")); print(len(R), "roads,", sum(r[1] == "IR" for r in R), "of them interstate;", len(S), "streams;", len(B), "buildings;", f"{time.time() - t0:.0f} s")
