"""How many pieces of land the strip of each branch touches. Counts only: no names, no addresses, nothing about any owner is asked for or kept.
Run: python3 work/route-branches/parcels.py       After line.py. Needs a network (about a minute). Writes data/parcels.json
Source: Ohio's statewide parcel map, https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0"""
from concurrent.futures import ThreadPoolExecutor
from geo import *
from net import ask
U = "https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0/query"
def count(b):
    J = json.load(open(D(f"line_{b}.json"))); lon, lat = np.array(J["lon"]), np.array(J["lat"]); parts = [np.arange(a, min(a + 301, len(lon))) for a in range(0, len(lon) - 1, 300)]; o = {}
    def one(r, ft): p = [[round(float(x), 6), round(float(y), 6)] for x, y in zip(lon[r][::4], lat[r][::4])]; return ask(U, {"where": "1=1", "geometry": json.dumps({"paths": [p], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryPolyline", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", **({"distance": ft, "units": "esriSRUnit_Foot"} if ft else {}), "returnCountOnly": "true"}, tries=6)["count"]
    for ft in (0, 65):
        with ThreadPoolExecutor(3) as ex: n = list(ex.map(lambda r: one(r, ft), parts))
        o[str(ft)] = sum(n); print(f"{NAME[b]}, within {ft} ft of the middle: {sum(n)} pieces of land, in {len(parts)} parts", flush=True)
    return dict(o, miles=J["mile"][-1], counted_twice_at_most=len(parts) - 1)
if __name__ == "__main__": json.dump({b: count(b) for b in NAME}, open(D("parcels.json"), "w"), indent=0)
