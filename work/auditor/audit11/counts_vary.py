"""Audit 11: the "90 of 100" for the branches lets only prices vary; every box count sits at its likely guess. What if the counts vary too, inside the project's own low and high guesses?
Ranges that are the project's: loads that move today 34 / 310 / 1,890 (settle6/total.py: 340-1,240-4,200 times 10-25-45%), Amazon 150 / 400 / 850, Lorain's iron 0.40 / 1 / 1.38 (mega-5000/flows.csv), named boxes (factory-planner/demand.csv).
Ranges that are MINE (guess), because the project gives none: steel out of the mill and Whirlpool's goods, half / 1 / one and a half. Run: python -B counts_vary.py"""
import contextlib, io, json, os
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import own_list as O
R = np.random.default_rng(77); N = O.N; g = O.graph(O.base + O.TOL + O.DAY); D = {}; tri = lambda a, b, c: R.triangular(a, b, c, N)
VARY = {"today": tri(34, 310, 1890) / 310, "Amazon": tri(150, 400, 850) / 400, "iron": tri(.40, 1, 1.38), "mill": tri(.5, 1, 1.5), "chips": tri(.5, 1, 1.5), "Whirlpool goods": tri(.5, 1, 1.5), "washers": tri(.5, 1, 1.5), "named": tri(.23, 1, 2.8)}; VARY["full mill"] = VARY["mill"]
def income(vary, mill=1.0):
    tot = 0; by = {}
    for (gr, what, a, b, n, rd, k, lg) in O.two:
        if a not in D: D[a] = O.dist(g, a)
        L = D[a].get(b); rd = O.road(a, b) if rd is None else rd
        if L is None: continue
        L += 3 if "Clyde" in (a, b) else 0; z = O.gain(L, rd, k, lg, sum(t in ("Dayton", "Toledo") for t in (a, b)))
        if O.med(z) <= 0: continue
        x = n * 300 * z * (mill if gr in ("mill", "full mill") else 1) * (VARY.get(gr, 1.0) if vary else 1.0); tot = tot + x; by[gr] = by.get(gr, 0) + x
    x = O.IRON * mill * 300 * (O.gain(186.5 + 19.35 + 10, 176.2, "open", False, 0, 1.5 * 29.2) - O.gain(186.5, 176.2, "open", False, 0, O.TR)) * (VARY["iron"] if vary else 1.0); by["iron"] = x; tot = tot + x - (10 * O.sm + O.ex) - 3 * O.sm
    return tot, by
out = {}
for nm, v, m in (("counts at their likely guess", False, 1.0), ("counts vary too", True, 1.0), ("counts vary, the mill at 3 of 10 million tons", True, .3)):
    t, by = income(v, m); z = t - O.UB; out[nm] = dict(brings_in=O.p3(t), left=O.p3(z), chance=round(float((z >= 0).mean()), 3)); print(f"{nm:48s} brings in {O.p3(t)}, left {O.p3(z)}, chance {float((z >= 0).mean()):.0%}"); print("     by group, $M in the middle:", {k: round(float(np.median(q)) / 1e6, 1) for k, q in by.items()})
t, by = income(False); steel = by["mill"] + by["full mill"] + by["iron"] - (10 * O.sm + O.ex); rest = t - steel; out["the steel mill's part"] = dict(steel=O.p3(steel), without_it=O.p3(rest), chance_without=round(float((rest >= O.UB).mean()), 3))
print(f"of what the branches bring in, the steel mill (coil, scrap, Lorain's iron, less Lorain's side track) is {O.p3(steel)}, {float(np.median(steel / t)):.0%}; without the mill they bring {O.p3(rest)} against {O.p3(O.UB)} of upkeep, chance {float((rest >= O.UB).mean()):.0%}")
json.dump(out, open(os.path.join(O.H, "counts_vary.json"), "w", encoding="utf-8", newline="\n"), indent=1)
