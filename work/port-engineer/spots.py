"""Slide port: how many machines and stands Ohio needs, and what a shared public port can handle.
Run: python3 work/port-engineer/spots.py   (reads the day's boxes from spec/numbers.json, changes nothing there)
"""
import json
import os
import random

from design import HERE, PITCH, high, likely, low, tri

SPEC = os.path.join(HERE, "..", "..", "spec", "numbers.json")
RUSH = (2.0, 2.5, 3.0)            # busiest hours against the average hour. The lead asked for 2.5; spread is a guess
MOVES = (2, 3, 4)                 # port moves for each loaded box: 2 if every box is refilled where it was emptied, 4 if never. Guess
MACHINE_MIN = (1.9, 2.3, 3.0)     # machine minutes for one move and getting back (timing.py: 1.6 min of work, plus rolling)
MACHINE_USE = 0.6                 # never plan a machine busier than this, so bunched cars do not wait
STAND_USE = 0.85                  # a few stands are always empty, waiting for the next box
PER_ROW = (4, 8, 12)              # stands one machine serves


def boxes():
    d = json.load(open(SPEC, encoding="utf-8"))
    found = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "boxes_per_day" and isinstance(v, dict):
                    found.append(float(v["value"]))
                walk(v)
    walk(d)
    return found[0]


def need(per_day, rush, moves, fill, wait, mmin):
    """Statewide: stands boxes sit on, machines if every one could be pooled, and places for cars to stand."""
    hour = per_day / 24 * rush
    stands = hour * 2 * (fill + wait) / STAND_USE        # each loaded box sits twice: once being filled, once being emptied
    machines = hour * moves * mmin / 60 / MACHINE_USE
    car_places = hour * moves * 2.0 / 60 / MACHINE_USE   # a car is tied up about 2 minutes for each box moved
    return stands, machines, car_places


def spread(rows, k):
    v = sorted(r[k] for r in rows)
    return v[len(v) // 10], v[len(v) // 2], v[len(v) * 9 // 10]


def public_port(stands=6, truck_places=2, hours=16, fill=None):
    """One siding, one machine. Boxes for small shops sit longer because pallets come by van."""
    fill = 3.0 if fill is None else fill
    by_stands = stands * hours * STAND_USE / (fill + likely("wait_hours"))
    by_trucks = truck_places * hours * 60 * 0.5 / 15     # a truck holds a place 15 min, half the places in use. Guess
    by_machine = hours * 60 / likely_mm() * MACHINE_USE / 2     # two moves for each box: in and out
    return by_stands, by_trucks, min(by_stands + by_trucks, by_machine), by_machine


def likely_mm(): return MACHINE_MIN[1]


def main(n=20000):
    per_day = boxes()
    rng = random.Random(5)
    t = lambda r: rng.triangular(r[0], r[2], r[1])
    rows = [need(per_day, t(RUSH), t(MOVES), tri("fill_hours", rng), tri("wait_hours", rng), t(MACHINE_MIN)) for _ in range(n)]
    st, mc, cp = (spread(rows, k) for k in range(3))
    mid = need(per_day, RUSH[1], MOVES[1], likely("fill_hours"), likely("wait_hours"), MACHINE_MIN[1])
    machines_real = [s / p for s, p in zip(st, (PER_ROW[2], PER_ROW[1], PER_ROW[0]))]
    print(f"OHIO, {per_day:,.0f} loaded boxes a day, busy hours {RUSH[1]} times the average")
    print(f"  Old way of counting, 12 min a car at a spot, 60% busy: {2 * per_day / 24 * RUSH[1] / (60 / 12 * 0.6):,.0f} loading spots")
    print(f"  A box sits about {likely('fill_hours') + likely('wait_hours'):.1f} h while people fill or empty it. A car is tied up about 2 min.")
    print("                                            low    likely      high")
    print(f"  Stands for boxes to sit on             {st[0]:7,.0f} {st[1]:9,.0f} {st[2]:9,.0f}   (at the likely numbers alone: {mid[0]:,.0f})")
    print(f"  Machines, if each serves 12, 8 or 4    {machines_real[0]:7,.0f} {machines_real[1]:9,.0f} {machines_real[2]:9,.0f}")
    print(f"  Machines the moves alone would need    {mc[0]:7,.0f} {mc[1]:9,.0f} {mc[2]:9,.0f}")
    print(f"  Places for cars to stand               {cp[0]:7,.0f} {cp[1]:9,.0f} {cp[2]:9,.0f}")
    busy = PER_ROW[1] / (likely("fill_hours") + likely("wait_hours")) * 2 * MACHINE_MIN[1] / 60
    print(f"  One machine with {PER_ROW[1]} stands is busy {busy * 100:.0f}% of the time. Its row is {PER_ROW[1] * PITCH / 12:,.0f} ft long")
    print("  So the wait is what costs money. An hour less at the stand saves "
          f"{(mid[0] - need(per_day, RUSH[1], MOVES[1], likely('fill_hours') - 1, likely('wait_hours'), MACHINE_MIN[1])[0]):,.0f} stands.")
    print("\nA SHARED PUBLIC PORT: one siding, one machine, 6 stands with landings for vans and pickups, 2 truck places at the end, open 16 h")
    a, b, tot, m = public_port()
    print(f"  Small shops loading by van, 3 h a box: {a:.0f} boxes a day. Trucks picking up a box: {b:.0f} a day")
    print(f"  About {tot:.0f} boxes a day in all. The machine could do {m:.0f}, so stands set the limit, not the machine")
    out = dict(stands=dict(low=st[0], likely=st[1], high=st[2]), machines=dict(low=machines_real[0], likely=machines_real[1], high=machines_real[2]),
               car_places=dict(low=cp[0], likely=cp[1], high=cp[2]), public_port_boxes_per_day=tot, row_ft=PER_ROW[1] * PITCH / 12, machine_busy=busy)
    json.dump(out, open(os.path.join(HERE, "spots_result.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
