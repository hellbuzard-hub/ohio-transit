"""The plan's track, town by town. Decided on December 26, 2026: the first line and two branches, Cleveland to Toledo and Jeffersonville to Dayton. The first line ends at Cleveland's yard, 7.6 miles before the Turnpike; those miles are built with the branch to Toledo (TAIL_MI). The loop is dropped (loop_was.json holds what it came to).
One place for the network. Read by plan.py, legs.py, branches.py, branch_day.py and settle6/total.py. Numbers only, no money. Run: python3 work/lead/legs/net.py     It prints the miles and writes nothing.
Two sets of miles live here:
  WERE    the old 20-town network with the loop, from the traffic model's own file. It is used for one thing: how many boxes each pair of towns asks for. The same boxes are asked for as before, so old and new can be compared.
  EDGE    the track of the plan, measured on real land (work/route-branches/route_branches.geojson).
Sources: people in each town work/traffic-engineer/traffic.c; road miles from OpenStreetMap roads (router.project-osrm.org), work/mega-5000/raw/roads/road_miles.json and road.json here."""
import json, os
import numpy as np
HN = os.path.dirname(os.path.abspath(__file__)); W_ = os.path.join(HN, "..", ".."); _j = lambda *p: json.load(open(os.path.join(W_, *p), encoding="utf-8"))
# ---- the towns, from the traffic model's file on the final route
NET = [l.split() for l in open(os.path.join(W_, "traffic-final", "nets", "own_10000.net"), encoding="utf-8")]; TOWN = [" ".join(r[4:]) for r in NET if r[0] == "H"]; POS = [(float(r[1]), float(r[2])) for r in NET if r[0] == "H"]; ix = {n: i for i, n in enumerate(TOWN)}
PULL = dict(zip(TOWN, (2.1, .31, .14, 1.1, 1.1, .15, 2.1, .20, .81, .14, .18, .12, .10, .62, .14, .45, .18, .05, .09, .25)))              # people in millions: work/traffic-engineer/traffic.c
def piece(a, b):
    s = {TOWN[a], TOWN[b]}
    if s <= {"Cleveland", "Elyria-Lorain", "Sandusky-Norwalk", "Toledo"}: return "Turnpike"
    if s == {"Cleveland", "Lordstown"}: return "Lordstown"
    if s <= {"Cincinnati", "Middletown", "Dayton"}: return "I-75 south"
    if s <= {"Dayton", "Sidney-Anna", "Lima", "Findlay", "Toledo"}: return "I-75 north"
    if s <= {"Columbus South", "Springfield", "Dayton"}: return "I-70"
    if s <= {"Columbus South", "Newark", "Coshocton", "Dennison", "Mingo Junction"}: return "state's own line"
    return "first line"
_ALL = [(int(r[1]), int(r[2]), float(r[3]) + float(r[4]), piece(int(r[1]), int(r[2]))) for r in NET if r[0] == "L"]; CLYDE = len(TOWN); TOWN.append("Clyde"); ix["Clyde"] = CLYDE
_sn, _tl = ix["Sandusky-Norwalk"], ix["Toledo"]; WERE = [e for e in _ALL if {e[0], e[1]} != {_sn, _tl}] + [(_sn, CLYDE, 4.0, "Turnpike"), (CLYDE, _tl, 51.0, "Turnpike")]      # Whirlpool's town, 60 miles from Cleveland on the old network
NOBILL = {"Newark", "Coshocton", "Dennison", "Mingo Junction"}                                    # they ride the state's own 147 miles, and no bill of ours holds that track
# ---- the plan's track: miles between ports, from the measured line
_G = _j("route-branches", "route_branches.geojson")["features"]; _stop = {(f["properties"]["branch"], f["properties"]["name"]): f["properties"]["miles"] for f in _G if f["properties"].get("kind") == "stop"}; _join = {f["properties"]["branch"]: f["properties"]["first_line_mile"] for f in _G if f["properties"].get("kind") == "join"}
TAIL_MI = _j("lead", "north_yard", "tail.json")["miles"]                                          # the town "North end" is Cleveland's yard. The old network file has it at the Turnpike, 7.6 miles on
PORT = {f["properties"]["name"]: tuple(f["geometry"]["coordinates"]) for f in _G if f["properties"].get("kind") == "stop"}      # where the five new ports stand
_t = lambda n: _stop["Cleveland to Toledo", n]
SHARED = _j("route-branches", "numbers.json")["branch_port_to_port_mi"]["value"]["Jeffersonville to Dayton"] - _stop["Jeffersonville to Dayton", "Dayton"]      # the branch to Dayton leaves the first line at mile 38.38, south-west of the Jeffersonville port at 41.6, so its cars share that stretch
STEPS = [("North end", "Elyria-Lorain", TAIL_MI + _t("Elyria-Lorain")), ("Elyria-Lorain", "Sandusky-Norwalk", _t("Sandusky-Norwalk") - _t("Elyria-Lorain")), ("Sandusky-Norwalk", "Clyde", _t("Clyde") - _t("Sandusky-Norwalk")), ("Clyde", "Toledo", _t("Toledo") - _t("Clyde")), ("Jeffersonville", "Dayton", SHARED + _stop["Jeffersonville to Dayton", "Dayton"])]
_n, _c, _l = ix["North end"], ix["Cleveland"], ix["Lodi and Seville"]; ENDS_AT_THE_YARD = lambda a, b, m: m + TAIL_MI if {a, b} == {_n, _c} else m - TAIL_MI if {a, b} == {_n, _l} else m      # our track to the yard is 7.6 miles shorter, the way on into the city that much longer
EDGE = [(a, b, ENDS_AT_THE_YARD(a, b, m), p) for a, b, m, p in _ALL if p in ("first line", "state's own line")] + [(ix[a], ix[b], m, "US-35" if b == "Dayton" else "Turnpike") for a, b, m in STEPS]
MILES = {"Turnpike": TAIL_MI + _t("Toledo"), "US-35": _stop["Jeffersonville to Dayton", "Dayton"]}; PLAN = ("Turnpike", "US-35"); NAME = {"Turnpike": "Cleveland to Toledo", "US-35": "Jeffersonville to Dayton"}      # new track only: this is what is built and kept up
LEG_TOWNS = {"Dayton": 15.6, "Toledo": 10.4}                                                        # the port stops this many miles short of downtown, as the crow flies (work/route-branches/numbers.json); a truck does the rest
SIDE_LORAIN, SIDE_CLYDE = 10.0, 3.0                                                                 # miles of side track from the port to the plant: Lorain's iron works and Whirlpool's washer plant ("about", work/route-branches/stops.py)
def ways(pieces=PLAN, edges=None):
    """shortest miles between all towns when these pieces are built beside the first line"""
    n = len(TOWN); d = np.full((n, n), 1e9); np.fill_diagonal(d, 0)
    for a, b, m, p in edges if edges is not None else EDGE:
        if p in pieces or p in ("first line", "state's own line"): d[a, b] = min(d[a, b], m); d[b, a] = d[a, b]
    for k in range(n): d = np.minimum(d, d[:, k:k + 1] + d[k:k + 1, :])
    return d
FULL = ways(("Turnpike", "Lordstown", "I-75 south", "I-75 north", "I-70"), WERE)                    # the old network with the loop: only for the weights below
FIRST_TOWNS = {t for t in TOWN if ways(())[ix[t], ix["Columbus South"]] < 1e8} - NOBILL             # towns on the first line, with the city ends of Cleveland and Cincinnati
def on_first(a, b, d=None, one=ways(())):
    """of the way from town a to town b: the miles on the first line, city ends included. A branch hangs on one port, so the way out to a branch town is the first line as far as that port"""
    j = lambda t: t if t in FIRST_TOWNS else "Jeffersonville" if t == "Dayton" else "North end"; m = one[ix[j(a)], ix[j(b)]]; return float(m)
_RT, _RA = _j("mega-5000", "raw", "roads", "road_miles.json")["miles"], json.load(open(os.path.join(HN, "road.json"), encoding="utf-8"))["miles"]; _RN = {"Columbus South": "Rickenbacker", "Columbus North": "New Albany", "Cleveland": "North end", "Cincinnati": "South end"}
def road(a, b):
    """road miles between two towns, the shorter of the two ways, from OpenStreetMap roads (router.project-osrm.org)"""
    x, y = _RN.get(a, a), _RN.get(b, b); return min(_RT[x][y], _RT[y][x]) if x in _RT and y in _RT[x] else _RA[a][b]
def pattern(home=None):
    """how a day's boxes spread over the towns, as the traffic model has it: people at both ends, less for longer trips, none under 40 miles; adds to 1. home: all of them start or end there. The towns without track are still in it: their boxes stay on trucks"""
    T = list(PULL); w = {(a, b): PULL[a] * PULL[b] / FULL[ix[a], ix[b]] ** .7 for a in T for b in T if a != b and FULL[ix[a], ix[b]] >= 40} if home is None else {(home, b): PULL[b] / FULL[ix[home], ix[b]] ** .7 for b in T if FULL[ix[home], ix[b]] >= 40}
    s = sum(w.values()); return {k: v / s for k, v in w.items()}
trucks = lambda a, b: (a in LEG_TOWNS) + (b in LEG_TOWNS)                                           # how many ends of this trip need a truck for the last stretch
if __name__ == "__main__":
    print("between ports:", ", ".join(f"{a} to {b} {m:.2f}" for a, b, m in STEPS)); print("new track:", {NAME[k]: round(v, 2) for k, v in MILES.items()}, "| leaves the first line at mile", _join, "| shared with the first line", round(SHARED, 2))
    d = ways()
    for a, b in (("Cincinnati", "Toledo"), ("Columbus South", "Toledo"), ("Cleveland", "Toledo"), ("Dayton", "Toledo"), ("Dayton", "Cleveland"), ("Dayton", "Columbus South"), ("Dayton", "Cincinnati")): print(f"  {a} to {b}: {d[ix[a], ix[b]]:.0f} miles by line, {on_first(a, b):.0f} of them on the first line; {road(a, b):.0f} by road; it was {FULL[ix[a], ix[b]]:.0f} on the loop")
