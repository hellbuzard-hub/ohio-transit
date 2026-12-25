"""Runs the lock engineer's whole proof, three scripts at a time instead of one after another. Same scripts, same words out.

Run: python3 work/lead/prove_lock.py      about two and a half minutes instead of six
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lock-engineer")
sys.path.insert(0, HERE)
import prove  # noqa: E402

PARTS = [("join.py",), ("join.py", "--iced"), ("join.py", "--reach"), ("release.py",), ("faults.py",), ("strength.py",), ("clash.py",),
         ("height.py",), ("loads.py",), ("sums.py",), ("model3d.py",), ("lock.py",)]


def one(part):
    t = time.time()
    out = subprocess.run([sys.executable, os.path.join(HERE, part[0]), *part[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace",
                         env={**os.environ, "PYTHONIOENCODING": "utf-8"}, cwd=os.path.join(HERE, "..", ".."))
    return part, out, time.time() - t


if __name__ == "__main__":
    t0 = time.time()
    with ThreadPoolExecutor(3) as pool:
        got = {p: (o, s) for p, o, s in pool.map(one, PARTS)}
    bad = [p for p, (o, _) in got.items() if o.returncode]
    for p in bad:
        print("STOPPED WITH AN ERROR:", " ".join(p), got[p][0].stderr[-800:])
    if bad:
        sys.exit(1)
    prove.run = lambda *part: got[part][0].stdout.splitlines()
    prove.main()
    print(f"\n{time.time() - t0:.0f} s in all; the parts one after another take {sum(s for _, s in got.values()):.0f} s: " + ", ".join(f"{' '.join(p)} {s:.0f}" for p, (_, s) in got.items()))
