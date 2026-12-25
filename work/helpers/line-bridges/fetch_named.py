"""A second net, so a long bridge whose map point sits far from the road is not missed:
every ODOT bridge record in the 15 I-71 counties whose "feature crossed" text has 71 (or 70, for the shared stretch in Columbus) in it.
Keeps the ones within 2,000 ft of I-71 that the first net (fetch_odot.py, 150 m) did not catch.

Run: python3 fetch_named.py     (after fetch_odot.py and fetch_overlap.py)
Source: https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0
"""
import json, os
from fetch_odot import ask, DATA
from lines71 import load, nearest
COUNTIES = "HAM WAR CLI GRE FAY MAD PIC FRA DEL MRW RIC ASD WAY MED CUY".split()

if __name__ == "__main__":
    got, off = [], 0
    while True:
        d = ask("Assets/Bridge_Inventory/MapServer/0", outFields="*", returnGeometry="true", resultOffset=off, resultRecordCount=1000, orderByFields="OBJECTID",
                where="(INVENT_FEAT LIKE '%71%' OR (COUNTY_CD='FRA' AND INVENT_FEAT LIKE '%70%')) AND COUNTY_CD IN (" + ",".join("'%s'" % c for c in COUNTIES) + ")")
        for f in d["features"]:
            a = f["attributes"]; a["_lon"] = (f.get("geometry") or {}).get("x"); a["_lat"] = (f.get("geometry") or {}).get("y"); got.append(a)
        if not d.get("exceededTransferLimit") or not d["features"]: break
        off += len(d["features"])
    have = {a["SFN"] for a in json.load(open(os.path.join(DATA, "odot_near.json")))}
    L = load(); extra = []
    for a in got:
        if a["SFN"] in have or a["_lon"] is None: continue
        dist = min(nearest(L["C"], a["_lon"], a["_lat"])[0], nearest(L["N"], a["_lon"], a["_lat"])[0])
        if dist <= 2000: a["_far_ft"] = round(dist); extra.append(a)
    json.dump(extra, open(os.path.join(DATA, "odot_named_far.json"), "w"))
    print(len(got), "records name 71 (or 70 in Franklin County);", len(extra), "of them are within 2,000 ft of I-71 and were not in the first net:")
    for a in sorted(extra, key=lambda a: a["_far_ft"]):
        print("  %5d ft | %s | on: %s | crosses: %s | %s | length %s ft" % (a["_far_ft"], a["SFN"], a["STR_LOC_CARRIED"], a["INVENT_FEAT"], a["NLFID"], a["OVRL_STR_LEN"]))
