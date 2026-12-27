"""How much air a car pushes when it rides in a string, as a share of what it pushes alone, averaged over every car-mile of an ordinary day at 10,000 boxes a day. The plan's traffic program works it out and the day tests don't keep it, so it is measured here:
six ordinary days on the plan's network, with 16.5% of the boxes out of the rush (our rule) and with none, and the same on the loop's network as it was, to compare like with like.
Run: python3 work/lead/legs/drag.py     (about 20 seconds)     Writes drag.json. The empty miles and the cars in a string of the same days stand beside it."""
import json, os, subprocess, sys
sys.dont_write_bytecode = True; HD = os.path.dirname(os.path.abspath(__file__)); FN = os.path.join(HD, "..", "..", "traffic-final"); sys.path[:0] = [HD, FN]
import day_runs as D
SETS = {"the plan, 16.5% of boxes out of the rush": (os.path.join(HD, "nets"), "plan_10000", .5), "the plan, no box moved": (os.path.join(HD, "nets"), "plan_10000", 1), "the first line and the loop, 9.9% of boxes out of the rush (history)": (os.path.join(FN, "nets"), "own_10000", .7), "the first line and the loop, no box moved (history)": (os.path.join(FN, "nets"), "own_10000", 1)}
OUT = {}; mean = lambda z: sum(z) / len(z)
for nm, (nets, net, rush) in SETS.items():
    k = dict(fleet=3900, rush=rush, **D.BUSY); js = [[f"net={os.path.relpath(nets, FN).replace(os.sep, '/')}/{net}.net", "days=1", f"seed={s}"] + [f"{a}={b}" for a, b in k.items()] for s in range(11, 17)]
    p = subprocess.run(["node", "--expose-gc", "many.js", ".", "day_own.js"], capture_output=True, text=True, cwd=FN, input=json.dumps(js)); L = p.stdout.split("\n")[:-1]; assert p.returncode == 0 and len(L) == len(js), p.stderr[:300]
    r = [json.loads(l) for l in L]; OUT[nm] = dict(days=len(r), drag=[round(f(q["drag"] for q in r), 4) for f in (min, lambda z: mean(list(z)), max)], string=round(mean([q["string"] for q in r]), 2), empty=round(mean([q["empty"] for q in r]), 3), locked=round(mean([q["locked"] for q in r]), 3)); print(nm, OUT[nm], flush=True)
json.dump(OUT, open(os.path.join(HD, "drag.json"), "w", encoding="utf-8", newline="\n"), indent=1)
