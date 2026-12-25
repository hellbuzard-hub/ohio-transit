"""Fetches what the Columbus farmland route has to dodge: towns, built-up areas, railroads and scenic rivers east of Columbus.

Run: python3 work/line-engineer/fetch_bypass.py       Needs only Python 3 and a network. About a minute.
Source: Ohio DOT public map server, https://tims.dot.state.oh.us/ags/rest/services/ (Boundaries, Assets, Environmental)
Writes: data/bypass_base.json   {towns, urban, rails, scenic}: lists of {name, rings or paths}
"""
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
B = "https://tims.dot.state.oh.us/ags/rest/services/"
BOX = (-83.36, 39.62, -82.40, 40.46)


def fields(layer):
    return json.load(urllib.request.urlopen(B + layer + "?f=json", timeout=90))


def grab(layer, name, offset=0.0004, where="1=1"):
    out, start = [], 0
    while True:
        q = {"where": where, "geometry": ",".join(map(str, BOX)), "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326, "spatialRel": "esriSpatialRelIntersects",
             "outFields": name, "returnGeometry": "true", "maxAllowableOffset": offset, "geometryPrecision": 5, "f": "json", "resultOffset": start}
        d = json.load(urllib.request.urlopen(B + layer + "/query?" + urllib.parse.urlencode(q), timeout=150))
        if "error" in d:
            raise SystemExit(f"{layer}: {d['error']}")
        out += [{"name": " ".join(str(v) for v in f["attributes"].values()), **{k: v for k, v in f["geometry"].items() if k in ("rings", "paths")}} for f in d["features"] if f.get("geometry")]
        if not d.get("exceededTransferLimit") or not d["features"]:
            return out
        start += len(d["features"])


if __name__ == "__main__":
    base = {"towns": grab("Boundaries/Cities_and_Villages/MapServer/0", "CORPORATION_NAME"),
            "urban": grab("Boundaries/Census_Urban_Areas/MapServer/0", "NAME20"),
            "rails": grab("Assets/Rail_Lines/MapServer/0", "PRIMARY_OPERATOR,RR_SUBDIVISION,LINE_TYPE", 0.0002),
            "scenic": grab("Environmental/Scenic_Rivers/MapServer/0", "RIVER_NAME")}
    json.dump(base, open(os.path.join(HERE, "data", "bypass_base.json"), "w"))
    for k, v in base.items():
        print(k, len(v), sorted({x["name"] for x in v})[:60])
