"""Small helper: I-71 as two lines (C = northbound, N = southbound) with highway miles, in local feet. Used by build_table.py."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
LAT0 = 40.0; FT = 364567.2                      # feet per degree of latitude (about); longitude is scaled by each point's own latitude
def dxy(lon1, lat1, lon2, lat2):
    c = math.cos(math.radians((lat1 + lat2) / 2))
    return (lon2 - lon1) * FT * c * 1.00336, (lat2 - lat1) * FT   # 1.00336: the earth is a bit wider at the equator
def load():
    f = json.load(open(os.path.join(DATA, "road_geom.json")))
    seg = {"C": [], "N": []}
    for x in f:
        a = x["attributes"]
        if a["OVERLAP_INDICATOR"] != "P": continue
        off = a["STL_BEGIN_NBR"] - a["CTL_BEGIN_NBR"]
        for p in x["geometry"]["paths"]:
            for q, r in zip(p, p[1:]):
                if q[2] is None or r[2] is None: continue
                seg[a["CARDINALITY_CD"]].append((q[0], q[1], q[2] + off, r[0], r[1], r[2] + off, a))
    for k in seg: seg[k].sort(key=lambda s: s[2])
    return seg
def nearest(lines, lon, lat, box=0.02):
    """Closest point on a line: (distance ft, mile, road row, side: + = right of travel north)."""
    best = (9e9, None, None, 0)
    for s in lines:
        if min(abs(s[0] - lon), abs(s[3] - lon)) > box or min(abs(s[1] - lat), abs(s[4] - lat)) > box: continue
        ax, ay = dxy(lon, lat, s[0], s[1]); bx, by = dxy(lon, lat, s[3], s[4])
        ux, uy = bx - ax, by - ay; L2 = ux * ux + uy * uy
        t = 0 if L2 == 0 else max(0, min(1, -(ax * ux + ay * uy) / L2))
        px, py = ax + t * ux, ay + t * uy; d = math.hypot(px, py)
        if d < best[0]:
            cross = ux * (-py) - uy * (-px)       # + = the asked point lies left of the line
            best = (d, s[2] + t * (s[5] - s[2]), s[6], -1 if cross > 0 else 1)
    return best
