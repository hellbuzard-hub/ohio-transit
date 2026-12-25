"""Proves each "done when" line, or says it misses. Runs the other scripts one after another and prints what they found.

Run: python3 work/lock-engineer/prove.py      about six minutes. Or run any one of the scripts named below on its own.
"""
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(name, *args):
    out = subprocess.run([sys.executable, os.path.join(HERE, name), *args], capture_output=True, text=True, cwd=os.path.join(HERE, "..", ".."))
    if out.returncode:
        print(out.stderr[-1500:])
        sys.exit(f"{name} stopped with an error")
    return out.stdout.splitlines()


def lines(rows, *starts):
    got = [r.strip() for r in rows if r.strip().startswith(starts)]
    return got or [f"{starts[0]} is missing from the output: MISS"]


def main():
    shape, join, iced, reach = run("lock.py"), run("join.py"), run("join.py", "--iced"), run("join.py", "--reach")
    strong, go, bad, load, small = run("strength.py"), run("release.py"), run("faults.py"), run("loads.py"), run("sums.py")
    run("model3d.py")
    touch, high = run("clash.py"), run("height.py")
    fails = list(csv.DictReader(open(os.path.join(HERE, "failures.csv"), encoding="utf-8")))
    between = [f for f in fails if not f["does anyone stand between the cars"].startswith("no")]
    checks = [
        ("1. Locks in 3 seconds at 1 mph or less", "join.py", lines(join, "LOCK TIME", "MISS", "RUN TWICE", "FALSE YES")),
        ("2. Holds 50,000 lb with twice that in reserve", "strength.py", lines(strong, "HOLD")),
        ("3. Works at 20 below with packed snow. Sums and simulation only: nothing has been frozen yet", "join.py --iced, sums.py",
         lines(iced, "ICED HOOK", "FALSE YES") + lines(small, "Hook plate frozen", "Side lever on a hook frozen", "Snow", "Cup", "Packed snow")),
        ("4. Nobody ever stands between two cars", "failures.csv",
         [f"{len(fails)} ways to fail, {len(between)} put a person between cars. That is my own reading of each row: no script can prove it"]),
    ]
    for head, script, found in checks:
        print(f"{head}\n   {script}")
        for f in found:
            print("      " + f)
    print("\nAlso")
    for rows, starts in ((reach, ("SIDEWAYS REACH",)), (go, ("LET GO", "HOLD ON", "Deepest")), (bad, ("POWER OFF",)), (load, ("LOADS:", "The lock is sized", "main line curve", "turnout", "factory curve", "300 ft S curve")),
                         (small, ("The guide lip takes", "LEAN:", "SUMS")), (touch, ("LOCKED CLASH", "TILT")), (high, ("HEIGHT REACH", "COMING LEVEL", "HEIGHT AND LOCK")), (shape, ("WEIGHT", "Two noses overlap"))):
        for f in lines(rows, *starts):
            print("   " + f)


if __name__ == "__main__":
    main()
