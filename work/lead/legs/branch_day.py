"""Can the first line with two branches still move 10,000 boxes a day, and 15,000? The plan's own traffic program (work/traffic-final/day_own.c) on a new network: the first line on its final heights, Cleveland to Toledo and Jeffersonville to Dayton. No boxes on the state's own line to Mingo Junction: no bill of ours holds that track.
Our rule is 95% on time even on the worst day (the auditor's point: the average is not enough), so smaller loads are run too.
The same pattern of towns, without the towns that lose their track and without boxes that would lose money going the long way round; then scaled back up to 10,000 (or 15,000), so the first line gets MORE boxes than with the whole loop.
Run: python3 work/lead/legs/branch_day.py 50     runs for 50 seconds and says what is left; when nothing is left it writes branch_day.json."""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True; HD = os.path.dirname(os.path.abspath(__file__)); FN = os.path.join(HD, "..", "..", "traffic-final"); sys.path.insert(0, FN)
import day_runs as D
D.NETS = os.path.join(HD, "nets"); D.CACHE = os.path.join(HD, "day_cache.jsonl"); os.makedirs(D.NETS, exist_ok=True)
def build(src, dst, total):
    """the plan's network file, changed"""
    sys.path.insert(0, HD)
    with contextlib.redirect_stdout(io.StringIO()): import legs as G
    L = [l.split() for l in open(os.path.join(FN, "nets", src + ".net"), encoding="utf-8")]; H = [r for r in L if r[0] == "H"]; name = [" ".join(r[4:]) for r in H]; legs = [r for r in L if r[0] == "L"]; keepleg = [i for i, r in enumerate(legs) if G.piece(int(r[1]), int(r[2])) in ("first line", "Turnpike")]
    d = G.ways(("Turnpike", "US-35")); on = [i for i, n in enumerate(name) if d[i, G.ix["Columbus South"]] < 1e8 and n not in G.NOBILL]; new = {o: k for k, o in enumerate(on)}; lost = [name[i] for i in range(len(name)) if i not in new]
    out = [" ".join(H[i]) for i in on] + [" ".join(["L", str(new[int(legs[i][1])]), str(new[int(legs[i][2])]), *legs[i][3:]]) for i in keepleg] + [f"L {new[G.ix['Jeffersonville']]} {new[G.ix['Dayton']]} {G.US35} 0.0 0 0"]; F, dropped, was = [], 0.0, 0.0
    for r in (r for r in L if r[0] == "F"):
        a, b, v = int(r[1]), int(r[2]), float(r[3]); was += v
        if a in new and b in new:
            c0, l_, r_ = G.lin("ordinary", False)
            if G.np.median(c0 + d[a, b] * l_ + G.road(name[a], name[b]) * r_) > 0: F.append((new[a], new[b], v, r[4:])); continue
        dropped += v
    k = total / sum(f[2] for f in F); out += [f"F {a} {b} {v * k} " + " ".join(q) for a, b, v, q in F]; at = {o: n for n, o in enumerate(keepleg)}; out += [" ".join(["G", str(at[int(r[1])]), *r[2:]]) for r in L if r[0] == "G"]
    open(os.path.join(D.NETS, dst + ".net"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n"); return dict(towns_without_track=lost, share_of_the_old_pattern_that_rides=round(1 - dropped / was, 3), scaled_up_by=round(k, 3))
INFO = {}
for src, dst, n in tuple(("own_10000", f"br_{n}", n) for n in (5000, 6000, 7000, 8000, 10000)) + (("own_15000", "br_15000", 15000),):
    f = os.path.join(D.NETS, dst + ".json")
    if not os.path.exists(f): json.dump(build(src, dst, n), open(f, "w", encoding="utf-8", newline="\n"), indent=1)
    INFO[dst] = json.load(open(f, encoding="utf-8"))
_read = D.read
def read(net):
    """here every track of our own is shut in turn, the branches too"""
    if net not in D.NET: _read(net); b = open(os.path.join(D.NETS, net + ".net"), encoding="utf-8").read().split("\n"); hub = D.NET[net][2]; legs = [l.split() for l in b if l[:1] == "L"]; D.NET[net] = (D.NET[net][0], [(i, hub[int(l[1])], hub[int(l[2])]) for i, l in enumerate(legs) if float(l[3]) > 0 and "Mingo Junction" not in (hub[int(l[1])], hub[int(l[2])]) and "Dennison" not in (hub[int(l[1])], hub[int(l[2])]) and "Newark" not in (hub[int(l[1])], hub[int(l[2])])], hub)
    return D.NET[net]
D.read = read; D.DAYS = range(11, 23)
S = {}
CAR = lambda n: {5000: 2400, 6000: 2800, 7000: 3300, 8000: 3900, 10000: 4300, 15000: 6600}[n]
for n in (5000, 6000, 7000, 8000, 10000, 15000): S[f"{n:,} a day, {CAR(n):,} cars"] = (f"br_{n}", CAR(n), dict(D.BUSY, rush=.7), n in (5000, 10000), 10)          # 9.9% of boxes leave the rush, as in the plan; at 5,000 and 10,000 also both tracks shut for 14.5 hours from 8
S["10,000 a day, 3,900 cars"] = ("br_10000", 3900, dict(D.BUSY, rush=.7), False, 10); S["15,000 a day, 6,600 cars, 16.5% of boxes out of the rush"] = ("br_15000", 6600, dict(D.BUSY, rush=.5), False, 10)
for at in (8, 9, 11, 12, 13): S[f"10,000 a day, 4,300 cars, shut at {at}"] = ("br_10000", 4300, dict(D.BUSY, rush=.7), False, at)          # 10 is the worst hour with the loop; is it here?
D.SETS.update(S)
if __name__ == "__main__":
    D.load(); left = D.work([j for n in S for j in D.jobs(n)], float(sys.argv[1]) if len(sys.argv) > 1 else 50); out = {}
    for n in S:
        if all(D.key(*j) in D.HAVE for j in D.jobs(n)): q = out[n] = D.summary(n); long = q.get("both_tracks_14_5_h"); print(f"{n}: ordinary {q['ordinary']:.2%}, a track shut 2 h at 10 am {q['shut_average']:.2%} on average, worst day {q['worst_day']:.2%} on {q['worst_day_on']}, {q['days_under_95']} of {q['days']} days under 95%; busiest {q['busiest_track']} {q['room_used_in_its_busiest_hour']:.0%} of its room; {q['min_a_box']} min a box; stands {q['stands']}; longest junction wait {q['longest_wait_at_a_junction_min']} min" + (f"; both tracks shut 14.5 h: {long['average']:.1%} at {long['worst_place']}, {long['best_place']:.1%} at the best place" if long else ""))
    print(f"{left} simulated days left")
    if not left: json.dump(dict(network=INFO, runs=out), open(os.path.join(HD, "branch_day.json"), "w", encoding="utf-8", newline="\n"), indent=1)
