"""The 24 automated factories as freight: what they make, where they stand and which boxes ride the line. One place, read by total.py (the whole freight list) and factories.py (people, robots, money).
Needs beat.json and reach.json. Which boxes ride: goods for people more than 500 miles away leave by train, so they ride our line to the train yards at Rickenbacker, and parts come back the same way. Everything else leaves by truck from the factory's own dock and earns the line nothing (the auditor's point: people near Cincinnati and Cleveland can't use a third of it)."""
import json, os
HC = os.path.dirname(os.path.abspath(__file__)); GOODS = json.load(open(os.path.join(HC, "beat.json"), encoding="utf-8"))["goods"]; REACH = json.load(open(os.path.join(HC, "reach.json"), encoding="utf-8"))["goods"]; SIX = json.load(open(os.path.join(HC, "six.json"), encoding="utf-8")); GROUP = "24 automated factories"
ONE, LONG, DAYS = 18250, 1.42, 350                                                                  # one full-size factory: 18,250 forty-foot boxes a year, 50 a day. A 53 ft box holds 1.42 times as much. Freight moves 350 days a year
# What they make. Only goods that pass both tests: (1) with no import tax and China standing still, Ohio is cheaper at its own door in 3 draws of 4; (2) when China buys the same robots and cuts its price a tenth, today's import taxes still leave Ohio cheaper, 3 draws of 4, in states where at least half of Americans live.
# And no kind takes more than a third of what the states we win buy abroad. A small market gets a half-size factory. The two that go first, to prove it, are half size too: one for wood furniture, one for plastics
MIX = {"Wood tables, desks and shelves": 6.5, "Sofas and padded chairs": 7, "Plastic boxes, bottles and bags": 4.5, "Vinyl floors": 2, "Bottles and jars": 1, "Paper cups and boxes": 1, "Safety glass": .5}
T1, T2 = "and robots from Texas", "China answers, today's import taxes"; PASS = {g: (r["steps"][T1]["chance"], REACH[g][T2]["people"]) for g, r in GOODS.items()}; passes = lambda g: PASS[g][0] >= .75 and PASS[g][1] >= .5
CAP = {g: SIX_ * 1e6 * REACH[g][T2]["people"] / 3 / (ONE * GOODS[g]["declared"]) for g in MIX for SIX_ in [GOODS[g]["world_musd"]]}      # full-size factories that fit in a third of what those states buy abroad
for g_, n_ in MIX.items(): assert passes(g_) and n_ <= CAP[g_] + .05, (g_, n_, PASS[g_], round(CAP[g_], 2))
COUNT, NF = sum(int(n + .5) for n in MIX.values()), sum(MIX.values()); STEEL = sum(n * ONE * GOODS[k]["steel_kg"] for k, n in MIX.items()) / 907.185; assert COUNT == 24      # short tons a year
PARKS = {"Clinton County": 25.0, "Fayette County, beside the mill": 40.5, "Morrow County": 146.0, "Ashland and Medina Counties": 189.0}; PLAN, PLANTS = (5, 4, 10, 3.5), (5, 4, 10, 5); assert sum(PLAN) == NF and sum(PLANTS) == COUNT      # miles from the south end of the first line; full-size factories in each, and how many buildings that is (the three half-size ones stand near Cleveland). Most stand in Morrow County: it is far from every train yard, so our cars save the most there. Near Cleveland a truck to the city train yards is almost as cheap
YARD_, NORTH_, MILL_ = 79.8, 227.0, 40.5;      # NORTH_: the Turnpike, for the truck trip to Cleveland's own train yards; our line ends 7.6 miles before it
PARTS_IN = .30; OHIO = 11.8 / 329; BY_TRAIN = sum(n * REACH[k]["by train"] for k, n in MIX.items()) / NF       # 0.3 boxes of plastic, foam, board and parts in for each box out, off the trains (guess)
def freight(Flow, n_by_park=PLAN):
    """Each box pays what the cheapest truck would cost. For the park near Cleveland that is a short truck trip to Cleveland's train yards, though our cars take the box the other way, to Rickenbacker."""
    fs = []; per = ONE / LONG / DAYS                                                                # 53 ft boxes a day from one factory
    for (pk, at), n in zip(PARKS.items(), n_by_park):
        if not n: continue
        m = abs(at - YARD_); road = min(m, abs(NORTH_ - at)) / 1.11
        fs.append(Flow(GROUP, f"{pk}: goods to the trains at Rickenbacker", n * per * BY_TRAIN, m, 0, road, "ordinary", True, 0, days=DAYS)); fs.append(Flow(GROUP, f"{pk}: parts from the trains", n * per * PARTS_IN, m, 0, road, "ordinary", True, 0, days=DAYS)); m = abs(at - MILL_)
        if m > 1: fs.append(Flow(GROUP, f"{pk}: steel from the mill", n * STEEL / NF / 29.2 / DAYS, m, 0, m / 1.11, "coil", False, 0, days=DAYS))
        if len([v for v in n_by_park if v]) > 1: fs.append(Flow(GROUP, f"{pk}: boxes from abroad that Ohio no longer buys", -n * ONE * OHIO * .5 / DAYS, 135.1, 0, 121.7, "ordinary", False, 0, days=DAYS))      # half of the sea boxes Ohio buys are on the freight list already, on an average trip. Ohioans buy their share of our goods in their place
    return fs
