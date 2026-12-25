"""A track shut for 14.5 hours, as long as a burning truck shut I-80. One track, and both tracks, on flat ground and on I-71's real hills.
The older number on the sheet, 71.7%, came from work/break-safety/long_block.py. That run shut ONE track on flat ground, and the lead wrote it down as both. This runs both.
Run: python3 work/lead/day/long_block.py   (about a minute; needs day.js: bash work/lead/cc.sh day.c day.js in this folder). Writes long_block.json"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); CARS, SEEDS = 3900, range(11, 19)
LEGS = [l.split() for l in open(os.path.join(H, "whole_both_rules.net"), encoding="utf-8") if l[0] == "L"]; HUB = [" ".join(l.split()[4:]) for l in open(os.path.join(H, "whole_both_rules.net"), encoding="utf-8") if l[0] == "H"]
FIRST = [i for i, l in enumerate(LEGS) if l[6] == "1" and float(l[3]) > 0]                             # the stretches of the first line
RULES = dict(slot=20, byexit=1); OLD = dict(slot=10, flat=0)
def sim(k): return json.loads(subprocess.run(["node", "day.js"] + [f"{a}={b}" for a, b in dict(days=1, fleet=CARS, **k).items()], capture_output=True, text=True, cwd=H).stdout)
def many(ks):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(sim, ks))
def day(net, leg, way, hours=14.5, seeds=SEEDS, **k):
    b = [r["within_hour"] for r in many([dict(k, net=net, seed=s, blockh=hours, blockat=8, blockleg=leg, blockdir=way) for s in seeds])]; return dict(average=round(sum(b) / len(b), 4), worst=round(min(b), 4), days=len(b))
if __name__ == "__main__":
    old = day("flat.net", 5, 1, seeds=range(11, 15), **OLD); assert abs(old["average"] - .717) < .003, old           # the old run, said again: one track, flat
    out = {"one track, flat, the old run": old, "both tracks, flat": day("flat.net", 5, 2, seeds=range(11, 15), **OLD)}
    name = lambda i: f"{HUB[int(LEGS[i][1])]} to {HUB[int(LEGS[i][2])]}"
    for way, tag in ((2, "both tracks"), (0, "one track, first way"), (1, "one track, other way")): out[f"{tag}, real hills, both rules"] = {name(i): day("whole_both_rules.net", i, way, seeds=range(11, 13) if way < 2 else SEEDS, **RULES) for i in FIRST}
    w = min(out["both tracks, real hills, both rules"].items(), key=lambda z: z[1]["average"]); out["worst place, both tracks"] = dict(where=w[0], **w[1])
    ones = {**{k + " (first way)": v for k, v in out["one track, first way, real hills, both rules"].items()}, **{k + " (other way)": v for k, v in out["one track, other way, real hills, both rules"].items()}}
    q = min(ones, key=lambda z: ones[z]["average"]); i = next(i for i in FIRST if q.startswith(name(i))); out["worst place, one track"] = dict(where=q, **day("whole_both_rules.net", i, 0 if "first" in q else 1, **RULES))
    for h in (2, 6): i = next(i for i in FIRST if name(i) == w[0]); out[f"both tracks, {h} hours, the worst place"] = day("whole_both_rules.net", i, 2, hours=h, **RULES)
    json.dump(out, open(os.path.join(H, "long_block.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    for k, v in out.items(): print(k, json.dumps(v))
