"""Auditor, read9. Does the number sheet still say what the scripts say? For each number on spec/numbers.json with a low, a middle and a high, looks for the same three numbers in the result files (json) that the scripts wrote.
No match does not prove a mistake: some numbers are guesses or live only in a text file. It is a list to look at.
Run: python3 work/auditor/read9_sheet.py"""
import glob, json, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); S = json.load(open(os.path.join(R, "spec", "numbers.json"), encoding="utf-8")); T = []
def walk(o, p, f):
    if isinstance(o, dict):
        if all(k in o for k in ("low", "high")) and isinstance(o.get("value", o.get("likely")), (int, float)): T.append((float(o["low"]) if isinstance(o["low"], (int, float)) else 0, float(o.get("value", o.get("likely"))), float(o["high"]) if isinstance(o["high"], (int, float)) else 0, f, p))
        for k, v in o.items(): walk(v, f"{p}/{k}", f)
    elif isinstance(o, list):
        if 3 <= len(o) <= 4 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in o): a = sorted(o[:3]); T.append((float(a[0]), float(a[1]), float(a[2]), f, p))
        elif len(o) < 400: [walk(v, f"{p}/{i}", f) for i, v in enumerate(o)]
for f in glob.glob(os.path.join(R, "work", "**", "*.json"), recursive=True):
    if os.path.getsize(f) > 1_500_000 or "auditor" in f or "route_own" in f: continue
    try: walk(json.load(open(f, encoding="utf-8")), "", os.path.relpath(f, os.path.join(R, "work")).replace("\\", "/"))
    except Exception: pass
OLD = re.compile(r"middle|before|/inputs/|daily_look|first_sketch|_old|/was"); LIVE = [t for t in T if not OLD.search(t[3] + t[4])]                  # leave out runs of older plans
near = lambda a, b, tol: abs(a - b) <= max(abs(a), abs(b), 1e-9) * tol
flat = [(k, v) for k, v in S.items() if isinstance(v, dict) and all(isinstance(v.get(x), (int, float)) and not isinstance(v.get(x), bool) for x in ("low", "value", "high"))]
print(len(T), "results of three numbers read;", len(flat), "numbers with a range on the sheet"); miss = []
for k, v in flat:
    a = [v["low"], v["value"], v["high"]]; hit = [t for t in T for s in (1, 1000, .001, 100, .01, 1e6, 1e-6) if all(near(x, y * s, .021) for x, y in zip(a, t[:3]))]
    if hit: continue
    half = [(t, s) for t in T for s in (1, 1000, .001, 100) if sum(near(x, y * s, .06) for x, y in zip(a, t[:3])) == 3]
    miss.append((k, a, v.get("unit", "")[:46], v.get("note", "")[-60:], half[:1]))
print(len(flat) - len(miss), "match within 2%;", len(miss), "don't. Of these, close (within 6%) to a result, so perhaps left behind by a newer run:")
for k, a, u, n, h in miss:
    if h: t, s = h[0]; print(f"   {k:28s} sheet {a}  {u}\n        result {[round(x * s, 3) for x in t[:3]]}  {t[3]} {t[4][:70]}")
print("\nNumbers that only an older run still holds (the line in the middle of I-71, before the last fixes, or a copied input):")
for k, v in flat:
    if any(k == m[0] for m in miss): continue
    a = [v["low"], v["value"], v["high"]]; hits = lambda pool: [t for t in pool for s in (1, 1000, .001, 100, .01, 1e6, 1e-6) if all(near(x, y * s, .021) for x, y in zip(a, t[:3]))]
    if hits(LIVE): continue
    old = hits(T)[0]; same = [t for t in LIVE if t[4].split("/")[-1] == old[4].split("/")[-1] and near(t[1], old[1], .25)][:2]
    print(f"   {k:28s} sheet {a}  only in {old[3]} {old[4][:44]}" + "".join(f"\n        the same line in {t[3]} now: {[round(x, 1) for x in t[:3]]}" for t in same))
print("The others, by name:", ", ".join(k for k, *_, h in miss if not h))
