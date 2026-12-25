"""Finds every place where I-71 itself is on a bridge or a big pipe: a line in the middle needs its own crossing there.

Run: python3 work/line-engineer/own_bridges.py       Needs only Python 3. Reads the bridge helper's saved ODOT records, writes nothing there.
Source of the records: Ohio DOT bridge inventory, https://tims.dot.state.oh.us/ags/rest/services/Assets/Bridge_Inventory/MapServer/0
Writes: data/own_bridges.csv   one row per place: mile, what is underneath, length, kind (bridge or pipe), one deck or two
"""
import collections
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True                       # leave no cache files in the helper's folder
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "helpers", "line-bridges", "data", "odot_near_m.json")
WHAT = {"1": "road", "2": "railroad", "3": "path", "4": "road and railroad", "5": "water", "6": "road and water", "7": "railroad and water",
        "8": "road, railroad and water", "9": "ground", "0": "other"}

rows = []
for a in json.load(open(SRC, encoding="utf-8")):
    nlf = a["NLFID"] or ""
    if not re.match(r"SHAMIR00071|S...IR00071", nlf) or a["INVENT_ON_UND_CD"] not in ("1", " ", None, ""):
        continue
    if (a["_dc"] or 999) > 400 and (a["_dn"] or 999) > 400:
        continue
    side = nlf[-1:]                                   # C = southbound or both (the mile-counting side), N = northbound
    rows.append(dict(mile=a["_mi"] if side != "N" else a["_miN"], mi_c=a["_mi"], sfn=a["SFN"], side=side, under=WHAT.get(a["TYPE_SERV2_CD"], a["TYPE_SERV2_CD"]),
                     name=(a["INVENT_FEAT"] or "").strip(), length=a["OVRL_STR_LEN"] or 0, pipe=a["MAIN_STR_TYPE_CD"] in ("19",), deck=a["DECK_WD"] or 0,
                     lanes=a["LANES_ON"], built=a["YR_BUILT"], skew=a["SKEW_DEG"], on=(a["STR_LOC_CARRIED"] or "").strip(), spans=a["MAIN_SPANS"], median=a["MEDIAN_CD"]))
rows.sort(key=lambda r: r["mi_c"])
places, used = [], set()
for i, r in enumerate(rows):
    if i in used:
        continue
    group = [r]
    for j in range(i + 1, len(rows)):
        s = rows[j]
        if s["mi_c"] - r["mi_c"] > 0.12:
            break
        if j not in used and s["under"] == r["under"] and s["pipe"] == r["pipe"] and s["side"] != r["side"] and len(group) == 1:
            group.append(s)
            used.add(j)
    places.append(group)
out = []
for g in places:
    out.append({"i71_mile": round(sum(x["mi_c"] for x in g) / len(g), 2), "under": g[0]["under"], "name": g[0]["name"][:40], "kind": "pipe" if g[0]["pipe"] else "bridge",
                "length_ft": round(max(x["length"] for x in g)), "decks": len(g), "deck_width_ft": round(max(x["deck"] for x in g), 1), "skew_deg": g[0]["skew"],
                "sides": "+".join(x["side"] for x in g), "bridge_numbers": " ".join(x["sfn"].strip() for x in g)})
with open(os.path.join(HERE, "data", "own_bridges.csv"), "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(len(rows), "records ->", len(out), "places")
if __name__ == "__main__" and "-v" in sys.argv:
    for o in out:
        if 19.5 <= o["i71_mile"] <= 100.5 or 121.5 <= o["i71_mile"] <= 236:
            print(f"{o['i71_mile']:6.2f} {o['kind']:6s} {o['under'][:18]:18s} {o['name'][:26]:26s} L={o['length_ft']:5d} decks={o['decks']} {o['sides']:3s} w={o['deck_width_ft']} skew={o['skew_deg']}")
c = collections.Counter((o["kind"], o["under"], o["decks"]) for o in out if 19.5 <= o["i71_mile"] <= 100.5 or 121.5 <= o["i71_mile"] <= 236)
for k, v in sorted(c.items(), key=str):
    print(k, v)
