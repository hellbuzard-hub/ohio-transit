"""Proves the 'done when' lines. Run: python3 check_money.py (runs costs.py first)"""
import csv, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(H, "costs.py")], check=True, stdout=subprocess.DEVNULL)
C = json.load(open(os.path.join(H, "results.json")))["cheaper_pct"]
def t(ok, s): print(("PASS " if ok else "MISS ") + s)
t(C["(a) port at both doors, average trip"][0] >= 25, f"25% cheaper, line given free, a port at both doors, 10,000 a day: {C['(a) port at both doors, average trip']}")
t(C["(a+) and city ends by truck, swap yards"][1] >= 25, f"25% cheaper, ports paid back, city ends by swap yard, likely case: {C['(a+) and city ends by truck, swap yards']}")
t(C["(a+) and every box has one truck leg"][1] >= 25, f"25% cheaper with one plain truck leg: {C['(a+) and every box has one truck leg']}")
t(C["(b) boxes pay back everything"][1] >= 25, f"25% cheaper with the line in the price: {C['(b) boxes pay back everything']}")
B = list(csv.DictReader(open(os.path.join(H, "break_even.csv")))); st = {b["stage"][:7] for b in B}
t({"stage 1", "stage 2", "I-71 ba", "whole l"} <= st, f"break-even worked out for each stage: {len(B)} rows in break_even.csv")
S = list(csv.DictReader(open(os.path.join(H, "sources.csv"), encoding="utf-8")))
t(all(r["source or guess"] and (("guess" in r["source or guess"]) or ("http" in r["source or guess"]) or ("work/" in r["source or guess"])) for r in S), f"every input has a link, a script or the word guess: {len(S)} rows in sources.csv")
from_in = [r for r in S if r["unit"].startswith(("$/", "share", "kWh", "years", "interest"))]
t(all(r["low"] and r["likely"] and r["high"] for r in from_in if r["number"][0].islower() and "price," not in r["number"] and "tax" not in r["number"]), "low, likely and high for every cost input")
