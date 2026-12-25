"""Runs every car sum and prints one line for each promise: python3 work/car-engineer/check_car.py      (numpy; about a minute)

It reads what the other scripts print, so nothing here is typed in by hand. Exit code 0 only if all four "done when" lines pass.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ("car.py", "weigh.py", "frame.py", "motors.py", "brakes.py", "ride.py", "height.py", "draw.py", "model3d.py")


def main():
    text = {}
    for s in SCRIPTS:
        r = subprocess.run([sys.executable, os.path.join(HERE, s)], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        text[s] = r.stdout
        if r.returncode:
            print(f"  FAIL  {s} stopped with an error: {r.stderr.strip().splitlines()[-1]}")
    find = lambda s, words: next((ln.strip() for ln in text[s].splitlines() if words in ln), f"FAIL  line not found in {s}: {words}")
    done = [("weigh.py", "38,000 lb or less, empty"), ("motors.py", "30 mph up a 3% hill with a full box:"), ("brakes.py", "Stops within 750 ft from 45 mph"), ("frame.py", "Frame at least twice as strong")]
    print("DONE WHEN  (the four targets of the car-engineer's job)")
    got = [(s, find(s, w)) for s, w in done]
    for s, ln in got:
        print(f"  {ln}   [{s}]")
    print("\nEVERY OTHER LINE THAT FAILS")
    n = p = 0
    for s in SCRIPTS:
        part = ""
        for ln in text[s].splitlines():
            if ln.strip() and not ln.startswith(" "):
                part = ln.strip()
            if part.startswith("WHAT FAILS"):
                continue
            p += "PASS" in ln
            if "FAIL" in ln and "true misses" not in ln:
                n += 1
                print(f"  {re.sub(' {2,}', '  ', ln.strip())}   [{s}]")
    print(f"  ({p} lines pass, {n} fail)")
    m = json.load(open(os.path.join(HERE, "model3d.json")))
    need = dict(box=("at", "size", "turn"), cylinder=("at", "radius", "length", "axis"), extrude=("plane", "points", "holes", "from", "to"))
    ok = len(m["parts"]) < 250 and all(all(k in q for k in ("name", "group", "color") + need[q["shape"]]) for q in m["parts"])
    print(f"\n  {'PASS' if ok else 'FAIL'}  model3d.json has the agreed shape: {len(m['parts'])} parts (under 250)")
    sys.exit(0 if all(ln.startswith("PASS") for _, ln in got) else 1)


if __name__ == "__main__":
    main()
