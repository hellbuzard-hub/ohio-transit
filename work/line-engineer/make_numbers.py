"""Writes numbers.json: the changes I want in the shared sheet, taken from the scripts so they can't drift apart.

Run: python3 work/line-engineer/make_numbers.py       Needs numpy and shapely, and the files the other scripts here write.
"""
import json
import os

import bridges
import corridor as c
import costs

HERE = os.path.dirname(os.path.abspath(__file__))
ME = "python3 work/line-engineer/"
MANUAL = "https://www.dot.state.oh.us/Divisions/Engineering/Roadway/DesignStandards/roadway/Location%20and%20Design%20Manual/Section_700.pdf?ID=181"


def rng(f, n=1, by=1e6):
    t = [round(x / by, n) for x in costs.three(f)]
    return {"value": t[1], "low": t[0], "high": t[2]}


def numbers():
    K = [r for r in bridges.over() if r["base_plan"] == "yes" and r["height_ft"] != ""]
    low = min(K, key=lambda r: r["height_ft"])
    on = sum(s[1] - s[0] for s in c.STRETCHES if s[3])
    farm = c.bypass_miles()
    miles = on + farm
    B = costs.base_plan()
    tot = [sum(x[2][i] for x in B) for i in range(3)]
    each = [round(x / miles / 1e6, 1) for x in tot]
    base = [s for s in c.STRETCHES if s[3]]
    one = lambda f, hw=True: rng(lambda v: costs.all_in(f(v), v, hw))
    return {
        "_status": "final for wave 1, December 25, 2026. The first four change keys already in the sheet. The rest are new.",
        "rail_to_ground_in": {"value": c.TROUGH["rail_above_lane_in"], "unit": "in, top of rail above the edge of the highway lane", "why": f"was 26 (stone track). Slab track in the middle of I-71. Stone track, {c.TROUGH['stone_rail_above_lane_in']} in, is used only on the {farm:.1f} farmland miles, where new bridges are 23 ft 4 in clear", "source": "my drawing, work/line-engineer/section_middle.svg"},
        "bridge_clear_ft": {"value": low["height_ft"], "unit": "ft above the lanes", "why": f"was 16, a design rule and not a height. This is the lowest bridge on the base plan with a height on record: Williamsport-Chesterville Road, mile {low['i71_mile']}. One bridge, State Route 314 at mile 155.06, has no height on record. With the 46 in floor this leaves 14.9 in, or {low['spare_in_new_car_slab']} in after bounce and track error. With a 64 in floor the car does not fit", "source": low["link"]},
        "i71_mi": {"value": round(miles, 1), "unit": "mi", "why": f"was 243. {on:.1f} miles on I-71 plus {farm:.1f} on farmland round Columbus, from I-71 mile {base[0][0]} to {base[-1][1]}", "source": ME + "corridor.py"},
        "new_line_mi": {"value": round(686 - 243 + miles), "unit": "mi", "why": "was 686. Only the I-71 part changes; I have not checked the other 443 miles", "source": "686 - 243 + 227"},
        "line_cost_musd_per_mile": {"value": each[1], "low": each[0], "high": each[2], "unit": "$ million a mile, two tracks, all in, 2026", "why": "new. Built from quantities and bid prices, in place of the unsourced $10 to $25 million. Leaves out the power cable, strips and substations, cars and ports", "source": ME + "costs.py"},
        "i71_line_cost_musd": {"value": round(tot[1] / 1e6), "low": round(tot[0] / 1e6), "high": round(tot[2] / 1e6), "unit": "$ million", "why": "new. The base plan: 227 miles, 4 flyovers and 4 port exits", "source": ME + "costs.py"},
        "line_ends_i71_mile": {"value": [base[0][0], base[-1][1]], "unit": "I-71 mile markers", "why": "new. For the traffic engineer: the hubs at mile 14.6 (Cincinnati) and 235.8 (Cleveland) are past the ends of the line", "source": ME + "corridor.py"},
        "farmland_i71_mile": {"value": [c.LEAVES, c.RETURNS], "unit": "I-71 mile markers where the farmland route leaves and returns", "why": f"new. {farm:.1f} miles of its own land, past Rickenbacker at its mile 11.5 and Intel at 46.3", "source": ME + "corridor.py"},
        "track_spacing_ft": {"value": c.TROUGH["track_spacing_ft"], "unit": "ft, middle of one track to middle of the other", "why": "new. Leaves 8 ft from each track to a 4 ft crash wall round a bridge leg. The leg is taken as 3 ft thick, a guess", "source": "https://codes.ohio.gov/ohio-revised-code/section-4963.42"},
        "side_room_ft": {"value": c.TROUGH["track_to_wall_ft"], "unit": "ft, middle of a track to a wall or leg", "why": "new. Ohio law asks 8. The state's own design manual normally wants 18 (section 701.3), so the state must allow it", "source": MANUAL},
        "trough_width_ft": {"value": round(c.TROUGH["width_ft"], 1), "unit": "ft, outside of wall to outside of wall", "why": "new. 52 ft at a port exit, for about 2,000 ft", "source": "my drawing, work/line-engineer/section_middle.svg"},
        "port_exit_middle_musd": {**one(costs.exit_ramp), "unit": "$ million each, all in", "why": "new. From the middle of I-71: a ramp and one bridge over one side of the highway", "source": ME + "costs.py"},
        "port_exit_farmland_musd": {**one(costs.farm_exit, False), "unit": "$ million each, all in", "why": "new. A side track and two crossovers", "source": ME + "costs.py"},
        "spur_musd_per_mile": {**one(costs.spur_mile, False), "unit": "$ million a mile, one track, all in", "why": "new. From a port exit to a plant, before road bridges", "source": ME + "costs.py"},
        "road_bridge_musd": {**one(costs.road_over, False), "unit": "$ million each, all in", "why": "new. A two-lane road lifted over the line or a spur", "source": ME + "costs.py"},
    }


if __name__ == "__main__":
    N = numbers()
    with open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8") as h:
        json.dump(N, h, indent=2)
    for k, v in N.items():
        if isinstance(v, dict):
            print(f"{k:26} {v['value']}" + (f"  ({v['low']} to {v['high']})" if "low" in v else "") + f"  {v['unit']}")
