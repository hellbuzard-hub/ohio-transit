"""Saves an air photo centred on a bridge's map point, so a hand ruling can be checked by eye.
Run: python3 look_from_above.py 3107531 1805401 ...      (bridge numbers; optional last word like 700 = half-width in feet)
Writes data/air/<number>.jpg, north up. The bridge's map point is the centre of the picture.
Photo source: Esri World Imagery, https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer
"""
import json, math, os, sys, urllib.parse, urllib.request
from lines71 import DATA
OUT = os.path.join(DATA, "air"); os.makedirs(OUT, exist_ok=True)
rows = json.load(open(os.path.join(DATA, "odot_near.json"))) + json.load(open(os.path.join(DATA, "odot_named_far.json")))
pos = {r["SFN"].strip(): (r.get("_lon") or r["LONGITUDE_DD"], r.get("_lat") or r["LATITUDE_DD"]) for r in rows}
args = sys.argv[1:]; half = 500
if args and args[-1].isdigit() and len(args[-1]) < 5: half = int(args.pop())
for sfn in args:
    lon, lat = pos[sfn]; dy = half / 364567.2; dx = dy / math.cos(math.radians(lat))
    q = urllib.parse.urlencode({"bbox": "%f,%f,%f,%f" % (lon - dx, lat - dy, lon + dx, lat + dy), "bboxSR": 4326, "imageSR": 3857, "size": "900,900", "format": "jpg", "f": "image"})
    req = urllib.request.Request("https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export?" + q, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=90) as r: b = r.read()
    open(os.path.join(OUT, sfn + ".jpg"), "wb").write(b)
    print(sfn, "saved,", len(b), "bytes; centre %.6f, %.6f; picture is %d ft across" % (lat, lon, 2 * half))
