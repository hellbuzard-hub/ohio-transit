"""The city ends, passing tracks on the state's single track, stands, and where empties go. Saves ends.json.  python3 ends.py"""
import json, math
from run import many, SHOP
R = json.load(open("results.json")); out = {}; hub = [h[0] for h in R["6000"]["hubs"]]
END = {"Cleveland": (4.4, 3), "Cincinnati": (11.9, 7)}
print("THE CITY ENDS. Minutes from the last port on our line to the city hub, one box")
for c, (mi, leg) in END.items():
    trk = mi * 1.25; run = trk / 20 * 60       # existing track wanders 25% more than I-71 and is slow: 20 mph. Both guesses
    row = {"borrowed track, clear": run, "own line at 45 mph": mi / 45 * 60, "truck": 5 + 30 + mi * 1.18 / 35 * 60}  # slide off 5 min, wait for a truck 30 (guess), 35 mph (guess)
    print(f"  {c}, {mi} miles:", ", ".join(f"{k} {v:.0f}" for k, v in row.items())); out[c] = row
    for n in ("named 92", "1000", "6000", "15000"):
        cars = max(l[3] for l in R[n]["legs"] if l[0] == leg); peak = cars / 24 * 2.5; string = max(1.5, R[n]["string"][1]); sl = (15 + string * 43.67 / (20 * 1.467)) / 60
        best = None                            # one track, taking turns each way. Shortest turn that clears the rush; the wait it costs
        for tracks, sec in ((1, run), (3, run / 3)):
            for C in range(int(2 * sec) + 4, 1200, 2):
                green = C / 2 - sec
                if green > 0 and green / sl * string >= peak * C / 60: best = (tracks, C, (C - green) ** 2 / (2 * C)); break
            else: best = (tracks, 0, float("nan"))
            print(f"    {n:8s} {cars:5.0f} cars a day each way, " + ("one track, no passing place" if tracks == 1 else "two passing places") + f": average wait {best[2] * (1 if tracks == 1 else 2):.0f} min"); out[f"{c} {n} {tracks}"] = best
print("\nSTATE'S SINGLE TRACK, Columbus to Mingo Junction, 147 miles: passing tracks so strings each way never wait long (a meet every half gap)")
for n in ("1000", "6000", "15000"):
    tot = 0
    for leg, mi in ((17, 33), (18, 36), (19, 33), (20, 45)):
        q = max(l[3] for l in R[n]["legs"] if l[0] == leg) / 24 * 2.5 / R[n]["string"][1]; tot += max(1, math.ceil(mi * 2 * q / 45))
    print(f"  {n}: {tot} passing tracks, one every {147 / tot:.1f} miles"); out["passing " + n] = tot
print("\nLONGER WAIT AT THE ENDS, 45 min instead of 10, 6,000 a day:")
for w in (10, 45):
    rs = many([dict(boxes=6000, days=4, fleet=f, slot=10, LINKWAIT=w) for f in range(1700, 3000, 100)]); r = next(r for r in rs if r["within_hour"] >= .99); print(f"  wait {w}: {r['fleet']} working cars for 99% on time, {r['fleet'] / SHOP:.0f} in all, {r['hours']:.2f} h a box")
print("\nSTANDS (2 h a box at each end, 85% used) with 6,000 a day, and empty flow")
rs = {n: many([dict(boxes=b, days=4, fleet=f, slot=10, **({"named": 1} if n[0] == "n" else {}))])[0] for n, b, f in (("named 92", 92.3, 48), ("1000", 1000, 440), ("6000", 6000, 2100), ("15000", 15000, 5000))}
for n, r in rs.items(): print(f"  {n}: stands {r['stands_by_hub'] / .85:.0f}, empty miles {r['empty'] * 100:.0f}% of loaded, drag {r['drag']:.2f}, locked {r['locked']:.2f}, string {r['string']:.1f}, cars {r['fleet'] / SHOP:.0f}, on time {r['within_hour']:.3f}"); out["stands " + n] = r["stands_by_hub"] / .85; out["groups " + n] = {k: r[k] for k in ("empty", "drag", "locked", "string", "i71", "within_hour", "hours")}
H = rs["6000"]["hubs"]; net = sorted(((h[1] - h[2]), h[0], h[3]) for h in H)
print("  ends the day with spare cars and boxes:", [(n, round(-x)) for x, n, _ in net[:4]], " short:", [(n, round(x)) for x, n, _ in net[-6:]], " to move a day:", round(sum(x for x, *_ in net if x > 0)))
print("  most stands:", sorted([(round(h[3] / .85), h[0]) for h in H], reverse=True)[:5])
L = {(l[1], l[2]): l[3] for l in rs["6000"]["legs"]}
print("  port cars an hour, busiest hour:", [(h[0], round(max(h[1], h[2]) / 24 * 2.5), "in or out") for h in H if h[1] > 400])
json.dump(out, open("ends.json", "w"), indent=1)
