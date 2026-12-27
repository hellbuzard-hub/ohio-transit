"""The two highways' own middle lines, from Ohio DOT's road inventory. Run: python3 work/route-branches/fetch_roads0.py     Writes data/highways.json (longitude, latitude, piece by piece)"""
from net import *
U = T + "Roadway_Information/Road_Inventory/MapServer/0"; F = "OBJECTID,NLF_ID,ROUTE_TYPE,ROUTE_NBR,STREET_NAME,LANES_NBR,ADT_TOTAL_NBR,CARDINALITY_CD,CTL_BEGIN_NBR,CTL_END_NBR"
out = {}
for nm, w, box in (("I-80", "NLF_ID LIKE '%IR00080%'", "-83.80,41.15,-81.60,41.72"), ("I-90", "NLF_ID LIKE '%IR00090%'", "-83.80,41.15,-81.95,41.72"), ("US-35", "NLF_ID LIKE '%US00035%'", "-84.30,39.50,-83.40,39.85"), ("I-71", "NLF_ID LIKE '%IR00071%'", "-83.80,39.45,-83.40,39.75")):
    try: r = shapes(U, F, box, w, .00005, 2000)
    except SystemExit: r = shapes(U, "*", box, w, .00005, 1000)
    out[nm] = r; print(nm, len(r), sorted({x["NLF_ID"] for x in r})[:20], {k: v for k, v in r[0].items() if k != "paths"} if r else "")
json.dump(out, open(D("highways.json"), "w"), separators=(",", ":"))
