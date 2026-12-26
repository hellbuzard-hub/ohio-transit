"""Audit 7, the last look at the finished words (work/auditor/last/page.txt, pitch.txt, report.txt) against the number sheet and the files behind them.
Run: python3 work/auditor/audit7.py                  the sums behind audit7_last_look.md. A second or two; reads only, writes nothing
     python3 work/auditor/audit7.py find "regex" ... every place the three texts say it, with file and line
     python3 work/auditor/audit7.py side "homes" ... every number told about a thing, side by side"""
import collections, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, ".."); J = lambda *p: json.load(open(os.path.join(W, *p), encoding="utf-8"))
T = {f: re.sub(r"[ \t]+", " ", open(os.path.join(H, "last", f + ".txt"), encoding="utf-8").read()) for f in ("page", "pitch", "report")}; line = lambda t, i: t.count("\n", 0, i) + 1
if sys.argv[1:2] == ["find"]:
    for pat in sys.argv[2:]:
        print("##", pat); [print(f"  {f}:{line(t, m.start())}: ...{' '.join(t[max(0, m.start() - 160):m.end() + 160].split())}...") for f, t in T.items() for m in re.finditer(pat, t, re.I)]
    sys.exit()
if sys.argv[1:2] == ["side"]:
    for th in sys.argv[2:]:
        got = collections.OrderedDict()
        for f, t in T.items():
            for m in re.finditer(rf"((?:\$\s?)?\d[\d,]*(?:\.\d+)?(?:\s?(?:billion|million|%))?)((?:\s[\w\-’'/]+){{0,3}}?\s(?:{th}))\b", t, re.I): got.setdefault(" ".join((m[1] + m[2]).lower().split()), []).append(f"{f}:{line(t, m.start())}")
        print("##", th); [print(f"   {k[:80]:80s} {', '.join(v[:5])}") for k, v in sorted(got.items())]
    sys.exit()

S = J("..", "spec", "numbers.json"); C = J("research-center", "center.json"); B = J("lead", "china", "beat.json")["goods"]; R = J("traffic-final", "results.json"); D = J("traffic-final", "final.json"); F = J("lead", "china", "factories.json"); TT = J("lead", "settle6", "total.json")
print("1. THE RESEARCH CENTER")
SO, PB = (B[k]["factory_musd"][1] for k in ("Sofas and padded chairs", "Plastic boxes, bottles and bags")); hall, two = C["worth"]["first_building_till_first_gate_musd"], C["already_priced_musd"]["two proving factories"]
print(f"  the plants the hall is said to save: 7 for sofas ${7 * SO:,.0f} million and 4 for plastic boxes ${4 * PB:,.0f} million, ${7 * SO + 4 * PB:,.0f} million in all. The hall never tries a sofa")
print(f"  the hall costs ${hall} million by the first decision. With half the money lost (their guess) it pays if the chance is over: all 11 plants {hall / (.5 * (7 * SO + 4 * PB)):.1%}; the plastic-box plants alone {hall / (.5 * 4 * PB):.0%}; the two half-size factories (${two} million), which are all a 45% mark can stop, {hall / (.5 * two):.0%}")
need, goal, year = C["loop_proof"]["clean_car_miles_needed"], C["loop_proof"]["goal_one_in"], C["loop_proof"]["loop_car_miles_a_year"]
for good in (1, 2, 3, 10): r = 1 / (goal * good); print(f"  a car that breaks down once in {goal * good:>9,} miles passes 'no breakdown in {need:,}' {math.exp(-need * r):4.0%} of the time; starting over after each breakdown it takes {(math.exp(need * r) - 1) / r / year:.1f} years on average")
print(f"  whole center opens {C['opens']['whole'][1]:.1f}; the tax and the digging start {S['i71_digging_starts']['value'] if 'i71_digging_starts' in S else 2035}; the law that names the center: {S['center_opens']['note'][:52]}")
print("2. THE SAME THING, TWO NUMBERS")
print(f"  factories' boxes: {F['boxes_on_line']:.0f} on each of 350 days = {F['boxes_on_line'] * 350 / 300:.0f} on each of 300; the list says {TT['24 automated factories']['boxes'] if '24 automated factories' in TT else 870}")
bt = F["by_train"]; print("  by train, factories.json:", str(bt)[:200])
print("3. TRAFFIC ON THE FINAL HEIGHTS (work/traffic-final)")
for name, q in R["hour_a_track_shuts"].items():
    rows = [v for v in q.values() if isinstance(v, dict) and "worst_day" in v]; w = min(rows, key=lambda v: v["average"]); print(f"  {name[:60]:60s} worst hour {w['average']:.1%}, worst day {min(v['worst_day'] for v in rows):.1%}, {sum(v['days_under_95'] for v in rows)} of {sum(v['days'] for v in rows):,} days under 95%")
print("  longest wait at any junction, minutes, 10,000 a day with the new rules:", max(v["longest_wait_at_a_junction_min"] for k, v in D.items() if "10,000, rush 0.7" in k and "longest_wait_at_a_junction_min" in v), "; the sheet and the report say", S["junction_wait_min"]["high"])
print("4. MAIN FACTS IN THE TEXTS AGAINST THE SHEET")
v = lambda k: S[k]["value"]; num = lambda s: float(re.sub(r"[^\d.]", "", s).strip(".")); FACTS = [("homes", 66, r"(\d+) homes and 41"), ("upkeep, first line, $ million", v("upkeep_i71_musd") if "upkeep_i71_musd" in S else 81, r"first line[’']s upkeep(?:,|:) \$(\d+) million"), ("cars owned", 4333, r"(\d,\d{3}) cars(?: owned|,)"), ("stands", 3620, r"(3,\d{3}) (?:loading )?stands"), ("driving jobs", 6300, r"about (\d,\d{3}) (?:truck )?driving jobs"),
    ("saved a box, $", 162, r"saves? \$(\d{2,4})\b"), ("public money a box, $", 444, r"(?:costs|put in) \$(\d{3}) (?:a box|for each one)"), ("whole bill, $ billion", 27.0, r"\$(\d\d(?:\.\d)?) billion for all five"), ("public part, $ billion", 23.2, r"\$(2\d\.\d) billion (?:for the line|in about|through)"), ("the tax, years", 6.5, r"about (\d\.\d) years"), ("the tax, $ billion a year", 3.7, r"(?:brings in|raises) about \$(\d\.\d) billion a year"),
    ("income line, $", 160389, r"\$(160,\d{3})"), ("mill, $ a ton", 995, r"(?:about|At) \$(9\d\d)\b"), ("steel today, $", 1415, r"\$(1,4\d\d)\b"), ("sea line, $ billion", 23.5, r"\$(2\d\.\d) billion more"), ("sea line, miles", 530, r"(5[23]\d) miles"), ("center, acres", 519, r"(5\d\d) acres(?:, with| and a 2)"), ("center, $ million", 640, r"\$(6\d\d) million(?: \(5| to build|\))"), ("hall, $ million", 32, r"\$(3\d) million"), ("loop short, $ million", 49, r"\$(4\d) million a year"), ("joins", 300000, r"(\d{3},000) (?:joins|lock-ups|times)")]
for name, want, pat in FACTS:
    got = [(f"{f}:{line(t, m.start())}", num(m[1])) for f, t in T.items() for m in re.finditer(pat, t)]; bad = [g for g in got if abs(g[1] - want) > .012 * want]; print(f"  {name:32s} {want:>9,}  {len(got):2d} places, {'all the same' if not bad else 'DIFFERENT ' + str(bad)}")
