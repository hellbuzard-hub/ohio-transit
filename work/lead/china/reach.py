"""How far from Ohio do the goods still win? Every state: a box made in Ohio against the same box from China, delivered to the middle of that state's people. All 20,000 draws of beat.py, so each state gets a chance, not just a yes or no.
Six cases: China does nothing, or buys the same robots and cuts its price a tenth; each with no import tax, only the older taxes, and today's. A state counts as won when Ohio is cheaper there in 3 draws of 4 (the auditor's test, work/auditor/audit5_china.md).
Then the same for a rival that pays half of China's wages, as Vietnam does: it already sells America more of these seven kinds than China (rivals.json). It stands still, or buys the robots and cuts its price a tenth too.
Run: python3 work/lead/china/reach.py    Needs mill.json and the tax table (beat.py). Writes reach.json (with the state figures, so nothing has to be fetched again).
People and the middle of each state's people: 2020 census, https://www2.census.gov/geo/docs/reference/cenpop2020/CenPop2020_Mean_ST.txt
Inland price of a box: by truck $190 and $2.74 a mile, which gives our own truck sum of $523 for 121.7 miles; by train $600 and $1.15 a mile with a truck at both ends (guess: $1,280 for the 591 miles to Newark, $3,190 from Los Angeles to Ohio). Whichever is less. Road miles are the straight line and 17% (guess).
Ocean: the average box pays $4,000 (beat.py). New York costs $1,344 more than Los Angeles (Drewry, December 17, 2026: https://www.transportnews.net/a/drewry-world-container-index-up-6-percent-4609-dec-17); 55% land in the West (guess)."""
import csv, json, math, os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import beat as BT; OLD = os.path.join(H, "reach.json")
if len(sys.argv) > 1: ST = [dict(name=r["STNAME"], pop=int(r["POPULATION"]), lat=float(r["LATITUDE"]), lon=float(r["LONGITUDE"])) for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))]       # the census file, only the first time
else: ST = json.load(open(OLD, encoding="utf-8"))["states"]
ST = [{k: s[k] for k in ("name", "pop", "lat", "lon")} for s in ST if s["name"] not in ("Alaska", "Hawaii", "Puerto Rico")]
def miles(a, b): p = math.pi / 180; h = math.sin((b[0] - a[0]) * p / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin((b[1] - a[1]) * p / 2) ** 2; return 3958.8 * 2 * math.asin(math.sqrt(h)) * 1.17
land = lambda mi: min(190 + 2.74 * mi, 600 + 1.15 * mi); OHIO = (39.96, -82.99); EXTRA = 7660 - 6316; WEST = 4000 - .45 * EXTRA; HANDLE = 300                      # $300 to take a box off the ship and out of the port (guess)
PORTS = {"Los Angeles": (33.74, -118.26, 0), "Oakland": (37.80, -122.30, 0), "Seattle": (47.58, -122.35, 0), "Houston": (29.73, -95.02, EXTRA), "Savannah": (32.13, -81.14, EXTRA), "Norfolk": (36.90, -76.33, EXTRA), "Newark": (40.69, -74.15, EXTRA)}
for s in ST:
    d = miles(OHIO, (s["lat"], s["lon"])); s["from_ohio"] = round(land(d)); s["miles"] = round(d); s["port"], s["from_china"] = min(((n, round(WEST + x + HANDLE + land(miles((a, o), (s["lat"], s["lon"]))))) for n, (a, o, x) in PORTS.items()), key=lambda z: z[1])
POP = np.array([s["pop"] for s in ST], float); ALL = POP.sum(); SHARE = POP / ALL; NAMES = [s["name"] for s in ST]; R = dict(states=ST, people=float(ALL), goods={}); print(f"{ALL / 1e6:.0f} million people in 48 states and Washington, D.C. China's box to Ohio's door costs ${next(s['from_china'] for s in ST if s['name'] == 'Ohio'):,} to move (beat.py uses about $6,300)")
TAXES = ("no import tax", "only the older import taxes", "today's import taxes")
for g in BT.G:
    r, d = BT.run(g, draws=True); q = {}
    for j, t in enumerate(TAXES):
        tax = (0, *r["tax"])[j] * d["declared"]; ours = d["gate"] + d["parts"][j]
        for a, port in (("", d["port"]), ("China answers, ", d["hit"])):
            base = port * 1.0 + tax * (port / d["port"]) + d["fees"] + d["sea"] - 4000; ch = np.array([(ours + s["from_ohio"] < base + s["from_china"]).mean() for s in ST]); lead = np.array([np.median(100 * (1 - (ours + s["from_ohio"]) / (base + s["from_china"]))) for s in ST])
            q[a + t] = dict(people=round(float(SHARE[ch >= .75].sum()), 3), states=int((ch >= .75).sum()), even=round(float(SHARE[ch >= .5].sum()), 3), lead=round(float((lead * SHARE).sum()), 1), lost=[n for n, c in zip(NAMES, ch) if c < .75])
    # the lowest import tax that wins states with half of all Americans, 3 draws in 4, when China answers (as a share of the price our customs sees)
    need = np.array([np.percentile((d["gate"] + d["parts"][2] + s["from_ohio"] - d["hit"] - d["fees"] - d["sea"] + 4000 - s["from_china"]) / d["declared"] / (d["hit"] / d["port"]), 75) for s in ST]); o = np.argsort(need); q["tax needed"] = round(float(need[o][np.searchsorted(SHARE[o].cumsum(), .5)]), 3); q["tax"] = r["tax"]; w_ = np.array([s["name"] not in q["China answers, today's import taxes"]["lost"] for s in ST]); far = np.array([s["miles"] > 500 for s in ST]); q["by train"] = round(float(SHARE[w_ & far].sum() / max(SHARE[w_].sum(), 1e-9)), 3)      # of the people we can sell to, the part more than 500 miles away: their boxes go by train (guess: under 500 miles a truck takes them)
    tv = BT.rival_tax(BT.G[g][0]); q["rival"] = dict(tax=round(tv, 3))
    for a, port in (("stands still", d["viet"]), ("answers", d["hitv"])):
        for j, t in ((0, "no import tax"), (2, "today's import taxes")):
            tax = (tv if j else 0) * d["declared"] * (port / d["port"]); ours = d["gate"] + d["parts"][j]; base = port + tax + d["fees"] + d["sea"] - 4000; ch = np.array([(ours + s["from_ohio"] < base + s["from_china"]).mean() for s in ST]); lead = np.array([np.median(100 * (1 - (ours + s["from_ohio"]) / (base + s["from_china"]))) for s in ST]); q["rival"][f"{a}, {t}"] = dict(people=round(float(SHARE[ch >= .75].sum()), 3), lead=round(float((lead * SHARE).sum()), 1))
    need = np.array([np.percentile((d["gate"] + d["parts"][2] + s["from_ohio"] - d["hitv"] - d["fees"] - d["sea"] + 4000 - s["from_china"]) / d["declared"] / (d["hitv"] / d["port"]), 75) for s in ST]); o = np.argsort(need); q["rival"]["tax needed"] = round(float(need[o][np.searchsorted(SHARE[o].cumsum(), .5)]), 3)
    R["goods"][g] = q
short = lambda v: f"{v['lead']:+5.1f}% {v['people']:4.0%}"
print(f"{'':36s}" + "average American's door, % cheaper, and share of Americans where Ohio wins 3 times in 4\n" + f"{'':36s}" + " | ".join(f"{a + b:>14s}" for a in ("still: ", "answers: ") for b in ("none", "older", "today")))
for g, q in sorted(R["goods"].items(), key=lambda z: -z[1]["China answers, today's import taxes"]["people"]): print(f"  {g:34s}" + " | ".join(f"{short(q[a + t]):>14s}" for a in ("", "China answers, ") for t in TAXES) + f" | tax needed {q['tax needed']:4.0%}, today {q['tax'][1]:3.0%}, older {q['tax'][0]:3.0%}")
print("\nA RIVAL AT HALF OF CHINA'S PAY, average American's door and share of Americans won: stands still, today's taxes | answers, today's taxes | tax it takes, tax it pays today")
for g, q in sorted(R["goods"].items(), key=lambda z: -z[1]["rival"]["stands still, today's import taxes"]["people"])[:16]: v = q["rival"]; print(f"  {g:34s}{short(v['stands still, today' + chr(39) + 's import taxes'])} | {short(v['answers, today' + chr(39) + 's import taxes'])} | {v['tax needed']:4.0%}, {v['tax']:4.0%}")
if not os.environ.get("DRY"): json.dump(R, open(OLD, "w", encoding="utf-8", newline="\n"), indent=0)
