"""ChatGPT said two of our money numbers don't add up: $536M / ($523 - $276) / 300 days = 7,234 boxes a day, not 5,420; and $275M, not $263M, if Washington gives half and payments rise 2% a year.
This finds out who is right, on the same 60,000 draws. Run: python3 work/lead/worries/accounts.py    Writes accounts.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "settle6")); sys.path.insert(0, os.path.join(H, "..", "money5"))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import money5 as M
np, D, crf, swarm, truck, spread, g = M.np, M.D, M.crf, M.swarm, M.truck, M.spread, M.g; med = lambda z: float(np.median(z)); R = {}
b10, b71 = swarm(10000, D), swarm(10000, D, "I-71"); T = truck(121.7, D)["own"]
up10 = sum(z for n, z in b10["parts"].items() if "upkeep" in n); up71 = sum(z for n, z in b71["parts"].items() if "upkeep" in n); var = sum(z for n, z in b71["parts"].items() if "upkeep" not in n) + b71["ports"]
R["parts of our $276, $ a box"] = {n: round(med(z), 1) for n, z in b10["parts"].items()} | {"stands": round(med(b10["ports"]), 1)}
R["line upkeep inside the $276"] = round(med(up10), 1); R["what a box leaves for the line, upkeep not taken out twice"] = round(med(T - var), 1); R["what a box leaves if the full $276 is taken off"] = round(med(T - b10["ap"]), 1)
z = M.payback("I-71", False)[0]; R["boxes a day, our sum"] = [round(v) for v in np.percentile(z, (5, 50, 95))]
sys.path.insert(0, os.path.join(H, "..", "settle6")); os.chdir(os.path.join(H, "..", "..", ".."))
with contextlib.redirect_stdout(io.StringIO()): import total as TT
NEED, HALF, BOTH = TT.need71(), TT.need71(grant=.5), TT.need71(grant=.5, rise=.02); FREE = TT.need71(grant=1.0)
for n, v in (("full price", NEED), ("half", HALF), ("half, rising 2%", BOTH), ("no building money at all: upkeep and power stations", FREE)): R["must earn, $M a year, " + n] = [round(float(x) / 1e6, 1) for x in np.percentile(v, (5, 50, 95))]
r = np.ravel(D["rate"]); once = np.ravel(spread(g["ONCE71"], False)); R["the rate, 5/50/95"] = [round(float(x), 4) for x in np.percentile(r, (5, 50, 95))]; R["once, 5/50/95"] = [round(float(x)) for x in np.percentile(once, (5, 50, 95))]
R["first-year payment on half, today's dollars"] = round(med(once * .5 * crf(1.05 / 1.02 - 1, 40)), 1); R["first-year payment on half, in the first year's own dollars"] = round(R["first-year payment on half, today's dollars"] * 1.02, 1)
json.dump(R, open(os.path.join(H, "accounts.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(json.dumps(R, indent=1))
