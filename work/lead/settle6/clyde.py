"""Do boxes from Whirlpool's plant at Clyde beat a truck? Line miles from work/factory-planner/line.py (Clyde joins at Sandusky-Norwalk, 4 miles off, guess that its own spur adds 4). Road miles measured on the public road network (OSRM demo, see road.json) or, if that is missing, guesses."""
import json, os, sys
from model import *
sys.path.insert(0, os.path.join(W, "factory-planner")); import line as Ln
road = {"Cleveland": 72, "Toledo": 52, "Columbus South": 122, "Mansfield": 62, "Dayton": 152, "Cincinnati": 212, "Lima": 92, "Jeffersonville": 150}                    # guesses, checked against road.json below
f = os.path.join(H, "road.json")
if os.path.exists(f): road.update(json.load(open(f))["Clyde"])
print(f"{'Clyde to':16s} {'line mi':>7s} {'road mi':>7s} {'truck $':>8s} {'53 ft, port at both doors: ours $, saves %':>44s} {'one yard at the far end: saves %':>34s} {'40 ft: saves %':>16s}")
for t, R in road.items():
    L = Ln.line_miles("Sandusky-Norwalk", t) + 4; T = mid(truck(R, D)["own"]); o = mid(ours(L, D, True)) + 82 * L / 135.1; o40 = (mid(ours(L)) + 82 * L / 135.1) * 1.42; y = mid(D["leg_yard"]); print(f"{t:16s} {L:7.0f} {R:7.0f} {T:8.0f} {o:20.0f} {100 * (1 - o / T):10.0f} {100 * (1 - (o + y) / T):30.0f} {100 * (1 - o40 / T):18.0f}")
