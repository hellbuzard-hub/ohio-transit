"""Power and water for the 24 automated factories, on top of the steel mill, the chip plants, the line and the ten later projects (work/mega-5000/). The second auditor found the ten missing from the first sum, though their boxes and workers were counted.
Electricity for each dollar of goods, from the government's 2022 factory energy survey (EIA MECS): power used, table 11.1 (million kWh); fuel used, table 1.2 (trillion Btu), and fuel for each dollar shipped, table 6.1 (thousand Btu), which together give the dollars shipped.
https://www.eia.gov/consumption/manufacturing/data/2022/pdf/Table11_1.pdf , Table6_1.pdf , Table1_2.pdf
Run: python3 work/lead/china/power.py    Writes power.json. Needs beat.json, factories.json and work/factory-planner/mega_out.json"""
import json, math, os
HC = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(HC, "..", "..")); J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); G, F, M = J(HC, "beat.json")["goods"], J(HC, "factories.json"), J(W, "factory-planner", "mega_out.json")
use = lambda gwh, tbtu, kbtu: gwh * 1e6 / (tbtu * 1e12 / (kbtu * 1e3))                                 # kWh for each dollar shipped
PLASTIC = use(71359, 361, 1.3); FURN = use((51 - 14 - 1 - 4) * 1e12 / 3412 / 1e6, 51, .9); PAPER = use(96642, 2003, 9.0); BOTTLES = use(3497, 54, 8.2); FLAT = use(1576, 44, 10.1)      # furniture's own power number is held back by the survey: it is what is left of its fuel once gas, oil and wood are taken off
RATE = {"Wood tables, desks and shelves": FURN, "Sofas and padded chairs": FURN, "Plastic boxes, bottles and bags": PLASTIC, "Vinyl floors": PLASTIC, "Bottles and jars": BOTTLES, "Paper cups and boxes": PAPER, "Safety glass": FLAT}
R = {"kwh_per_dollar": {k: round(v, 3) for k, v in dict(plastics=PLASTIC, furniture=FURN, paper=PAPER, glass_bottles=BOTTLES, flat_glass=FLAT).items()}}; gwh = 0
for q in F["rows"]: k = q["goods"]; e = RATE[k] * G[k]["value"] * q["boxes"] / 1e6; gwh += e; R.setdefault("mw", {})[k] = round(e * 1000 / 8760, 1)
ROBOT_KW = 1.0                                                                                        # a robot at work, average (guess)
rob = F["robots"] / 1.1 * 7000 * ROBOT_KW / 1e6; avg = (gwh + rob) * 1000 / 8760; pk = avg * 1.4      # the peak is 1.4 times the average, as for the mill's low case (guess)
R.update(gwh=round(gwh), robots_gwh=round(rob), avg_mw=round(avg), peak_mw=round(pk), each_avg_mw=round(avg / F["full_size"], 1), each_peak_mw=round(pk / F["full_size"], 1))
TEN = J(W, "mega-5000", "mega5000.json")["power_mw"][1]; R.update(ten_projects_avg_mw=round(TEN), ten_projects_peak_mw=round(TEN * 1.4))      # the same 1.4
# The ninth audit (work/auditor/read9_report.md) found the line's own share stale. Looking again, five more parts of the plan were in no power sum at all, though the page said "everything in this plan".
# Megawatts on average, low, likely, high. All guesses: nobody has sized these buildings. Floors: work/lead/mega2.json. kWh for a square foot of floor in a year: 30 to 70 in a factory, 8 to 25 in an automated warehouse (guesses)
MG, SH = J(W, "lead", "mega2.json"), J(W, "..", "spec", "numbers.json"); mw_ = lambda kwh_a_year: kwh_a_year / 8760 / 1000; FLOOR_W = MG["floor, million sq ft"] * 1e6 * .75      # Whirlpool's three new quarters; the plant that stands is on the grid today
OTHER = {"Whirlpool, the three new quarters": [mw_(FLOOR_W * k) for k in (30, 45, 70)],
         "Amazon, five centers and five factories": [mw_(15e6 * a_ + 5e6 * b_) for a_, b_ in ((8, 30), (15, 45), (25, 70))],
         "The two defense plants": [15, 30, 60],
         "Water plant and its pumps": [MG["water_pump_mw"] + mw_(37e6 / 1000 * k * 365) for k in (2, 3.5, 6)],                          # 37 million gallons a day cleaned again, 2 to 6 kWh for 1,000 gallons (guess)
         "Research center": [SH["center_mw"][k] for k in ("low", "value", "high")],
         "Second train yard": [1, 3, 6]}
OTH = sum(v[1] for v in OTHER.values()); R["others_mw"] = {k: [round(x, 1) for x in v] for k, v in OTHER.items()}; R.update(others_avg_mw=round(OTH), others_avg_range_mw=[round(sum(v[i] for v in OTHER.values())) for i in (0, 2)], others_peak_mw=round(OTH * 1.4))
UNIT = M["nuclear_mw"] / M["reactors"]; a, p = M["all_mw_avg"][1] + avg + TEN + OTH, M["all_mw_peak"][1] + pk + (TEN + OTH) * 1.4
LOST = 1.05                                                                                           # about 5% of American power is lost in the wires, 2018 to 2022: https://www.eia.gov/tools/faqs/faq.php?id=105&t=3 . The reactors have to send that too; until the ninth audit this script left it out
R.update(all_avg_mw=round(a), all_peak_mw=round(p), reactors_mw=M["nuclear_mw"], one_down_mw=round(M["nuclear_mw"] - UNIT), lost_on_the_way=LOST - 1, sent_avg_mw=round(a * LOST), sent_peak_mw=round(p * LOST), line_avg_mw=round(M["all_mw_avg"][1] - M["steel_mw_avg"][1] - M["chip_mw_avg"][1]), line_peak_mw=round(M["line_mw_peak"]), spare_avg_one_down=round(M["nuclear_mw"] - UNIT - a * LOST), short_peak_one_down=round(p * LOST - (M["nuclear_mw"] - UNIT)), spare_peak_all_up=round(M["nuclear_mw"] - p * LOST))
# until the reactors run each chip plant brings its own gas power, as Meta does beside its data center in New Albany: a 200 MW plant the state approved on June 9, 2025 (https://content.govdelivery.com/accounts/OHPUC/bulletins/3e43bed)
# and that ran in late July 2026 (https://epoch.ai/data/ai-data-centers/directory/meta-prometheus). Some of them stay as the spare for the worst hour with a reactor down
FF = J(W, "build-planner", "factories_first.json")["dates"]; r1 = FF["first reactor runs"]["likely"]; early = sum(2033 + 1.4 * i <= r1 - .5 for i in range(8)); one_pk = M["chip_mw_peak"][1] / 8; DROP = J(HC, "mill.json")["megawatts the furnaces can drop when asked"]; short = p * LOST - (M["nuclear_mw"] - UNIT)      # chip plants open every 17 months from 2033 (work/build-planner/factories_first.py)
HIGH = (sum(v[2] for v in OTHER.values()) - OTH) * 1.4 * LOST                                          # how much more the worst hour asks if the smaller loads run at their high guess
BLOCK = 200; blocks = math.ceil(early * one_pk / BLOCK); spare = max(0, math.ceil((short + HIGH - DROP[0]) / BLOCK))      # the spares are gas plants the chip makers have already built. Since the tenth audit they are sized for the smaller loads at their high guess: sized for the middle guess, five fell short in that case, and the test of it could not fail
R["one_reactor_down_share"] = round(M["reactors"] * 1 / 18, 2)                                         # guess: each reactor stops for fuel about one month in 18
R["a_fifth_reactor_busd"] = round(M["nuclear_cost_busd"][1] / M["reactors"], 1)
R["gas"] = dict(block_mw=BLOCK, chip_plants_before_reactors=early, their_peak_mw=round(early * one_pk), blocks=blocks, spare_blocks=spare, spare_mw=spare * BLOCK, cost_busd=[round(blocks * BLOCK * v / 1e6, 1) for v in (2000, 3000, 4000)], approved_to_running_months=13.5)      # $2,000 to 4,000 a kilowatt: guess
R["worst_hour_open_mw"] = round(short - DROP[1]); R["worst_hour_open_mw_mill_low"] = round(short - DROP[0]); R.update(short_peak_one_down_high=round(short + HIGH), worst_hour_to_spare_mw=round(spare * BLOCK + DROP[0] - short), worst_hour_to_spare_high_mw=round(spare * BLOCK + DROP[0] - short - HIGH))
OHIO_TWH = 153.7                                                                                      # Ohio's electricity sales in 2024, 153,707,376 MWh: https://www.eia.gov/electricity/state/ohio/
R["share_of_ohio_pct"] = round(100 * (gwh + rob) / 1000 / OHIO_TWH, 1)
R["water_mgd"] = round(F["people"] * 40 / 1e6 + F["full_size"] * .1, 1)                                         # 40 gallons a worker a day and 0.1 million gallons a day of cooling water a factory (guesses)
print(json.dumps(R, indent=1)); json.dump(R, open(os.path.join(HC, "power.json"), "w", encoding="utf-8", newline="\n"), indent=1)
