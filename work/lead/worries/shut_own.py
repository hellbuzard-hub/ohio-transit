"""Both tracks shut at one spot for 1, 2, 6 or 14.5 hours, with the plan's rules: one box in six out of the rush (16.5%), groups of 20 minutes in the morning and while a track is shut.
Since December 26, 2026 on the plan's network, the first line and two branches (work/lead/legs/net.py). It tries every piece of track, two starting hours and 8 random days, and keeps the worst.
Run: python3 work/lead/worries/shut_own.py 60     runs for 60 seconds and says what is left; when nothing is left it writes shut_own.json. The days are kept with the plan's own (work/lead/legs/plan_days.jsonl)."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "legs"))
import branch_day as B                                                         # sets the networks, the cache and which tracks are shut
D = B.D; NET = "plan_10000"; BASE = dict(D.BUSY, rush=.5, fleet=B.FLEET[10000]); name = {i: f"{x} to {y}" for i, x, y in D.read(NET)[1]}
jobs = {(h, at, i, s): (NET, dict(BASE, seed=s, blockh=h, blockat=at, blockleg=i, blockdir=2)) for h in (14.5, 2, 1, 6) for at in (8, 10) for i in name for s in D.LONG}
if __name__ == "__main__":
    D.load(); left = D.work(list(jobs.values()), float(sys.argv[1]) if len(sys.argv) > 1 else 50); print(left, "simulated days left")
    if not left:
        R = {}
        for h in (1, 2, 6, 14.5):
            by = {(at, i): [D.HAVE[D.key(*jobs[h, at, i, s])]["w"] for s in D.LONG] for at in (8, 10) for i in name}; w = min(by, key=lambda k: D.mean(by[k]))
            R[f"{h:g}"] = dict(average=round(D.mean(by[w]), 4), worst=round(min(by[w]), 4), place=name[w[1]], shut_from=w[0], from_8=round(min(D.mean(by[(8, i)]) for i in name), 4), from_10=round(min(D.mean(by[(10, i)]) for i in name), 4), best_place=round(max(map(D.mean, by.values())), 4)); print(h, R[f"{h:g}"])
        json.dump(R, open(os.path.join(H, "shut_own.json"), "w", encoding="utf-8", newline="\n"), indent=1)
