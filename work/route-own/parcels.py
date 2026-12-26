"""How many pieces of land the strip touches, beside I-71 and on the farmland part round Columbus. Counts only: no names, no addresses, nothing about any owner is asked for or kept.
Run: python3 work/route-own/parcels.py       After line.py. Needs a network (about a minute). Writes data/parcels.json
Source: Ohio's statewide parcel map, https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0"""
from line import *
U = "https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0/query"
if __name__ == "__main__":
    J = json.load(open(D("line.json"))); mile, lon, lat, k = (np.array(J[q]) for q in ("mile", "lon", "lat", "kind")); out = {}
    def count(r, ft): p = [[round(float(x), 6), round(float(y), 6)] for x, y in zip(lon[r][::3], lat[r][::3])]; d = ask(U, {"where": "1=1", "geometry": json.dumps({"paths": [p], "spatialReference": {"wkid": 4326}}), "geometryType": "esriGeometryPolyline", "inSR": 4326, "spatialRel": "esriSpatialRelIntersects", **({"distance": ft, "units": "esriSRUnit_Foot"} if ft else {}), "returnCountOnly": "true", "f": "json"}); return d.get("count", d)
    for q, nm in (("own", "own land beside I-71"), ("farm", "farmland round Columbus")):
        i = np.flatnonzero(k == q); runs_ = np.split(i, np.flatnonzero(np.diff(i) > 1) + 1); parts = [r[a:a + 151] for r in runs_ for a in range(0, len(r) - 1, 150)]; o = {}
        for ft in (0, 65):
            with ThreadPoolExecutor(3) as ex: n = list(ex.map(lambda r: count(r, ft), parts))
            bad = [x for x in n if not isinstance(x, int)]; o[str(ft)] = sum(x for x in n if isinstance(x, int)); print(f"{nm}, within {ft} ft of the middle: {o[str(ft)]} pieces of land in {len(parts)} parts, {len(bad)} parts without an answer", bad[:1], flush=True); assert not bad
        o["miles"] = float(sum(mile[r[-1]] - mile[r[0]] for r in runs_)); o["counted_twice_at_most"] = len(parts) - len(runs_); out[q] = o
    json.dump({**out["own"], "farmland": out["farm"]}, open(D("parcels.json"), "w")); print(out)
