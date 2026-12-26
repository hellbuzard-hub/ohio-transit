# The first line on its own land: the drawn route

**It fits beside I-71 for $4.07 billion ($3.24 to 6.68 billion), $1.33 billion less than in the middle of the highway.** That is track, land, bridges and port exits. Not in it: homes, rescue side tracks ($190 million), digging under the old bridges ($12.9 million) and land fights. Nobody has walked it.

**The route.** 227.3 true miles: 158.6 on our own land beside I-71, 53.3 on our own farmland round Columbus, 1.9 over the Little Miami, 13.6 in the middle of I-71 near Cleveland. On our own land no slope passes 2%, or 1% at a stop or switch. The tightest curve is 3,101 ft; we need 1,350.

| It crosses or takes | Beside I-71 | Round Columbus |
| --- | --- | --- |
| Homes / other buildings within 85 ft of its middle | 41 / 33 | 25 / 8 (the old way: 141 / 5) |
| New road bridges over the line | 89 | 38 |
| Roads the line passes over | 42 | 10 |
| Small roads closed | 39 | 12 |
| Working railroads | 7 | 5 |
| Stream bridges / pipes | 52 / 140 | 12 / 39 |
| Acres | 2,432 | 789 |
| Pieces of land touched / cut in two | 1,807 / 1,164 | 594 / 388 |

It also flies over I-71 once, at mile 14. One owner may hold several pieces of land.

**Where it is still tight.** It crosses open ground inside the limits of Lebanon (1.8 miles), New Albany (1.7, the Intel stop), Bellville (0.3) and Seville (0.2), park land at Charles Mill Lake (0.3) and a private shooting club (0.6). It crosses no open lake but clips the edge of two swamps. East of Pataskala (route miles 106.6 to 108.4) it squeezes past a housing estate: 3 homes within 85 ft, 85 within 500. The first sketch was worse: over the lake, through South Lebanon, Seville and a metro park, with 352 homes within 85 ft.

**The seven old bridges that stay** (110 before). We fit under all of them. None gives Ohio's 21 ft unless we dig. Miles and prices are in `bridges_own.csv`.

| Its legs stand on | Bridge: height, and depth to dig, ft |
| --- | --- |
| concrete pads in soil | Remsen Rd 16.83, dig 4.75. Sleepy Hollow Rd 17.16, dig 4.42. Grafton Rd 16.44, dig 5.14. Royalton Rd 16.67, dig 4.91 |
| steel piles | Boston Rd 16.67, dig 4.91 |
| unclear code | Granger Rd 16.93, dig 4.65. Laurel Rd 17.16, dig 4.42 |

**Footings.** The dig ends 6.6 to 7.3 ft below the lanes, right beside the legs, so soil would slide from under the four sets of pads unless new small piles carry them first; the $12.9 million (5.6 to 24.2) holds $0.3 million a bridge for that (guess).

**Tests.** 20 of the 31 were met before, 21 now, 22 with the dig. "Every bridge measured" goes from miss to pass (0 of 7 unmeasured, was 1 of 110). "Ohio's 21 ft" goes from miss to pass only with the dig (all 7 fall short without it). Nothing got worse.

| Tied to the highway | Before | Now |
| --- | --- | --- |
| Ambulance crossings | 14 | 0 |
| Line within 1,640 ft of I-71's drivers (battery fire) | 161 miles | 40 miles |
| A truck crash that reaches the track | once in 40 years | once in 464 years |
| Four port exits | $64.7 million | $27.4 million (22.1 to 46.6) |
| Three more exits for the factory parks | $76 million | $20.5 million (16.6 to 34.9) |
| Rescue side tracks | 23, every 10 miles | 29, at most 8 miles apart |
| Snow | walled strip holds 2.4 of the worst days | 28 miles in cuts can drift (guess) |
| Homes that hear 55 decibels or more | 536 | 607, or 177 behind earth banks (not priced) |
| Upkeep | $81 million a year | no change (guess) |
| Walls, now a fence | $4.6 million a mile | $0.5 million a mile |
| Farms that need a way across | none beside I-71 | about 140, $16 million (6 to 35), guess, made before the pieces of land were counted |
| Power line to the track | 15.3 miles in all | 16.1 miles |
| Work inside the highway | 160.5 miles | 13.4 miles, saves $639 million (433 to 1,351) |

**Two mistakes found.** Our old height file (`i71_grade.csv`) lies 29 ft too low outside the farmland; `profile_own.csv` is right. And I wrote that the track is on the ground at Mansfield's stop, route mile 169.0. It is 22 ft up, so the port belongs at 168.7 to 168.9, where it is 2 to 13 ft up.

**Not checked.** The ground on foot, soil, buried pipes, wells, graves, flood levels, who owns what, how deep the pads sit, what the unclear code means.

Sums: `price_own.py`, `total.py`, `compare.py`, `tests_own.py`, `legs.py`. Prices: `work/line-engineer/costs.py`. Map sources: `fetch_map.py`. All of it is our own idea; no town, owner or company has agreed to anything.
