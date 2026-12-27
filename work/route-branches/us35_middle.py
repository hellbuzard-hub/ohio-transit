"""Could the last miles into Dayton run in the middle of US-35, the way the first line's last 13 miles run in the middle of I-71? Reads the state's own record of the middle's width from Xenia to downtown.
Run: python3 work/route-branches/us35_middle.py      Needs a network. Writes data/us35_middle.json. Source: Ohio DOT road inventory, https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0"""
from geo import *
from net import ask, T
if __name__ == "__main__":
    U = T + "Roadway_Information/Road_Inventory/MapServer/0/query"; cols = "COUNTY_CD CTL_BEGIN_NBR CTL_END_NBR SEGMENT_LENGTH_NBR MEDIAN_TYPE_CD MEDIAN_WIDTH_NBR LANES_NBR ROADWAY_WIDTH SHOULDER_PVD_WIDTH_IN_LT SPEED_LIMIT_NBR ADT_TOTAL_NBR SEGMENT_DESCRIPTION_TXT".split(); R = []
    for c in ("GRE", "MOT"):
        d = ask(U, {"where": f"ROUTE_TYPE='US' AND ROUTE_NBR='00035' AND CARDINALITY_CD='C' AND COUNTY_CD='{c}'", "outFields": ",".join(cols), "returnGeometry": "true", "outSR": 4326, "maxAllowableOffset": .001, "geometryPrecision": 5})
        for f in d["features"]: a = f["attributes"]; q = f["geometry"]["paths"]; R.append(dict(a, lon0=q[0][0][0], lat0=q[0][0][1], lon1=q[-1][-1][0], lat1=q[-1][-1][1]))
    R.sort(key=lambda a: (a["COUNTY_CD"] != "GRE", -a["CTL_BEGIN_NBR"])); json.dump(R, open(D("us35_middle.json"), "w"), indent=0); out = []
    for a in R:
        k = (a["COUNTY_CD"], a["MEDIAN_WIDTH_NBR"], a["MEDIAN_TYPE_CD"], a["LANES_NBR"])
        if out and out[-1][0] == k: out[-1][1] = min(out[-1][1], a["CTL_BEGIN_NBR"]); out[-1][3] += a["CTL_END_NBR"] - a["CTL_BEGIN_NBR"]; out[-1][4:6] = [min(out[-1][4], a["lon0"]), max(out[-1][5], a["lon1"])]
        else: out.append([k, a["CTL_BEGIN_NBR"], a["CTL_END_NBR"], a["CTL_END_NBR"] - a["CTL_BEGIN_NBR"], a["lon0"], a["lon1"]])
    for k, a, z, m, x, y in out:
        if x < -83.88 or y < -83.88: print(f"  {k[0]} mile {a:6.2f} to {z:6.2f} ({m:4.2f} mi)  middle {k[1]} ft, type {k[2]}, lanes {k[3]}   lon {x:.3f} to {y:.3f}")
