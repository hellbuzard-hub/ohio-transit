"""One simulated day at 6,000 boxes a day, groups every 10 minutes, for the moving map. Writes trips.json.  python3 make_trips.py"""
import json, os, collections
from try_ import sim
r = sim(boxes=6000, days=1, fleet=2100, slot=10, seed=3, trips="trips_raw.txt")
HUB = [h[0] for h in r["hubs"]]
# what each town would plausibly send, from the notes in map/geo.json. The freight in this case is not from real orders
SENDS = {"Cleveland": "steel", "Middletown": "steel", "Mingo Junction": "steel", "Sidney-Anna": "engines", "Findlay": "tires", "Toledo": "car parts", "Lordstown": "batteries", "Jeffersonville": "batteries", "Dayton": "aircraft parts", "Lima": "fuel products"}
K, T, load, end = collections.defaultdict(list), {}, {}, {}
for l in open("trips_raw.txt"):
    a = l.split()
    if a[0] == "K": K[int(a[1])].append([float(a[2]) - 1440, int(a[3]), float(a[4]), a[5], None if a[6] == "-1" else int(a[6])])
    elif a[0] == "L": load[int(a[1])] = float(a[2]) - 1440
    elif a[0] == "U": end[int(a[1])] = float(a[2]) - 1440
    else: T[int(a[1])] = tuple(map(int, a[2:]))
os.remove("trips_raw.txt")
def at(a, b, t):    # the key at minute t between two keys
    if a[1] != b[1]: return [t] + a[1:]
    return [t, a[1], a[2] + (b[2] - a[2]) * (t - a[0]) / max(b[0] - a[0], 1e-9), a[3], a[4]]
out, sid = [], {}
for i in sorted(K):
    if i not in end: continue
    k = K[i]; full = T[i][2]
    if i in load: k.insert(0, [load[i], k[0][1], k[0][2], "loading", None])
    k.sort(key=lambda x: x[0]); k.append([end[i], k[-1][1], k[-1][2], k[-1][3], None])
    if k[-1][0] <= 0 or k[0][0] >= 1440: continue
    c = []
    for q, x in enumerate(k):
        if x[0] < 0:
            if q + 1 < len(k) and k[q + 1][0] > 0: c.append(at(x, k[q + 1], 0.0))
        elif x[0] <= 1440: c.append(x)
        else: c.append(at(k[q - 1], x, 1440.0)); break
    z = []
    for t, leg, s, st, n in c:
        x = [round(t, 1), leg, round(s, 3), st, None if n is None else sid.setdefault(n, len(sid) + 1)]
        x = [int(v) if isinstance(v, float) and v == int(v) else v for v in x]
        if z and z[-1] == x: continue
        z.append(x)
    f, g = HUB[T[i][0]], HUB[T[i][1]]; out.append({"id": len(out) + 1, "what": SENDS.get(f, "goods") if full else "empty box", "from": f, "to": g, "keys": z})
def size(o): return len(json.dumps(o, separators=(",", ":")))
print("all trips:", len(out), "boxes,", round(size(out) / 1e6, 2), "MB,", len(sid), "strings")
# drop whole strings: boxes linked by a shared string stand or fall together
par = list(range(len(out)))
def root(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
first = {}
for i, b in enumerate(out):
    for k in b["keys"]:
        if k[4]: par[root(i)] = root(first.setdefault(k[4], i))
grp = collections.defaultdict(list)
for i in range(len(out)): grp[root(i)].append(i)
print("linked groups:", len(grp), "biggest", sorted(map(len, grp.values()))[-3:])
import random; random.seed(1); order = list(grp.values()); random.shuffle(order)
ABOUT = "numbered as in sim/swarm.c, share runs 0 to 1 from the leg's first town to its second. When the leg number changes, the box has just rolled off the end of the old leg: slide it to that end, then start the new leg"
head = {"minutes": 1440, "about": "", "legs": ABOUT, "boxes": []}; room = 1.46e6 - size(head) - 500; keep = []
for g in order:
    n = sum(size(out[i]) + 1 for i in g)
    if n <= room: room -= n; keep += g
keep = [out[i] for i in sorted(keep)]; full = sum(b["what"] != "empty box" for b in out); kf = sum(b["what"] != "empty box" for b in keep)
head["about"] = f"One simulated day at 6,000 boxes a day, groups leaving every 10 minutes. Holds {len(keep)} of the day's {len(out)} moving boxes ({kf} of {full} full, the rest empty). Every string is whole; whole strings were dropped to fit. Freight names are only examples."
for n, b in enumerate(keep): b["id"] = n + 1
head["boxes"] = keep; json.dump(head, open("trips.json", "w"), separators=(",", ":")); print(head["about"], os.path.getsize("trips.json"), "bytes")
