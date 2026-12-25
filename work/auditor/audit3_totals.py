"""The lead's list of flows (work/lead/settle6/total.py) with the auditor's corrections put in one at a time, then together, on the lead's own model.
Works in a throw-away copy, because the lead's model rewrites files in work/lead/fix3 when it loads. Run: python3 work/auditor/audit3_totals.py (about 20 seconds). Changes nothing in the project.
  coil    the full-size mill's coil counted without the scrap that rides back (audit3_flows.py, part 1): 467 more boxes, not 542
  trucks  truckloads one full box replaces: 1.22 (24 tons on an open trailer at 80,000 lb), and 0.9 for coil (guess: between 1.22 and 0.75, Ohio's 120,000 lb coil permit)
  win     today's 1,240 boxes are what COULD ride (boxable.py). Take the share the sea line's own sum wins when it is cheaper than a truck: 25% (sea.py line 263, guess)
  Lorain  the iron plant pays for the 24 miles of loop it needs early (work/mega-5000/report.md), at I-71's cost a mile a year, less what its boxes bring the loop"""
import os, shutil, sys, tempfile, types
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

def main(C):
    keep = shutil.ignore_patterns("*.png", "*.jpg", "*.pdf", "*.webp")
    for d in ("spec", "sim", "map"): shutil.copytree(os.path.join(ROOT, d), os.path.join(C, d), ignore=keep)
    for d in WORK: shutil.copytree(os.path.join(ROOT, "work", d), os.path.join(C, "work", d), ignore=keep)
    os.makedirs(os.path.join(C, "work", "law-and-permits")); shutil.copy(os.path.join(ROOT, "work", "law-and-permits", "permits.csv"), os.path.join(C, "work", "law-and-permits"))
    os.chdir(C); S = os.path.join(C, "work", "lead", "settle6"); sys.path.insert(0, S)
    import flows as f
    code = open(os.path.join(S, "total.py"), encoding="utf-8").read().split('if __name__ == "__main__":')[0].replace("from flows import *", "from flows import *\nfrom audit_cls import Flow")
    MILL = 'Flow("The mill at full size, all by box", "70% of its coil, all its iron, 30% of its scrap", top, top_t / top * 135, 0, top_t / top * 135 * .93, "heavy")'
    MILL2 = 'Flow("The mill at full size, all by box", "steel coil", 239.7, top_t / top * 135, 0, top_t / top * 135 * .93, "heavy"), Flow("The mill at full size, all by box", "iron and scrap", 227.7, top_t / top * 135, 0, top_t / top * 135 * .93, "heavy")'
    TODAY, WON = '(340, 1240, 4200)', '(34, 310, 1890)'; assert MILL in code and TODAY in code
    def go(name, coil=False, trucks=False, win=False, lorain=False):
        f.LOADS["heavy"], f.LOADS["coil"] = (1.22, .9) if trucks else (29.2 / 22, 29.2 / 22); f.memo.clear()
        class Flow(f.Flow):
            def __init__(s, group, what, n, first, loop, road, kind="ordinary", long=False, legs=0, days=300):
                if kind == "heavy" and "steel coil" in what and "scrap" not in what: kind = "coil"
                super().__init__(group, what, n, first, loop, road, kind, long, legs, days)
        m = types.ModuleType("audit_cls"); m.Flow = Flow; sys.modules["audit_cls"] = m
        src = code.replace(MILL, MILL2) if coil else code
        src = src.replace(TODAY, WON) if win else src
        g = {"__name__": "x", "__file__": os.path.join(S, "total.py")}; exec(compile(src, "t", "exec"), g); np = g["np"]
        fs = g["F"] + g["NEWF"] + g["EXTRA"]; z = g["total"](fs); need, half = g["NEED"], g["need71"](grant=.5)
        if lorain: z = z - (24 * need / 227 - sum(x.n[1] * 300 * x.g * (1 - x.share) for x in g["NEWF"] if x.group == "Lake iron plant"))
        print(f"  {name:52s} {sum(x.n[1] for x in fs):6,.0f} boxes  ${np.median(z) / 1e6:4.0f}M a year  {np.median(z / need):4.0%} of I-71 ({np.percentile(z / need, 5):.0%} to {np.percentile(z / need, 95):.0%})  {np.median(z / half):4.0%} of Ohio's half, chance it covers that half {(z >= half).mean():.0%}")
    go("as the lead has it"); go("coil without the scrap", coil=True); go("trucks: 1.22, coil 0.9", trucks=True); go("25% of today's freight switches", win=True); go("Lorain's 24 miles paid for", lorain=True)
    go("coil and trucks", coil=True, trucks=True); go("coil, trucks and Lorain", coil=True, trucks=True, lorain=True); go("coil, trucks and win", coil=True, trucks=True, win=True); go("all four", True, True, True, True)
if __name__ == "__main__":
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        C = os.path.join(t, "copy"); os.makedirs(C); main(C); os.chdir(ROOT)
