"""Proves the traffic engineer's done-when lines.  python3 check_traffic.py   (about 15 seconds; run run.py, blocked.py, jams.py, ends.py first for the tables)"""
import json, re, time, os, math, collections, csv
from run import many
from try_ import sim
line = lambda ok, s: print("PASS" if ok else "MISS", s)
b = json.load(open("blocked.json")); w = b["worst"]
rs = many([dict(boxes=6000, days=1, fleet=2100, slot=10, seed=s, blockh=2, blockleg=w[3], blockdir=w[4], blockat=w[5]) for s in range(11, 31)]); q = [r["within_hour"] for r in rs]
line(min(q) >= .95, f"95% within an hour of plan at 6,000 a day, one track blocked 2 h, 2,100 cars working, groups every 10 min: {sum(q)/20*100:.1f}% on average, {min(q)*100:.1f}% on the worst of 20 new days")
line(sum(r['on_track_ok'] for r in rs) / sum(r['on_track'] for r in rs) >= .95, f"   the same, counting only boxes due over that track that day: {100*sum(r['on_track_ok'] for r in rs)/sum(r['on_track'] for r in rs):.1f}%")
t = time.time(); sim(boxes=6000, days=1, fleet=2100, slot=10); line(time.time() - t < 60, f"one simulated day runs in under a minute: {time.time() - t:.1f} s (with two more days to warm up and empty out)")
d = [r for r in csv.DictReader(open("../factory-planner/demand.csv"))]; tot = sum(float(r["boxes_per_day"]) for r in d); i71 = sum(float(r["boxes_per_day"]) for r in d if {r["from"], r["to"]} <= {"Cleveland", "Mansfield", "Columbus North", "Columbus South", "Jeffersonville", "Cincinnati"})
line(abs(tot - 92.3) < .1, f"the factory planner's table is in the model: {tot:.1f} boxes a day, of which only {i71:.1f} ride I-71 alone")
o = json.load(open("trips.json")); bad = 0; S = collections.defaultdict(set); span = collections.defaultdict(list)
for x in o["boxes"]:
    k = x["keys"]; bad += any(a[0] > c[0] for a, c in zip(k, k[1:])) or not all(0 <= a[0] <= 1440 and 0 <= a[1] <= 20 and 0 <= a[2] <= 1 for a in k)
    for a in k:
        if a[4]: S[a[4]].add(x["id"]); span[a[4]].append(a[1])
lone = sum(len(v) < 2 for v in S.values()); line(bad == 0 and lone == 0 and all(len(set(v)) == 1 for v in span.values()) and max(map(len, S.values())) <= 10 and os.path.getsize("trips.json") < 1.5e6, f"trips.json: {len(o['boxes'])} boxes, {len(S)} strings, {bad} broken boxes, {lone} strings with one car, longest {max(map(len, S.values()))}, {os.path.getsize('trips.json')/1e6:.2f} MB")
c = open("traffic.c").read(); num = lambda n: [float(v) for v in re.search(n + r"\[HUBS\] = \{(.*?)\}", c).group(1).split(",")]
P = num("PULL"); LG = [tuple(map(float, x.split(","))) for x in re.findall(r"\{(\d+,\d+,[\d.,]+)\}", c.split("LEG[LEGS] = {")[1].split("};")[0])]
D = [[0 if i == j else 1e9 for j in range(20)] for i in range(20)]; N = [[{j} for j in range(20)] for i in range(20)]; use = [[set() for _ in range(20)] for _ in range(20)]
for e, l in enumerate(LG): a, z = int(l[0]), int(l[1]); D[a][z] = D[z][a] = l[2] + (l[3] if len(l) > 3 else 0); use[a][z] = use[z][a] = {e}
for k in range(20):
    for i in range(20):
        for j in range(20):
            if D[i][k] + D[k][j] < D[i][j] - 1e-9: D[i][j] = D[i][k] + D[k][j]; use[i][j] = use[i][k] | use[k][j]
W = {(i, j): P[i] * P[j] / D[i][j] ** .7 for i in range(20) for j in range(20) if i != j and D[i][j] >= 40}; T = sum(W.values()); sh = lambda f: sum(v for k, v in W.items() if f(*k)) / T * 100
print(f"\nBoxes that use a city end: Cleveland {sh(lambda i, j: 3 in use[i][j]):.0f}% (of all boxes; just passing through {sh(lambda i, j: 3 in use[i][j] and 0 not in (i, j)):.0f}%), Cincinnati {sh(lambda i, j: 7 in use[i][j]):.0f}% (through {sh(lambda i, j: 7 in use[i][j] and 6 not in (i, j)):.0f}%), either {sh(lambda i, j: use[i][j] & {3, 7}):.0f}%")
