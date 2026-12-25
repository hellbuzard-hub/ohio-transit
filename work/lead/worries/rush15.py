"""The same free rule at 15,000 boxes a day. Uses the traffic engineer's own 15,000 a day network (work/traffic-new/nets/shut_whole_slow.net, written last by traffic_new.py).
Run: python3 work/lead/worries/rush15.py     (about a minute)     Writes rush15.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "day")); sys.path.insert(0, H)
import long_block as B
from day_tests import day
NET = "../../traffic-new/nets/shut_whole_slow.net"; L = [l.split() for l in open(os.path.join(H, "..", "day", NET), encoding="utf-8")]; hub = [" ".join(l[4:]) for l in L if l[0] == "H"]; legs = [l for l in L if l[0] == "L"]; total = sum(float(l[3]) for l in L if l[0] == "F"); assert 14500 < total < 15500, total
N = {hub[int(l[1])] + " > " + hub[int(l[2])]: i for i, l in enumerate(legs)}; CN = next(i for k, i in N.items() if {"Columbus South", "Columbus North"} == set(k.split(" > "))); NE = next(i for k, i in N.items() if set(k.split(" > ")) == {"Lodi and Seville", "North end"}); R = {}; print(f"{total:,.0f} boxes a day, 6,600 cars working")
B.CARS = 6600
for r in (1, .9, .8, .7):
    q = dict(net=NET, slot=20, byexit=1, rush=r); a = day(**q); b = [day(blockh=2, blockat=8, blockleg=i, blockdir=d, **q) for i, d in ((CN, 0), (CN, 1), (NE, 1))]; shape = [.2] * 5 + [.6, 1.4, 2.2, 2.5, 2.1, 1.7, 1.5, 1.4, 1.5, 1.6, 1.6, 1.4, 1, .7, .5, .4, .3, .3, .3]; moved = sum(max(0, x - 1) for x in shape) * (1 - r) / 24
    R[r] = dict(moved=round(moved, 3), ordinary=a["average"], average=min(x["average"] for x in b), worst=min(x["worst"] for x in b)); print(f"  {moved:5.1%} of boxes moved out of the rush: ordinary day {a['average']:.1%}; a track shut 2 h, average {R[r]['average']:.1%}, worst day {R[r]['worst']:.1%}", flush=True)
json.dump(R, open(os.path.join(H, "rush15.json"), "w", encoding="utf-8", newline="\n"), indent=1)
