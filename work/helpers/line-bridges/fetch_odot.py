"""Reads I-71's line and the bridge records near it from ODOT's public map server. Saves small JSON files in data/.

Run: python3 fetch_odot.py       (run inside work/helpers/line-bridges; needs only Python 3 and a network)
Sources (open in a browser to see them):
  road line : https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0
  bridges   : https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0
"""
import json, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); os.makedirs(DATA, exist_ok=True)
BASE = "https://tims.dot.state.oh.us/ags/rest/services/"

def ask(layer, **q):
    q = {"f": "json", "outSR": 4326, **q}
    body = urllib.parse.urlencode(q).encode()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + layer + "/query", data=body), timeout=120) as r:
                d = json.load(r)
            if "error" in d: raise RuntimeError(d["error"])
            return d
        except Exception as e:
            print("retry", k, layer, str(e)[:200]); time.sleep(2 + 3 * k)
    raise SystemExit("gave up on " + layer)

def road():
    d = ask("Roadway_Information/Road_Inventory/MapServer/0", where="ROUTE_TYPE='IR' AND ROUTE_NBR='00071'",
            outFields="NLF_ID,COUNTY_CD,CARDINALITY_CD,CTL_BEGIN_NBR,CTL_END_NBR,STL_BEGIN_NBR,STL_END_NBR,MEDIAN_TYPE_CD,MEDIAN_WIDTH_NBR,LANES_NBR,"
                      "SURFACE_WIDTH_LEFT,SURFACE_WIDTH_RIGHT,ROADWAY_WIDTH,OVERLAP_INDICATOR,AREA_CODE_NBR",
            returnGeometry="true", returnM="true")
    json.dump(d["features"], open(os.path.join(DATA, "road_geom.json"), "w"))
    return d["features"]

def bridges():
    """Every bridge record whose text, county and place could put it on I-71: ask by a thin band around the line."""
    feats = json.load(open(os.path.join(DATA, "road_geom.json")))
    seen = {}
    lines = [[ [p[0], p[1]] for p in path] for f in feats for path in f["geometry"]["paths"]]
    # send the line in chunks so each request stays small
    chunk, n = [], 0
    def send(ch):
        d = ask("Assets/Bridge_Inventory/MapServer/0", where="1=1", outFields="*", returnGeometry="true",
                geometry=json.dumps({"paths": ch, "spatialReference": {"wkid": 4326}}), geometryType="esriGeometryPolyline",
                inSR=4326, spatialRel="esriSpatialRelIntersects", distance=150, units="esriSRUnit_Meter")
        for f in d["features"]:
            a = f["attributes"]; a["_lon"] = (f.get("geometry") or {}).get("x"); a["_lat"] = (f.get("geometry") or {}).get("y")
            seen[(a["SFN"], a["OBJECTID"])] = a
    for l in lines:
        # thin the line to about 1 point in 3 to keep the request small, always keep the ends
        l2 = l if len(l) < 8 else l[::3] + [l[-1]]
        chunk.append(l2); n += len(l2)
        if n > 400: send(chunk); print(len(seen), end=" ", flush=True); chunk, n = [], 0
    if chunk: send(chunk)
    print()
    json.dump(list(seen.values()), open(os.path.join(DATA, "odot_near.json"), "w"))
    return seen

if __name__ == "__main__":
    r = road(); print(len(r), "road pieces", sum(len(p) for f in r for p in f["geometry"]["paths"]), "points")
    b = bridges(); print(len(b), "bridge records within 150 m of I-71")
