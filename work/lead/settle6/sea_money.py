"""The line from Columbus to Port Newark, on the same 60,000 draws as all the project's other money. work/sea-line/sea.py gives the route, the prices and who could ride; its own sums use the single
likeliest guesses, and those are too kind when costs are lopsided. Run: python3 work/lead/settle6/sea_money.py      Writes sea_money.json."""
import json
from model import *
S = json.load(open(os.path.join(W, "sea-line", "sea.json"), encoding="utf-8")); V = S["routes"]["nj_i70_i76_i78"]; m = V["money"]; MI, RD = V["miles"], V["road_miles"]; hours = (V["car"]["hours_east"] + V["car"]["hours_west"]) / 2
rng = np.random.default_rng(6); tri = lambda a, b, c_: rng.triangular(a, b, c_, len(np.ravel(D["rate"])))
def far(P, miles=MI, road=RD, hrs=hours):
    """A box from end to end: the truck, and our running cost with a port at both ends."""
    like = P is K; pick = (lambda a, b, c_: np.array([float(b)])) if like else tri
    t_ = road / (1 - pick(.10, .17, .30)) * P["truck_mile"] + P["truck_dwell"]                                          # long trips find a load home far more often than short ones: 17%, the national average; range guess
    use, wait = pick(.60, .80, .90), pick(3, 4, 6); year = 300 * 24 * use / (hrs + wait) * miles                          # car-miles a car a year: work/sea-line, guess
    price = P["car_with_engine"] - P["engine_out"] + P["battery_in"]; kwh = P["kwh_mile"] * V["car"]["kwh_mile_full"] / 2.0 * 2.0 / 1.68
    mile = price * crf(P["rate"], P["car_years"]) / year + P["car_repairs"] + kwh * P["kwh_price"] + P["insurance"]; b = swarm(10000, P); port = b["ports"] + b["parts"]["ports, running"]
    return t_, mile * miles * (1 + pick(.05, .08, .15)) + port
def must(P, tot=m["total_musd"], power=m["power_musd"], miles=MI, build_yr=0):
    """Dollars a year. control_mile already holds the rescue crews (counted twice before audit 3). build_yr: years of interest while it is built, as model.py does for I-71."""
    like = P is K; o = spread(tot, like) * 1e6 * (1 + P["rate"]) ** (build_yr / 2); return o * crf(P["rate"], 40) + (P["track_upkeep"] + P["control_mile"]) * miles + P["power_upkeep"] * spread(power, like) * 1e6
if __name__ == "__main__":
    OUT = {}
    def say(n, z, like=None): v = [min(x, 1e6) for x in q(z)]; OUT[n] = [round(x) for x in v] + ([round(like)] if like is not None else []); print(f"  {n:64s} {v[1]:10,.0f}  ({v[0]:,.0f} to {v[2]:,.0f})" + (f"   likeliest guess {like:,.0f}" if like is not None else ""))
    Tr, Us = far(D); Tk, Uk = far(K); N, Nk = must(D), must(K); one = lambda z: float(np.ravel(z)[0])
    say("bill, $ million, track, power, stops, rescue", spread(m["total_musd"], False), m["total_musd"][1]); say("must earn, $ million a year", N / 1e6, one(Nk) / 1e6)
    say("truck, end to end, $", Tr, one(Tk)); say("ours, running and ports, $", Us, one(Uk)); gain = Tr - Us; need = np.where(gain > 0, N / 300 / np.maximum(gain, 1e-9), 1e9); say("boxes a day, end to end, to match the truck", need, one(Nk / 300 / (Tk - Uk)))
    N4 = must(D, build_yr=4); say("  the same, with four years of interest while it is built", np.where(gain > 0, N4 / 300 / np.maximum(gain, 1e-9), 1e9))
    for off in (.25,): g2 = gain - off * Tr; say(f"boxes a day if the shipper keeps {off:.0%}", np.where(g2 > 0, N / 300 / np.maximum(g2, 1e-9), 1e9))
    for v in (1000, 5000, 10000): say(f"all in, a box at {v:,} a day, $", Us + N / 300 / v, one(Uk + Nk / 300 / v))
    OUT["chance 5,000 a day pays"] = float((need <= 5000).mean()); print(f"  chance that 5,000 a day end to end pays it back: {(need <= 5000).mean():.0%}")
    OUT["miles"] = MI; OUT["hours"] = hours; json.dump(OUT, open(os.path.join(H, "sea_money.json"), "w"), indent=1)
