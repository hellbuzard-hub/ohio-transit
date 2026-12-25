"""The lead's own traffic run at 10,000 boxes a day and 3,900 cars (work/lead/ten/load.py), with one track shut longer than the 2 hours tested.
Run: python3 work/break-safety/long_block.py   (under a minute; reads the traffic engineer's model, writes nothing)"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
TE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "traffic-engineer")
W = json.load(open(os.path.join(TE, "blocked.json")))["worst"]
def sim(a):
    h, s = a; k = dict(GAP=26.5, chaseto=0.000001, boxes=10000, days=1, fleet=3900, slot=10, seed=s, blockh=h, blockleg=W[3], blockdir=W[4], blockat=W[5])
    return h, json.loads(subprocess.run(["node", "traffic.js"] + [f"{a}={b}" for a, b in k.items()], capture_output=True, text=True, cwd=TE).stdout)
rs = list(ThreadPoolExecutor(3).map(sim, [(h, s) for h in (0, 2, 6, 14.5) for s in (11, 12, 13, 14)]))
for h in (0, 2, 6, 14.5):
    v = [r["within_hour"] for q, r in rs if q == h]; print(f"track shut {h:4} h: {sum(v)/len(v):.1%} of boxes within an hour of plan, worst day {min(v):.1%}")
print("fields:", ", ".join(k for k in rs[0][1] if k != "legs"))
