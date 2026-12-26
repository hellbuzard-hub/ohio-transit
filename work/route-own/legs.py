"""What the legs of the seven old bridges stand on, by the state's own bridge records, and how deep the dig goes beside them.
Run: python3 work/route-own/legs.py       After tests_own.py. Needs a network (seconds). Writes data/legs.json
Source: Ohio DOT bridge inventory, item 536 (pier foundation), https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0 ; what the codes mean: the same address with /metadata"""
import csv, json, os, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); U = "https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0/query"
CODE = {"1": "steel piles", "2": "concrete piles", "3": "drilled concrete shafts", "4": "concrete pads in the soil, no piles", "5": "timber piles", "6": "rock", "7": "steel piles"}      # the state's short list; it leaves out 8
STAY = json.load(open(os.path.join(H, "data", "tests.json")))["stay"]; RAW = list(csv.DictReader(open(os.path.join(H, "..", "line-engineer", "data", "i71_bridges_raw.csv"), encoding="utf-8")))
FLOOR = .75 + 1 + 1 - 7 / 12                                             # ft from the lanes down to the bottom of the dig with no dip: 9 in of rail and clip, 1 ft of slab, 1 ft of stone, less the 7 in the rail stands over the lanes (work/line-engineer/draw.py, costs.py)
if __name__ == "__main__":
    sfn = {min(RAW, key=lambda r: abs(float(r["mile"]) - b["i71_mile"]))["SFN"]: b for b in STAY}; q = {"where": "SFN IN (" + ",".join(f"'{k}'" for k in sfn) + ")", "outFields": "SFN,PIER_PRED_CD,MAIN_SPANS", "returnGeometry": "false", "f": "json"}
    d = json.load(urllib.request.urlopen(urllib.request.Request(U, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"}), timeout=90))["features"]; out = []
    for f in d: a = f["attributes"]; b = sfn[a["SFN"]]; out.append(dict(i71_mile=b["i71_mile"], bridge=b["bridge"], code=a["PIER_PRED_CD"], legs_stand_on=CODE.get(a["PIER_PRED_CD"], "not in the state's short list"), dig_ft=b["dig_ft"], bottom_of_dig_below_lanes_ft=round(FLOOR + b["dig_ft"], 1)))
    out.sort(key=lambda r: r["i71_mile"]); json.dump(out, open(os.path.join(H, "data", "legs.json"), "w"), indent=1); [print(r) for r in out]
