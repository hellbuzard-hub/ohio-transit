"""Writes profile_own.csv: the height of the rail along the whole new line, one row every tenth of a route mile, south end to north end, in the layout of work/traffic-own/own_grade.csv,
so it can stand in for that file (2,271 rows, the first six columns are i71_grade.csv's). Then it tries the file on the traffic rule. Run: python3 work/route-own/heights_own.py       After price_own.py.
  mile        the sheet's route mile, 0 by Mason to 227 by North Royalton, so every stop keeps its mile
  step_ft     the real length from this row to the next; added up they give the true miles from the south end (227.6)
  height_ft   the top of the rail. Own land and the farmland part: price_own.py's cheapest line. River bridge: the old plan's, as high as I-71. Last 13 miles: 7 in over I-71's lanes
              Both I-71 parts are 29 ft higher than in i71_grade.csv, which lies that much too low (price_own.py, LOW)
  ground_ft   the ground as the US Geological Survey measured it, also under the river bridge (own_grade.csv repeats the rail there)
The seven dips under the old bridges near Cleveland are NOT in it: bridges_own.csv has their depth."""
import types
from price_own import *
FT_M, COLS = 3.28084, ["mile", "lon", "lat", "height_m", "grade_pct", "heading_deg", "height_ft", "ground_ft", "step_ft", "part"]
NAMES = {"own": "own land", "river": "river bridge", "farm": "farmland round Columbus", "middle": "in the middle, near Cleveland"}
def profile():
    lon, lat = (np.array(J[k]) for k in ("lon", "lat")); up = np.maximum.accumulate(s) + np.arange(len(s)) * 1e-9; m = np.interp(S, up, mile); m[0], m[-1] = 0.0, mile[-1]          # true mile of every tenth of a route mile
    w = whole(C.V[1]); at, z = (np.concatenate([p[k] for p in w["P"]]) for k in ("at", "z")); knd = kind[np.searchsorted(mile, m).clip(0, len(mile) - 1)]
    top = w["P"][-1]["z"][-1]          # on the flyover, 23.4 ft over the lanes; from there it comes down inside the middle at 2%
    rail = np.where((knd == "own") | (knd == "farm"), np.interp(m, at, z), np.where(knd == "middle", np.maximum(H71 + 7 / 12, top - GRADE * 5280 * (m - RUNS[-1][1])), H71)); ground = np.interp(m, gm, gf)
    step = np.append(np.diff(m) * 5280, 528.0); x, y = np.interp(m, mile, lon), np.interp(m, mile, lat); slope = np.append(np.diff(rail) / step[:-1], 0); head = np.degrees(np.arctan2(np.gradient(x) * math.cos(math.radians(LAT)), np.gradient(y))) % 360
    return dict(mile=S, true=m, lon=x, lat=y, rail=rail, ground=ground, step=step, slope=slope, head=head, kind=knd)
def write(q, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(COLS)
        for i in range(len(q["mile"])): w.writerow([f"{q['mile'][i]:.1f}", f"{q['lon'][i]:.6f}", f"{q['lat'][i]:.6f}", f"{q['rail'][i] / FT_M:.3f}", f"{100 * q['slope'][i]:.3f}", f"{q['head'][i]:.0f}", f"{q['rail'][i]:.2f}", f"{q['ground'][i]:.1f}", f"{q['step'][i]:.0f}", NAMES[q["kind"][i]]])
def rule(path):
    """work/traffic-own/rules.py's own functions on this file instead of own_grade.csv: only the part above its main, nothing written"""
    d = os.path.join(W, "traffic-own"); src = open(os.path.join(d, "rules.py"), encoding="utf-8").read().split('if __name__ == "__main__":')[0]; a = 'os.path.join(ME, "own_grade.csv")'; assert a in src
    g = {"__name__": "rules_on_my_file", "__file__": os.path.join(d, "rules.py")}; exec(compile(src.replace(a, repr(path)), "rules.py, in memory", "exec"), g); g["use"](g["NEWS"]); return g
if __name__ == "__main__":
    q = profile(); out = os.path.join(H, "profile_own.csv"); write(q, out); first = list(csv.DictReader(open(os.path.join(W, "traffic-own", "own_grade.csv"), encoding="utf-8"))); mine = list(csv.DictReader(open(out, encoding="utf-8"))); assert list(first[0]) == list(mine[0]) == COLS and len(first) == len(mine) == 2271 and [r["mile"] for r in first] == [r["mile"] for r in mine] and {r["part"] for r in first} == {r["part"] for r in mine}
    R_ = dict(rows=len(mine), true_miles=round(float(q["step"][:-1].sum() / 5280), 2), steepest_pct={}, climb_ft=dict(north=round(float(np.maximum(np.diff(q["rail"]), 0).sum())), south=round(float(np.maximum(-np.diff(q["rail"]), 0).sum()))), stops_pct={})
    for k, nm in NAMES.items(): i = np.flatnonzero(q["kind"] == k); j = i[np.abs(q["slope"][i]).argmax()]; R_["steepest_pct"][nm] = [round(float(100 * abs(q["slope"][j])), 2), float(q["mile"][j])]
    for nm, x in STOPS.items(): k = round(x * 10); R_["stops_pct"][nm] = round(float(100 * np.abs(q["slope"][max(0, k - 3):k + 3]).max()), 2)          # the same window as own_profile.py: three steps each side
    for nm, path in (("first sketch", os.path.join(W, "traffic-own", "own_grade.csv")), ("this route", out)):
        g = rule(path); t = g["tracks"](False); wet = g["wet_minutes"](g["NEWS"]); T = g["T"]; R_[nm] = dict(slow_spots=g["spots"](), worst_gap_s=max(v["gap_s"] for v in t.values()), nose_to_nose_s=round(float(max(T.ROOM[x, False][0][0].max() for x in (1, -1))), 1), by_part=g["worst_by_part"](), wet_minutes=[wet["north"], wet["south"]], kwh_a_mile_full=g["both"](g["NEWS"])["kwh_a_mile"], climb_ft=round(float(np.maximum(np.diff(g["NEWZ"]), 0).sum())))
    # the same with the track dug down under the seven old bridges: the row nearest each one lowered by the whole dip (a dip is 2% down, 2% up and about 600 to 700 ft long, shorter than two rows, so this is on the safe side)
    dug = {k: np.array(x) for k, x in q.items()}; digs = [(to_route(b["i71_mile"]), b["dig_ft"]) for b in json.load(open(D("tests.json")))["stay"]]
    for x, d in digs: dug["rail"][round(x * 10)] -= d
    dug["slope"] = np.append(np.diff(dug["rail"]) / dug["step"][:-1], 0); tmp = os.path.join(H, "data", "dug_tmp.csv"); write(dug, tmp); g = rule(tmp); T = g["T"]; os.remove(tmp); R_["with the seven dips"] = dict(rows=[(round(x, 2), d) for x, d in digs], slow_spots=g["spots"](), nose_to_nose_s=round(float(max(T.ROOM[x, False][0][0].max() for x in (1, -1))), 1), steepest_step_pct_near_a_dip=round(float(max(100 * np.abs(dug["slope"][round(x * 10) - 1:round(x * 10) + 1]).max() for x, _ in digs)), 1))
    json.dump(R_, open(D("heights_check.json"), "w"), indent=1); [print(f"{k}: {v}") for k, v in R_.items()]
