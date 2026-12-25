"""Gets truck counts, lanes and median widths on the interstates of the route from the federal road file (HPMS, data year 2025 list), and saves them in data/.
Run: python3 work/sea-line/fetch_trucks.py     Source: https://geo.dot.gov/server/rest/services/Hosted/HPMS_FULL_OH_2025/FeatureServer/0 (and PA, WV, NJ, MD, VA)
aadt_combination = tractor-trailers a day, both ways; aadt_single_unit = straight trucks. Writes data/hpms_<state>_<road>.json"""
import json, os, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda n: os.path.join(HERE, "data", n)
WANT = {"OH": (70, 76, 80, 71, 77, 270), "WV": (70, 64, 68, 77), "PA": (70, 76, 78, 80, 81, 79, 276), "NJ": (78, 80, 95), "MD": (70, 68), "VA": (64, 81)}
F = "data_year,route_id,begin_point,end_point,route_number,route_signing,facility_type,through_lanes,median_type,median_width,aadt,aadt_combination,aadt_single_unit,aadt_combination_vd,county_id,terrain_type"
def ask(st, road):
    out, off = [], 0
    while True:
        q = dict(where=f"route_number={road} AND f_system=1 AND aadt>0", outFields=F, returnGeometry="true", outSR=4326, geometryPrecision=4, maxAllowableOffset=0.003, resultOffset=off, resultRecordCount=2000, orderByFields="objectid", f="json")
        u = f"https://geo.dot.gov/server/rest/services/Hosted/HPMS_FULL_{st}_2025/FeatureServer/0/query"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, data=urllib.parse.urlencode(q).encode(), headers={"User-Agent": "python-urllib"}), timeout=120))
        if "error" in d: print(st, road, d["error"]); break
        fs = d.get("features", []); off += len(fs)
        for x in fs:
            p = x.get("geometry", {}).get("paths") or []
            a = dict(x["attributes"]); a["path"] = [q for part in p for q in part]; out.append(a)
        if not d.get("exceededTransferLimit") or not fs: break
    return out
for st, roads in WANT.items():
    for r in roads:
        f = D(f"hpms_{st}_{r}.json")
        if os.path.exists(f): continue
        try: v = ask(st, r)
        except Exception as e: print("FAIL", st, r, repr(e)[:120]); continue
        json.dump(v, open(f, "w"), separators=(",", ":")); print(st, r, len(v), "rows", os.path.getsize(f) // 1000, "kB", v[0]["data_year"] if v else "")
