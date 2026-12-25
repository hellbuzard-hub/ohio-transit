# Factory planner: who would ship on the line

**We are not at 1,000 boxes a day. I can name four shippers with about 92 boxes a day between places on the line, and every one of those counts is a guess. None is proven.** Company pages say what a plant makes. They don't say how much it ships, or where to.

| Boxes a day | |
| --- | --- |
| Proven by a page: how much, and both ends | **0** |
| Named shippers, amount guessed | **92** (21 to 257) |
| Target | 1,000 |

**The bigger worry: 1,000 may not be out there yet.** About 1,240 boxes a day (340 to 4,200, a guess) already move inside Ohio, go far enough, fit a box, and start and end near the line. The shared sheet plans for 6,000. Most Ohio freight is short. The average ton that stays in the state goes 46 miles ([2002 federal survey](https://www2.census.gov/programs-surveys/cfs/tables/2002/states/ec02tcf-oh.pdf), the newest I could open), and an ordinary load only beats a truck after 55.

## Added December 25: the big three

You asked for nuclear, a 10 million ton steel mill, and huge chip making. The full answer is in `mega.md`. **These are plans. None of it counts toward the 92 below.**

| | Where | Size | Power, average | Boxes a day (guess) | Most likely to stop it |
| --- | --- | --- | --- | --- | --- |
| Nuclear | Perry | 4 reactors, $42 billion | makes 4,468 MW | 0 | No owner to carry the cost |
| Steel | Jeffersonville | 10 million tons, $13 billion | uses 711 MW | 476 | Water, then buyers |
| Chips | New Albany | 8 factories, $160 billion | uses 1,751 MW | 72 | Customers for the chips |

Together that is about 550 boxes a day (150 to 1,120), or 5% of 10,000. The two land listings at Jeffersonville do not add up to 3,071 acres: one is an outlet mall on about 49.

## The freight I count

| From, to (line miles) | Boxes a day | Who and what | What a page proves | Saving over a truck |
| --- | --- | --- | --- | --- |
| Cleveland to Columbus South (143) | 27 (7 to 59) | Cleveland-Cliffs steel coil | Columbus coats coil [from other Cliffs plants](https://www.clevelandcliffs.com/operations/steelmaking/columbus), rated [441,000 tons a year in 2022](https://www.galvinfo.com/wp-content/uploads/sites/8/2022/07/North-American-HD-EG-Lines-SI-2022-07-06.xlsx_.pdf) | 31% |
| Middletown to Columbus South (94) | 27 (7 to 59) | Cleveland-Cliffs steel coil | The same. The two rows split one coating line | 20% |
| Lima to Dayton (72) | 24 (2 to 110) | P&G laundry soap | [Lima makes it](https://local12.com/news/local/procter-gamble-501-million-expansion-ohio-plant-add-120-jobs-lima-fabric-care-employment) | 32% |
| Columbus North to Cleveland (127) | 8 (2 to 15) | Anheuser-Busch beer | [The brewery](https://www.ohiomfg.com/our-communities/anheuser-busch-builds-skills-capacity-in-columbus/) and [its distributor](https://www.gray.com/project/house-of-larose) | 48% |
| Columbus South to Sidney-Anna (108) | 6 (2 to 13) | Rumpke waste paper to Wapakoneta | [Both towns](https://www.rumpke.com/blog/columbus-oh-recycling-guide), and [109,533 bales a year](https://www.rumpke.com/blog/rrrc-celebrates-one-year-milestone) to all buyers | 29% |
| Columbus South to Dayton (70) | 1 (0 to 2) | Rumpke scrap metal | Both towns | 35% |

These save shippers about $3.7 million a year in running cost, before any track is paid for. If Cliffs moves its coil by rail today, its part of that isn't real.

I left out another 676 boxes a day, each with its reason in `not_counted.csv`. The only freight I found with official tons and both ends named is trash ([Ohio EPA, 2025](https://dam.assets.ohio.gov/image/upload/epa.ohio.gov/Portals/34/document/general/2025-Facility-Data-Report.pdf)), and all four of those lanes end at landfills 6 to 13 miles off the line.

**When a trip pays:** after 55 line miles for an ordinary load, 34 for a heavy one, and 127 for a light, bulky one. One truck trip at one end pushes the ordinary load to 184.

## Plants

- **Day one on I-71: Cliffs in Cleveland, Cliffs in Columbus, and the Anheuser-Busch brewery in Columbus.** Steel goes south and beer goes north on the same leg. That is only about 34 boxes a day. All three sit where the middle of I-71 has no room (line-engineer's draft). The Columbus steel plant also needs a 3.7 mile spur, and the line must reach mile 247. Until the Turnpike leg opens, the beer's last 10 miles go by truck, which cuts its saving from 48% to 12%.
- **The 2027 test line has no proven freight between two of its stops.** Ask JSW Steel at Mingo Junction first. I found no Ohio buyer for its steel.
- **The other 22:** House of LaRose, Cliffs Middletown, P&G Lima, P&G Union, Rumpke Columbus, Pratt Wapakoneta, Owens Corning Medina, CertainTeed Milan, Goodyear Findlay, Whirlpool Findlay and Clyde, First Solar, Honda Anna, L-H Battery, GE Evendale, Ford Sharonville, Ford Cleveland Engine, Fuyao, Cliffs Mansfield and Coshocton, JSW, Ultium. All are within 5 miles of the line. For most of them the freight is still a question to ask.
- **Left off:** Intel (no chips before 2030), Anduril (planes don't ride in boxes), Jeep (past the Toledo end), Honda's car plants (34 miles or more off, a guess).

## New sites, new products, and what doesn't fit

- **Sites:** 20 on I-71. The best is the Mid-West Mega Commerce Center at mile 66.7. Ten list power, water and sewer. Four are bare exits, picked as guesses.
- **Make:** vehicle parts, pumps and valves, machine tools, cooling equipment. Making all that Ohio imports in these groups is only about 460 boxes a day (guess), so new plants must also sell outside Ohio. See `manufacturing_plan.md`.
- **Doesn't fit:** stone, sand, gasoline, chemicals, waste, coal, grain, ore. That is about 65% of truck tons (2002; which goods fit is my guess).

## Where I differ

- **factory-north** put the Cleveland mill 9 miles off the line. It measured to the end of the drawn map, mile 236. The mill is 1.4 miles from mile 247, and the traffic model's own miles reach 245, so I count it. I dropped its Whirlpool row: at 45 miles the line costs 12% more than a truck.
- **factory-south** has 34 for Middletown and 30 for P&G. I have 27, because a coating line rarely runs flat out (80%, guess), and 24, because a box holds more than a truck.
- **Shared sheet:** the average trip there is 138 miles. My six average 106.

## Who to ask, once the user says yes

Cliffs first: one answer settles 53 of the 92. Then P&G, Rumpke, JSW, and Norfolk Southern's rail yard at Rickenbacker, where freight already rides in boxes. Ask how many loads a day, from where to where, how heavy, and by truck or rail.

## Proof

| Done when | Run | It prints |
| --- | --- | --- |
| 1,000 boxes a day from named shippers | `python3 work/factory-planner/make_demand.py` | `1,000 boxes a day from named shippers: NOT MET (sourced 0, with guesses 92)` |
| A table the traffic model can read | the same | `all 6 rows use hub names from sim/swarm.c` |
| Map layer | `python3 work/factory-planner/make_sites.py` | `plants: 25, farthest 4.7 miles off the line; day one: 3` |

`boxable.py`, `breakeven.py` and `new_plants.py` print the rest.

**Not checked:** I typed plant addresses from memory and matched them with the Census address finder. Three had no match and are placed by hand. Eight plants, P&G Union, House of LaRose and Fuyao among them, rest on pages from before 2026. Federal freight tables by city pair would not open.
