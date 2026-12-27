"""Audit 11: the report and the page say "about 3,090 boxes a day in sight" (1,240 that move today + 1,762 of the big plants + 92 named). That was counted for the towns of the loop.
How many of them have both ends on today's track, and still beat a truck? The project's own pattern of towns, my own code (own_list.py). Run: python -B in_sight.py"""
import contextlib, io, json, os
with contextlib.redirect_stdout(io.StringIO()): import own_list as O
g = O.graph(O.base + O.TOL + O.DAY); D = {a: O.dist(g, a) for a in list(O.PEOPLE) + ["Clyde"] if a in g}
def share(home=None, long=False):
    if home: ws = {(home, b): O.PEOPLE[b] / O.OLD[home][b] ** .7 for b in O.PEOPLE if O.OLD[home][b] >= 40}
    else: ws = {(a, b): O.PEOPLE[a] * O.PEOPLE[b] / O.OLD[a][b] ** .7 for a in O.PEOPLE for b in O.PEOPLE if a != b and O.OLD[a][b] >= 40}
    s = sum(ws.values()); track = pays = 0; F1 = set(O.ON)
    for (a, b), v in ws.items():
        L = D.get(a, {}).get(b)
        if L is None: continue
        track += v / s; L += 3 if "Clyde" in (a, b) else 0
        if a in F1 and b in F1: pays += v / s; continue                 # the project counts these as one average trip, which pays
        if O.med(O.gain(L, O.road(a, b), "ordinary", long, sum(t in ("Dayton", "Toledo") for t in (a, b)))) > 0: pays += v / s
    return track, pays
def flows(groups):
    n = track = pays = 0
    for f in O.one:
        if f[0] in groups: n += f[2]; track += f[2]; pays += f[2] * (O.med(O.gain(f[3] + f[8], f[4], f[5], f[6], 0, f[7])) > 0)
    for f in O.two:
        if f[0] in groups and f[1] != "general":
            n += f[4]; L = D.get(f[2], {}).get(f[3]); rd = f[5] if f[5] is not None else O.road(f[2], f[3])
            if L is None: continue
            L += 3 if "Clyde" in (f[2], f[3]) else 0; track += f[4]; pays += f[4] * (O.med(O.gain(L, rd, f[6], f[7], sum(t in ("Dayton", "Toledo") for t in (f[2], f[3])))) > 0)
    return n, track, pays
rows = {}; t, p = share(); rows["moves today, 1,240"] = (1240, 1240 * t, 1240 * p); t2, p2 = share(long=True); rows["Amazon, 400"] = (400, 400 * t2, 400 * p2)
for nm, gr in (("steel mill", ("mill",)), ("chip plants", ("chips",)), ("washers to Columbus", ("washers",)), ("named", ("named",))): rows[nm] = flows(gr)
t3, p3_ = share("Clyde", True); rest = 723 - rows["washers to Columbus"][0]; rows["Whirlpool, the rest"] = (rest, rest * t3, rest * p3_)
print(f"{'':28s}{'said':>8s}{'track':>8s}{'pays':>8s}"); [print(f"{k:28s}{a:8.0f}{b:8.0f}{c:8.0f}") for k, (a, b, c) in rows.items()]; S = [sum(v[i] for v in rows.values()) for i in range(3)]; print(f"{'in all':28s}{S[0]:8.0f}{S[1]:8.0f}{S[2]:8.0f}   (the report says 3,090)")
json.dump({k: [round(x) for x in v] for k, v in {**rows, "in all": S}.items()}, open(os.path.join(O.H, "in_sight.json"), "w", encoding="utf-8", newline="\n"), indent=1)
