"""Who owns the big land near each mega site? Adds up parcels by the owner's mailing address on Ohio's public
statewide parcel map (it holds no owner names). Read only. Writes mega_parcels.json, which mega.py reads."""
import json, math, urllib.parse, urllib.request, collections
U = "https://services2.arcgis.com/MlJ0G8iWUyC7jAmu/arcgis/rest/services/OhioStatewidePacels_full_view/FeatureServer/0"
SITES = {  # lon, lat, half-width miles
    "Jeffersonville": (-83.585, 39.625, 3.5), "Conneaut": (-80.545, 41.955, 2.5), "Lorain": (-82.13, 41.445, 2.5),
    "Perry": (-81.143, 41.801, 1.5), "New Albany (Intel)": (-82.72, 40.10, 3.0), "Haverhill": (-82.83, 38.585, 2.5), "Conesville": (-81.88, 40.185, 3.5)}
def get(path, **q):
    q["f"] = "json"
    r = urllib.request.Request(U + path, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(r, timeout=50))
out = {}
import sys
for name, (x, y, h) in SITES.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    dy, dx = h / 69, h / 69 / math.cos(math.radians(y)); rows = []; off = 0
    while True:
        d = get("/query", geometry=f"{x-dx},{y-dy},{x+dx},{y+dy}", geometryType="esriGeometryEnvelope", inSR=4326,
                spatialRel="esriSpatialRelIntersects", where="1=1", outFields="LocalParcelID,StateLUC,SitusAddressAll,MailAddressAll,LandArea,Shape__Area,CurrentTo",
                returnGeometry="false", returnCentroid="true", outSR=4326, resultOffset=off, resultRecordCount=2000)
        if "error" in d: print(name, d["error"]); break
        rows += d["features"]; off += 2000
        if not d.get("exceededTransferLimit") or off > 16000: break
    k = 1 / 43560   # the map stores square feet: Honda parcel 454.0 ac listed, 453.7 by shape
    by = collections.defaultdict(lambda: [0, 0, 0, 0, set()])
    for r in rows:
        a = r["attributes"]; ac = (a["Shape__Area"] or 0) * k; b = by[" ".join((a["MailAddressAll"] or "?").upper().split())]
        c = r.get("centroid") or {"x": x, "y": y}
        b[0] += ac; b[1] += 1; b[2] += c["x"] * ac; b[3] += c["y"] * ac; b[4].add(str(a["StateLUC"]))
    top = sorted(by.items(), key=lambda t: -t[1][0])[:16]
    out[name] = {"parcels": len(rows), "data_date": str(rows[0]["attributes"]["CurrentTo"]) if rows else None, "top": [
        {"mail": m, "acres": round(v[0]), "parcels": v[1], "lon": round(v[2]/v[0], 4), "lat": round(v[3]/v[0], 4), "use": sorted(v[4])[:4]} for m, v in top if v[0] > 0]}
    print("\n==", name, len(rows), "parcels", out[name]["data_date"])
    for t in out[name]["top"]: print(f'{t["acres"]:6} ac {t["parcels"]:4}  {t["mail"][:52]:52} {t["lon"]},{t["lat"]} {t["use"]}')
import os
P = "work/factory-planner/mega_parcels.json"
old = json.load(open(P)) if os.path.exists(P) else {}
old.update(out); json.dump(old, open(P, "w"), indent=1)
