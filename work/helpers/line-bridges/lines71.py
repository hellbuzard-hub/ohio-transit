"""I-71 as two lines with highway miles: C = the northbound road's centre line, N = the southbound road's centre line.
Built from ODOT's road inventory (data/road_geom.json, read by fetch_odot.py). In downtown Columbus I-71 shares
I-70's road for 1.3 miles; there the southbound line comes from I-70's westbound line (data/i70_fra.json, fetch_overlap.py).

Highway mile = ODOT's state log mile: 0 at the Ohio River, rising north. ODOT's mile-marker layer
(https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/State_Milepost/MapServer/0) sits on it within 0.001 mile.
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
FT = 364567.2                                   # feet in one degree of latitude near 40 north

def dxy(lon1, lat1, lon2, lat2):
    c = math.cos(math.radians((lat1 + lat2) / 2))
    return (lon2 - lon1) * FT * c * 1.00336, (lat2 - lat1) * FT

def nearest(lines, lon, lat, box=0.02):
    """Closest point on a line: (distance ft, mile, road record)."""
    best = (9e9, None, None)
    for s in lines:
        if min(abs(s[0] - lon), abs(s[3] - lon)) > box or min(abs(s[1] - lat), abs(s[4] - lat)) > box: continue
        ax, ay = dxy(lon, lat, s[0], s[1]); bx, by = dxy(lon, lat, s[3], s[4])
        ux, uy = bx - ax, by - ay; L2 = ux * ux + uy * uy
        t = 0 if L2 == 0 else max(0, min(1, -(ax * ux + ay * uy) / L2))
        d = math.hypot(ax + t * ux, ay + t * uy)
        if d < best[0]: best = (d, s[2] + t * (s[5] - s[2]), s[6])
    return best

def load():
    seg = {"C": [], "N": []}; shared = []
    for x in json.load(open(os.path.join(DATA, "road_geom.json"))):
        a = x["attributes"]; off = a["STL_BEGIN_NBR"] - a["CTL_BEGIN_NBR"]
        for p in x["geometry"]["paths"]:
            for q, r in zip(p, p[1:]):
                if q[2] is None or r[2] is None: continue
                s = (q[0], q[1], q[2] + off, r[0], r[1], r[2] + off, a)
                seg[a["CARDINALITY_CD"]].append(s)
                if a["OVERLAP_INDICATOR"] == "S": shared.append(s)
    # the shared stretch: borrow I-70's lanes and median for the northbound line, and I-70's westbound line as our southbound line
    i70 = json.load(open(os.path.join(DATA, "i70_fra.json")))
    c70 = [(q[0], q[1], 0, r[0], r[1], 0, x["attributes"]) for x in i70 if x["attributes"]["CARDINALITY_CD"] == "C"
           for p in x["geometry"]["paths"] for q, r in zip(p, p[1:])]
    for i, s in enumerate(seg["C"]):
        if s[6]["OVERLAP_INDICATOR"] == "S":
            d, _, a70 = nearest(c70, (s[0] + s[3]) / 2, (s[1] + s[4]) / 2)
            a = dict(s[6]); a.update({k: a70[k] for k in ("MEDIAN_TYPE_CD", "MEDIAN_WIDTH_NBR", "LANES_NBR", "SURFACE_WIDTH_LEFT", "SURFACE_WIDTH_RIGHT")}); a["_from_i70"] = True
            seg["C"][i] = s[:6] + (a,)
    shared = [s for s in seg["C"] if s[6]["OVERLAP_INDICATOR"] == "S"]
    for x in i70:
        if x["attributes"]["CARDINALITY_CD"] != "N": continue
        for p in x["geometry"]["paths"]:
            for q, r in zip(p, p[1:]):
                d1, m1, a1 = nearest(shared, q[0], q[1]); d2, m2, a2 = nearest(shared, r[0], r[1])
                if d1 < 250 and d2 < 250 and abs(m1 - m2) > 1e-6: seg["N"].append((q[0], q[1], m1, r[0], r[1], m2, a1))
    for k in seg: seg[k].sort(key=lambda s: s[2])
    return seg

if __name__ == "__main__":
    L = load()
    for k in "CN": print(k, len(L[k]), "pieces, mile", round(L[k][0][2], 3), "to", round(max(s[5] for s in L[k]), 3))
    mp = [m for m in json.load(open(os.path.join(DATA, "mileposts.json")))["features"] if "IR00071" in m["attributes"]["NLF_ID"]]
    worst = max(abs(m["attributes"]["MILEPOST"] - nearest(L["C"], *m["geometry"]["points"][0])[1]) for m in mp)
    print(len(mp), "mile markers checked; worst gap between marker and our mile: %.4f mile" % worst)
