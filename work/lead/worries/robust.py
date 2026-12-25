"""Do the two free fixes hold up? (1) moving 3% of boxes out of the rush, on three times as many random days and with every track of the first line shut in turn; (2) the slower speeds on wet rail.
Run: python3 work/lead/worries/robust.py    (about a minute and a half)    Writes robust.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "day")); sys.path.insert(0, H)
import long_block as B
from day_tests import go
R = {}; FIRST = [i for i, l in enumerate(B.LEGS) if l[6] == "1" or l[-1] == "1"]; name = lambda i: B.HUB[int(B.LEGS[i][1])] + " > " + B.HUB[int(B.LEGS[i][2])]; FIRST = [i for i in FIRST if float(B.LEGS[i][3]) > 0]
SEEDS = range(11, 35); print("tracks of the first line:", [name(i) for i in FIRST])
def all_tracks(tag, net="whole_both_rules.net", **q):
    n = [r["within_hour"] for r in go([dict(q, net=net, slot=20, byexit=1, seed=s) for s in SEEDS])]; out = {}
    for i in FIRST:
        for d in (0, 1): w = [r["within_hour"] for r in go([dict(q, net=net, slot=20, byexit=1, seed=s, blockh=2, blockat=8, blockleg=i, blockdir=d) for s in SEEDS])]; out[name(i) + (" back" if d else "")] = (sum(w) / len(w), min(w), sum(x < .95 for x in w))
    k = min(out, key=lambda x: out[x][0]); bad = sum(v[2] for v in out.values()); R[tag] = dict(ordinary=round(sum(n) / len(n), 4), ordinary_worst=round(min(n), 4), worst_track=k, average=round(out[k][0], 4), worst_day=round(min(v[1] for v in out.values()), 4), days_under_95=bad, days=len(out) * len(SEEDS))
    print(f"{tag:52s} ordinary {R[tag]['ordinary']:.1%} | worst track shut 2 h ({k}): {out[k][0]:.1%}, worst day of {R[tag]['days']} {R[tag]['worst_day']:.1%}; days under 95%: {bad}", flush=True)
DAY = os.path.join(H, "..", "day"); wet = os.path.join(DAY, "whole_wet.net"); out = []
for l in open(os.path.join(DAY, "whole_both_rules.net"), encoding="utf-8"):
    p = l.split()
    if p and p[0] == "L": f = 1.041 if p[6] == "1" else 45 / 44.1; p[3] = str(float(p[3]) * f); l = " ".join(p) + "\n"          # 12.5 minutes more on 227 miles (ideas_line.py); the loop's hills aren't measured, so flat wet speed there
    elif p and p[0] == "G": p[4] = str(float(p[4]) * 1.041); l = " ".join(p) + "\n"
    out.append(l)
open(wet, "w", encoding="utf-8", newline="\n").writelines(out)
all_tracks("the plan today"); all_tracks("3% of boxes out of the rush", rush=.9); all_tracks("5% of boxes out of the rush", rush=.85)
all_tracks("wet rail, slower speeds, the plan today", net="whole_wet.net"); all_tracks("wet rail, slower speeds, 3% out of the rush", net="whole_wet.net", rush=.9)
json.dump(R, open(os.path.join(H, "robust.json"), "w", encoding="utf-8", newline="\n"), indent=1)
