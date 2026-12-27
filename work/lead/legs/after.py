"""What the change from the loop to two branches does to a few small sums that only the words use. The eleventh audit (work/auditor/audit11/report.md, findings 1, 4 and 10) found them still counted for the loop.
  1. FREIGHT IN SIGHT. The loose count took every load that could ride: 92 named, 1,240 that move today, 1,762 from the big plants. It was made for the loop's towns. How many still have our track at both ends, and of those, how many go for less than a truck costs? Same towns, same miles and same money as the strict list (net.py, settle6/total.py).
  2. THE TRUCKS ON I-71. How big a share of them 10,000 boxes a day would be.
  3. CAR MILES A YEAR, for fires, and what an unfenced line would do, by the safety helper's own sums (work/break-safety/safety_sums.py).
Run: python3 work/lead/legs/after.py     Writes after.json. A few seconds."""
import contextlib, io, json, os, sys
sys.dont_write_bytecode = True; HA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HA, "..", "settle6"))
with contextlib.redirect_stdout(io.StringIO()): from total import *
JA = lambda *p: json.load(open(os.path.join(HA, "..", "..", *p), encoding="utf-8")); MEGA_ = JA("lead", "mega2.json"); PAT = JA("lead", "legs", "nets", "plan_10000.json"); LOAD = JA("lead", "legs", "plan_load.json")["10000"]; WAS_L = JA("lead", "ten", "load.json"); d_ = NT.ways(); OUT_ = {}
# ---- 1. freight in sight
def spread_out(home=None, long=False):
    """of boxes spread over the towns as the traffic model spreads them: the share with our track at both ends, and the share that also beats a truck"""
    track = ride = BOTH_ENDS if home is None else 0.0
    for (a, b), w in NT.pattern(home).items():
        if home is None and {a, b} <= NT.FIRST_TOWNS or {a, b} & NT.NOBILL: continue
        q = dict(a=a, b=b, road=NT.road(a, b), kind="ordinary", long=long); track += w * (way(q, d_) is not None); ride += w * (rides(q, d_) is not None)
    return track, ride
def listed(group):
    ws = [w for w in WANT if w["group"] == group]
    base = sum(f.n[1] for f in F if f.group == group and f.first and not f.branch); alls = base + sum(w["n"][1] for w in ws); return alls, base + sum(w["n"][1] for w in ws if way(w, d_) is not None), base + sum(w["n"][1] for w in ws if rides(w, d_) is not None)
rows_ = {k: listed(k) for k in ("Shippers we can name", "The steel mill", "The chip plants", "Whirlpool, washers")}; WHIRL = MEGA_["washer_boxes"]["53 ft"] + MEGA_["washer_in"] + MEGA_["motor_boxes"] + MEGA_["goods_boxes"][1]; REST = WHIRL - rows_["Whirlpool, washers"][0]
for name_, n_, home, long in (("Freight that moves today", TODAY[1], None, False), ("Amazon", MEGA_["amazon_boxes"][1], None, True), ("Whirlpool, everything else", REST, "Clyde", True)): t_, r__ = spread_out(home, long); rows_[name_] = (n_, n_ * t_, n_ * r__)
tot_ = [sum(v[i] for v in rows_.values()) for i in range(3)]; OUT_["freight in sight"] = {k: [round(x) for x in v] for k, v in rows_.items()}; OUT_["freight in sight, all"] = dict(could_ride_on_the_loop=round(tot_[0]), track_at_both_ends=round(tot_[1]), beats_a_truck_too=round(tot_[2])); OUT_["of the freight that moves today"] = [round(v * rows_["Freight that moves today"][2] / TODAY[1]) for v in TODAY]
print(f"{'FREIGHT IN SIGHT, boxes a day':36s}{'counted':>9s}{'track':>8s}{'rides':>8s}"); [print(f"  {k:34s}{a:9.0f}{b:8.0f}{c_:8.0f}") for k, (a, b, c_) in list(rows_.items()) + [("all of it", tot_)]]
# ---- 2. the trucks on I-71: 15,462 a day both ways between Clinton and Wayne County, the state's own count (work/inventor/report.md)
TR71 = 15462; on71 = PAT["boxes"] * PAT["line_mi"] * PAT["on_the_first_line"] / N_["i71_mi"]["value"]; FITS_ = .70 * .60; OUT_["trucks on I-71"] = dict(trucks_a_day=TR71, boxes_on_an_average_mile=round(on71), share=round(on71 / TR71, 3), of_those_whose_goods_fit_a_box=round(on71 / TR71 / FITS_, 2), why="70% haul goods, 60% of those fit a box: guesses, work/inventor/ideas.py")
kept = PAT["share_of_the_old_pattern_that_rides"]; OUT_["10,000 a day"] = dict(trips_that_kept_their_track=round(1e4 * kept), filled_up_by=PAT["scaled_up_by"], why="the loop plan's 10,000 trips a day, less those that lost their track or no longer beat a truck; the rest was scaled up to 10,000 to test how much the line can carry")
print(f"I-71: {on71:,.0f} boxes on an average mile of the first line, {on71 / TR71:.0%} of the {TR71:,} trucks there; {on71 / TR71 / FITS_:.0%} of the ones whose goods fit a box (guess). Of the loop's 10,000 trips {1e4 * kept:,.0f} still ride; the traffic was scaled up {PAT['scaled_up_by']} times to test 10,000")
# ---- 3. car miles, fires, and people on an unfenced track
cm = 1e4 * LOAD["line_mi"] * (1 + LOAD["empty"]) * 365; STR_ = JA("lead", "legs", "branch_day.json")["runs"]; STR_ = next(v["string"] for k, v in STR_.items() if k.startswith("10,000 a day, 3,900 cars") and f"{100 * N_['rush_moved']['value']:.1f}% out of the rush" in k and v.get("string")); sm = cm / STR_
dead, saved_, fires_ = sm * 794 / 500e6, 1e4 * LOAD["road_mi"] * 365 * 5340 / 330e9, [round(cm / 1e9 * 6917 / 223 * k, 1) for k in (.1, .3, 1)]; OUT_["a year at 10,000 a day"] = dict(car_miles_million=round(cm / 1e6), cars_in_a_string=round(STR_, 2), string_miles_million=round(sm / 1e6), fires=fires_, deaths_if_unfenced=round(dead), deaths_saved_off_the_road=round(saved_, 1), fence_must_stop=round(1 - saved_ / dead, 3))
print(f"A YEAR: {cm / 1e6:.0f} million car miles in strings of {STR_:.1f}; {fires_} fires; an unfenced line would kill about {dead:.0f} people, trucks off the road save {saved_:.1f}, so the fence must stop {1 - saved_ / dead:.0%}")
json.dump(OUT_, open(os.path.join(HA, "after.json"), "w", encoding="utf-8", newline="\n"), indent=1)
