"""One track blocked for two hours at 6,000 a day, and leaving when ready against timed groups. Saves blocked.json.  python3 blocked.py"""
import json
from run import many
fleet = json.load(open("results.json"))["6000"]["cars_working"]; out = {}
m = lambda rs, k: sum(r[k] for r in rs) / len(rs)
print("Which track, and when, hurts most? Leave when ready, 4 days each, share of that day's boxes within an hour of plan")
js = [dict(boxes=6000, days=1, fleet=fleet, blockh=2, blockat=a, blockleg=l, blockdir=d) for l in range(3, 8) for d in (0, 1) for a in (6, 8, 13)]
rs = many([dict(j, seed=s) for j in js for s in (1, 2, 3, 4)]); tab = []
for i, j in enumerate(js): q = rs[4 * i:4 * i + 4]; tab.append((round(m(q, "within_hour"), 4), round(sum(r["on_track_ok"] for r in q) / sum(r["on_track"] for r in q), 3), max(r["held_cars"] for r in q), j["blockleg"], j["blockdir"], j["blockat"]))
tab.sort(); [print("  ", t) for t in tab[:4]]; W = tab[0]
print("Worst: leg, direction, hour =", W[3:], "\n\nway of leaving | fleet | normal: within 1 h, hours, locked, drag | blocked: within 1 h, boxes over an hour late, those due on that track within 1 h, cars held")
for f in (fleet, fleet + 200, fleet + 400):
    for s in (0, 5, 10, 20):
        n = many([dict(boxes=6000, days=1, fleet=f, slot=s, seed=k) for k in range(1, 9)]); b = many([dict(boxes=6000, days=1, fleet=f, slot=s, seed=k, blockh=2, blockleg=W[3], blockdir=W[4], blockat=W[5]) for k in range(1, 9)])
        r = dict(normal=m(n, "within_hour"), hours=m(n, "hours"), locked=m(n, "locked"), drag=m(n, "drag"), blocked=m(b, "within_hour"), worst_day=min(x["within_hour"] for x in b), late=m(b, "done") * (1 - m(b, "within_hour")), on=sum(x["on_track_ok"] for x in b) / sum(x["on_track"] for x in b), held=max(x["held_cars"] for x in b), strings=max(x["held_strings"] for x in b), worst_late_h=max(x["worst_late_h"] for x in b))
        out[f"{f}/{s}"] = r; print(f"  {'ready ' if not s else f'{s:2d} min'} | {f} | {r['normal']:.3f} {r['hours']:.2f} {r['locked']:.2f} {r['drag']:.2f} | {r['blocked']:.3f} (worst of 8 days {r['worst_day']:.3f}) {r['late']:.0f} {r['on']:.3f} {r['held']} cars, {r['strings']} strings, worst {r['worst_late_h']:.1f} h")
ok = out[f"{fleet+200}/0"]
json.dump(dict(worst=W, rows=out), open("blocked.json", "w"), indent=1)
print("PASS" if ok["worst_day"] >= .95 else "MISS", f"95% within an hour with one track blocked two hours: {ok['blocked']*100:.1f}% on average, {ok['worst_day']*100:.1f}% on the worst of 8 days, {fleet+200} working cars")
