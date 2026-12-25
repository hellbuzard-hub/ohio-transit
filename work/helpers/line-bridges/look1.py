import json, os, re, collections
from geo71 import load, nearest, DATA
L = load()
mp = json.load(open(os.path.join(DATA, "mileposts.json")))["features"]
e = []
for m in [z for z in mp if "IR00071" in z["attributes"]["NLF_ID"]]:
    x, y = m["geometry"]["points"][0]; d, mi, a, s = nearest(L["C"], x, y); e.append((m["attributes"]["MILEPOST"], mi, d))
e.sort(); print(len(e), "mile markers; first", e[:2], "last", e[-2:])
print("worst gap between marker number and state log mile:", max(abs(a - b) for a, b, c in e if b), " worst offset ft", max(c for a, b, c in e))
b = json.load(open(os.path.join(DATA, "odot_near.json")))
r71 = re.compile(r"(?<!\d)71(?!\d)")
rows = []
for x in b:
    if x["_lon"] is None: continue
    dc, mc, ac, sc = nearest(L["C"], x["_lon"], x["_lat"]); dn, mn, an, sn = nearest(L["N"], x["_lon"], x["_lat"])
    x["_dc"], x["_dn"], x["_mi"], x["_miN"] = dc, dn, mc, mn
    rows.append(x)
json.dump(rows, open(os.path.join(DATA, "odot_near_m.json"), "w"))
c = collections.Counter()
for x in rows:
    t = bool(r71.search(x["INVENT_FEAT"] or "")); own = x["ROUTE_TYPE"] == "IR" and x["ROUTE_NBR"] == "00071"
    c[(("text says 71 is under" if t else "no 71 in under text"), ("log is on I-71" if own else "log on other road"), "near<80ft" if min(x["_dc"], x["_dn"]) < 80 else "far")] += 1
for k, v in sorted(c.items()): print(v, k)
