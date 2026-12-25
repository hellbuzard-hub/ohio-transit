"""ChatGPT's fixes for the safety and traffic worries, tested on our own models. Each block prints: the idea, our number before, our number after.
Run: python3 work/lead/worries/ideas_line.py     (under a minute)     Writes ideas_line.json"""
import csv, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "..", "..", "..")); sys.path.insert(0, os.path.join(H, "..", "day")); sys.path.insert(0, H)
import numpy as np
from day_tests import day, B
N = json.load(open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8")); n = lambda k: N[k]["value"]; R = {}; G = 32.174; FT = 22 / 15
LEGS = {B.HUB[int(l[1])] + " > " + B.HUB[int(l[2])]: i for i, l in enumerate(B.LEGS)}; CN = next(i for k, i in LEGS.items() if set(k.split(" > ")) == {"Columbus South", "Columbus North"}); NE = LEGS["Lodi and Seville > North end"]

# ---- 1. slow down on wet hills so that even one brake 1.5 s late stops in 750 ft
def stop(mph, grade, late=1.5, grip=None): v = mph * FT; return late * v + v * v / (2 * G * ((grip or n("brake_g")) - grade))
def top(grade, goal=750): return next(m / 10 for m in range(450, 50, -1) if stop(m / 10, grade) <= goal)
print("1. WET HILLS. Top speed that still stops in 750 ft with one brake 1.5 s late:", {f"{g:.0%} down": top(g) for g in (0, .01, .02, .03)}, f"| at 45 mph on flat wet track it needs {stop(45, 0):.0f} ft")
Z = np.array([float(r["height_m"]) / .3048 for r in csv.DictReader(open(os.path.join(H, "..", "power_route", "data", "i71_grade.csv")))]); lost = {}
for way, z in (("north", Z), ("south", Z[::-1])):
    s = np.append((z[1:] - z[:-1]) / 528, 0); down = np.maximum(0, -np.minimum(s, np.append(s[1:], 0))); lim = np.array([top(min(.05, d)) for d in np.round(down, 3)]) * FT; v2 = lim ** 2                          # the steeper of the next two tenths of a mile
    for a, i in ((2 * 1.6 * 528, range(len(v2) - 2, -1, -1)), (2 * 1.0 * 528, range(1, len(v2)))):                                                                   # slow at 0.05 g before the hill, speed up at 1 ft/s2 after it
        for j in i: v2[j] = min(v2[j], v2[j + 1 if a > 3000 * .4 and i.step == -1 else j - 1] + a)
    lost[way] = float((528 / np.sqrt(v2) - 528 / 66).sum() / 60); R["wet end to end, min, " + way] = round(lost[way], 1); R["wet slowest mph, " + way] = round(float(np.sqrt(v2.min())) / FT, 1)
R["wet avg trip min"] = round(sum(lost.values()) / 2 * n("avg_trip_mi") / n("i71_mi"), 1); R["wet top speed"] = {str(g): top(g) for g in (0, .01, .02, .03)}; R["flat wet slow brake ft"] = round(stop(45, 0)); print(f"   costs {lost['north']:.1f} min north, {lost['south']:.1f} south, end to end; {R['wet avg trip min']} min on an average trip, and only when the rail is wet")

# ---- 2. the one bad day: spread the rush instead of buying cars
print("2. ONE BAD DAY. A share of the boxes that would leave in the rush leave at another hour:"); R["rush"] = {}
for r in (1, .95, .9, .85, .8, .7):
    q = dict(slot=20, byexit=1, rush=r); a = day(**q); b = [day(blockh=2, blockat=8, blockleg=i, blockdir=d, **q) for i, d in ((CN, 0), (CN, 1), (NE, 1))]; shape = [.2] * 5 + [.6, 1.4, 2.2, 2.5, 2.1, 1.7, 1.5, 1.4, 1.5, 1.6, 1.6, 1.4, 1, .7, .5, .4, .3, .3, .3]; moved = sum(max(0, x - 1) for x in shape) * (1 - r) / 24
    R["rush"][r] = dict(busiest_hour=round(1 + 1.5 * r, 2), moved=round(moved, 3), ordinary=a["average"], average=min(x["average"] for x in b), worst=min(x["worst"] for x in b)); print(f"   busiest hour {1 + 1.5 * r:.2f} times the average, {moved:5.1%} of boxes moved: ordinary {a['average']:.1%}, track shut 2 h {R['rush'][r]['average']:.1%}, worst day {R['rush'][r]['worst']:.1%}", flush=True)

# ---- 3. a locked crossing for ambulances: both tracks held a few minutes at the busiest spot, at the busiest time
print("3. AMBULANCE CROSSING. Both tracks held at the worst spot, 8 in the morning:"); R["hold"] = {}
base = day(slot=20, byexit=1)["average"]
for m in (3, 5, 10, 20): z = day(blockh=m / 60, blockat=8, blockleg=CN, blockdir=2, slot=20, byexit=1); R["hold"][m] = dict(average=z["average"], worst=z["worst"]); print(f"   {m:2d} min: {z['average']:.2%} on time (without: {base:.2%}), worst day {z['worst']:.1%}", flush=True)

# ---- 4. stuck brakes let off through the lock
free = {"by hand": (2, 25, 10), "through the lock": (2, 3, 2)}; R["dead"] = {k: dict(average=sum(v) + 5 / 20 * 60, worst=sum(v) + 10 / 20 * 60) for k, v in free.items()}; print("4. STUCK BRAKES, minutes until the track is clear, a rescue track every 10 miles:", R["dead"], "(find it, someone or the next string gets there, free the brakes, push at 20 mph)")
for k in free: z = day(blockh=R["dead"][k]["average"] / 60, blockat=8, blockleg=CN, blockdir=0, slot=20, byexit=1); R["dead"][k]["on_time"] = z["average"]; R["dead"][k]["worst_day"] = z["worst"]; print(f"   {k}: {z['average']:.2%} on time that day at the worst spot and hour, worst day {z['worst']:.1%}", flush=True)

# ---- 5. how many test joins prove the lock
joins = 10000 * (1 + n("empty_run")) * (1 - 1 / 6.5) * 300; R["joins a year"] = round(joins, -4); bad = lambda k: 1 - .05 ** (1 / k)
for k in (2000, 30000, 300000): R[f"{k} clean joins prove"] = dict(one_in=round(1 / bad(k)), bad_a_year=round(joins * bad(k)), days_nonstop=round(k * 20 / 86400, 1)); print(f"5. LOCK. {k:,} joins with none bad show, 95% sure, fewer than 1 bad in {1 / bad(k):,.0f}: up to {joins * bad(k):,.0f} a year in service ({joins / 1e6:.1f} million joins a year). One rig, 20 seconds a join and release (guess): {k * 20 / 86400:.1f} days without stopping")
json.dump(R, open(os.path.join(H, "ideas_line.json"), "w", encoding="utf-8", newline="\n"), indent=1)
