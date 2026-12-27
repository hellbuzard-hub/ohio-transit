"""Public parks and other protected land beside the last miles of the first line and the first miles of the branch to Toledo, so the search for Cleveland's port leaves them out.
Source: US Geological Survey, Protected Areas Database, https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0  (private owners' names are not kept)
Run: python3 work/lead/north_yard/parks.py      writes parks.json beside it"""
import json, os, urllib.parse, urllib.request
PUBLIC = dict(FED="federal", STAT="state", LOC="local government", DIST="park or water district", JNT="joint")
def owner(a):
    """the owner's name only when it is a public body. Private owners' names stay out of our files, even though the public map shows them"""
    return (a.get("Loc_Own") or PUBLIC[a["Own_Type"]]) if a.get("Own_Type") in PUBLIC else "private or not known"
def title(a): return a["Unit_Nm"] if a.get("Own_Type") in PUBLIC else "protected land in private hands"
H = os.path.dirname(os.path.abspath(__file__)); URL = "https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0/query"
def ask(box):
    out, at = [], 0
    while True:
        p = dict(where="1=1", geometry=",".join(map(str, box)), geometryType="esriGeometryEnvelope", inSR=4326, spatialRel="esriSpatialRelIntersects", outFields="Unit_Nm,Loc_Own,Own_Type,Des_Tp,Pub_Access,GIS_Acres", returnGeometry="true", outSR=4326, maxAllowableOffset=.00005, resultOffset=at, resultRecordCount=200, f="json")
        with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(p), timeout=60) as r: j = json.load(r)
        assert "error" not in j, j; out += j["features"]; at += len(j["features"])
        if not j.get("exceededTransferLimit"): return out
if __name__ == "__main__":
    rows = []; seen = set()
    for box in ((-81.95, 41.02, -81.74, 41.20), (-81.90, 41.20, -81.74, 41.33), (-82.12, 41.24, -81.90, 41.36)):          # Medina County's I-71, Strongsville, the first miles of the branch
        for f in ask(box):
            a = f["attributes"]; key = (a["Unit_Nm"], a["Loc_Own"], a["GIS_Acres"], len(f["geometry"]["rings"]))
            if key not in seen: seen.add(key); rows.append(dict(name=title(a), owner=owner(a), kind=a["Own_Type"], use=a["Des_Tp"], acres=a["GIS_Acres"], rings=[[[round(x, 6), round(y, 6)] for x, y in r] for r in f["geometry"]["rings"]]))
    json.dump(rows, open(os.path.join(H, "parks.json"), "w", encoding="utf-8"), separators=(",", ":")); print(len(rows), "pieces,", round(os.path.getsize(os.path.join(H, "parks.json")) / 1e3), "kB"); print(sorted({(r["owner"] or "?", r["name"]) for r in rows})[:60])
