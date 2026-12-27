"""Is one track enough for the ramp between I-71's middle and Cleveland's yard? It is a single track, about 3,100 ft from the switches to where it becomes two (work/lead/world/port_way.py), and every box that starts or ends in Cleveland uses it, both ways.
A string coming in never waits: the computer only lets a string out when no other is due on the ramp until it is clear. So the strings that leave wait in the yard. This works out how long.
Boxes with an end in Cleveland: work/lead/legs/plan_load.json, all through this yard. Rush hours: 2.5 times the average hour from 7 to 9 and 15 to 17, with half of what is over the average moved to other hours, the plan's one box in six. Cars in a string: 6.4 on average (running.json). Gap between strings going the same way: 26.5 s.
Guesses: 35 miles an hour on average over the ramp, 10 s for the switches, half the boxes each way, empty cars on top.
Run: python3 work/lead/north_yard/ramp_room.py     About 20 seconds. Writes ramp_room.json."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: json.load(open(os.path.join(H, *p), encoding="utf-8")); LOAD = J("..", "legs", "plan_load.json"); CARS = J("..", "legs", "running.json")["cars_in_a_string"]; rng = np.random.default_rng(76)
LONG, CAR_M, V, POINTS, GAP = 353371 + 110 - 352531, 13.31, 35 * .44704, 10.0, 26.5
def profile(moved=.5): p = np.array([2.5 if h in (7, 8, 15, 16) else (24 - 10) / 20 for h in range(24)]); q = np.where(p > 1, 1 + (p - 1) * (1 - moved), p); return q * 24 / q.sum()
def day(boxes, ends, empty, moved, two=False):
    """one day. Returns how long each leaving string waits, seconds, and the share of the busiest hour in which the ramp is in use"""
    n = boxes * ends * (1 + empty) / CARS / 2; p = profile(moved) / 24
    def times(): k = rng.poisson(n); t = np.sort(rng.choice(24, k, p=p) * 3600.0 + rng.random(k) * 3600); [t.__setitem__(i, max(t[i], t[i - 1] + GAP)) for i in range(1, len(t))]; return t
    inn, out = times(), times(); size = lambda k: np.clip(rng.normal(CARS, 2.4, k), 1, 10); on = (LONG + size(len(inn)) * CAR_M) / V + POINTS; off = (LONG + size(len(out)) * CAR_M) / V + POINTS; wait, last, j = [], -1e9, 0
    for t, d in zip(out, off):                                                       # the ones that leave, in order: each looks for the first moment with nobody coming in until it is through
        s = max(t, last + GAP)
        while True:
            a = np.searchsorted(inn, s - 200); hit = [i for i in range(a, len(inn)) if inn[i] < s + d and inn[i] + on[i] > s]
            if not hit: break
            s = inn[hit[-1]] + on[hit[-1]]
        wait.append(s - t); last = s
    busy = np.zeros(86400, bool)
    for t, d in list(zip(inn, on)) + list(zip(out + np.array(wait), off)): busy[int(t):int(t + d)] = True
    return np.array(wait), max(busy[h * 3600:(h + 1) * 3600].mean() for h in range(24)), len(inn) + len(out)
R = {}
for nm, boxes, load, moved in (("the first line alone, the boxes we can count", 3326, "5000", .5), ("the first line alone, break-even with ports", 4560, "5000", .5), ("10,000 a day, the plan's rule", 10000, "10000", .5), ("10,000 a day, nobody moves out of the rush", 10000, "10000", 0.0)):
    e, z = LOAD[load]["cleveland_ends_a_box"], LOAD[load]["empty"]; d = [day(boxes, e, z, moved) for _ in range(60)]; w = np.concatenate([q[0] for q in d]) / 60
    R[nm] = dict(boxes_a_day=boxes, strings_a_day=round(np.mean([q[2] for q in d])), average_wait_min=round(float(w.mean()), 1), one_in_twenty_waits_over_min=round(float(np.percentile(w, 95)), 1), longest_wait_min=round(float(w.max()), 1), ramp_in_use_in_the_busiest_hour=round(float(np.mean([q[1] for q in d])), 2))
room = {}
for boxes in range(4000, 10001, 500):                                                       # up to how many boxes a day does one track do? No more than 1 leaving string in 20 waits over 5 minutes
    k = "10000"; w = np.concatenate([day(boxes, LOAD[k]["cleveland_ends_a_box"], LOAD[k]["empty"], .5)[0] for _ in range(60)]) / 60; room[boxes] = round(float(np.percentile(w, 95)), 1)
ENOUGH = max(b for b, v in room.items() if v <= 5); assert all(v <= 5.6 for b, v in room.items() if b <= ENOUGH)
json.dump(dict(one_track_is_enough_up_to=ENOUGH, one_in_twenty_waits_over_min_by_boxes=room, single_track_ft=round(LONG / .3048), seconds_a_string=round((LONG + CARS * CAR_M) / V + POINTS), runs=R), open(os.path.join(H, "ramp_room.json"), "w", encoding="utf-8", newline="\n"), indent=1); print("a string holds the ramp", round((LONG + CARS * CAR_M) / V + POINTS), "s"); [print(f"  {k:46s} {v}") for k, v in R.items()]; print("one leaving string in 20 waits over ... minutes:", room, "| one track does up to", ENOUGH, "boxes a day on the whole line")
