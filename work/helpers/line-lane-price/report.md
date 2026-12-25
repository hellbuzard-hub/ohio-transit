# Lane or track on I-71: track wins

**Answer.** Two slab tracks beat two fenced, paved lanes on the 243 miles of I-71: about $562,000 against $676,000 per mile a year at 6,000 boxes a day, building and running together. The lane wins only where track needs more than about $2.3 million a mile of extra work that a lane would not, for example rebuilding more than one road bridge every 3 miles.

Slab track is rail fixed to a concrete slab instead of laid on stone. A mile here is a mile of route, both directions. A car-mile is one car moved one mile. Proof: `python3 work/helpers/line-lane-price/lane.py`. Its last two lines are the "done when" lines. Output is saved in lane_result.txt.

| Low / likely / high | Two slab tracks | Two paved lanes |
| --- | --- | --- |
| Building, $ million per mile, guideway only | 4.9 / 8.1 / 15.1 | 3.5 / 6.1 / 9.8 |
| Running, $ per car-mile (energy, wheels or tires, renewal) | 0.12 / 0.22 / 0.44 | 0.33 / 0.53 / 0.95 |
| Running, $ thousand per mile a year at 6,000 boxes | 83 / 155 / 302 | 230 / 368 / 658 |

- **Building is too close to call.** Stone track is $1.9 million a track-mile bare, $3.1 million with land and design (Iowa DOT, 2026). Slab adds 28% to 30% (German and Japanese figures). Two lanes are $3.5 to $6.1 million (Iowa, 2026). An Ohio Turnpike two-lane rebuild in 2014 cost $5.8 million a mile. None of these is a lane built for this car.
- **Energy: tires use 71% more**, 2.37 against 1.39 kWh per car-mile (spread 35% to 151%). It is the force sum in spec/check.py with rolling changed from 0.002 to 0.006. The first guess of 65% holds.
- **Tires: 20 to 24 a car, not 16 to 18.** Common truck tires carry 5,675 lb each in pairs, so a 111,200 lb car needs 20. Six axles (24 tires) keep each axle under the 20,000 lb limit Interstate pavement is built for. Sixteen needs heavier-rated tires at 93% to 100% of their limit. Tires cost about 6.7 cents per car-mile; truck fleets paid 5 cents for 18 tires in 2025. Four steel wheels cost about 1 cent.
- **Repaving.** Ohio's schedule repaves asphalt at years 14, 24 and 34. At Iowa's prices, with a rebuild at year 35, that is $159,000 per mile a year. Slab track needs about $54,000 (rail life and upkeep there are guesses).
- **Money.** A lane adds $53 to each box trip. The swarm falls from 31% cheaper than a truck to 21%, under the 25% target. Energy and tires alone cancel the lane's cheaper building.
- **Winter grip and stopping from 45 mph.** Tires on a wet road: 214 ft. Packed snow: 358 ft (guess). Ice: 697 ft (guess), the same as steel on wet rail at the sheet's 0.1 g. On the worst rail (wet leaves or ice, grip 0.05) steel needs 1,373 ft, far past the 750 ft target. A tire car can slide sideways on ice. A rail car cannot.

**Where the lane wins.** (1) Under bridges, if Ohio's 21 ft rule binds track and a lane only has to meet the 16 ft road rule. I did not check that law. A new two-lane road bridge over an interstate is $6.3 million (Iowa, 2026). (2) Steep ramps and tight turns to factory doors: in the wet a tire car brakes about three times harder than the sheet's 0.1 g. (3) It needs no switches ($133,000 to $282,000 each in 2010). But one car cannot run on both, so this is a choice for the whole line.

**Prices for the line engineer** are in unit_prices.csv: 93 rows, each with a link or the word guess. Concrete barrier $165 to $189 a ft (ODOT bids, February 2026). Fence $58,000 to $198,000 a mile, both sides (2010). Retaining wall $71 to $99 per sq ft all-in (Ohio Turnpike bids, 2018). Bridge carrying one track over a road $3.5 to $5.5 million; reworking a road bridge so a track fits under it $2.2 to $3.3 million (both 2010). The 2010 prices are bare; their source adds 54% for unknowns, design and management.

**Could not find.** The federal bridge price per sq ft and highway cost tables (the fhwa.dot.gov pages gave server errors). A US price for slab track under freight. A cost index reaching back to 2010, so old prices are raised only by the 68% rise since 2021. Measured tire grip on snow and ice. Ohio's power price. I guessed that a tire car weighs the same as the rail car. Several physics numbers are from Wikipedia tables that cite textbooks.

**Planning numbers.** Energy uses the sheet's 44,000 lb car. The tire count is also shown for 38,000 and 45,680 lb.
