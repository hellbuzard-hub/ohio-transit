"""Which junction jams first, and what fixes it. Saves jams.json.  python3 jams.py
A track end is 'full' at 100%: every group needs 15 s plus its length. Peak use = day average x 2.5."""
import json
from run import many
R = json.load(open("results.json")); F = {1000: 440, 6000: 2100, 15000: 5000}; out = {}
def show(name, k, n=3):
    rs = many([dict(k, seed=s) for s in (1, 2, 3)]); L = [r["legs"] for r in rs]; rows = []
    for i, l in enumerate(L[0]):
        a = lambda j: sum(x[i][j] for x in L) / 3
        rows.append((round(a(5), 1), round(max(x[i][6] for x in L), 1), round(a(4) * 250), f"out: {l[1]} to {l[2]}", round(a(3)))); rows.append((round(a(8), 1), round(max(x[i][9] for x in L), 1), round(a(7) * 250), f"in: {l[2]}, from {l[1]}", round(a(3))))
    rows.sort(reverse=True); r = {q: round(sum(x[q] for x in rs) / 3, 3) for q in ("within_hour", "locked", "drag", "string", "hours")}
    out[name] = dict(summary=r, worst=rows[:8]); print(f"\n{name}: {r}\n   average wait min, worst wait min, % full in the busiest hour, where, cars a day"); [print("  ", x) for x in rows[:n]]
if __name__ == "__main__":
    for b in (1000, 6000, 15000): show(f"{b} ready", dict(boxes=b, days=3, fleet=F[b]))
    show("15000 groups every 10 min", dict(boxes=15000, days=3, fleet=5000, slot=10))
    show("15000 groups every 5 min", dict(boxes=15000, days=3, fleet=5000, slot=5))
    show("15000 ready, but every string splits at every junction", dict(boxes=15000, days=3, fleet=5000, keepthru=0))
    show("15000 no strings at all", dict(boxes=15000, days=2, fleet=5000, trainlen=1))
    for b, f in ((25000, 8600), (35000, 12000)):
        show(f"{b} ready", dict(boxes=b, days=2, fleet=f)); show(f"{b} groups every 10 min", dict(boxes=b, days=2, fleet=f, slot=10))
    print("\nBlocked two hours, harder days, 2,100 working cars at 6,000 a day, groups every 10 min: average and worst of 6 days")
    for n, x in {"as planned": {}, "rush 3 times the average": dict(rush=1.33), "lopsided freight": dict(imb=.4), "both": dict(rush=1.33, imb=.4), "blocked 4 hours": dict(blockh=4)}.items():
        q = [r["within_hour"] for r in many([dict(dict(boxes=6000, days=1, fleet=2100, slot=10, blockh=2, blockleg=5, blockdir=1, seed=s), **x) for s in range(1, 7)])]; out["blocked, " + n] = q; print(f"   {n}: {sum(q)/6:.3f}, {min(q):.3f}")
    json.dump(out, open("jams.json", "w"), indent=1)
