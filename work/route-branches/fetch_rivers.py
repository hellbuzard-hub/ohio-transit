"""The water of the wide rivers near the Toledo branch, as outlines, so that the search knows a wide river from a brook.
Run: python3 work/route-branches/fetch_rivers.py      Writes data/rivers_wide.json: [name or empty, rings]. Source: US Geological Survey, National Hydrography Dataset, https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/9 (stream or river, drawn as an area)"""
from geo import *
from net import ask, NHD
BOX = {"Sandusky": (-83.16, 41.35, -82.98, 41.43), "Vermilion": (-82.36, 41.27, -82.27, 41.36), "Huron": (-82.66, 41.27, -82.56, 41.36), "Portage": (-83.38, 41.43, -83.28, 41.52), "Black, both branches": (-82.17, 41.27, -82.05, 41.36)}
if __name__ == "__main__":
    f = D("rivers_wide.json"); have = json.load(open(f)) if os.path.exists(f) else {}
    for k, (a, b, c, d) in BOX.items():
        if k in have: continue
        r = ask(NHD + "9/query", {"where": "FTYPE=460", "geometry": f"{a},{b},{c},{d}", "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": "*", "returnGeometry": "true", "maxAllowableOffset": .00003, "geometryPrecision": 6}, tries=10).get("features", []); have[k] = [x["geometry"]["rings"] for x in r]; json.dump(have, open(f, "w"), separators=(",", ":")); print(k, len(r), "outlines", sum(len(q) for x in have[k] for q in x), "points", flush=True)
