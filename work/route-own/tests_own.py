"""The old bridges that stay on the new route, what each needs, and the extra tests of spec/extra_checks.py run twice: with the old bridge list and with the new one.
Run: python3 work/route-own/tests_own.py       After price_own.py. Writes bridges_own.csv (a drop-in for work/line-engineer/bridges_over_route.csv) and data/tests.json. spec/ is only read."""
import contextlib, csv, io, json, os, re, sys, types
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, "..", "..")); LE = os.path.join(ROOT, "work", "line-engineer"); sys.dont_write_bytecode = True; sys.path.insert(0, LE)
with contextlib.redirect_stdout(io.StringIO()): import costs as C
IN_AT = 218.0; OLD = os.path.join(LE, "bridges_over_route.csv"); NEW = os.path.join(H, "bridges_own.csv"); rows = list(csv.DictReader(open(OLD, encoding="utf-8"))); was = [r for r in rows if r["base_plan"] == "yes"]
stay = [r for r in was if float(r["i71_mile"]) >= IN_AT]; RAIL = json.load(open(os.path.join(ROOT, "spec", "numbers.json"), encoding="utf-8"))["rail_to_ground_in"]["value"] / 12; CAR = 14 + 8 / 12                      # the highest point of an empty car on slab track over the lanes, with spring bounce and track error, before any spare: 13.92 + .25 + .5 = 14.67 ft (spec/extra_checks.py)
dig = lambda r: max(0.0, 21 + RAIL - float(r["height_ft"])); price = lambda ft: [round(C.all_in(C.dip(v, ft), v) / 1e6, 1) for v in C.V]; wall = [round(C.all_in(C.crash_wall(v), v) / 1e6, 2) for v in C.V]
def write(path):
    f_ = list(rows[0]) + ["dig_down_ft_for_21_ft", "dig_cost_low_musd", "dig_cost_likely_musd", "dig_cost_high_musd"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, f_); w.writeheader()
        for r in rows:
            q = dict(r)
            if r["base_plan"] == "yes":
                if r in stay: d = dig(r); lo, li, hi = price(d); q.update(work=f"crash wall round the legs; to give 21 ft over the rail, dig the track {d:.1f} ft deeper under it, or rebuild the bridge at $6.3 million", dig_down_ft_for_21_ft=f"{d:.2f}", dig_cost_low_musd=lo, dig_cost_likely_musd=li, dig_cost_high_musd=hi)
                else: q.update(base_plan="no", work="not on the new route: the line has left the highway here")
            w.writerow(q)
SRC = open(os.path.join(ROOT, "spec", "extra_checks.py"), encoding="utf-8").read(); PATH = 'os.path.join(ROOT, "work", "route-own", "bridges_own.csv")'; DIG = 'float(r["dig_down_ft_for_21_ft"] or 0)'; assert PATH in SRC and DIG in SRC          # since 18:32 on December 25, 2026 the shared tests read bridges_own.csv, digging included
def run(csv_path, dug=False):
    s = SRC.replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {os.path.join(ROOT, 'spec')!r}").replace(PATH, repr(csv_path))
    if not dug: s = s.replace(DIG, "0.0")                                                               # the bridges as they stand, no digging
    g = {"__name__": "extra", "__file__": os.path.join(ROOT, "spec", "extra_checks.py")}; a = sys.argv; sys.argv = ["extra_checks.py"]; b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b): exec(compile(s, "extra_checks.py, in memory", "exec"), g)
    except SystemExit: pass
    finally: sys.argv = a
    return {name: (bool(good), got) for good, name, got in g["rows"]}
if __name__ == "__main__":
    write(NEW); print(f"bridges over the route: {len(was)} before, {len(stay)} now"); print("  I-71 mile  bridge                              height ft  legs    dig ft for 21   $M low, likely, high")
    for r in stay: print(f"  {float(r['i71_mile']):8.2f}  {r['bridge'][:34]:34s} {float(r['height_ft']):8.2f}  {r['legs_in_middle']:7s} {dig(r):8.2f}      {price(dig(r))}")
    tot = [round(sum(C.all_in(C.dip(v, dig(r)), v) for r in stay) / 1e6, 1) for v in C.V]; print("  digging under all of them:", tot, "| a crash wall round the legs, each:", wall, "| rebuilding all:", round(6.3 * len(stay), 1))
    a, b, d = run(OLD), run(NEW), run(NEW, True); ok = lambda q: sum(v[0] for v in q.values()); print(f"extra tests met: {ok(a)} of {len(a)} with the old bridges, {ok(b)} of {len(b)} with the new, {ok(d)} if the track is dug down under the bridges that stay"); ch = []
    for k in a:
        if a[k] != b[k] or a[k][0] != d[k][0]: ch.append(dict(test=k, before="pass" if a[k][0] else "miss", before_says=a[k][1], now="pass" if b[k][0] else "miss", now_says=b[k][1], dug_down="pass" if d[k][0] else "miss")); print(f"  {k}\n     before: {ch[-1]['before']}, {a[k][1]}\n     now:    {ch[-1]['now']}, {b[k][1]}\n     with the track dug down: {ch[-1]['dug_down']}, {d[k][1]}")
    print("  still a miss:", [k for k in b if not b[k][0]])
    json.dump(dict(before=len(was), now=len(stay), stay=[dict(i71_mile=float(r["i71_mile"]), bridge=r["bridge"], height_ft=float(r["height_ft"]), legs=r["legs_in_middle"], dig_ft=round(dig(r), 2), dig_musd=price(dig(r))) for r in stay], dig_all_musd=tot, crash_wall_each_musd=wall, rebuild_all_musd=round(6.3 * len(stay), 1), met_before=ok(a), met_now=ok(b), met_dug=ok(d), tests=len(a), changed=ch, still_miss=[k for k in b if not b[k][0]]), open(os.path.join(H, "data", "tests.json"), "w"), indent=1)
