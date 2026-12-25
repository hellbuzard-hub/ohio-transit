"""Looks for numbers we have dropped in everything the user sees. Run: python3 work/lead/stale.py"""
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OLD = {"31,445": "car, now 31,484", "31,616": "car, now 31,484", "30,841": "car, now 31,484", "33,215": "longer car, now 33,254", "114,700": "lock, now 112,400", "24,661": "wheel, now 24,671", "2.69 s": "lock time, now 2.64",
       "$24.8 billion": "bill, now 25.4", "$46.9 billion": "high bill, now 48.1", "$34.4 billion": "45% over, now 35.2", "$21.4 billion": "public part, now 22.0", "$265": "box, now 276", "$718": "box all in, now 741", "$59 a person": "now 60",
       "4,410": "break-even, now 4,626", "4,615": "break-even, now 4,626", "14,198": "whole line, now 14,890", "33% cheaper": "now 31", "49% cheaper": "now 47", "47 strips": "now 43", "8 grid connections": "now 10", "3,667 cars": "now 4,333", "2,200 a day": "gate, now 3,630", "3,450": "gate, now 3,630", "1,407 people": "now about 1,600",
       # wave 4: all money moved to the middle of the draws
       "$25 billion": "bill, now 28", "$22.0 billion": "public part, now 24.3", "$22 billion": "public part, now 24.3", "3,630": "gate, now 4,270", "6,250": "gate, now 7,520", "4,626": "break-even, now 5,420", "14,890": "whole line, now 17,630", "$427": "public money a box, now 464", "$60 a person": "now 66", "about 390 a day": "mill, now 456", "about 70 a day": "chips, now 84", "19,952": "now 21,900", "$716": "now 789", "38% of": "now 35"}
def words(p):
    t = open(p, encoding="utf-8").read(); return re.sub(r"<[^>]+>", " ", t) if p.endswith(".html") else t
bad = 0; files = [f for pat in ("web/*.html", "web/*.js", "web/data/facts.js", "web/mega.json", "deliver/*.md", "deliver/*.html", "work/lead/public_readme.md") for f in glob.glob(os.path.join(ROOT, pat))]
for f in files:
    t = words(f)
    for k, why in OLD.items():
        for m in re.finditer(r"(?<![\d,])" + re.escape(k) + r"(?!\d)", t): bad += 1; print(os.path.relpath(f, ROOT), "|", k, "|", why, "|", " ".join(t[max(0, m.start() - 60):m.end() + 40].split()))
print(f"{len(files)} files looked at, {bad} old numbers left"); sys.exit(bool(bad))
