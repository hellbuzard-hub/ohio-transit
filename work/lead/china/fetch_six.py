"""What China sent us in 2025 by six-digit code, for the bulky groups: our value at the ship's side, what the trip cost, China's own value and weight, and what we bought from the whole world.
Source: UN Comtrade, https://comtradeapi.un.org (reporter 842 is the United States, 156 is China, partner 0 is the world). Run: python3 -I work/lead/china/fetch_six.py   Writes six.json beside itself."""
import json, os, sys, time, urllib.request
C = "392310,392321,392329,392330,392340,392350,392390,392410,392490,392210,392220,392290,392510,392520,392530,392590,392610,392620,392630,392640,392690,940310,940320,940330,940340,940350,940360,940370,940382,940383,940389,940391,940399".split(",")
D = "940131,940139,940141,940149,940152,940153,940159,940161,940169,940171,940179,940180,940191,940199,481810,481820,481830,481850,481890,481910,481920,481930,481940,481950,481960,482361,482369,482370,482390,961900,701010,701020,701090,701310,701322,701328,701333,701337,701341,701342,701349,701391,701399,700711,700719,700721,700729,391810,391890,841810,841821,841829,841830,841840,841850,841869,841891,841899".split(",")
def get(k, rep, par, flow):
    u = f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2025&reporterCode={rep}&partnerCode={par}&flowCode={flow}&cmdCode={','.join(k)}&motCode=0&customsCode=C00&partner2Code=0"
    for t in range(6):
        try: return json.load(urllib.request.urlopen(u, timeout=40))["data"]
        except Exception as e: err = e; time.sleep(3 + 2 * t)
    print("ERR", err); return []
us, cn, wd = {}, {}, {}
for k in (C, D):
    for r in get(k, 842, "0,156", "M"): (us if r["partnerCode"] == 156 else wd)[r["cmdCode"]] = r
    time.sleep(1.2)
    for r in get(k, 156, 842, "X"): cn[r["cmdCode"]] = r
    time.sleep(1.2)
out = {}
for c in C + D:
    a, b, w = us.get(c), cn.get(c), wd.get(c)
    if not a or not a["fobvalue"]: continue
    f, i = a["fobvalue"], a["cifvalue"]; out[c] = dict(fob=f / 1e6, trip=(i - f) / f, boxes=(i - f) / 4000, cn=(b["primaryValue"] / 1e6 if b else 0), kg=(b["netWgt"] / 1e6 if b and b["netWgt"] else 0), world=(w["fobvalue"] / 1e6 if w else 0))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "six.json"), "w"), indent=0)
print("code | ours $M | trip | boxes | China's $M | $/kg | world $M | tons a box")
for c, v in sorted(out.items(), key=lambda z: (z[0][:4], -z[1]["boxes"])):
    if v["boxes"] > 1500: k = v["cn"] / v["kg"] if v["kg"] else 0; print(f"{c} {v['fob']:7,.0f} {v['trip']:6.1%} {v['boxes']:8,.0f} {v['cn']:7,.0f} {k:6.2f} {v['world']:8,.0f} {(4 / v['trip'] / k if k and v['trip'] else 0):5.1f}")
