"""Should the first line stop at Cleveland's yard, mile 219.7, and leave the last 7.6 miles, in the middle of I-71, for the branch to Toledo?
What it saves: those miles are paid for and kept up about eight years later. What it costs: one site on our list, 118 acres in North Royalton, has its own side track at the very end of the line. Until the branch opens, its boxes change to a truck at the yard, a swap-yard trip each.
Everything else at Cleveland is the same either way: no yard fits beside the last miles, so every other Cleveland box changes at mile 219.7 whether the rest is built or not (farther.py).
Same draws as every other money number. Run: python3 work/lead/north_yard/shorter.py     Writes shorter.json. The price of the last miles: tail.json (tail.py)."""
import contextlib, csv, io, json, os, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "money5"))
with contextlib.redirect_stdout(io.StringIO()): import money5 as M
np, D = M.np, M.D; J = lambda *p: json.load(open(os.path.join(H, *p), encoding="utf-8")); P3 = lambda z, d=0: [round(float(v), d) if d else round(float(v)) for v in np.percentile(z, (5, 50, 95))]
T = J("tail.json"); mi = T["miles"]; price = M.spread(T["all_musd"], False); d = J("..", "route", "dates.json")["dates"]; years = d["branches open, 10,000 a day possible"][1] - d["first line opens"][1] if "first line opens" in d else d["branches open, 10,000 a day possible"][1] - d["I-71 opens"][1]
up = ((D["track_upkeep"] + D["control_mile"]) * mi + D["power_upkeep"] * M.spread(T["parts_musd"]["cables, power strips and empty pipe"], False) * 1e6) / 1e6      # $ million a year to keep those miles
site = "North Royalton 118 acres"; boxes = sum(float(q["boxes_likely"]) for q in csv.DictReader(open(os.path.join(H, "..", "..", "mega-5000", "flows.csv"), encoding="utf-8")) if site in (q["from"], q["to"]) and q["project"] != "Four makers of bulky goods")
b = M.swarm(10000, D); L = M.vol(10000)["line"]; per_mile = sum(b["parts"][k] for k in ("cars", "repairs", "power", "insurance")) / L; trucks = boxes * 300 * (D["leg_yard"] - (mi + 2.7) * per_mile) / 1e6      # a truck for the last stretch, less what our own cars no longer drive
r = np.ravel(D["rate"]); af = (1 - (1 + r) ** -years) / r; wait = price * (1 - (1 + r) ** -years); net = wait + (up - trucks) * af
R = dict(miles=mi, years=round(years, 1), can_wait_musd=P3(price), worth_of_waiting_musd=P3(wait), upkeep_saved_musd_a_year=P3(up, 1), boxes_at_north_royalton=round(boxes), their_trucks_musd_a_year=P3(trucks, 1), better_by_musd=P3(net), chance_it_is_better=round(float((net > 0).mean()), 2))
if __name__ == "__main__": json.dump(R, open(os.path.join(H, "shorter.json"), "w", encoding="utf-8", newline="\n"), indent=1); [print(f"  {k:32s} {v}") for k, v in R.items()]
