"""ChatGPT named three more kinds of goods a ship is worst at: foam packaging, foam insulation boards, empty drums (work/chatgpt/chain_attack.answer.md). Does America buy them abroad at all?
US imports in 2025, $ million (UN Comtrade's free preview, https://comtradeapi.un.org, no key and no name given). Run: python3 work/lead/china/try_gpt3.py"""
import json, os, time, urllib.request
CODES = {"392111": "foam board, polystyrene", "392113": "foam board, polyurethane", "392119": "foam board, other plastic", "392510": "plastic tanks over 300 liters", "731010": "steel drums, 50 to 300 liters"}; WHO = {156: "China", 704: "Vietnam", 484: "Mexico", 124: "Canada", 0: "World"}
u = f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2025&reporterCode=842&partnerCode={','.join(map(str, WHO))}&flowCode=M&cmdCode={','.join(CODES)}&motCode=0&customsCode=C00&partner2Code=0"
for k in range(5):
    try: rows = json.load(urllib.request.urlopen(u, timeout=40))["data"]; break
    except Exception as e: print("again:", e); time.sleep(4)
got = {(r["cmdCode"], WHO[r["partnerCode"]]): r["fobvalue"] / 1e6 for r in rows}; R = {n: {w: round(got.get((c, w), 0), 1) for w in WHO.values()} for c, n in CODES.items()}
for n, q in R.items(): print(f"{n:34s}" + "  ".join(f"{w} {v:7,.0f}" for w, v in q.items()))
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "try_gpt3.json"), "w", encoding="utf-8", newline="\n"), indent=1)
