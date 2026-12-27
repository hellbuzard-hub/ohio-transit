"""The traffic tests of the first line and its two branches in the shape of work/traffic-final/results.json (that file holds the loop's), so the report can read them from one place. It adds one test: ONE track shut for 14.5 hours, as long as
a truck fire once shut I-80, on every piece of track, both ways, from 8 and from 10 in the morning, on 8 random days.
Run: python3 work/lead/legs/running.py 50     runs for 50 seconds and says what is left; when nothing is left it writes running.json. After branch_day.py and work/lead/pilot/days.py. The days are kept with the plan's own (plan_days.jsonl)."""
import json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import branch_day as B
D = B.D; NET = "plan_10000"; CARS = B.FLEET[10000]; name = {i: (x, y) for i, x, y in D.read(NET)[1]}; HR = {8: "8 am", 9: "9 am", 10: "10 am", 11: "11 am", 12: "12 noon", 13: "1 pm"}
ONE = {(at, i, d): [(NET, dict(B.RULE(.5), fleet=CARS, seed=s, blockh=14.5, blockat=at, blockleg=i, blockdir=d)) for s in D.LONG] for at in (8, 10) for i in name for d in (0, 1)}
if __name__ == "__main__":
    D.load(); left = D.work([j for q in ONE.values() for j in q], float(sys.argv[1]) if len(sys.argv) > 1 else 50); print(left, "simulated days left")
    if not left:
        one = {k: [D.HAVE[D.key(*j)]["w"] for j in q] for k, q in ONE.items()}; w = min(one, key=lambda k: D.mean(one[k])); x, y = name[w[1]]; J = lambda *p: json.load(open(os.path.join(H, *p), encoding="utf-8")); RUN, WAIT = J("branch_day.json")["runs"], J("..", "pilot", "days.json")
        row = lambda k: {a: RUN[k][b] for a, b in (("worst_track", "worst_track"), ("average", "shut_average"), ("worst_day", "worst_day"), ("days_under_95", "days_under_95"), ("days", "days"))}; at = lambda n, cars, out, hours, pre="": {HR[h]: row(f"{pre}{n:,} a day, {cars:,} cars, {out} out of the rush, shut at {h}") for h in hours}; few = lambda k: {"10 am": dict(average=WAIT[f"{k} wait, a track shut at 10"]["worst_track"], worst_day=WAIT[f"{k} wait, a track shut at 10"]["worst_day"], days_under_95=WAIT[f"{k} wait, a track shut at 10"]["under_95"], days=WAIT[f"{k} wait, a track shut at 10"]["days"])}
        A10 = RUN[f"10,000 a day, {CARS:,} cars, 16.5% out of the rush, shut at 10"]; L = A10["both_tracks_14_5_h"]
        R = dict(read_me="The plan since December 26, 2026: the first line and two branches, 3,900 working cars of 4,333 owned. Every track is shut in turn, the branches' too. Hours not listed were not run. The loop's own tests stay in work/traffic-final/results.json",
                 cars_in_a_string=A10["string"], worst_hour="10 am", ordinary_day=A10["ordinary"], minutes_a_box=A10["min_a_box"],
                 hour_a_track_shuts={"THE NEW RULES: 10,000 a day, 16.5% out of the rush, groups every 20 minutes only from 6 to 11 and while a track is shut": at(10000, CARS, "16.5%", (8, 9, 10, 11, 12, 13)), "the new rules, wet rail": at(10000, CARS, "16.5%", (8, 10), "wet rail, "),
                                     "10,000 a day, nobody waits": few("0%"), "10,000 a day, 5% out of the rush": few("5%"), "10,000 a day, 9.9% out of the rush": at(10000, CARS, "9.9%", (10,)), "15,000 a day, 16.5% out of the rush": at(15000, B.FLEET[15000], "16.5%", (10,)), "15,000 a day, 23.1% out of the rush": at(15000, B.FLEET[15000], "23.1%", (10,))},
                 one_track_14_5_h=dict(where=f"{x} > {y}" if w[2] == 0 else f"{y} > {x}", shut_from=w[0], average=round(D.mean(one[w]), 4), worst=round(min(one[w]), 4), best_place=round(max(map(D.mean, one.values())), 4)), both_tracks_14_5_h={k: L[k] for k in ("worst_place", "average", "worst_day", "best_place")})
        json.dump(R, open(os.path.join(H, "running.json"), "w", encoding="utf-8", newline="\n"), indent=1); print(json.dumps(R["one_track_14_5_h"])); [print(k[:60], q) for k, q in R["hour_a_track_shuts"].items()]
