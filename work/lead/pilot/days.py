"""The PDF asks: repeat both bad days with no shipper willing to wait, with 5% and with 10%. The plan's own traffic program: the worst track shut for 2 hours at 10 in the morning, and both tracks shut for 14.5 hours from 8.
Since December 26, 2026 on the plan's network, the first line and two branches (work/lead/legs/net.py), with every track shut in turn, the branches' too, and 24 random days. 16.5% of the boxes waiting is the plan's rule now; 9.9% was the rule with the loop.
Run: python3 work/lead/pilot/days.py 60     runs for 60 seconds and says what is left; when nothing is left it writes days.json. The days are kept with the plan's own (work/lead/legs/plan_days.jsonl)."""
import json, os, sys
sys.dont_write_bytecode = True; HP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HP, "..", "legs"))
import branch_day as B                                                         # sets the networks, the cache and which tracks are shut
D = B.D; D.DAYS = range(11, 35); S = {}; CARS = B.FLEET[10000]
for share, rush in (("0%", 1), ("5%", .85), ("9.9%", .7), ("16.5%", .5)): S[f"{share} wait, a track shut at 10"] = ("plan_10000", CARS, dict(D.BUSY, rush=rush), False, 10); S[f"{share} wait, both tracks shut"] = ("plan_10000", CARS, dict(D.BUSY, rush=rush), True, 8)
D.SETS.update(S)
def jobs(n): j = B._jobs(n); return j if "10" in n.split("shut at")[-1] else [q for q in j if q[1].get("blockh") == 14.5]
if __name__ == "__main__":
    D.load(); left = D.work([j for n in S for j in jobs(n)], float(sys.argv[1]) if len(sys.argv) > 1 else 50); print(left, "simulated days left")
    if not left:
        out = {}
        for n in S:
            if "both" in n: z = {}; [z.setdefault(k["blockleg"], []).append(D.HAVE[D.key(net, k)]["w"]) for net, k in jobs(n)]; out[n] = round(min(map(D.mean, z.values())), 4)
            else: q = B._sum(n); out[n] = dict(worst_track=q["shut_average"], worst_day=q["worst_day"], under_95=q["days_under_95"], days=q["days"], ordinary=q["ordinary"])
        json.dump(out, open(os.path.join(HP, "days.json"), "w", encoding="utf-8", newline="\n"), indent=1); [print(k, v) for k, v in out.items()]
