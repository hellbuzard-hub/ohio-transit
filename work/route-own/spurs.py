"""Picks the places for the rescue spurs: side tracks where a burning or broken car is pushed off the main line. One every 8 miles or less over the whole line, as far from houses as can be.
Run: python3 work/route-own/spurs.py       After line.py and review.py final, before price_own.py. Writes data/spurs.json. The least-cost pick over every tenth of a mile. What counts against a spot:
  each home within 1,640 ft (the space to clear round a battery fire, work/line-engineer/hazards.py) 10 points, each other building 2; a town, lake or park at its far end 300; a factory park, a port or an end of the line within 1,640 ft of its far end 300; a road, railroad or stream in the way 40 each;
  a bank or cut over 15 ft 60; where the main line is steeper than 1% at the switch (rule 5 in work/swarm-control/rules.md) it must be laid flat there: 10 for each $1 million that costs, found by solving the heights again over 2.5 miles each side. In the middle of I-71 the slope is fixed, so never there; 25 for a spot beside I-71 that is not one of the last build's. Weights: guesses."""
import shapely
from shapely.geometry import LineString
import price_own as PO
from price_own import *
from review import HP, HK
import hits
lon, lat, nn = (np.array(J[k]) for k in ("lon", "lat", "n")); XY = np.column_stack([lon * KX, lat * KY]); m_at = lambda x: float(np.interp(x, s, mile)); spot = lambda m: (float(np.interp(m, mile, lon)), float(np.interp(m, mile, lat)))
I71 = np.array(json.load(open(os.path.join(LE, "data", "i71_shape.json")))); HW = LineString(np.column_stack([I71[:, 1] * KX, I71[:, 2] * KY]))
def aside(m, off, ahead=0.0):
    """a spot off miles to the east (+) or west (-) of the line, ahead miles further north"""
    a, b = (np.array(spot(np.clip(m + ahead + q, 0, mile[-1]))) * [KX, KY] for q in (-.05, .05)); t = (b - a) / np.hypot(*(b - a)); p = (a + b) / 2 + off * np.array([t[1], -t[0]]); return p
def near(p, ft): d = shapely.distance(HP, shapely.Point(*p)) * 5280; return int((d[HK] <= ft).sum()), int((d[~HK] <= ft).sum())
def away(m): """+1 if I-71 lies to the west of the line here, so away from it is east"""; e, w_ = (HW.distance(shapely.Point(*aside(m, o))) for o in (.1, -.1)); return 1 if e >= w_ else -1
bad = shapely.union_all([g for _, _, g in hits.TOWNS] + [g for _, _, _, g in hits.LAKES] + [g for _, _, g in hits.PARKS]); shapely.prepare(bad)
RIV = (PIECES[0][1], PIECES[1][0]); MID = PIECES[2][1]          # the river bridge, and where the line goes into the middle of I-71
if __name__ == "__main__":
    PO.SPURS = []; WB = whole(C.V[1]); P8 = 8.0; NS, turn = J["north_shift"], sum(FARM_) / 2; x_ = np.arange(.5, 240, .1) + NS; at = np.r_[np.arange(.5, turn, .1), x_[(x_ > turn + .05) & (x_ < mile[-1] - .5)]];
    kd = kind[np.searchsorted(mile, at).clip(0, len(mile) - 1)]; H_ = np.concatenate([p["at"] for p in WB["P"]]); hh = np.concatenate([p["h"] for p in WB["P"]]); zz = np.concatenate([p["z"] for p in WB["P"]]); X_ = np.array([r["mile"] for r in WB["rows"] if r["fix"] != "closed"])
    MIDH = {"own": (H_, zz), "farm": (H_, zz), "middle": (np.array([m_at(x) for x in S[S > 213.4]]), H71[S > 213.4])}
    def tilt(m, k): """steepest slope of the main line at a switch, % (a tenth of a mile each side)"""; x, z = MIDH[k]; q = np.interp([m - .1, m, m + .1], x, z); return float(np.abs(np.diff(q)).max() / 5.28)
    LAST = np.r_[[7.4, 14.9, 22.9, 30.3, 38.2, 46.2, 54.2, 62.2, 69.0], np.array([127.8, 135.2, 143.1, 151.1, 158.5, 166.4, 173.2, 181.2, 197.2, 205.0, 211.7, 219.7]) + NS]          # the last build's spots outside the farmland part, all but the one at 189.2, which lay across the track from the Ashland and Medina park
    WORK = np.array([m_at(x) for x in STOPS.values()]); CLEAR = .5 + 1640 / 5280          # half the length of a factory park and the space to clear round a fire, miles
    def flat_cost(m):
        """$ million more for the line when it may slope 1% at most at a spur's switch here; the heights 2.5 miles away stay as they are"""
        i = int(np.abs(H_ - m).argmin()); lo = hi = i
        while lo > 0 and i - lo < 25 and H_[lo] - H_[lo - 1] < .15: lo -= 1
        while hi < len(H_) - 1 and hi - i < 25 and H_[hi + 1] - H_[hi] < .15: hi += 1
        PO.SPURS = []; q = H_[lo:hi + 1]; c0 = heights(q, C.V[1], zz[lo], zz[hi])["cost"]; PO.SPURS = [m]; c1 = heights(q, C.V[1], zz[lo], zz[hi])["cost"]; PO.SPURS = []; return max(0.0, C.all_in(c1 - c0, C.V[1], False) / 1e6)
    def spur_cost(m, k):
        side = away(m) if k != "farm" else None; best = None
        for sd in ((side,) if side else (1, -1)):
            p = aside(m, sd * .075 if k != "middle" else 0, .33 if k != "middle" else 0); h_, o_ = near(p, 1640); w = 10 * h_ + 2 * o_
            if tilt(m, k) > 1.0: w += 2000 if k == "middle" else 10 * flat_cost(m)           # a switch sits on 1% or less. On our own land price_own.py lays the line flat there; in the highway the heights are fixed
            if k != "middle": u = (H_ >= m - .05) & (H_ <= m + .4); w += (60 if np.abs(hh[u]).max(initial=0) > 15 else 0) + (40 if u.sum() > 1 and abs(np.diff(zz[u])).max() / 528 > .012 else 0)
            if k != "middle": w += 40 * int(((X_ > m - .03) & (X_ < m + .36)).sum()) + (300 if shapely.intersects_xy(bad, *p) else 0) + (300 if np.abs(WORK - m - .33).min() < CLEAR else 0)
            else: w += 1000 * (min(abs(m - m_at(x - 26.5 if x < 94.8 else x - 139.2 + 134.8)) for x in (220.29, 222.36, 224.44, 225.24, 227.67, 228.7, 231.28)) < .25)
            if k != "farm" and np.abs(LAST - m).min() > .02: w += 25
            if best is None or w < best[0]: best = (w, sd, h_, o_, p)
        return best
    cand = [(m, k, spur_cost(m, k)) for m, k in zip(at, kd) if k != "river" and not (k == "own" and RIV[0] - .45 < m < RIV[1] + .1) and m < mile[-1] - .5]; cm = np.array([q[0] for q in cand]); cw = np.array([q[2][0] for q in cand], float); N = 29; f_ = np.where(cm <= P8, cw, 1e9); back = []
    for i in range(1, N):
        g_ = np.full(len(cm), 1e9); b_ = np.zeros(len(cm), int)
        for j in range(len(cm)):
            lo = np.searchsorted(cm, cm[j] - P8 - 1e-9)
            if lo < j: u = lo + int(f_[lo:j].argmin()); g_[j] = f_[u] + cw[j]; b_[j] = u
        f_ = g_; back.append(b_)
    last = np.where(cm >= mile[-1] - P8, f_, 1e9); j = int(last.argmin()); pick = [j]
    for b_ in back[::-1]: j = int(b_[j]); pick.append(j)
    pick = pick[::-1]; SP = [dict(mile=round(float(cm[j]), 3), kind=cand[j][1], side="east" if cand[j][2][1] > 0 else "west", homes=cand[j][2][2], other=cand[j][2][3], end=[round(cand[j][2][4][0] / KX, 5), round(cand[j][2][4][1] / KY, 5)]) for j in pick]; gaps = np.diff([0] + [q["mile"] for q in SP] + [mile[-1]])
    json.dump(dict(spurs=SP, gaps=[round(float(g), 1) for g in gaps]), open(D("spurs.json"), "w"), indent=0); print("spurs at", [(round(q["mile"], 1), q["kind"][0], q["homes"]) for q in SP], "\n  widest gap", round(float(gaps.max()), 2), "| homes within 1,640 ft in all", sum(q["homes"] for q in SP), "| worst", max(q["homes"] for q in SP), "| on own land and steeper than 1% before price_own.py flattens it:", [q["mile"] for q in SP if q["kind"] != "middle" and tilt(q["mile"], q["kind"]) > 1.0], "| nearest a park, a port or an end, far end, miles:", round(min(float(np.abs(WORK - q["mile"] - .33).min()) for q in SP if q["kind"] != "middle"), 2))
