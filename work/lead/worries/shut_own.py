"""Both tracks of the first line shut at one spot for 1, 2, 6 or 14.5 hours, on the final route with the final rules: one box in ten out of the rush, groups of 20 minutes in the morning and while a track is shut.
The same simulator and the same 8 days as work/traffic-final/run_final.py, only read. It tries every piece of track and two starting hours, and keeps the worst. Run: python3 work/lead/worries/shut_own.py    Writes shut_own.json"""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "..", "traffic-final")); sys.dont_write_bytecode = True
import day_runs as D
NET = "own_10000"; BASE = dict(rush=.7, fleet=3900, **D.BUSY); T = D.read(NET)[1]; R = {}; t0 = time.time()
jobs = [(h, at, i, s) for h in (1, 2, 6, 14.5) for at in (8, 10) for i, _, _ in T for s in D.LONG]; parts = [jobs[k::24] for k in range(24)]
run = lambda js: D.sims([(NET, dict(BASE, seed=s, blockh=h, blockat=at, blockleg=i, blockdir=2)) for h, at, i, s in js])
with ThreadPoolExecutor(3) as ex: got = {j: q["w"] for js, qs in zip(parts, ex.map(run, parts)) for j, q in zip(js, qs)}
name = {i: f"{x} to {y}" for i, x, y in T}
for h in (1, 2, 6, 14.5):
    by = {(at, i): [got[(h, at, i, s)] for s in D.LONG] for at in (8, 10) for i in name}; w = min(by, key=lambda k: D.mean(by[k]))
    R[f"{h:g}"] = dict(average=round(D.mean(by[w]), 4), worst=round(min(by[w]), 4), place=name[w[1]], shut_from=w[0], from_8=round(min(D.mean(by[(8, i)]) for i in name), 4), from_10=round(min(D.mean(by[(10, i)]) for i in name), 4), best_place=round(max(map(D.mean, by.values())), 4))
    print(h, R[f"{h:g}"], flush=True)
json.dump(R, open(os.path.join(H, "shut_own.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(len(jobs), "days,", round(time.time() - t0), "seconds")
