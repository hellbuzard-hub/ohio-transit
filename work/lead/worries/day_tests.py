"""Two worries, tested on the real hills at 10,000 boxes a day. (1) The one bad day: is there a cheaper fix than 334 more cars? Try other group times. (2) A fire: how soon must a track open again?
Run: python3 work/lead/worries/day_tests.py   (about a minute). Uses work/lead/day/day.js. Writes day_tests.json"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "day")); import long_block as B
def go(ks):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(B.sim, ks))
def day(net="whole_both_rules.net", seeds=range(11, 19), **k):
    r = go([dict(k, net=net, seed=s) for s in seeds]); w = [q["within_hour"] for q in r]; return dict(average=round(sum(w) / len(w), 4), worst=round(min(w), 4), hours=round(sum(q["hours"] for q in r) / len(r), 3), string=round(sum(q["string"] for q in r) / len(r), 2))
if __name__ == "__main__":
    out = {"groups": {}, "both tracks shut, worst spot": {}, "one track shut, worst spot": {}}; N = {B.HUB[int(l[1])] + " > " + B.HUB[int(l[2])]: i for i, l in enumerate(B.LEGS)}; CN = N["Columbus South > Columbus North"] if "Columbus South > Columbus North" in N else N["Columbus North > Columbus South"]; NE = N["Lodi and Seville > North end"]
    for slot in (12, 15, 20, 25, 30):
        q = dict(slot=slot, byexit=1); a = day(**q); b = [day(blockh=2, blockat=8, blockleg=i, blockdir=d, **q) for i, d in ((CN, 0), (CN, 1), (NE, 1))]
        out["groups"][slot] = dict(ordinary=a, shut=b, worst_day=min(x["worst"] for x in b), worst_average=min(x["average"] for x in b)); print(f"groups every {slot} min: ordinary day {a['average']:.1%}, {a['hours']:.2f} h a box; a track shut 2 h: average {out['groups'][slot]['worst_average']:.1%}, worst day {out['groups'][slot]['worst_day']:.1%}", flush=True)
    for h in (1, 2, 3, 4, 6, 10, 14.5):
        x = out["both tracks shut, worst spot"][h] = day(blockh=h, blockat=8, blockleg=CN, blockdir=2, slot=20, byexit=1); y = out["one track shut, worst spot"][h] = day(blockh=h, blockat=8, blockleg=CN, blockdir=0, slot=20, byexit=1)
        print(f"shut {h:4} h: both tracks {x['average']:.1%} (worst day {x['worst']:.1%}), one track {y['average']:.1%} ({y['worst']:.1%})", flush=True)
    json.dump(out, open(os.path.join(H, "day_tests.json"), "w", encoding="utf-8", newline="\n"), indent=1)
