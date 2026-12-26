"""Who else sells America the seven kinds of goods the 24 factories make? US imports in 2025 by seller, $ million at the ship's side (UN Comtrade's free preview, https://comtradeapi.un.org, no key and no name given).
Run: python3 work/lead/china/fetch_rivals.py    Reads the codes from beat.py, writes rivals.json."""
import json, os, sys, time, urllib.request
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import beat as BT, flows24
WHO = {156: "China", 704: "Vietnam", 484: "Mexico", 124: "Canada", 0: "World"}; KIND = {g: list(BT.G[g][0]) for g in flows24.MIX}; codes = [c for v in KIND.values() for c in v]
u = f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2025&reporterCode=842&partnerCode={','.join(map(str, WHO))}&flowCode=M&cmdCode={','.join(codes)}&motCode=0&customsCode=C00&partner2Code=0"
for k in range(5):
    try: rows = json.load(urllib.request.urlopen(u, timeout=40))["data"]; break
    except Exception as e: print("again:", e); time.sleep(4)
got = {}
for r in rows: got[(r["cmdCode"], WHO[r["partnerCode"]])] = r["fobvalue"] / 1e6
out = {g: {w: round(sum(got.get((c, w), 0) for c in cs), 1) for w in WHO.values()} for g, cs in KIND.items()}
for g, q in out.items(): print(f"{g:34s}" + "  ".join(f"{w} {v:7,.0f}" for w, v in q.items()) + f"   Vietnam is {q['Vietnam'] / q['China']:.1f} times China")
a = {w: sum(q[w] for q in out.values()) for w in WHO.values()}; out["all seven"] = {w: round(v, 1) for w, v in a.items()}; print("all seven", out["all seven"], f"China {a['China'] / a['World']:.0%}, Vietnam {a['Vietnam'] / a['World']:.0%}, Mexico {a['Mexico'] / a['World']:.0%}, Canada {a['Canada'] / a['World']:.0%}")
json.dump(out, open(os.path.join(H, "rivals.json"), "w", encoding="utf-8", newline="\n"), indent=1)
