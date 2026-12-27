"""How many more grid connections does the first line need when it feeds two branches? The cables beside the track may carry 550 amps each. With the plan's traffic they would carry more when one of the ten connections is out.
It takes the minute-by-minute load of all 45 strips on the coldest day (one run of day_plan.py, kept in loads.npy), and for every way to lose one connection or one cable it works out the amps, his own sum (power_sim.feeder). Then it adds real substations of 138,000 volts or more, one at a time, the one that helps most first, until no cable is more than 1% over its limit. (This quick sum is a little hard on a cut cable: it leaves the strips there their full power, though a strip that has lost one of its two cables keeps only half. day_plan.py runs the stronger design properly.)
The substations: work/power-engineer/data/substations_raw.json (OpenStreetMap). The line: work/route-own/route_own.geojson.
Run: python3 work/lead/legs/power/find_points.py     Writes points.json, which day_plan.py reads for its stronger design."""
import csv, json, math, os, sys
sys.argv = [sys.argv[0], "0", "now"]; import day_plan as D, numpy as np
HP = D.HP; ps, c = D.ps, D.c; W = os.path.join(HP, "..", "..", ".."); LF = os.path.join(HP, "loads.npy"); LIMIT = ps.AC_AMPS
if not os.path.exists(LF): D.begin("now"); r, loads, feed = ps.run(keep_loads=True, cars=D.CARS, day=ps.COLDEST, station_mw=10.0, grid_mw=1e3); np.save(LF, loads); print("the coldest day:", r["mean_mw"], "MW on average,", r["peak_mw"], "at the peak, lowest battery", r["lowest_level"])
loads = np.load(LF); mids = ps.strips()[0]
KX, KY = math.cos(math.radians(40.2)) * 69.17, 69.05; road = c.Road(); RX, RY = road.lon * KX, road.lat * KY                                  # the line, every tenth of a mile
def near(lon, lat): d = np.hypot(RX - lon * KX, RY - lat * KY); i = int(np.argmin(d)); return float(road.mile[i]), float(d[i])
CAND = []
for e in json.load(open(os.path.join(W, "power-engineer", "data", "substations_raw.json"), encoding="utf-8"))["elements"]:
    t = e.get("tags", {}); kv = [int(v) for v in t.get("voltage", "").split(";") if v.strip().isdigit()]; p = e.get("center", e)
    if not kv or max(kv) < 138000 or "lat" not in p: continue
    m, off = near(p["lon"], p["lat"])
    if off <= 7 and 0 < m < 227: CAND.append(dict(route_mile=round(m, 1), miles_off=round(off, 2), name=t.get("name", "no name on the map"), kv=max(kv) // 1000, operator=t.get("operator", "not shown on the map"), link=f"https://www.openstreetmap.org/{e['type']}/{e['id']}", lon=p["lon"], lat=p["lat"]))
print(len(CAND), "real substations of 138,000 volts or more within 7 miles of the line")
def worst(conns):
    """most amps in one cable, and most volts lost, over: all on, every connection out, every cable cut"""
    conns = np.array(sorted(conns)); ps.grid = lambda: conns; out = {}; every = np.ones(len(conns), bool); base = ps.share_out(mids, conns, every, "two"); a, v, _ = ps.feeder(loads, base, "two"); out["all on"] = (a, v)
    for i in range(len(conns)): live = every.copy(); live[i] = False; a, v, _ = ps.feeder(loads, ps.share_out(mids, conns, live, "two"), "two"); out[f"connection at mile {conns[i]:.0f} out"] = (a, v)
    for i in range(len(conns) - 1): f = base.copy(); z = (mids > conns[i]) & (mids < conns[i + 1]); f[i, z], f[i + 1, z] = 0.0, 1.0; a, v, _ = ps.feeder(loads, f, "two"); out[f"cable cut north of mile {conns[i]:.0f}"] = (a, v)
    return out
now = [float(x["i71_mile"]) for x in c.rows("grid.csv")]; w0 = worst(now); over = {k: v for k, v in w0.items() if v[0] > LIMIT}
print(f"TEN CONNECTIONS: most amps {max(v[0] for v in w0.values())}, allowed {LIMIT:.0f}. Over the limit in {len(over)} of {len(w0)} cases:"); [print("  ", k, v) for k, v in sorted(over.items(), key=lambda q: -q[1][0])]
have, added = list(now), []
while max(v[0] for v in worst(have).values()) > 1.01 * LIMIT and len(added) < 10:
    best = None
    for q in CAND:
        if min(abs(q["route_mile"] - m) for m in have) < 3: continue
        w = worst(have + [q["route_mile"]]); score = (sum(max(0, v[0] - LIMIT) for v in w.values()) + 3 * q["miles_off"], q["miles_off"])            # what is left over the limit, and a little for a long buried line to the substation
        if best is None or score < best[0]: best = (score, q, w)
    have.append(best[1]["route_mile"]); added.append(best[1]); print(f"add mile {best[1]['route_mile']} ({best[1]['name']}, {best[1]['kv']} kV, {best[1]['miles_off']} miles off): most amps now {max(v[0] for v in best[2].values())}, {sum(v[0] > LIMIT for v in best[2].values())} cases over")
w1 = worst(have); print(f"{len(have)} CONNECTIONS: most amps {max(v[0] for v in w1.values())}, most volts lost {max(v[1] for v in w1.values())}%")
price = {r["piece"]: tuple(float(r[k]) for k in ("low_each_million_usd_2026", "likely_each", "high_each")) for r in csv.DictReader(open(os.path.join(D.OWN, "results", "costs.csv"), encoding="utf-8"))}; one = lambda s: next(v for k, v in price.items() if k.startswith(s)); far = sum(q["miles_off"] for q in added)
musd = [round(len(added) * g + far * b, 1) for g, b in zip(one("Grid connections"), one("Buried 138"))]; print(f"{len(added)} more connections and {far:.1f} miles of buried line to them: ${musd[1]:.0f} million ({musd[0]:.0f} to {musd[2]:.0f}), at the first line's own prices")
json.dump(dict(price_musd=musd, limit_amps=LIMIT, ten=dict(most_amps=max(v[0] for v in w0.values()), most_volts_lost_pct=max(v[1] for v in w0.values()), over_the_limit={k: v[0] for k, v in over.items()}, cases=len(w0)), added=added, all_miles=sorted(have), with_them=dict(most_amps=max(v[0] for v in w1.values()), most_volts_lost_pct=max(v[1] for v in w1.values()))), open(os.path.join(HP, "points.json"), "w", encoding="utf-8", newline="\n"), indent=1)
