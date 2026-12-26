"""Puts the public research center, the last piece of the plan, on the shared sheet (only the lead runs this), then runs both checks. Run last, after route/sheet.py. python3 work/lead/center/sheet.py
The rows are the factory planner's (work/research-center/numbers.json); this only checks them and copies them."""
import json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H, "..", "..", "..")); N = json.load(open(os.path.join(R, "work", "research-center", "numbers.json"), encoding="utf-8"))
NEW = {}
for k, q in N.items():
    assert k.startswith("center_"), k; q = {a: b for a, b in q.items() if b is not None}; assert {"value", "unit", "note"} <= set(q), k
    if "low" in q: assert q["low"] <= q["value"] <= q["high"], (k, q["low"], q["value"], q["high"])
    guess = "guess" in q["note"].lower(); assert guess or "http" in q["note"] or "work/" in q["note"], f"{k} has neither a link nor the word guess"
    NEW[k] = dict(value=q["value"], unit=q["unit"], status=q.get("status", "guess" if guess else "design"), owner="factory-planner", note=q["note"], **({"low": q["low"], "high": q["high"]} if "low" in q else {}))
sh = {k: NEW[f"center_share_{k}_pct"]["value"] for k in ("washington", "ohio", "companies") if f"center_share_{k}_pct" in NEW}; assert not sh or sum(sh.values()) == 100, sh
p = os.path.join(R, "spec", "numbers.json"); text = open(p, encoding="utf-8").read(); was = json.loads(text); body = text.rstrip(); assert body.endswith("}"); body = body[:-1].rstrip()
for k in [k for k in was if k.startswith("center_") and k not in NEW]: body = re.sub(rf'(?m)^  "{k}": .*\n?', "", body).rstrip().rstrip(",")
for k, q in NEW.items():
    line = f'"{k}": ' + json.dumps(q, ensure_ascii=False); f_ = re.search(rf'(?m)^  "{k}": .*?(,?)$', body); body = body[:f_.start()] + "  " + line + f_[1] + body[f_.end():] if f_ else body + ",\n  " + line
new = body + "\n}\n"; json.loads(new); open(p, "w", encoding="utf-8", newline="\n").write(new)
for k, q in NEW.items(): print(f"  {k:34s} {q['value']!s:>9} ({q.get('low', '')} to {q.get('high', '')}) {q['unit'][:60]}" + ("" if was.get(k) == q else "   changed"))
for f in ("check.py", "extra_checks.py"): z = subprocess.run([sys.executable, os.path.join(R, "spec", f)], capture_output=True, text=True, encoding="utf-8", cwd=R).stdout.strip().splitlines(); print(z[-1] if z else f"{f} said nothing")
