"""Runs every traffic case and saves results.json. About a minute.  python3 run.py"""
import json
from concurrent.futures import ThreadPoolExecutor
from try_ import sim
P = ThreadPoolExecutor(4)
def many(js): return list(P.map(lambda k: sim(**k), js))
SHOP = .9            # share of the fleet fit to run on any day. Guess
CASE = {"named 92": dict(named=1, boxes=92.3, days=200), "1000": dict(boxes=1000, days=30), "6000": dict(boxes=6000, days=8), "15000": dict(boxes=15000, days=4)}
GRID = {"named 92": [24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 70], "1000": range(260, 760, 40), "6000": range(1500, 3300, 100), "15000": range(3600, 8000, 200)}
VAR = {"flat day": dict(rush=.4), "sharp rush, 3 times": dict(rush=1.33), "freight even both ways": dict(imb=0), "freight lopsided": dict(imb=.4), "short trips": dict(dexp=2), "long trips": dict(dexp=.2),
       "every string splits at every junction": dict(keepthru=0), "chase always": dict(chaseto=1), "strings of 5": dict(trainlen=5)}
KEYS = ["locked", "string", "drag", "i71", "line_mi", "link_mi", "road_mi", "empty", "hours", "within_hour"]
out = {}
def smallest(name, extra={}):
    """fewest cars that put 97% of boxes within an hour of plan on a normal day (95% for the named freight, too few boxes to smooth out)"""
    rs = many([dict(CASE[name], fleet=f, **extra) for f in GRID[name]]); want = .95 if name == "named 92" else .97
    return next((r for r in rs if r["within_hour"] >= want), rs[-1])
if __name__ == "__main__":
    print("OLD MODEL CHECK, 6,000 boxes, old legs, old rules: locked, string, drag. swarm_fixed.c mode 2 says 64% 4.8 0.73")
    r = sim(boxes=6000, days=30, fleet=60000, rush=0, imb=0, keepthru=0, joinmi=0, splitmi=0, GAP=0, chaseto=1, oldlegs=1); print("  ", r["locked"], r["string"], r["drag"], r["line_mi"])
    for n in CASE:
        base = smallest(n); f = base["fleet"]; v = {}
        vs = {k: x for k, x in VAR.items() if not (n == "named 92" and ("trips" in k or "freight" in k))}
        for (k, x), r in zip(vs.items(), many([dict(CASE[n], fleet=f, **x) for x in vs.values()])): v[k] = r
        if n == "named 92":
            for k, b in (("low boxes", 21), ("high boxes", 257)): v[k] = sim(named=1, boxes=b, days=200, fleet=round(f * max(.35, b / 92.3) * 1.15))
        fl = {k: smallest(n, x)["fleet"] for k, x in vs.items() if k.split()[0] in ("flat", "sharp", "freight", "short", "long")}
        row = {k: [min([base[k]] + [r[k] for r in v.values()]), base[k], max([base[k]] + [r[k] for r in v.values()])] for k in KEYS}
        row["cars"] = [round(min([f, *fl.values()]) / SHOP), round(f / SHOP), round(max([f, *fl.values()]) / SHOP)]; row["cars_working"] = f; row["stands_by_hub"] = base["stands_by_hub"]
        row["variants"] = {k: {q: r[q] for q in ("locked", "string", "drag", "i71", "line_mi", "within_hour")} | {"fleet": fl.get(k)} for k, r in v.items()}; row["legs"] = base["legs"]; row["hubs"] = base["hubs"]; out[n] = row
        print(f"\n{n}: low / likely / high"); [print(f"  {k:12s}", " / ".join(f"{x:g}" for x in row[k])) for k in KEYS + ["cars"]]; print("  drag by variant", {k: (x["drag"], x["fleet"]) for k, x in row["variants"].items()})
        json.dump(out, open("results.json", "w"))
