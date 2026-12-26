"""A check from real trade, asked for by the second auditor. beat.py guesses that the same goods from a U.S. plant sell for 1.25 times what they sell for from China. Canada buys from both, so what it paid is a rough test.
Run: python3 work/lead/china/canada.py          Reads UN Comtrade (whole year 2025, Canada as the buyer), then runs beat.py's own sums again with the price Canada paid. Writes canada.json."""
import builtins, io, json, os, sys, time, urllib.request
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import flows24 as F
URL = "https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2025&reporterCode=124&partnerCode=156,842&flowCode=M&cmdCode="
CODES = {"Vinyl floors": ("391810", "a square meter"), "Paper cups": ("482369", "a kg"), "Paper boxes": ("481910", "a kg"), "Safety glass": ("700719", "a square meter"), "Glass bottles": ("701090", "a dozen")}      # each in the unit that customs really counted (altQty), because the weights are often estimated
got = {}
for name, (code, unit) in CODES.items():
    for k in range(5):
        try: rows = json.load(urllib.request.urlopen(urllib.request.Request(URL + code, headers={"User-Agent": "python-urllib"}), timeout=40))["data"]; break
        except Exception as e: rows = []; time.sleep(5)
    p = {}
    for q in rows:
        if q.get("motCode") in (0, None) and q.get("customsCode") in ("C00", None) and q.get("partner2Code") in (0, None) and q.get("altQty") and not q.get("isAltQtyEstimated") and q.get("primaryValue"): p[q["partnerCode"]] = q["primaryValue"] / q["altQty"]
    if 156 in p and 842 in p: got[name] = dict(us=round(p[842], 3), china=round(p[156], 3), ratio=round(p[842] / p[156], 2), unit=unit); print(f"{name:14s} U.S. ${p[842]:6.2f} {unit}, China ${p[156]:6.2f}: {p[842] / p[156]:.2f} times")
    time.sleep(4)
assert len(got) >= 4, "too few prices read"
# what America paid for one piece from China and from Vietnam: do they sell the same thing?
PIECE = {"padded seats, wood frame": "940161", "padded seats, metal frame": "940171", "wood tables and other wood furniture": "940360"}; piece = {}
for name, code in PIECE.items():
    for k in range(5):
        try: rows = json.load(urllib.request.urlopen(urllib.request.Request(URL.replace("reporterCode=124", "reporterCode=842").replace("156,842", "156,704") + code, headers={"User-Agent": "python-urllib"}), timeout=40))["data"]; break
        except Exception as e: rows = []; time.sleep(5)
    p = {q["partnerCode"]: (q["primaryValue"] / q["altQty"], q["altQty"]) for q in rows if q.get("motCode") in (0, None) and q.get("customsCode") in ("C00", None) and q.get("partner2Code") in (0, None) and q.get("altQty")}
    if 156 in p and 704 in p: piece[name] = dict(china=round(p[156][0]), vietnam=round(p[704][0]), china_pieces_m=round(p[156][1] / 1e6, 1)); print(f"{name:38s} China ${p[156][0]:.0f} a piece ({p[156][1] / 1e6:.0f} million), Vietnam ${p[704][0]:.0f}")
    time.sleep(4)
assert len(piece) == 3, "piece prices not read"
r = [q["ratio"] for q in got.values()]; mid = float(np.mean(r)); print(f"on average {mid:.2f} times, from {min(r):.2f} to {max(r):.2f}. Rough: the mix of goods inside each code differs")
src = open(os.path.join(H, "beat.py"), encoding="utf-8").read(); old = "PUS, PLANT = tri(1.10, 1.25, 1.45)"; assert src.count(old) == 1; lo, hi = min(r), max(r); src = src.replace(old, f"PUS, PLANT = tri({lo}, {mid:.3f}, {hi})")
main = src.index('if __name__ == "__main__":'); ns = {"__name__": "beat_again", "__file__": os.path.join(H, "beat.py")}; exec(compile(src[:main], "beat.py with Canada's prices", "exec"), ns)      # only the sums, not the part that writes beat.json
base = json.load(open(os.path.join(H, "beat.json"), encoding="utf-8"))["goods"]; out = {}
for g in F.MIX:
    s = ns["run"](g); s = s[0] if isinstance(s, tuple) else s; k = "and robots from Texas"; a, b = base[g]["steps"][k]["cheaper"][1], s["steps"][k]["cheaper"][1]; out[g] = dict(before=round(a, 1), after=round(b, 1), chance=round(s["steps"][k]["chance"], 3), hit_today=round(s["grid"][3][2][1][0], 1)); print(f"  {g:32s} {a:+5.1f}% -> {b:+5.1f}%  (chance {s['steps'][k]['chance']:.0%}); China answers, today's taxes, Ohio door {s['grid'][3][2][1][0]:+.1f}%")
lead = [round(min(q["after"] for q in out.values())), round(max(q["after"] for q in out.values()))]; print(f"the lead at an Ohio door with no import tax: {lead[0]} to {lead[1]}%, not {min(q['before'] for q in out.values()):.0f} to {max(q['before'] for q in out.values()):.0f}%; {sum(q['chance'] >= .75 for q in out.values())} of {len(out)} still have 3 chances in 4")
json.dump(dict(prices=got, pieces=piece, average=round(mid, 2), low=lo, high=hi, goods=out, lead=lead, still_pass=sum(q["chance"] >= .75 for q in out.values()), link="https://comtradeapi.un.org"), open(os.path.join(H, "canada.json"), "w", encoding="utf-8", newline="\n"), indent=1)
