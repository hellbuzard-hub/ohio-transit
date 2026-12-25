"""Auditor: does sim/swarm.c count cars as locked that never catch their string?

This moves every car along the road in small time steps. It holds no catch-up formula: a car is locked only while it touches
another car. Hubs, legs and demand are read from sim/swarm.c, which it does not change.
Run: python3 work/auditor/swarm_test.py        about 40 seconds, plain Python 3
"""
import os
import random
import re
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = open(os.path.join(ROOT, "sim", "swarm.c"), encoding="utf-8").read()
CRUISE, CATCH, CAP = 45.0, 50.0, 10
LEG = [(int(a), int(b), float(m)) for a, b, m in re.findall(r"\{(\d+), (\d+), (\d+)\}", SRC.split("LEG[LEGS] = {")[1].split("};")[0])]
PULL = [float(x) for x in SRC.split("PULL[HUBS] = {")[1].split("}")[0].split(",")]
HUBS = len(PULL)
assert (HUBS, len(LEG)) == (20, 21)


def share(k):
    """Drag of k locked cars as a share of k cars alone, as sim/swarm.c has it."""
    return 1 if k == 1 else (.8 + .5 + (k - 2) * .3) / k


def three_cars(leg=72.0, gap_min=3, dt=1 / 36000):
    """Three cars leave 0, 3 and 6 minutes apart. Returns the mile where each one touches the car ahead."""
    leave = [0, gap_min / 60, 2 * gap_min / 60]
    pos, met, t = [0.0, 0.0, 0.0], [None] * 3, 0.0
    while pos[0] < leg:
        t += dt
        pos[0] += CRUISE * dt
        for i in (1, 2):
            if t > leave[i]:
                pos[i] += CATCH * dt
                if pos[i] >= pos[i - 1]:
                    pos[i] = pos[i - 1]
                    if met[i] is None:
                        met[i] = pos[i]
    return met


def roads():
    d = [[0 if i == j else 1e9 for j in range(HUBS)] for i in range(HUBS)]
    nxt = [[j for j in range(HUBS)] for _ in range(HUBS)]
    for a, b, m in LEG:
        d[a][b] = d[b][a] = m
    for k in range(HUBS):
        for i in range(HUBS):
            for j in range(HUBS):
                if d[i][k] + d[k][j] < d[i][j] - 1e-9:
                    d[i][j], nxt[i][j] = d[i][k] + d[k][j], nxt[i][k]
    return d, nxt


def drive(rule, boxes=6000, days=2.5, warm=0.5, seed=11, dt=15 / 3600):
    """Every car, every step. rule 'shipped' decides whether to chase the way sim/swarm.c does. 'position' looks at where the string really is."""
    rng = random.Random(seed)
    d, nxt = roads()
    pairs = [(i, j) for i in range(HUBS) for j in range(HUBS) if i != j and d[i][j] >= 40]
    weights = [PULL[i] * PULL[j] / d[i][j] ** .7 for i, j in pairs]
    total = int(boxes * days)
    births = sorted(zip((rng.random() * days * 24 for _ in range(total)), rng.choices(pairs, weights, k=total)))
    length = {}
    for a, b, m in LEG:
        length[a, b] = length[b, a] = m
    last, strings, ready, nb = {}, [], [], 0
    miles = locked = by_string = drag = 0.0
    chasers = never = 0
    for step in range(int(days * 24 / dt)):
        t = step * dt
        while nb < total and births[nb][0] <= t:
            ready.append(births[nb][1])
            nb += 1
        for hub, dest in ready:
            leg = (hub, nxt[hub][dest])
            s, L = last.get(leg), length[leg]
            if s and s["n"] < CAP and (
                    (t - s["left"]) * CRUISE * CATCH / (CATCH - CRUISE) < L if rule == "shipped"
                    else s["cars"] and s["cars"][0][2] and s["cars"][0][0] * CATCH / (CATCH - CRUISE) < L):
                s["n"] += 1
                s["left"] = t
                s["cars"].append([0.0, dest, False, s["n"] == 1])  # position, where to, is it the front car, has it touched the string
                if s["cars"][0][2] and s["cars"][0][0] == 0.0:
                    s["cars"][-1][3] = True
            else:
                s = {"n": 1, "left": t, "cars": [[0.0, dest, True, True]], "L": L, "to": leg[1]}
                last[leg] = s
                strings.append(s)
        ready = []
        count = t >= warm * 24
        for s in strings:
            L, cars, ahead, chain, moved, speed = s["L"], s["cars"], None, 0, 0.0, 0.0
            groups = []
            for c in cars:
                old = c[0]
                new = old + (CRUISE if c[2] else CATCH) * dt
                touch = ahead is not None and new >= ahead - 1e-9
                if touch:
                    new = ahead
                    c[3] = c[3] or on_string
                ahead = new
                on_string = c[2] or (touch and on_string)
                if touch:
                    groups[-1][0] += 1
                else:
                    groups.append([1, min(new, L) - old, (new - old) / dt])
                c[0] = new
            if count:
                for g, dist, mph in groups:
                    miles += g * dist
                    drag += g * dist * share(g) * (mph / CRUISE) ** 2
                    if g > 1:
                        locked += g * dist
                        by_string += g * g * dist
            while cars and cars[0][0] >= L - 1e-9:
                c = cars.pop(0)
                if count and not c[2]:
                    chasers += 1
                    never += not c[3]
                if c[1] != s["to"]:
                    ready.append((s["to"], c[1]))
        strings = [s for s in strings if s["cars"]]
    return 100 * locked / miles, by_string / locked, 100 * drag / miles, 100 * never / max(chasers, 1)


if __name__ == "__main__":
    met = three_cars()
    print("THREE CARS leave 0, 3 and 6 minutes apart on a 72 mile leg. The front one runs 45 mph, the others 50 until they touch.")
    f = CRUISE * CATCH / (CATCH - CRUISE)
    print(f"  moved step by step: the second locks at mile {met[1]:.1f}, the third at mile {met[2]:.1f}")
    print(f"  sim/swarm.c counts: the second from mile {f * 3 / 60:.1f}, the third from mile {f * 3 / 60:.1f}")
    print(f"  measured from the front car instead: {f * 3 / 60:.1f} and {f * 6 / 60:.1f}\n")
    print("WHOLE NETWORK, 6,000 boxes a day, every car moved in 15 second steps")
    for rule, what in (("shipped", "chase when sim/swarm.c says to"), ("position", "chase only a string it can reach")):
        a, b, c, e = drive(rule)
        print(f"  {what:36s} locked {a:.1f}% of miles, {b:.1f} cars a string, drag {c:.1f}% of solo, {e:.0f}% of joiners never touch their string")
        sys.stdout.flush()
