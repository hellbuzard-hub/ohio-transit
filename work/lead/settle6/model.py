"""What one box leaves over for the line, for any trip: the truck's own cost for the road miles, less our cost for the line miles, before a dollar goes to track.
The money engineer's model with the wave 3 fixes, on the same 60,000 draws as money5.py. Used by flows.py here.
Paying the line back means the boxes together save, over trucks, as much as the line costs. If shippers keep part of that saving, it takes more boxes."""
import contextlib, io, os, sys
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "..", "..")); sys.path.insert(0, os.path.join(W, "lead", "money5"))
keep = os.getcwd()
with contextlib.redirect_stdout(io.StringIO()): import money5 as M
os.chdir(keep); np, D, K, crf, swarm, truck, spread, vol, g = M.np, M.D, M.K, M.crf, M.swarm, M.truck, M.spread, M.vol, M.g
mid = lambda z: float(np.median(z)); q = M.q; LONG_CAR, LONG_STAND = (400000 + 14600) / 400000, 510000 / 470000                # the 53 ft car and stand: work/car-engineer/long53/report.md
def ours(L, P=D, long=False):
    """Our cost of one box over L line miles with a port at both doors, without the line and its upkeep."""
    b = swarm(6000, P, "I-71", line=L); p = dict(b["parts"]); 
    if long: p["cars"] = p["cars"] * LONG_CAR; p["power"] = p["power"] * 33254 / 31484
    return sum(z for n, z in p.items() if "upkeep" not in n) + b["ports"] * (LONG_STAND if long else 1)
PL = M.PL; far = lambda P=D: P["far_truck"] - PL.TAIL_MI * (ours(200, P) - ours(100, P)) / 100      # what a box to or from Cleveland costs more because its yard stands 7.6 miles before the Turnpike: the truck's extra miles less our own
def left(L, R, legs=0, P=D, long=False, leg="leg_yard", cle=0): return truck(R, P)["own"] - ours(L, P, long) - legs * P[leg] - (cle * far(P) if cle else 0)      # cle: ends in Cleveland a box
def need71(P=D, build_yr=0.0, rise=0.0, grant=0.0):
    """Dollars a year that I-71 must earn: 5% over 40 years, plus upkeep and the control room. grant: the share of the building bill that Washington gives and nobody pays back."""
    like = P is K; mi = PL.FIRST_MI; st = spread([vol(10000)["station"] * k for k in (.35, 1, 2.2)], like) * 1e6 * mi / PL.WAS_MI; c40 = crf((1 + P["rate"]) / (1 + rise) - 1, 40); o = spread(g["ONCE71"], like) * 1e6 * (1 - grant) * (1 + P["rate"]) ** (build_yr / 2); pw = spread(g["POW71"], like) * 1e6 + st
    return (P["track_upkeep"] + P["control_mile"]) * mi + P["power_upkeep"] * pw + (o + st) * c40
if __name__ == "__main__":
    N = need71(); say = lambda n, z, f="{:,.0f}": print(f"  {n:70s} {f.format(q(z)[1])}  ({f.format(q(z)[0])} to {f.format(q(z)[2])})")
    say("I-71 must earn, $ million a year", N / 1e6); G = left(135.1, 121.7); say("left over from an average box, a port at both doors, $", G); say("boxes a day", N / 300 / G)
    _s = swarm(6000, D, "I-71"); e = _s["ends"]; Gy = left(135.1, 121.7, e, cle=_s["cle"]); say("left over with swap yards at the city ends, $", Gy); say("boxes a day", N / 300 / np.maximum(Gy, 1e-9)); print("  city ends a trip, on average", e)
    print("  and if the shipper keeps part of the truck's price")
    for off in (.1, .25):
        for nm, z in (("a port at both doors", G), ("swap yards", Gy)): w = z - off * truck(121.7, D)["own"]; say(f"{off:.0%} off for the shipper, {nm}: boxes a day", N / 300 / np.where(w > 0, w, np.nan) if (w > 0).all() else np.where(w > 0, N / 300 / np.maximum(w, 1e-9), 1e9))
