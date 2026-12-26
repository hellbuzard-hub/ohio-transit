"""How much of the work must robots really do before each kind of goods still beats China 3 times in 4, with no import tax? Those shares are the pass marks for the robots' second test. The auditor saw that a mark of 45% would pass the very robot (60%) that sinks the sofa and plastic-box plants.
Run: python3 work/lead/pilot/marks.py     Writes marks.json. Needs china/beat.py."""
import contextlib, io, json, math, os, sys
sys.dont_write_bytecode = True; HM = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HM, "..", "china"))
with contextlib.redirect_stdout(io.StringIO()): import beat as B
np = B.np; TOP = "and robots from Texas"; S2 = B.S2.copy(); R = {}
def chance(g, share):
    """the whole plan's chance if robots do this much of the work people could hand over, no spread on it: that is what the test measures"""
    B.S2 = np.full_like(S2, share); r = B.run(g)["steps"][TOP]; B.S2 = S2; return r["chance"], r["cheaper"][1]
import flows24
for g in flows24.MIX:
    hand = B.HAND.get(g, 1.0); lo, hi = .2, .94
    if chance(g, lo)[0] >= .75: mark = lo
    else:
        for _ in range(9): m = (lo + hi) / 2; lo, hi = (lo, m) if chance(g, m)[0] >= .75 else (m, hi)
        mark = hi
    R[g] = dict(we_count_on_pct=round(100 * .85 * hand), pass_mark_pct=math.ceil(100 * mark * hand), lead_if_robots_do_60=round(chance(g, .6)[1], 1), chance_if_robots_do_60=round(chance(g, .6)[0], 2)); print(g, R[g])
json.dump(R, open(os.path.join(HM, "marks.json"), "w", encoding="utf-8", newline="\n"), indent=1)
