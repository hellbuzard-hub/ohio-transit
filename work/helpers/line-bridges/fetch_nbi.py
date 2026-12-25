"""Reads the same bridges from the federal National Bridge Inventory (NBI), as served by the US DOT's NTAD map server.
It holds what ODOT's layer leaves out: item 10 (height over the route), 55 and 56 (side room to legs or walls).

Run: python3 fetch_nbi.py     (after fetch_odot.py and fetch_named.py)
Source: https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0  (data as of June 20, 2025)
"""
import json, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
URL = "https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/query"

def ask(where):
    out, off = [], 0
    while True:
        body = urllib.parse.urlencode({"f": "json", "where": where, "outFields": "*", "returnGeometry": "false",
                                       "resultOffset": off, "resultRecordCount": 1000}).encode()
        for k in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(URL, data=body), timeout=120) as r: d = json.load(r)
                if "error" in d: raise RuntimeError(d["error"])
                break
            except Exception as e:
                print("retry", k, str(e)[:200]); time.sleep(2 + 3 * k)
        else: raise SystemExit("gave up")
        out += [f["attributes"] for f in d["features"]]
        if not d.get("exceededTransferLimit"): return out
        off += len(d["features"])

if __name__ == "__main__":
    near = json.load(open(os.path.join(DATA, "odot_near.json")))
    far = os.path.join(DATA, "odot_named_far.json")            # the second net, from fetch_named.py
    if os.path.exists(far): near += json.load(open(far))
    ids = sorted({a["SFN"].strip() for a in near if a["SFN"]})
    got = []
    for i in range(0, len(ids), 80):
        got += ask("STATE_CODE_001='39' AND STRUCTURE_NUMBER_008 IN (" + ",".join(f"'{s}'" for s in ids[i:i + 80]) + ")")
        print(len(got), end=" ", flush=True)
    print()
    r71 = ask("STATE_CODE_001='39' AND ROUTE_NUMBER_005D='00071'")
    txt = ask("STATE_CODE_001='39' AND (FEATURES_DESC_006A LIKE '%71%') AND COUNTY_CODE_003 IN ('061','165','027','057','047','129','097','049','041','117','139','005','169','103','035')")
    print(len(got), "by number,", len(r71), "tagged route 71,", len(txt), "with 71 in the text")
    keep = {}
    for a in got + r71 + txt: keep[(a["STRUCTURE_NUMBER_008"].strip(), a["RECORD_TYPE_005A"])] = a
    json.dump(list(keep.values()), open(os.path.join(DATA, "nbi_near.json"), "w"))
    print(len(keep), "kept")
