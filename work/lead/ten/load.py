"""Can the line carry 10,000 containers a day, and 15,000? Runs the traffic engineer's own model at both, under swarm control's rules:
cars lock only in port, groups leave every 10 minutes, nobody catches up on the move, 26.5 seconds between strings. Under a minute.
Run: python3 work/lead/ten/load.py        Writes work/lead/ten/load.json"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); TE = os.path.join(HERE, "..", "..", "traffic-engineer"); SHOP = 0.9
sim = lambda **k: json.loads(subprocess.run(["node", "traffic.js"] + [f"{a}={b}" for a, b in ({"GAP": 26.5, "chaseto": 0.000001} | k).items()], capture_output=True, text=True, cwd=TE).stdout)
many = lambda js: list(ThreadPoolExecutor(4).map(lambda k: sim(**k), js)); mean = lambda rs, k: sum(r[k] for r in rs) / len(rs)
W = json.load(open(os.path.join(TE, "blocked.json")))["worst"]; block = dict(blockh=2, blockleg=W[3], blockdir=W[4], blockat=W[5]); out = {"blocked_track": W[3:]}
for boxes, fleets, days in ((6000, range(1700, 2500, 100), 4), (10000, range(2700, 4700, 200), 3), (15000, range(4200, 6400, 300), 2)):
    rs = many([dict(boxes=boxes, days=days, fleet=f, slot=10) for f in fleets]); base = next((r for r in rs if r["within_hour"] >= .97), rs[-1]); f = base["fleet"]
    step = 200 if boxes < 9000 else 300; tried = []
    for extra in range(0, 7 * step, step):
        b = many([dict(boxes=boxes, days=1, fleet=f + extra, slot=10, seed=s, **block) for s in range(11, 19)]); tried.append((f + extra, round(mean(b, "within_hour"), 4), min(r["within_hour"] for r in b)))
        if tried[-1][2] >= .95: break
    n = many([dict(boxes=boxes, days=1, fleet=tried[-1][0], slot=10, seed=s) for s in range(1, 9)]); r = n[0]
    legs = sorted((l for x in n for l in x["legs"]), key=lambda x: -max(x[5], x[8]))
    out[boxes] = dict(normal_day_fleet=f, blocked_day=tried, working=tried[-1][0], owned=round(tried[-1][0] / SHOP), **{k: round(mean(n, k), 3) for k in ("within_hour", "locked", "string", "drag", "i71", "line_mi", "road_mi", "link_mi", "empty", "hours")},
                      stands=round(mean(n, "stands_by_hub") / .85), busiest_leg=legs[0], ends={c: round(max(l[3] for l in r["legs"] if l[0] == e)) for c, e in (("Cleveland", 3), ("Cincinnati", 7))})
    print(boxes, json.dumps(out[boxes]), flush=True)
json.dump(out, open(os.path.join(HERE, "load.json"), "w"), indent=1)
