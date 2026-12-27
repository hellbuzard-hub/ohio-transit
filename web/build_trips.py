"""One simulated day at 10,000 boxes for the moving map: the first line and its two branches, on the real hills. Runs the plan's own traffic program (work/traffic-final/day_own.c) on the plan's own network, by the plan's rules: groups every 10 minutes, every 20 in the morning rush, sorted by exit, and one box in six waits out the rush. It packs every trip small enough for a phone.
In Cleveland and Cincinnati a truck does the last miles, so here a box starts and ends at the port at the city's edge.
Run: python3 web/build_trips.py        A few seconds. Writes web/data/trips.js"""
import base64, collections, json, os, re, struct, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); TE = os.path.join(HERE, "..", "work", "traffic-final"); LEGS = os.environ.get("LEGS") or os.path.join(HERE, "..", "work", "lead", "legs"); LOAD = json.load(open(os.path.join(LEGS, "plan_load.json")))
BOXES = 10000; raw = os.path.join(HERE, "data", "trips_raw.txt")
tmp = os.path.join(HERE, "data"); net = open(os.path.join(LEGS, "nets", f"plan_{BOXES}.net"), encoding="utf-8").read(); net, n = re.subn(r"^(L \d+ \d+) 0 [\d.]+ \d (\d)$", r"\1 0 0 0 \2", net, flags=re.M); assert n == 2, "the two city ends"
open(os.path.join(tmp, "page.net"), "w", encoding="utf-8", newline="\n").write(net); rel = lambda f: os.path.relpath(os.path.join(tmp, f), TE).replace(os.sep, "/")
r = json.loads(subprocess.run(["node", "day_own.js", "net=" + rel("page.net"), "days=1", f"fleet={LOAD[str(BOXES)]['working']}", "slot=10", "badslot=20", "busyfrom=6", "busyto=11", "rush=.5", "byexit=1", "seed=3", "trips=" + rel("trips_raw.txt")], capture_output=True, text=True, cwd=TE).stdout); os.remove(os.path.join(tmp, "page.net"))
print(f"on time within an hour {r['within_hour']:.1%}, {r['string']} carts to a string, {r['peak_moving']:,} moving at the busiest minute")
HUB = [h["name"] for h in r["hubs"]]; ST = ["loading", "alone", "catching", "locked", "splitting", "unloading"]
SENDS = {"Cleveland": "steel", "Toledo": "car parts", "Jeffersonville": "batteries", "Dayton": "aircraft parts", "Clyde": "washers"}   # examples, from the notes in map/geo.json; Clyde is where Whirlpool makes washers
K, T, load, end = collections.defaultdict(list), {}, {}, {}
for l in open(raw):
    a = l.split()
    if a[0] == "K": K[int(a[1])].append((float(a[2]) - 1440, int(a[3]), 0.0 if "nan" in a[4] else float(a[4]), a[5],          # nan: a place on a leg with no miles, at the two city ends
         -1 if a[6] == "-1" else int(a[6])))
    elif a[0] == "L": load[int(a[1])] = float(a[2]) - 1440
    elif a[0] == "U": end[int(a[1])] = float(a[2]) - 1440
    else: T[int(a[1])] = tuple(map(int, a[2:]))
os.remove(raw)
at = lambda a, b, t: (t, *a[1:]) if a[1] != b[1] else (t, a[1], a[2] + (b[2] - a[2]) * (t - a[0]) / max(b[0] - a[0], 1e-9), a[3], a[4])   # where a box is at minute t between two keys
what = ["empty box", "goods"] + sorted(set(SENDS.values())); boxes, words, sid = [], [], {}
for i in sorted(K):
    if i not in end: continue
    k = list(K[i]); full = T[i][2]
    if i in load: k.insert(0, (load[i], k[0][1], k[0][2], "loading", -1))
    k.sort(key=lambda x: x[0]); k.append((end[i], *k[-1][1:4], -1))
    if k[-1][0] <= 0 or k[0][0] >= 1440: continue
    c = []
    for q, x in enumerate(k):
        if x[0] < 0:
            if q + 1 < len(k) and k[q + 1][0] > 0: c.append(at(x, k[q + 1], 0.0))
        elif x[0] <= 1440: c.append(x)
        else: c.append(at(k[q - 1], x, 1440.0)); break
    z = []
    for t, leg, s, st, n in c:
        x = (round(t * 10), leg, round(s * 1000), ST.index(st), 0 if n < 0 else sid.setdefault(n, len(sid) + 1))
        if not z or z[-1] != x: z.append(x)
    assert all(0 <= a <= 14400 and 0 <= b < 32 and 0 <= s <= 1000 and n < 65536 for a, b, s, _, n in z)
    f, g = T[i][0], T[i][1]; boxes.append([what.index(SENDS.get(HUB[f], "goods")) if full else 0, f, g, len(z)])
    for t, leg, s, st, n in z: words += [t | (st & 3) << 14, s | leg << 10 | (st >> 2) << 15, n]
out = {"minutes": 1440, "a_day": BOXES, "hubs": HUB, "what": what, "states": ST, "boxes": boxes, "keys": base64.b64encode(struct.pack(f"<{len(words)}H", *words)).decode()}
path = os.path.join(HERE, "data", "trips.js"); open(path, "w", encoding="utf-8", newline="\n").write("// made by web/build_trips.py with work/traffic-final/day_own.c. Freight names are examples, not orders\nwindow.TRIPS=" + json.dumps(out, separators=(",", ":")) + ";\n")
print(f"{len(boxes):,} trips ({sum(b[0] > 0 for b in boxes):,} with a full box), {len(sid):,} strings, {len(words) // 3:,} moves, {os.path.getsize(path) / 1e6:.2f} MB")
