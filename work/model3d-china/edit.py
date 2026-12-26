"""Swaps exact pieces of scenes-china.js. Each old piece must be there exactly once. Used while building; pairs come from a file of ===/--- blocks."""
import sys, pathlib
f = pathlib.Path(__file__).with_name("scenes-china.js"); s = f.read_text(encoding="utf-8"); bad = 0
for part in pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").split("\n====\n"):
    if not part.strip(): continue
    old, new = part.split("\n----\n"); old, new = old.strip("\n"), new.strip("\n"); n = s.count(old)
    if n != 1: bad += 1; print("found", n, "times:", old[:110]); continue
    s = s.replace(old, new)
f.write_text(s, encoding="utf-8", newline="\n"); print("done" if not bad else f"{bad} not swapped")
