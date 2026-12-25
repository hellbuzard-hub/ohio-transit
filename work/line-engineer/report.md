# Line engineer: where it runs and what it costs

**The middle of I-71 has room for two tracks, except inside Cincinnati, Columbus and Cleveland.** The base plan is 227 miles: 160.5 along I-71 and 66.5 on farmland round Columbus, past Rickenbacker and Intel. It likely costs **$5.4 billion, or $23.8 million a mile** ($19.0 to $41.4 million), without the power cable, substations, cars and ports.

**Two problems.** One bridge has no height on record. And the line misses the factory planner's first three customers.

| Done when | Result | `python3 work/line-engineer/check_line.py` prints |
| --- | --- | --- |
| Every mile of I-71 has a cross-section and a cost | **Met** | 2,481 of 2,481 tenths of a mile |
| 6 in to spare under every bridge | **Missed by one bridge** | 109 of 110 proven; the lowest leaves 11.9 in |
| No road crossings | **Met on the main line** | 0 of 80 roads and 7 railroads met at their own level. Side tracks to plants are not laid out yet |

## 1. Where it runs

| I-71 miles | Where | Why | $ million a mile: low / likely / high |
| --- | --- | --- | --- |
| 0 to 25.4 | Not built | Cincinnati, **middle full** | 225 / 310 / 470 if raised |
| 26.5 to 94.8, less the next row | Middle, slab track | 84 ft between the lanes, or about 60 | 18-23 / 21-29 / 39-51 |
| 34.2 to 36.1 | Our own bridge, north side | I-71's twin bridges over the Little Miami River are 15 ft apart | 59 / 90 / 141 |
| 94.8 to 139.2 | 66.5 miles of farmland, stone track | Columbus, **middle full** from 100.5 to 122.5 | 14 / 18 / 29 |
| 139.2 to 231.4, less the next row | Middle, slab track | About 54 to 62 ft between the lanes | 20-21 / 25-26 / 44-46 |
| 178.4 to 180.9 | Our own ground | The two roads split round a hill | 15 / 19 / 36 |
| 234.3 to 248 | Not built | Cleveland, **middle full** | 225 / 310 / 470 if raised |

Slab track is rail fixed to concrete instead of laid on stone. Both tracks run in a trough 40 ft wide between concrete walls. `costs.csv` lists every stretch.

**The middle is not the cheapest place.** It costs $24.6 million a mile, beside the highway $22.6 million, farmland $17.8 million. It wins because the other two mean buying about 2,270 acres. Farmland is the fallback if the state refuses: about $1.1 billion less, though hills in the north would eat some of that.

## 2. Bridges

- **Height.** With the 46 in floor, a bridge must stand 14.67 ft above the lanes. That allows 2 in for bounce, 1 for track error (guess) and 6 to spare. The lowest is 15.16 ft, at mile 151.92. The track never has to dip.
- **The one left** is State Route 314, mile 155.06. The state's [inspection report](https://smsreports.dot.state.oh.us/CreateReport.aspx?SFN=5903238&IsBIA=true) leaves its height blank. I expect a pass: Ohio asks [16.5 ft](https://dam.assets.ohio.gov/image/upload/transportation.ohio.gov/roadway/ld1/figures/302-1) of a new bridge over an interstate, and the one it replaced stood [17.0 ft](https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/query?where=STRUCTURE_NUMBER_008%3D%275903211%27&outFields=*&returnGeometry=false&f=html). Someone has to measure it.
- **Legs** stand in the middle at 93 bridges, and likely at the other 17. The tracks pass on either side, behind crash walls. No leg moves.
- **The lower car is worth** $2.5 million in all on slab track ($0.02 million a mile), by saving 17 dips. It also makes stone track possible, about $0.9 million a mile cheaper, with 26 dips. I keep slab: stone track is jacked up as it is maintained, which eats the spare height.

**Which height rule?** Ohio's design manual asks [16 ft](https://dam.assets.ohio.gov/image/upload/transportation.ohio.gov/roadway/ld1/figures/302-2) for a bridge that stays over a rural interstate, but [23 ft](https://www.dot.state.oh.us/Divisions/Engineering/Roadway/DesignStandards/roadway/Location%20and%20Design%20Manual/Section_700.pdf?ID=181) for a new one over a railroad. [State law](https://codes.ohio.gov/ohio-revised-code/section-4957.35) says 21 ft above the rail. Our new farmland bridges give 23 ft 4 in. Over the middle, 108 of 109 are short of 21 ft, by up to 6.4 ft. Digging the track down would cost $213 million for 21 ft (93 to 392), or $330 million for 23.3 ft (151 to 544).

**Cheapest legal way:** leave the old bridges alone, and have the law that creates the line let them and their replacements keep their height. **A lawyer must check:** does "built over the track" reach a bridge that was there first? Is a state-owned line a "railroad"? The law names counties, cities, townships, companies and persons, but not the state, which maintains all 110. Does that matter? The line also needs [federal approval](https://www.law.cornell.edu/cfr/text/23/710.405) to use interstate land.

## 3. Track or lane

**Track, if the traffic comes.** At 6,000 boxes a day, track costs $562,000 a mile each year to build and run, and a fenced lane $676,000 (the lane helper's sum, re-run). Tires use 71% more energy. At 1,000 boxes the gap is only $35,000. **If the 21 ft law binds, the lane wins at about 3,000 boxes a day or fewer.** The factory planner guesses about 1,240 could ride today. One car can't run on both.

## 4. To a factory door

A ramp climbs between the two tracks, crosses one side of I-71 on a 300 ft bridge and comes down at the port: $25 million (16 to 42). On farmland it is a plain side track, $7 million (6 to 12). A fenced single track then runs to the plant, about $4 million a mile plus $5 million for each road bridge.

## 5. Weather, noise and trouble

- **Snow** goes in the strip between the tracks, which holds 2.4 days like the worst in 11 Januaries.
- **Water** leaves by a 24 in pipe sized for a 50-year storm.
- **Noise** at a house 150 ft away rises 0.2 decibels by day and 1.6 at night.
- **Deer** should not clear an 8.8 ft wall and screen, but it traps them on the highway. An outside fence is about $0.5 million a mile (guess), not in the price.
- **A truck that lands on the line and gets hit:** about once in 40 years, but my range is 582 years to 1. Mostly guesses.
- **Fire trucks** park on the highway shoulder, with a gate every quarter mile on each side.

## What worries me

1. **The first customers.** The two Cleveland-Cliffs plants and the Columbus brewery are 8 to 14 miles off in a straight line, inside the full cities. Reaching the Cleveland mill along I-71 costs about $4 billion (2.9 to 6.1) for about 34 boxes a day. Start with customers at the ports: 13 of the planner's 20 new sites are within a mile of the line.
2. **Room.** We have the 8 ft beside each track that [Ohio law](https://codes.ohio.gov/ohio-revised-code/section-4963.42) asks. The state's manual normally wants 18. Highway shoulders shrink to 7 or 8 ft at miles 91 to 95 and 226 to 231. The state must allow both.
3. **No fourth lane.** In a 60 ft middle the trough takes the last room, and closes the gaps police use to turn round.
4. **Two national scenic rivers,** the Little Miami and Big Darby Creek, need their own review.
5. **The farmland route** is good to about half a mile. Nobody has checked it house by house.

## Where I differ

- **Bridge helper:** 73 of 235 too low for the old car, over all 248 miles. I get 17 of 109 on the base plan, allowing 3 in more for bounce and track error. Both are right.
- **The lead's extra check** tests all 235. The three too low are in cities the base plan avoids.
- **My slip:** re-running the bridge helper's `build_table.py` rewrote `work/helpers/line-bridges/bridges.csv` with its own newer rulings. I have used a copy since.

**Is the price sane?** [Iowa](https://iowadot.gov/media/12889/download) builds a new four-lane rural interstate for $13.1 million a mile. The auditor found rail lines planned at $27 million (Utah) and $99 million (Las Vegas, in a highway median). I add up every low and every high, so the true spread is narrower. `costs.py -v` lists every price with its link.

**Files:** `route.geojson`, `bridges_over_route.csv` (the work at each bridge), `farmland_crossings.csv`, `costs.csv`, `numbers.json`, and five drawings: `section_middle.svg`, `section_at_bridge.svg`, `section_other.svg`, `exit.svg`, `mile_strip.svg`.
