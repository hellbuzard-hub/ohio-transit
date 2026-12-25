"""A January day on I-71 with the engines off: every car, every 8 seconds.

Run: python3 work/power-engineer/power_sim.py           About a minute. Ends with the PROOF lines for the report.
     python3 work/power-engineer/power_sim.py --all     Every grid connection, strip and cable cut in turn, on two days. About 20 minutes.
Writes results/sim.json and results/sim.txt (or sim_all.json and sim_all.txt).

The test passes only if no car's battery falls to 10%, the level where its engine would start.
A car under 35% holds 35 mph until it is back at 50%. A car under 50% does not speed up to catch the string ahead.
No car comes onto I-71 with under 60%. A car that ends a trip lower is topped up at the port before its next one (counted below).
What it leaves out: strings sharing the pull through their locks. That would only help.
"""
import collections
import json
import os
import sys
import time

import numpy as np

import common as c
import traffic

P, DT = c.P, 8.0
ORDINARY, COLDEST, WINDIEST = (2021, 29), (2019, 30), (2024, 13)   # the middling, coldest and hardest-for-one-car days in data/hard_days.csv
MILD = "mild"                             # stands in for the average day of the year: 52 F and four fifths of the middling January day's wind (both guesses)
STATION_MW, GRID_MW = 6.0, 30.0           # most one strip station (two halves of 3 MW), and one grid connection, may give
SC_VOLTS, AC_KV = 1500.0, 34.5
AC_R, AC_X = 0.025 * 5.28, 0.038 * 5.28   # ohms a mile, 1,000 kcmil aluminum 35 kV cable (Southwire data sheet, see report)
AC_AMPS = 550.0                           # what that cable may carry in a duct, same sheet
COLD_AMPS_WARM = 16700.0                  # a little under what cable.py lets both superconducting cables carry beside a dead cooling station
WORST_GRID, WORST_STRIP, WORST_CUT = 7, 43, 5           # the ones that hurt most, counted from 0 in the south (found with --all)
road, sky = c.Road(), c.Weather()
OUT = os.path.join(c.HERE, "results")


def strips():
    r = c.rows("strips.csv")
    return np.array([float(x["i71_mile_mid"]) for x in r]), np.array([float(x["miles"]) for x in r])


def grid():
    return np.array([float(x["i71_mile"]) for x in c.rows("grid.csv")])


def share_out(mids, conns, live, way):
    """share[connection][strip]: who feeds which strip. Every strip is fed from both sides, more from the nearer live connection.
    Ordinary cable ("two"): cable A brings the part from the south, cable B the part from the north. Past the last connection
    both cables bring half each from the two nearest. Superconducting ("cold"): one pool of current, so the last one does it all."""
    m = np.zeros((len(conns), len(mids)))
    on = np.flatnonzero(live)
    for z, x in enumerate(mids):
        left, right = on[conns[on] <= x], on[conns[on] > x]
        if len(left) and len(right):
            a, b = left[-1], right[0]
            f = (x - conns[a]) / (conns[b] - conns[a])
            m[a, z], m[b, z] = 1 - f, f
        else:
            ends = left[::-1][:2] if len(left) else right[:2]
            m[ends[0], z], m[ends[1], z] = (0.5, 0.5) if way == "two" else (1, 0)
    return m


def feeder(loads, feed, way):
    """Most amps in one ordinary cable (or in both superconducting ones together), most voltage lost on the way in %, average MW lost."""
    mids, conns = strips()[0], grid()
    amps = drop = lost = 0.0
    for i, x0 in enumerate(conns):
        for side in (-1, 1):
            z = np.flatnonzero((np.sign(mids - x0) == side) & (feed[i] > 0))
            if not len(z):
                continue
            z = z[np.argsort(np.abs(mids[z] - x0))]
            mw = loads[:, z] * feed[i, z]
            beyond = mw[:, ::-1].cumsum(axis=1)[:, ::-1]               # power flowing in each piece of cable
            if way == "cold":
                amps = max(amps, beyond[:, 0].max() * 1e6 / SC_VOLTS)
            else:
                a = beyond * 1e6 / (0.97 * 0.97) / (3 ** .5 * AC_KV * 1000)   # 97% power factor, 97% station efficiency (guesses)
                miles = np.diff(np.concatenate([[x0], mids[z]])) * side
                amps = max(amps, a[:, 0].max())                       # each half has a cable of its own
                lost += 3 * (a ** 2 * AC_R * miles).sum(axis=1).mean() / 1e6
                drop = max(drop, float((a * (AC_R * 0.97 + AC_X * 0.24) * miles).sum(axis=1).max() / (AC_KV * 1000 / 3 ** .5)))
    return round(float(amps)), round(100 * drop, 1), round(float(lost), 2)


class Air:
    """Rolling and air drag for a full-size car at 50, 45 and 35 mph, ready to look up by hour, direction and place."""

    def __init__(self, day):
        t, e, n = sky.grid(ORDINARY if day == MILD else day, road)
        if day == MILD:
            t, e, n = t * 0 + 11.0, e * 0.8, n * 0.8
        cells = np.arange(len(road.mile))
        self.rho = c.air_density(road.height, t)
        self.t = t
        self.roll = P["rolling"] * (1 + P["cold_rolling_per_c"] * np.clip(10 - t, 0, None)) + P["curves"]
        self.head, self.cross = np.zeros((2,) + t.shape, np.float32), np.zeros((2,) + t.shape, np.float32)
        for d, north in enumerate((True, False)):
            self.head[d], self.cross[d] = c.wind_on_track(road, cells, e, n, north)
        self.speeds = np.array([P["catch_mph"], P["cruise_mph"], P["slow_mph"]]) * 0.44704
        self.air = np.zeros((3, 2) + t.shape, np.float32)
        for s, v in enumerate(self.speeds):
            for d in range(2):
                self.air[s, d] = c.push(v, 0.0, 0.0, 1.0, self.head[d], self.cross[d], self.rho, t)


def run(day, boxes=6000, station_mw=STATION_MW, grid_mw=GRID_MW, seed=1, dead_strips=(), dead_grid=(), way="two", dark=None, cars=None, kwh=None, kw=None, cut=None, keep_loads=False):
    """dark = (from hour, to hour): that long, while the switches move, strips fed by the lost grid connection have only their other half.
    cut = i: a digger cut the cable just north of grid connection i. The other cable feeds the strips up to connection i + 1, through one half of each station."""
    kwh, big = kwh or P["battery_kwh"], kw or P["battery_kw"]
    mids, length = strips()
    conns = grid()
    live = np.array([i not in dead_grid for i in range(len(conns))])
    normal = share_out(mids, conns, np.ones(len(conns), bool), way)
    feed = share_out(mids, conns, live, way)
    left = np.where(normal[~live].sum(axis=0) > 0, 0.5, 1.0)    # a strip that loses one of its two cables has half its station left
    station = np.full(len(mids), station_mw)
    if cut is not None:
        z = (mids > conns[cut]) & (mids < conns[cut + 1])
        feed[cut, z], feed[cut + 1, z], station[z] = 0.0, 1.0, station_mw / 2
    zone = np.full(len(road.mile), -1)
    for i, (m, l) in enumerate(zip(mids, length)):
        if i not in dead_strips:
            zone[int(round((m - l / 2) * 10)):int(round((m + l / 2) * 10))] = i
    careful = np.zeros(len(road.mile), bool)                    # around a dead strip everybody holds 35 mph, from the strip before to the one after
    for i in dead_strips:
        lo = mids[i - 1] - length[i - 1] / 2 if i else 0
        hi = mids[i + 1] + length[i + 1] / 2 if i + 1 < len(mids) else 248
        careful[int(lo * 10):int(hi * 10)] = True
    cars, code = cars or (lambda x: (x, traffic.drag_codes(x)))(traffic.day(boxes, seed))
    air, heat = Air(day), 0.0 if day == MILD else P["winter_kw"]
    n = len(cars["t"])
    kg = np.where(cars["full"], P["box_full_lb"], P["box_empty_lb"]) * c.LB + P["car_lb"] * c.LB
    way_n = np.where(cars["b"] > cars["a"], 1.0, -1.0)
    dirn = (way_n < 0).astype(int)
    pos, lvl = cars["a"].copy(), np.full(n, P["start"])
    low, low_at, low_t, took = np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n)
    slowed, engine, was_slow, alone = (np.zeros(n, bool) for _ in range(4))
    waiting = collections.defaultdict(collections.deque)       # battery levels of cars standing at each hub
    order, ptr, act = np.argsort(cars["t"]), 0, np.zeros(0, int)
    t0, t1 = -14.0, 24.0 + 9
    top, span, e1, conv = P["full"], P["full"] - P["taper_from"], P["one_way_eff"], P["converter_eff"]
    dth, cap = DT / 3600, P["motor_wheel_kw"] * 1000
    minute, loads, energy = [], [], collections.Counter()
    acc, steps = np.zeros(len(mids)), 0
    peak_zone = np.zeros(len(mids))
    for s in range(int((t1 - t0) / dth)):
        t = t0 + s * dth
        new = []
        while ptr < n and cars["t"][order[ptr]] <= t:
            i = order[ptr]; ptr += 1
            if cars["t"][i] < t0:
                continue
            if cars["home"][i] and waiting[cars["a"][i]]:
                got = waiting[cars["a"][i]].popleft()          # it leaves with what the last car in had left, topped up to 60% at the port
                lvl[i] = max(got, P["start"])
                if t >= 0 and got < P["start"]:
                    energy["topped_up"] += 1; energy["top_up_kwh"] += (P["start"] - got) * kwh
            low[i], low_at[i], low_t[i] = lvl[i], pos[i], t
            new.append(i)
        if new:
            act = np.concatenate([act, np.array(new, int)])
        if not len(act):
            if ptr >= n:
                break
            continue
        a = act
        cell = np.clip((pos[a] * 10).astype(int), 0, len(road.mile) - 1)
        h = int(min(max(t, 0), 24)); d = dirn[a]
        cd = code[a, cell]; L = lvl[a]
        alone[a] |= (cd > 127) & (L < P["no_catch_below"])      # a car this low does not speed up to catch the string ahead. It drives on alone
        share = np.where(alone[a], 1.0, (cd & 127) / 100.0)
        sl = (L < P["slow_below"]) | (slowed[a] & (L < P["slow_until"]))
        slowed[a] = sl
        k = np.where(sl | careful[cell], 2, np.where((cd > 127) & ~alone[a], 0, 1))
        v = air.speeds[k]
        g = road.grade[cell] * way_n[a]
        f = kg[a] * c.G * (air.roll[h, cell] + g) + air.air[k, d, h, cell] * share
        hard = f * v > cap
        if hard.any():
            q = np.flatnonzero(hard); cq = cell[q]
            v = v.copy()
            v[q], _ = c.speed_and_power(kg[a[q]], g[q], share[q], air.head[d[q], h, cq], air.cross[d[q], h, cq], air.rho[h, cq], air.t[h, cq], v[q])
        wheel = np.where(hard, cap, np.maximum(f * v, -cap)) / 1000
        use = np.where(wheel > 0, wheel / P["drive_eff"], wheel * P["drive_eff"]) + P["onboard_kw"] + heat
        z = zone[cell]
        on = z >= 0
        gap = dark and dead_grid and dark[0] <= t < dark[1]
        limit = station * left if gap else station
        pull = normal if gap else feed
        room = big * np.clip((top - L) / span, 0, 1)
        back = np.clip(-use, 0, big)                            # braking power
        need = np.maximum(use, 0)
        ask = np.where(on, np.maximum(room - back, 0), 0.0)
        if on.any():
            zz = z[on]; nz = len(mids)
            base = np.bincount(zz, need[on] / conv, nz) / 1000
            poor = L[on] < 0.5
            c1 = np.bincount(zz, ask[on] / conv * poor, nz) / 1000
            c2 = np.bincount(zz, ask[on] / conv * ~poor, nz) / 1000
            f1 = np.clip((limit - base) / np.maximum(c1, 1e-9), 0, 1)
            f2 = np.clip((limit - base - c1 * f1) / np.maximum(c2, 1e-9), 0, 1)
            tot = pull @ (base + c1 * f1 + c2 * f2)
            chg = np.maximum(pull @ (c1 * f1 + c2 * f2), 1e-9)
            fg = np.clip((grid_mw - (tot - chg)) / chg, 0, 1)
            fz = np.where(pull > 0, fg[:, None], 1).min(axis=0)
            ask[on] *= np.where(poor, f1[zz], f2[zz]) * fz[zz]
            z_mw = np.bincount(zz, (need[on] + ask[on]) / conv, nz) / 1000
        else:
            z_mw = np.zeros(len(mids))
        into = np.where(on, np.minimum(ask + back, room), np.minimum(back, room))
        out = np.where(on, 0.0, need)
        lvl[a] = np.minimum(L + (into * e1 - out / e1) * dth / kwh, top)
        dist = np.minimum(v * DT / c.MI, np.abs(cars["b"][a] - pos[a]))
        pos[a] += way_n[a] * dist
        took[a] += dth
        newlow = lvl[a] < low[a]
        j = a[newlow]
        low[j], low_at[j], low_t[j] = lvl[j], pos[j], t
        engine[a] |= lvl[a] <= P["engine_starts_at"]
        was_slow[a] |= sl
        if 0 <= t < 24:
            acc += z_mw; steps += 1
            if steps == 8:                                      # about one minute
                loads.append(acc / 8); minute.append(t); acc, steps = np.zeros(len(mids)), 0
            energy["strip_mwh"] += z_mw.sum() * dth
            energy["car_mi"] += dist.sum()
            energy["battery_out_kwh"] += (out / e1).sum() * dth
            energy["drag_mi"] += (share * dist).sum(); energy["on_mi"] += dist[on].sum()
        done = np.abs(cars["b"][a] - pos[a]) < 1e-6
        if done.any():
            for i in a[done]:
                if not cars["probe"][i]:
                    waiting[cars["b"][i]].append(lvl[i])
            act = a[~done]
    loads = np.array(loads)
    day_cars = (cars["t"] >= 0) & (cars["t"] < 24)
    real, probe = day_cars & ~cars["probe"], day_cars & cars["probe"]
    w = np.flatnonzero(day_cars)[low[day_cars].argmin()]
    wr = np.flatnonzero(real)[low[real].argmin()]
    tell = lambda i: {"level": round(float(low[i]), 3), "mile": round(float(low_at[i]), 1), "hour": round(float(low_t[i] % 24), 1), "going": "north" if way_n[i] > 0 else "south",
                      "from": round(float(cars["a"][i])), "to": round(float(cars["b"][i])), "full_box": bool(cars["full"][i])}
    quarter = np.array([loads[i:i + 14].mean(axis=0) for i in range(0, len(loads) - 14, 14)])
    by_grid = quarter @ feed.T
    trip = took[real] - np.abs(cars["b"] - cars["a"])[real] / P["cruise_mph"]
    r = {"day": "a mild day" if day == MILD else c.day_name(day), "cars": int(real.sum()), "test_cars": int(probe.sum()), "engine_starts": int(engine[day_cars].sum()),
         "lowest_level": round(float(low[day_cars].min()), 3), "worst_test_car": tell(w), "worst_traffic_car": tell(wr),
         "slowed_cars": int(was_slow[real].sum()), "mean_minutes_late": round(float(trip.mean() * 60), 1),
         "mean_mw": round(energy["strip_mwh"] / 24, 1), "peak_mw": round(float(quarter.sum(axis=1).max()), 1),
         "kwh_per_mile": round(energy["strip_mwh"] * 1000 / energy["car_mi"], 2), "car_miles": round(energy["car_mi"]),
         "drag_share": round(energy["drag_mi"] / energy["car_mi"], 3), "strip_share_of_miles": round(energy["on_mi"] / energy["car_mi"], 3),
         "battery_kwh_per_mile": round(energy["battery_out_kwh"] / energy["car_mi"], 3),
         "topped_up_cars": int(energy["topped_up"]), "top_up_kwh_each": round(energy["top_up_kwh"] / max(energy["topped_up"], 1), 1),
         "strip_peak_mw": [round(float(x), 1) for x in loads.max(axis=0)], "grid_peak_mw": [round(float(x), 1) for x in by_grid.max(axis=0)],
         "grid_mean_mw": [round(float(x), 1) for x in by_grid.mean(axis=0)]}
    return (r, loads, feed) if keep_loads else r


def line(name, r):
    a, b = r["worst_test_car"], r["worst_traffic_car"]
    return (f"  {name[:62]:62s} {a['level']:6.0%} at mile {a['mile']:5.1f} {a['going']:5s} {b['level']:8.0%} {r['engine_starts']:8d} {r['slowed_cars']:7d} "
            f"{r['mean_mw']:7.1f} {r['peak_mw']:6.0f} {max(r['grid_peak_mw']):6.0f} {max(r['strip_peak_mw']):6.1f}")


HEAD = (f"  {'':62s} {'hardest car':>26s} {'traffic':>8s} {'engines':>8s} {'slowed':>7s} {'MW avg':>7s} {'peak':>6s} {'grid':>6s} {'strip':>6s}"
        f" {'amps':>7s} {'drop%':>5s}")


def main(everything):
    os.makedirs(OUT, exist_ok=True)
    cars = traffic.day(6000, 1); cars = (cars, traffic.drag_codes(cars))
    mids, conns = strips()[0], grid()
    text, res = [], {}

    def say(x=""):
        text.append(x); print(x, flush=True)

    def do(name, **k):
        k.setdefault("cars", cars)
        r, loads, feed = run(keep_loads=True, **k)
        r["feeder_amps"], r["volts_lost_pct"], r["feeder_loss_mw"] = feeder(loads, feed, k.get("way", "two"))
        res[name] = r
        say(line(name, r) + f" {r['feeder_amps']:7,d} {r['volts_lost_pct']:5.1f}")
        return r

    say("A JANUARY DAY ON I-71, 6,000 BOXES A DAY, ENGINES OFF")
    say("hardest car: lowest battery level of any car, full solo test cars included. traffic: the same for the ordinary traffic.")
    say("engines: cars whose battery fell to 10%, so the engine had to start. slowed: cars that held 35 mph for a while to save power.")
    say(HEAD)
    good = [do(f"{c.day_name(d)}, {w}, all on", day=d) for d, w in ((ORDINARY, "middling day"), (COLDEST, "coldest day"), (WINDIEST, "hardest day"))]
    do("a mild day, for the yearly sums, all on", day=MILD)
    dark = (7.9, 7.9 + 1 / 6)
    grid_out, strip_out, cuts = [], [], []
    for w, d in (("hardest", WINDIEST), ("coldest", COLDEST)) if everything else (("hardest", WINDIEST),):
        for i in range(len(conns)) if everything else [WORST_GRID]:
            grid_out.append(do(f"{w} day, grid connection at mile {conns[i]:.0f} out", day=d, dead_grid=(i,), dark=dark))
        for i in range(len(mids)) if everything else [WORST_STRIP]:
            strip_out.append(do(f"{w} day, strip {i + 1} (mile {mids[i]:.0f}) dead all day", day=d, dead_strips=(i,)))
        for i in range(len(conns) - 1) if everything else [WORST_CUT]:
            cuts.append(do(f"{w} day, one cable cut at mile {conns[i]:.0f}, all day", day=d, cut=i))
    cold = [do("superconducting line, coldest day, all on", day=COLDEST, way="cold")]
    which = range(len(conns)) if everything else [WORST_GRID]
    cold_out = [do(f"superconducting line, coldest day, mile {conns[i]:.0f} out", day=COLDEST, dead_grid=(i,), way="cold") for i in which]
    cooler = [do("superconducting line, coldest day, a cooling station out", day=COLDEST, way="cold", grid_mw=COLD_AMPS_WARM * SC_VOLTS / 1e6)]
    if everything:
        do("today's battery, 30 kWh and 100 kW, middling day", day=ORDINARY, kwh=30, kw=100)
        do("battery of 45 kWh, hardest day", day=WINDIEST, kwh=45)
        do("strip stations of 4 MW, coldest day", day=COLDEST, station_mw=4)
        more = traffic.day(15000, 2); more = (more, traffic.drag_codes(more))
        do("15,000 boxes a day, 8 MW stations, coldest day", day=COLDEST, boxes=15000, station_mw=8, grid_mw=60, cars=more)

    def verdict(name, runs):
        ok = all(r["engine_starts"] == 0 and r["lowest_level"] > P["engine_starts_at"] for r in runs)
        w = min(runs, key=lambda r: r["lowest_level"])
        say(f"PROOF  {name}: {ok}. Lowest battery {w['lowest_level']:.0%}, {sum(r['engine_starts'] for r in runs)} engine starts")
        return ok

    say()
    ok = [verdict("i71_engines_off, all day, three January days, everything on", good),
          verdict(f"{'any one' if everything else 'the worst'} grid connection out, 10 minutes of switching in the morning rush", grid_out),
          verdict(f"{'any one' if everything else 'the worst'} strip dead all day", strip_out),
          verdict(f"{'any' if everything else 'the worst'} stretch of one 34.5 kV cable cut all day", cuts),
          verdict("superconducting line, one grid connection out", cold + cold_out),
          verdict(f"superconducting line, one cooling station out (every connection held to {COLD_AMPS_WARM:,.0f} A)", cooler)]
    most = max(r["feeder_amps"] for r in good + grid_out + cuts), max(r["volts_lost_pct"] for r in good + grid_out + cuts)
    say(f"       34.5 kV cables: {most[0]} A at most, {AC_AMPS:.0f} allowed. {most[1]}% of the volts lost at worst. {max(r['feeder_loss_mw'] for r in good)} MW lost as heat on average")
    say(f"       all of it: {all(ok)}")
    name = "sim_all" if everything else "sim"
    json.dump(res, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    open(os.path.join(OUT, name + ".txt"), "w", encoding="utf-8").write("\n".join(text) + "\n")


if __name__ == "__main__":
    main("--all" in sys.argv)
