"""The recommended pair (one box in ten out of the rush, groups every 20 minutes only from 6 to 11 and while a track is shut) was picked on days 11 to 34. Here it runs on 24 days it was not picked on, 101 to 124.
Run: python3 work/traffic-own/fresh_days.py 60     Say it again until it says "all done" (about 2 minutes). Writes fresh_days.json"""
import json, os, sys, time
sys.dont_write_bytecode = True
import day_runs as D
if __name__ == "__main__":
    D.load(); end = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 60); NEW = range(101, 125); R = {}; pair = dict(rush=.7, fleet=3900, **D.BUSY); left = 0
    for net, hours in (("own_10000", (9, 10, 11)), ("own_10000_newfreight", (10,))):
        T = D.read(net)[1]; o = [(net, dict(pair, seed=s)) for s in NEW]; left += D.work(o, max(0, end - time.time()))
        for h in hours:
            js = {f"{x} > {y}" if d == 0 else f"{y} > {x}": [(net, dict(pair, seed=s, blockh=2, blockat=h, blockleg=i, blockdir=d)) for s in NEW] for i, x, y in T for d in (0, 1)}; left += D.work([j for v in js.values() for j in v], max(0, end - time.time()))
            if left: continue
            by = {t: [D.HAVE[D.key(*j)]["w"] for j in v] for t, v in js.items()}; w = min(by, key=lambda t: D.mean(by[t])); a = [D.HAVE[D.key(*j)]["w"] for j in o]; allw = [x for v in by.values() for x in v]
            R[f"{'with the new factory freight' if 'new' in net else '10,000 a day'}, shut at {h}"] = q = dict(ordinary=round(D.mean(a), 4), ordinary_worst=round(min(a), 4), worst_track=w, average=round(D.mean(by[w]), 4), worst_day=round(min(allw), 4), days_under_95=sum(x < .95 for x in allw), days=len(allw)); print(f"{net}, shut at {h}: {q}", flush=True)
    if left: print(left, "simulated days left")
    else: json.dump(R, open(os.path.join(D.ME, "fresh_days.json"), "w", encoding="utf-8", newline="\n"), indent=1); print("all done")
