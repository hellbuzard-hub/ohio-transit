"""The megalopolis tax: an extra 6% on Ohio's top 10% of earners. Who pays, what it raises, what it pays for and how long it has to run.
Run: python3 work/lead/tax/megalopolis.py     Writes megalopolis.json. A few seconds. Uses the same 60,000 draws as every other money number.

Where the income numbers come from
  IRS, tax year 2023, Ohio's row: https://www.irs.gov/pub/irs-soi/23instateshares.csv
  Ohio Department of Taxation, 2025 annual report, table 12 (page 154), returns by income, tax year 2023: ohio_returns_2023.csv beside this file
    https://dam.assets.ohio.gov/image/upload/tax.ohio.gov/communications/publications/annual_reports/2025annualreport.pdf
  Rates from 2026: 2.75% over $26,050, business income 3% (Ohio Revised Code 5747.02)
How people react
  Most reliable estimates of how income answers to tax: 0.12 to 0.4 (Saez, Slemrod and Giertz, page 58, https://eml.berkeley.edu/~saez/saez-slemrod-giertzJEL09elasticity.pdf)
  California 2012, up to 3 points more: 45.2% of the new money gone in the first year, 60.9% within two (Rauh and Shyu, https://www.nber.org/papers/w26349)
  Massachusetts, 4% over $1 million: $3.38 billion in fiscal 2026 against a first estimate of $1.2 billion a year by its own tax office (https://commonwealthbeacon.org/government/state-government/surtax-supporters-say-haul-shows-wealthy-are-staying-in-mass/)
"""
import contextlib, csv, io, json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "worries"))
with contextlib.redirect_stdout(io.StringIO()): from ideas_money2 import *
HERE = os.path.dirname(os.path.abspath(__file__)); RATE = .06; OUT = {}; P = lambda z: [float(v) for v in np.percentile(z, (5, 50, 95))]; r2 = lambda z, d=0: [round(v, d) if d else round(v) for v in z]
# ---------------------------------------------------------------- who is in the top 10%
IRS = dict(returns=5306380, top10=530638, line=160389, income10=188195824e3, top5=265319, line5=224421, income5=138560318e3, top1=53064, line1=523155, income1=71975996e3, income=455481579e3)
LINE = IRS["line"]; over = lambda n, inc: inc - n * LINE
base_irs = over(IRS["top10"], IRS["income10"]); pay1 = over(IRS["top1"], IRS["income1"])
print(f"THE TOP 10%: {IRS['top10']:,} tax returns of {IRS['returns']:,}, from ${LINE:,} of income a return up. They hold ${IRS['income10'] / 1e9:.1f} billion of Ohio's ${IRS['income'] / 1e9:.1f} billion ({IRS['income10'] / IRS['income']:.0%}). ${base_irs / 1e9:.1f} billion of it is above the line")
print(f"  the top 1% ({IRS['top1']:,} returns, from ${IRS['line1']:,}) would pay {pay1 / base_irs:.0%} of the tax; half of the top 10% earn under ${IRS['line5']:,} and would pay under ${RATE * (IRS['line5'] - LINE):,.0f}")
OUT["who"] = dict(returns=IRS["top10"], of=IRS["returns"], line=LINE, income_bn=round(IRS["income10"] / 1e9, 1), share_of_income=round(IRS["income10"] / IRS["income"], 3), above_line_bn=round(base_irs / 1e9, 1), top1_returns=IRS["top1"], top1_line=IRS["line1"], top1_pays=round(pay1 / base_irs, 3), median_income=IRS["line5"], median_pays=round(RATE * (IRS["line5"] - LINE)))
now = lambda y: 332 + .0275 * (y - 26050)
OUT["one return"] = {str(y): dict(now=round(now(y)), more=round(max(0, RATE * (y - LINE)))) for y in (150000, 200000, 250000, 300000, 500000, 1000000)}
for y, q in OUT["one return"].items(): print(f"  a return with ${int(y):>9,}: pays Ohio about ${q['now']:>7,} now, ${q['more']:>7,} more with the tax")
# ---------------------------------------------------------------- what it raises before anyone reacts
rows = [[r[0]] + [float(x or 0) for x in r[1:]] for r in list(csv.reader(open(os.path.join(HERE, "ohio_returns_2023.csv"), encoding="utf-8")))[1:]]
floor = lambda s: 0 if s.startswith("Under") else float(s.replace("Over ", "").split("-")[0].replace("$", "").replace(",", ""))
T12 = [dict(lo=floor(r[0]), n=r[1], fed=r[2], bus=r[5], non=r[6], tb=r[7], tn=r[8], jf=r[9], due=r[10]) for r in rows]
up_ = [t for t in T12 if t["lo"] >= 175000]; edge = next(t for t in T12 if t["lo"] == 150000); nU = sum(t["n"] for t in up_); n150 = nU + edge["n"]; a = math.log(n150 / nU) / math.log(175 / 150); N = lambda x: n150 * (x / 150000) ** -a
xs = np.linspace(LINE, 175000, 4001); part = float(np.trapezoid([N(x) - nU for x in xs], xs)); nE = N(LINE) - nU           # the slice of the class the line cuts through, on a power-law tail
kept = lambda t: t["due"] / (t["tb"] + t["tn"] - t["jf"])                                                                     # what stays Ohio's after credits for income earned in, or taxed by, another state
books = part * kept(edge) * (edge["bus"] + edge["non"]) / edge["fed"] + sum((t["fed"] - t["n"] * LINE) * kept(t) * (t["bus"] + t["non"]) / t["fed"] for t in up_)
wide = part * kept(edge) + sum((t["fed"] - t["n"] * LINE) * kept(t) for t in up_)
whole = nE * (LINE + part / nE) * kept(edge) * (edge["bus"] + edge["non"]) / edge["fed"] + sum(t["fed"] * kept(t) * (t["bus"] + t["non"]) / t["fed"] for t in up_)
bill26 = lambda t, share=1: share * kept(t) * (332 * t["n"] + .0275 * (t["non"] - 26050 * t["n"]) + .03 * t["bus"])
bill = sum(bill26(t) for t in up_) + bill26(edge, nE / edge["n"])
print(f"\nBEFORE ANYONE REACTS, $ billion a year, 2023 incomes\n  6 cents of each dollar above the line, every dollar the IRS counts    {RATE * base_irs / 1e9:.2f}\n  the same, on income as Ohio taxes it today (the number we use)        {RATE * books / 1e9:.2f}\n  the same, if business income lost its tax break                       {RATE * wide / 1e9:.2f}")
print(f"  other readings of 'an extra 6%': on every dollar they earn, not just those above the line {RATE * whole / 1e9:.2f}; 6% on top of the state tax they pay now (${bill / 1e9:.2f} billion) {RATE * bill / 1e9:.2f}")
print(f"  a tax on every dollar has a cliff: ${LINE + 1:,} would owe ${RATE * LINE:,.0f} more than ${LINE:,}")
OUT["before reaction, $bn"] = dict(irs=round(RATE * base_irs / 1e9, 2), ohio=round(RATE * books / 1e9, 2), no_business_break=round(RATE * wide / 1e9, 2), every_dollar=round(RATE * whole / 1e9, 2), their_tax_now=round(bill / 1e9, 2), six_pct_of_their_tax=round(RATE * bill / 1e9, 2), cliff=round(RATE * LINE))
OUT["average, $ a return"] = round(RATE * books / IRS["top10"])
# ---------------------------------------------------------------- what is left after people react
z_m = IRS["income10"] / IRS["top10"]; keep_now = 1 - (.24 + .0275 + .0225 + .0145)                                            # federal 24% bracket, Ohio, a city at 2 to 2.5%, Medicare: a middling top-10% dollar (guess on the mix)
def text(e_): drop = e_ * RATE / keep_now; return drop * z_m / (z_m - LINE) + drop * z_m * .0275 / (RATE * (z_m - LINE))          # share of the new money lost: smaller incomes, and the old 2.75% lost on them too
lo_, hi_ = text(.25), .609; loss = np.random.default_rng(31).triangular(lo_, .25, hi_, len(LIST)); NET = RATE * books * (1 - loss)
OUT["lost to reaction"] = dict(textbook={str(e_): round(text(e_), 3) for e_ in (.12, .25, .4)}, california=[.452, .609], used=r2(P(loss), 2)); OUT["raises, $M a year"] = [round(v / 1e6, -1) for v in P(NET)]
print(f"\nPEOPLE REACT: the textbook answer loses {text(.12):.0%} to {text(.4):.0%} of the new money, California lost 45% then 61%. We draw between {lo_:.0%} and {hi_:.0%}, most often 25% (guess); the middle draw loses {np.median(loss):.0%}")
print(f"  SO IT RAISES ${np.median(NET) / 1e9:.2f} billion a year ({P(NET)[0] / 1e9:.2f} to {P(NET)[2] / 1e9:.2f}), one point raises ${np.median(NET) / 6e6:.0f}M")
# ---------------------------------------------------------------- what it pays for, and for how long
pub = [v * 1e9 for v in fx["money"]["public"]]; PUB = spread([pub[1], pub[0], pub[2]], False); FIRST = spread(HAVE71, False) * 1e6; FMID = spread(OLD71, False) * 1e6; crf30 = np.ravel(crf(D["rate"], 30))
SEA = json.load(open(os.path.join(HERE, "..", "settle6", "sea_money.json")))["bill, $ million, track, power, stops, rescue"]; SEA_ = np.interp(np.random.default_rng(32).random(len(LIST)), (0, .05, .5, .95, 1), (.93 * SEA[0], *SEA[:3], 1.08 * SEA[2])) * 1e6; PORTS = 1e6 * (10 + 281 + 445 + 165)
print(f"\nYEARS THE TAX MUST RUN AT 6%, no loan, nothing from Washington unless it says so"); OUT["years"] = {}
for nm, cost in (("the first line", FIRST), ("the first line in the middle of I-71", FMID), ("the whole line", PUB), ("the whole line, Washington gives half", PUB / 2), ("Ohio's ports", PORTS), ("a line to Port Newark", SEA_)):
    y = P(cost / NET); OUT["years"][nm] = r2(y, 3); print(f"  {nm:42s} ${np.median(cost) / 1e9:5.2f} billion   {y[1]:5.2f} years ({y[0]:.1f} to {y[2]:.1f})")
yr = PUB / NET; OUT["chance done in"] = {str(k): round(float((yr <= k).mean()), 3) for k in (4, 5, 6, 7, 8, 10, 12, 15)}; print("  chance the whole line is paid for within: " + ", ".join(f"{k} years {v:.0%}" for k, v in OUT["chance done in"].items()))
# year by year in today's money. The tax starts in January of the year digging starts. The dates come from work/lead/route/dates.py: the first line on its own land, the land bought in two lots
START = 2035
dates = json.load(open(os.path.join(HERE, "..", "route", "dates.json"), encoding="utf-8"))["dates"]; assert int(dates["I-71 starts"][1]) == START; d0, d1, d2, d3 = (dates[k][1] for k in ("I-71 starts", "I-71 opens", "branches start", "branches open, 10,000 a day possible"))      # the whole line is the first line and two branches since December 26, 2026
def pot(start, net, first, pub_, step=.05):                                                                                   # the lowest the pot gets, the most it holds, and when the tax ends
    t = np.arange(min(start, d0), d3 + .01, step); got = np.minimum(np.maximum(t - start, 0) * net[:, None], pub_[:, None]); out = first[:, None] * np.clip((t - d0) / (d1 - d0), 0, 1) + (pub_ - first)[:, None] * np.clip((t - d2) / (d3 - d2), 0, 1); b = got - out; return b.min(1), b.max(1), start + pub_ / net, t, b
for s0 in (START, START + 1):
    idx = np.arange(0, len(NET), 6); lowest, most_, end, t, b = pot(s0, NET[idx], FIRST[idx], PUB[idx]); q = dict(ends=r2(P(end), 1), short=round(float((lowest < -1e6).mean()), 3), deepest_musd=round(float(np.percentile(-np.minimum(lowest, 0), 95)) / 1e6), fullest_bn=r2([v / 1e9 for v in P(most_)], 1)); OUT[f"start {s0}"] = q
    print(f"  start in {s0}: ends {q['ends'][1]:.1f} ({q['ends'][0]:.1f} to {q['ends'][2]:.1f}); the pot runs short on the way in {q['short']:.0%} of cases; holds up to ${q['fullest_bn'][1]:.1f} billion")
yrs = d3 - START; flat = RATE * np.median(PUB) / yrs / np.median(NET); OUT["rate that spreads it to the end of building"] = dict(years=round(yrs, 1), rate=round(float(flat), 4)); flat30 = RATE * np.median(PUB) / 30 / np.median(NET); OUT["rate over 30 years, no loan"] = round(float(flat30), 4)
print(f"  the same money at a lower rate: {flat:.1%} for the {yrs:.0f} years from {START} to the end of building, straight-line sum")
loan = PUB * crf30 * 30; OUT["loan"] = dict(all_by_loan_bn=round(float(np.median(loan)) / 1e9, 1), cash_bn=round(float(np.median(PUB)) / 1e9, 1), interest_saved_bn=round(float(np.median(loan - PUB)) / 1e9, 1), interest_saved_half_bn=round(float(np.median(loan - PUB)) / 2e9, 1))
print(f"  by loan the whole public part costs ${np.median(loan) / 1e9:.1f} billion over 30 years; in cash ${np.median(PUB) / 1e9:.1f} billion. Interest not paid: ${np.median(loan - PUB) / 1e9:.1f} billion")
# ---------------------------------------------------------------- what it does to the freight question
st_ = spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], False) * 1e6 * g["PL"].FIRST_MI / g["PL"].WAS_MI      # the build planner's price was for the old 695 miles; the first line's share is by the mile
stations = st_ * np.ravel(crf(D["rate"], 40)); free = W0["free"] - stations; left_ = LIST - free      # the tax pays for the power stations too, so freight owes the upkeep only
FIRST_ALL = FIRST + st_; y = P(FIRST_ALL / NET); OUT["years"]["the first line with its power stations"] = r2(y, 2)
OUT["freight with no loan"] = dict(list_musd=round(float(np.median(LIST)) / 1e6), upkeep_musd=round(float(np.median(free)) / 1e6), left_musd=M3(left_), chance_upkeep=round(float((LIST >= free).mean()), 4), in_sight_musd=round(float(np.median(total(F))) / 1e6), in_sight_chance=round(float((total(F) >= free).mean()), 4), boxes_upkeep=[round(v) for v in np.percentile(free / 300 / left(*AVG), (5, 50, 95))], back_a_year=round(float(np.median(left_ / FIRST_ALL)), 4))
q = OUT["freight with no loan"]; print(f"\nFREIGHT: with no loan the first line only has to earn its upkeep, ${q['upkeep_musd']}M a year ({q['boxes_upkeep'][1]:,} boxes a day with a port at both doors). The list earns ${q['list_musd']}M (covers it in {q['chance_upkeep']:.0%} of cases); freight in sight alone earns ${q['in_sight_musd']}M (covers it in {q['in_sight_chance']:.0%}). Left over: ${q['left_musd'][1]}M a year ({q['left_musd'][0]} to {q['left_musd'][2]}), {q['back_a_year']:.1%} a year on what the first line and its power stations cost; with the stations it takes {y[1]:.1f} years of the tax ({y[0]:.1f} to {y[2]:.1f})")
off_ = {}
for o in (.10, .20, .25, .31):
    k_ = LIST - o * sum(f.n[1] * 300 * np.median(truck(f.road, D)["own"]) * f.share * (LOADS[f.kind] if not f.long else 1) for f in ALL if f.pays); off_[f"{o:.0%}"] = dict(musd=round(float(np.median(k_)) / 1e6), chance_upkeep=round(float((k_ >= free).mean()), 3))
OUT["shippers keep this much off the truck price"] = off_; print("  if shippers really keep part of the saving: " + "; ".join(f"{k} off, the list earns ${v['musd']}M and covers the upkeep in {v['chance_upkeep']:.0%} of cases" for k, v in off_.items()))
# ---------------------------------------------------------------- what ChatGPT's attack added (work/chatgpt/tax_attack.answer.md): business income, the state line, the top 1%, a line that moves, interest on the pot
y = P(PUB / (NET * wide / books)); OUT["years"]["the whole line, business income counted like wages"] = r2(y, 2); OUT["business income counted like wages raises more by"] = round(float(wide / books - 1), 3)
KY = .035; OUT["moving to Kentucky saves, $ a year"] = {str(y_): dict(now=round(now(y_) - KY * y_), then=round(now(y_) + RATE * max(0, y_ - LINE) - KY * y_)) for y_ in (200000, 300000, 500000, 1000000)}            # Kentucky's 3.5% on all of it, a little high because its small deduction is left out
OUT["a quarter of the top 1%'s income gone, $M a year less"] = round(float(RATE * pay1 * books / base_irs / 4 / 1e6)); OUT["the line when it starts, if incomes grow 3% a year (guess)"] = round(LINE * 1.03 ** (START - 2023))
_, _, _, t_, b_ = pot(START, NET[idx], FIRST[idx], PUB[idx]); earn = np.maximum(b_, 0).sum(1) * .05 * .03; OUT["interest on the pot at 3% (guess), $bn"] = round(float(np.median(earn)) / 1e9, 1)
print(f"\nCHATGPT'S POINTS: business income counted like wages raises {wide / books - 1:.0%} more, done in {y[1]:.1f} years ({y[0]:.1f} to {y[2]:.1f}); a quarter of the top 1%'s income gone takes ${OUT[chr(97) + ' quarter of the top 1%' + chr(39) + 's income gone, $M a year less']}M a year away on paper; the line in {START} at 3% a year ${LINE * 1.03 ** (START - 2023):,.0f}; the pot would earn ${np.median(earn) / 1e9:.1f} billion at 3% (not counted)")
print("  a wage earner in Cincinnati who moves to Kentucky: " + "; ".join(f"${int(k):,} saves ${v['now']:,} now, ${v['then']:,} with the tax" for k, v in OUT["moving to Kentucky saves, $ a year"].items()))
small = FIRST / 2 * np.ravel(crf(D["rate"], 40)); OUT["loan on Ohio's half of the first line, $M a year"] = M3(small); print(f"THE SMALL READING: 6% on top of the state tax they pay now raises ${RATE * bill / 1e6:.0f}M a year. The loan on Ohio's half of the first line takes ${np.median(small) / 1e6:.0f}M a year ({np.percentile(small, 5) / 1e6:.0f} to {np.percentile(small, 95) / 1e6:.0f})")
tax25 = 10461.5 + 524.1; OUT["half goes home"] = dict(income_tax_fy25_musd=round(tax25), with_tax_musd=round(tax25 + np.median(NET) / 1e6), half_musd=round((tax25 + np.median(NET) / 1e6) / 2))
print(f"HALF GOES HOME (Ohio Constitution XII, 9): income tax was ${tax25 / 1e3:.1f} billion in fiscal 2025; with ours ${(tax25 + np.median(NET) / 1e6) / 1e3:.1f} billion, so ${(tax25 + np.median(NET) / 1e6) / 2e3:.1f} billion must go to schools, towns and counties")
json.dump(OUT, open(os.path.join(HERE, "megalopolis.json"), "w", encoding="utf-8", newline="\n"), indent=1)
