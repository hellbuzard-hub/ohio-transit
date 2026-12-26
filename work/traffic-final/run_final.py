"""The day tests again on the final route's heights (own_grade.csv here is work/route-own/profile_own.csv; the first tests, in work/traffic-own, ran on an early sketch of the same line).
The plan's own rules: 10,000 a day with 9.9% of boxes out of the rush, a track shut at six hours of the day, wet rail, one or both tracks shut for 14.5 hours; our first rule (3.3%); and 15,000 a day.
Run: python3 work/traffic-final/run_final.py 60     runs for 60 seconds and says what is left. When nothing is left it writes final.json. Then: python3 work/traffic-final/results_final.py"""
import json, os, sys
sys.dont_write_bytecode = True
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
import day_runs as D
M = D.MORNING; A, B = "own, 10,000, rush 0.9", "own, 15,000, rush 0.7"
NEW = {h: f"own, 10,000, rush 0.7, {M}, shut at {h}" for h in (8, 9, 10, 11, 12, 13)}; WET = {h: f"own, 10,000, rush 0.7, wet, {M}, shut at {h}" for h in (8, 10)}
FIRST = {h: A if h == 8 else f"{A}, shut at {h}" for h in (8, 6, 9, 10, 11, 12, 13, 15)}; F15 = {h: B if h == 8 else f"{B}, shut at {h}" for h in (8, 10, 12)}; F15S = {10: "own, 15,000, rush 0.5, shut at 10"}
names = [n for q in (NEW, WET, F15, F15S, FIRST) for n in q.values()]
ONE = {(at, i, d): [("own_10000", dict(D.SETS[NEW[8]][2], fleet=3900, seed=s, blockh=14.5, blockat=at, blockleg=i, blockdir=d)) for s in D.LONG] for at in (8, 10) for i, _, _ in D.read("own_10000")[1] for d in (0, 1)}      # one track shut as long as a truck fire once shut I-80
if __name__ == "__main__":
    D.load(); left = D.work([j for n in names for j in D.jobs(n)] + [j for q in ONE.values() for j in q], float(sys.argv[1]) if len(sys.argv) > 1 else 60); done = {n: D.summary(n) for n in names if all(D.key(*j) in D.HAVE for j in D.jobs(n))}; was = json.load(open(os.path.join(ME, "..", "traffic-own", "day_runs.json"), encoding="utf-8"))
    for n, q in done.items(): w = was[n]; print(f"{n[:22]:22s} {n.split(', ')[-1]:12s} ordinary {w['ordinary']:.2%} > {q['ordinary']:.2%} | shut 2 h {w['shut_average']:.2%} > {q['shut_average']:.2%} ({q['worst_track']}) | worst day {w['worst_day']:.2%} > {q['worst_day']:.2%} | under 95% {w['days_under_95']} > {q['days_under_95']} of {q['days']}" + (f" | both 14.5 h {w['both_tracks_14_5_h']['average']:.1%} > {q['both_tracks_14_5_h']['average']:.1%}" if "both_tracks_14_5_h" in q else ""))
    print(f"{left} simulated days left" if left else "all done")
    if not left:
        name = {i: (x, y) for i, x, y in D.read("own_10000")[1]}; one = {k: [D.HAVE[D.key(*j)]["w"] for j in q] for k, q in ONE.items()}; w = min(one, key=lambda k: D.mean(one[k])); x, y = name[w[1]]
        done["one track shut 14.5 hours"] = dict(where=f"{x} > {y}" if w[2] == 0 else f"{y} > {x}", shut_from=w[0], average=round(D.mean(one[w]), 4), worst=round(min(one[w]), 4), best_place=round(max(D.mean(v) for v in one.values()), 4)); print(done["one track shut 14.5 hours"])
        json.dump(done, open(os.path.join(ME, "final.json"), "w", encoding="utf-8", newline="\n"), indent=1)
