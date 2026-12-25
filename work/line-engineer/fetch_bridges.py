"""Reads the shape of I-71 and every bridge on, over or beside it from ODOT's public map server.

Run: python3 work/line-engineer/fetch_bridges.py     Needs numpy and a network. Takes about a minute.
Sources: Ohio DOT TIMS, https://tims.dot.state.oh.us/ags/rest/services/
         Roadway_Information/Road_Inventory/MapServer/0   (road shape and state log miles)
         Assets/Bridge_Inventory/MapServer/0              (one row per bridge, federal NBI items)
Writes: data/i71_shape.json     [state log mile, longitude, latitude] along the road
        data/i71_bridges_raw.csv  every bridge record within 250 ft of the road, with its mile
"""
import csv
import json
import math
import os
import urllib.parse
import urllib.request

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
BASE = "https://tims.dot.state.oh.us/ags/rest/services/"
FT_LAT = 364_567.0                      # feet in one degree of latitude at 40 north


def ask(layer, **q):
    body = urllib.parse.urlencode({"f": "json", "outSR": 4326, **q}).encode()
    with urllib.request.urlopen(urllib.request.Request(BASE + layer + "/query", data=body), timeout=120) as r:
        d = json.load(r)
    if "error" in d:
        raise SystemExit(f"{layer}: {d['error']}")
    return d["features"]


def ft(lon, lat):
    """Flat feet, good to about 0.3% over Ohio when used for short distances."""
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    return lon * FT_LAT * np.cos(np.radians(lat)), lat * FT_LAT


def shape(where):
    """The road as one list of [log mile, lon, lat], in order."""
    f = ask("Roadway_Information/Road_Inventory/MapServer/0", where=where, outFields="STL_BEGIN_NBR,STL_END_NBR",
            returnGeometry="true", maxAllowableOffset=0.000004)
    out = []
    for x in sorted(f, key=lambda x: x["attributes"]["STL_BEGIN_NBR"]):
        a, b = x["attributes"]["STL_BEGIN_NBR"], x["attributes"]["STL_END_NBR"]
        pts = [p for path in (x.get("geometry") or {}).get("paths", []) for p in path]
        if len(pts) < 2:
            continue
        lon, lat = np.array(pts).T[:2]
        X, Y = ft(lon, lat)
        d = np.r_[0, np.cumsum(np.hypot(np.diff(lon) * FT_LAT * math.cos(math.radians(lat.mean())), np.diff(Y)))]
        m = a + (b - a) * d / d[-1]
        out += [[round(float(q), 4), round(float(u), 6), round(float(v), 6)] for q, u, v in zip(m, lon, lat)]
    return out


KEEP = ("SFN STR_LOC_CARRIED INVENT_FEAT STR_LOC COUNTY_CD LATITUDE_DD LONGITUDE_DD NLFID CTL_BEGIN_NBR ROUTE_TYPE ROUTE_NBR INVENT_ON_UND_CD "
        "TYPE_SERV1_CD TYPE_SERV2_CD LANES_ON LANES_UND MAIN_STR_MTL_CD MAIN_STR_TYPE_CD MAIN_SPANS APPRH_SPANS MAX_SPAN_LEN OVRL_STR_LEN DECK_WD "
        "SKEW_DEG MINVRT_UNDCLR_C MIN_HORIZ_CLR_C PRED_PIER_TYP_CD ABUT_FWD_TYP_CD YR_BUILT MAJ_RECON_DT GEN_APPRAISAL CULVERT_FILL_DEPTH INVENT_RTE_ADT").split()


def bridges(line):
    """Every bridge record within 250 ft of the road, with the log mile of the nearest point on the road."""
    A = np.array(line)
    seen = {}
    step = 400
    for i in range(0, len(A) - 1, step):
        part = A[i:i + step + 1]
        g = {"paths": [[[p[1], p[2]] for p in part[::3]] + [[part[-1][1], part[-1][2]]]], "spatialReference": {"wkid": 4326}}
        for x in ask("Assets/Bridge_Inventory/MapServer/0", where="1=1", geometry=json.dumps({"paths": [g["paths"][0]], "spatialReference": g["spatialReference"]}),
                     geometryType="esriGeometryPolyline", inSR=4326, spatialRel="esriSpatialRelIntersects", distance=250, units="esriSRUnit_Foot",
                     outFields=",".join(KEEP), returnGeometry="false"):
            seen[x["attributes"]["SFN"]] = x["attributes"]
    k = FT_LAT * math.cos(math.radians(40.2))
    for a in seen.values():
        dx, dy = (A[:, 1] - a["LONGITUDE_DD"]) * k, (A[:, 2] - a["LATITUDE_DD"]) * FT_LAT
        sx, sy = np.diff(dx), np.diff(dy)
        t = np.clip(-(dx[:-1] * sx + dy[:-1] * sy) / np.maximum(sx * sx + sy * sy, 1e-9), 0, 1)
        d = np.hypot(dx[:-1] + t * sx, dy[:-1] + t * sy)
        j = int(d.argmin())
        a["mile"] = round(float(A[j, 0] + t[j] * (A[j + 1, 0] - A[j, 0])), 3)
        a["off_ft"] = round(float(d[j]))
    return sorted(seen.values(), key=lambda a: a["mile"])


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    line = shape("ROUTE_TYPE='IR' AND ROUTE_NBR='00071' AND CARDINALITY_CD='C'")
    json.dump(line, open(os.path.join(DATA, "i71_shape.json"), "w"))
    print(len(line), "points on the road, log mile", line[0][0], "to", line[-1][0])
    b = bridges(line)
    with open(os.path.join(DATA, "i71_bridges_raw.csv"), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, ["mile", "off_ft"] + KEEP)
        w.writeheader()
        w.writerows(b)
    print(len(b), "bridge records within 250 ft of the road")
