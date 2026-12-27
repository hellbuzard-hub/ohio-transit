"""One small, careful way to ask the public map servers, shared by every script here. Plain client name, a few tries, then it stops. Nothing to run here."""
import json, os, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); D = lambda n: os.path.join(H, "data", n); os.makedirs(os.path.join(H, "data"), exist_ok=True)
T = "https://tims.dot.state.oh.us/ags/rest/services/"; NHD = "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/"; PAD = "https://services.arcgis.com/v01gqwM5QqNysAAi/arcgis/rest/services/Manager_Name_PADUS/FeatureServer/0"; ORNL = "https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/USA_Structures_View/FeatureServer/0"
def ask(url, q, tries=4, timeout=100):
    """one small question to an ArcGIS map server; returns its answer as a dictionary"""
    for k in range(tries):
        try:
            r = urllib.request.Request(url, data=urllib.parse.urlencode({**q, "f": "json"}).encode(), headers={"User-Agent": "python-urllib"}); d = json.load(urllib.request.urlopen(r, timeout=timeout))
            if "error" not in d: return d
            print("  server says", str(d["error"])[:140], flush=True)
        except Exception as e: print("  try again:", str(e)[:90], flush=True)
        time.sleep(3 * (k + 1))
    raise SystemExit("gave up on " + url)
def shapes(url, fields, geom=None, where="1=1", offset=.0002, page=1000, kind="esriGeometryPolygon"):
    """every shape inside geom (a polygon in longitude and latitude), page by page"""
    out, start = [], 0; q0 = {"where": where, "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects", "outFields": fields, "returnGeometry": "true", "maxAllowableOffset": offset, "geometryPrecision": 5, "resultRecordCount": page}
    if geom is not None: q0.update({"geometry": geom if isinstance(geom, str) else json.dumps(geom), "geometryType": "esriGeometryEnvelope" if isinstance(geom, str) else kind})
    while True:
        d = ask(url + "/query", {**q0, "resultOffset": start}); out += [{**f["attributes"], **{k: v for k, v in f["geometry"].items() if k in ("rings", "paths", "x", "y")}} for f in d["features"] if f.get("geometry")]; start += len(d["features"])
        if not d.get("exceededTransferLimit") or not d["features"]: return out
