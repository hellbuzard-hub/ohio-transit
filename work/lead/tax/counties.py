"""Does "half goes home" bite in any one county? Ohio Constitution XII, 9 and Ohio Revised Code 5747.03(A)(2): each county must get back at least half of the state income tax paid in it.
Schools, universities, medical help, care programs, property tax relief, local government and library money all count. ChatGPT pointed out that this is checked county by county, not for the state as a whole.
Run: python3 work/lead/tax/counties.py    Writes counties.json. A few seconds.
  Income tax by county, 2023: table 22, page 160 of the state's 2025 annual tax report (ohio_counties_2023.csv beside this file)
  State money spent by county, fiscal 2025: Ohio Legislative Service Commission, State Spending by County (spending_2025.csv beside this file)
Where each county's share of the new tax comes from: nobody prints income above $160,389 by county, so we stretch the whole state's spread of incomes to each county's average (guess), and test the same trick on the income tax each county really pays.
"""
import csv, json, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: list(csv.reader(open(os.path.join(H, f), encoding="utf-8")))[1:]; MT = json.load(open(os.path.join(H, "megalopolis.json"), encoding="utf-8")); L_ = MT["who"]["line"]
C = {r[0]: [float(v) for v in r[1:]] for r in rd("ohio_counties_2023.csv")}; S = {r[0]: float(r[1]) for r in rd("spending_2025.csv")}; NAMES = sorted(C)
assert set(C) == set(S) and len(C) == 88 and sum(v[2] for v in C.values()) == 8873571282 and abs(sum(S.values()) - 49100510379) < 10                              # both match the state's printed totals
# ---------------------------------------------------------------- where the new tax would come from
T = [[float(x or 0) for x in r[1:]] for r in rd("ohio_returns_2023.csv")]; n = np.array([t[0] for t in T]); y = np.array([t[1] / t[0] for t in T]); keep = np.array([t[9] / max(1, t[6] + t[7] - t[8]) for t in T]); share = np.array([(t[4] + t[5]) / t[1] if t[1] > 0 else 0 for t in T]); share = np.minimum(share, 1); w = n * np.clip(keep, 0, 1)
new_ = lambda k: float((w * share * np.maximum(k * y - L_, 0)).sum()); now_ = lambda k: float((w * share * (np.maximum(k * y - 26050, 0) * .0275 + np.maximum(k * y - 107000, 0) * .0095)).sum())                                  # 2023 rates: 2.75%, then about 3.7% over $100,000 to $115,300
N = np.array([C[c][0] for c in NAMES]); AVG = np.array([C[c][1] / C[c][0] for c in NAMES]); PAID = np.array([C[c][2] for c in NAMES]); k1 = AVG / (sum(v[1] for v in C.values()) / N.sum()); g = N * np.array([now_(k) for k in k1]); g *= PAID.sum() / g.sum()
grid = np.linspace(.3, 3, 1351); nowg = np.array([now_(k) for k in grid]); scale = PAID.sum() / (N * np.array([now_(k) for k in k1])).sum(); k2 = np.array([np.interp(p / q / scale, nowg, grid) for p, q in zip(PAID, N)])                       # the stretch that gives the tax each county really pays
def split(k): b = N * np.array([new_(x) for x in k]); return b / b.sum()
s1, s2 = split(k1), split(k2); NEW = MT["raises, $M a year"][1] * 1e6; HI = MT["raises, $M a year"][2] * 1e6
i = {c: j for j, c in enumerate(NAMES)}; rich = ("Delaware", "Geauga", "Warren", "Union", "Hamilton", "Medina")
print("THE STRETCH, tested on the tax they pay now: " + ", ".join(f"{c} {g[i[c]] / PAID[i[c]]:.2f} of the real one" for c in rich))
# ---------------------------------------------------------------- what already goes home
# the lines the law counts, $ of state subsidies, fiscal 2025: schools, universities, medical help, developmental disabilities, behavioral health, revenue sharing (local government, library, property tax relief)
LINES = {"Delaware": (108408914, 2793728, 203830908, 17349671, 2777825, 24253484), "Warren": (152874136, 1106054, 272495384, 18405783, 4541555, 28241281), "Geauga": (28566718, 0, 86678047, 5231705, 1862370, 16617083),
         "Union": (36874951, 0, 71538433, 3930560, 1672987, 7744535), "Medina": (105443798, 358921, 207540253, 10125516, 3697963, 22386045), "Hamilton": (627938198, 337170504, 1883492042, 144626563, 12833251, 158126115)}
GRF = .8                                                                                                                        # the law counts general revenue money only. State-wide that is $21.92 billion of the $24.63 billion of medical help (89%); we count 80% of every line but the last (guess)
count = {c: GRF * sum(v[:5]) + v[5] for c, v in LINES.items()}; part = {c: count[c] / S[c] for c in LINES}; low = min(part.values()); home = np.array([count.get(c, low * S[c]) for c in NAMES])
ALLTAX = 10461.5e6 + 524.1e6; base = PAID / PAID.sum() * ALLTAX                                                                        # everything the income tax brought in, fiscal 2025, spread the way the returns are
out = {"counted, share of the state's subsidies": {c: round(v, 3) for c, v in part.items()}}
for nm, s_, more in (("our split, middle", s1, NEW), ("split that fits the tax they pay, middle", s2, NEW), ("our split, the tax at its best", s1, HI), ("richest counties half again as much", None, NEW)):
    if s_ is None: s_ = s1 * np.where(k1 > 1.15, 1.5, 1); s_ = s_ / s_.sum()
    need = (base + s_ * more) / 2; gap = np.maximum(0, need - home); before = np.maximum(0, base / 2 - home); short = [(NAMES[j], round(gap[j] / 1e6, 1)) for j in np.argsort(-gap) if gap[j] > 0]
    out[nm] = {"counties short": short, "owed_musd": round(gap.sum() / 1e6, 1), "owed today_musd": round(before.sum() / 1e6, 1), "share of the tax": round(gap.sum() / more, 4), "tightest": [(NAMES[j], round(home[j] / need[j], 2)) for j in np.argsort(home / need)[:6]]}
    print(f"{nm:45s} short: {short or 'none'}; the state would owe ${gap.sum() / 1e6:.0f}M a year, {gap.sum() / more:.1%} of the tax. Tightest: " + ", ".join(f"{a} {b:.2f}" for a, b in out[nm]["tightest"]))
out["from these counties, share"] = {c: round(float(s1[i[c]]), 3) for c in rich}; out["largest"] = [(NAMES[j], round(float(s1[j]), 3)) for j in np.argsort(-s1)[:8]]; five = [(NAMES[j]) for j in np.argsort(-s1)[:5]]
border = ["Hamilton", "Butler", "Clermont", "Lucas", "Mahoning", "Trumbull", "Columbiana", "Jefferson", "Belmont", "Lawrence", "Wood", "Fulton", "Williams", "Defiance", "Darke", "Preble", "Ashtabula", "Brown", "Adams", "Scioto", "Gallia", "Meigs", "Washington", "Monroe", "Mercer", "Van Wert", "Paulding"]
out["share from counties that touch another state"] = round(float(sum(s1[i[c]] for c in border)), 3); print("where the tax comes from: " + ", ".join(f"{a} {b:.0%}" for a, b in out["largest"]) + f"; counties that touch another state {out['share from counties that touch another state']:.0%}")
json.dump(out, open(os.path.join(H, "counties.json"), "w", encoding="utf-8", newline="\n"), indent=1)
