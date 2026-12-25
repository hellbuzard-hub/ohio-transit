# Inventor: ten ideas, two kept

**Answer.** Keep these two.
1. **A swap yard at the edge of each city.** Stop the line where I-71 still has room. Trucks run short turns into town, one box in and one box out each time. That cuts the last leg from about $258 to **$133 a box** ($103 to $170), all guesses.
2. **A handoff port at each end, with a car that also takes a 53 ft box.** Trucks that only cross Ohio trade boxes and turn for home. It could draw **up to about 1,100 boxes a day** (600 to 1,700, guess), against 92 we can name.

**Neither one fills 10,000 a day.** That many boxes puts about 3,200 on an average mile of I-71. The state counts [15,462 trucks a day there](https://tims.dot.state.oh.us/ags/rest/services/Roadway_Information/Road_Inventory/MapServer/0) (2025, both ways, Clinton to Wayne County). So 10,000 means winning one truck in five, or about half of the big trucks hauling goods that fit a box (guess). At 15,000 it is about three in four.

Every sum is in `ideas.py`. Truck and car prices come from `sim/costs.py`; most are guesses. Savings are running cost only. The I-71 track adds about $91 a box at 10,000 a day.

## The ten

| Idea | The number that could kill it | Verdict |
| --- | --- | --- |
| 1. Swap yard at the city edge | A turn over **2.0 hours**. I get 1.44 (1.13 to 1.84) | **Keep** |
| 2. Handoff port and 53 ft box | Pays only past **171 road miles**. We have 205 | **Keep** |
| 3. Run cars on Cleveland's Rapid transit tracks at night | 480 cars each way in 4 hours (guess), **27%** of the 1,749 needed | Dead |
| 4. The state ships its own road salt in the gaps | About **72 boxes a day**, perhaps 36 far enough (guess) | Too small, but worth asking: the state is the shipper |
| 5. Rent 4,333 car batteries to the power grid | $4.6 million a year, **$1.53 a box**, at [$333 a megawatt-day](https://modoenergy.com/research/en/pjm-capacity-auction-2027-2028-reliability-price-cap-elcc) and 58% credit (guess) | Dead |
| 6. One long load across several locked cars | **10.2 ft** tall at most, and about $1 a box (guess) | Dead |
| 7. A box that bakes, cures or cools as it rides | Only 3.1 hours aboard; spares **$8 a trip** (guess) | Dead |
| 8. Carry whole road trailers, so nobody needs a box | The floor must sit **7 in** above the rail. Ours is 46 | Dead under these bridges |
| 9. Rent the empty pipe for data cable | $2.3 million a year (guess), **0.8%** of the track payment | Dead |
| 10. One track in place of two | Saves about $1.4 billion (guess), but one stuck car stops **100%** of the line | Dead |

## Keeper 1: the swap yard

![Swap yard](swap_yard.svg)

A truck drops a box at the plant, picks up another and leaves. The box waits on wheels at the plant's own door, so the driver never does.

| 138 mile trip | Cost a box | Against a truck, $532 |
| --- | --- | --- |
| City end by truck, as priced now | $625 | 18% dearer |
| **One swap yard** | **$500** | **6% cheaper** |
| Swap yards at both ends | $634 | 19% dearer |

- **When it pays:** past 123 miles with one yard, 188 with two. Cincinnati to Cleveland, 227 miles with a yard at each end, comes out 9% cheaper.
- **Size at 10,000 a day:** 3,147 turns, about 380 trucks out at the peak hour and 393 yard stands. At 15,000: 4,684 turns, 560 trucks, 586 stands.
- **Cost:** about $185 million in stands, before land and ramps. It could replace about 1,139 stands at city plants ($535 million). Raising the line into the cities costs $3.1 to $4.7 billion; track beside a railroad, $238 to $357 million a city (law-and-permits).
- **First test, about $23,000 (guess), no track needed:** two trucks and ten trailer frames for ten days, on a real 12 mile city run. Pass if the average turn is under 2.0 hours and half the boxes come back full.
- **Weak spots:** it misses the 25% saving target. A driverless truck does the whole trip for $378. Cleveland would see about 146 trucks an hour each way at the peak.

## Keeper 2: the handoff port and the 53 ft box

![Handoff port](handoff_port.svg)

A driver from Kentucky drops a northbound box near Cincinnati, takes a southbound one and sleeps at home. The truck was passing anyway, so no local leg is added.

- **Saving:** $566 against $601 by truck, 6%. It wins 71% of the time.
- **How many:** 10,149 trucks a day pass the thinnest mile. I take 70% as big trucks, 25% as going end to end and 60% as goods that fit a box, all guesses. If a fifth of those switch, that is 217 a day, not 1,100.
- **Why 53 ft.** This is the part of our design I would throw out: a car that takes only a 40 ft box. A 40 ft box holds about [20 pallets, a 53 ft one 26](https://rxo.com/resources/shipper/intermodal-containers/). For light goods our 31% saving is really **11% a pallet**. With a 53 ft box it is 28%.
- **What a 53 ft car changes:** it is about 13 ft longer. The box is [102 in wide](https://seabox.com/products/detail/SB5531.9-53ft-dry-freight); our car is 96. I did not find where its lifting holes sit, so the port carts may not fit it. Frame, curves, side room and lock spacing all need checking.
- **Cost:** about $95 million at 217 boxes a day and $270 million at 1,100, for two exits, stands and cars (guess). Designing the longer car is extra.
- **First test, about $27,000 (guess):** two trucks trade 53 ft boxes near Columbus for 20 nights. Before that, ask the state for its truck trip data. Drop the idea if under 10% of I-71 trucks go end to end.

## The other questions

- **At night or in the gaps:** road salt. It is the only freight here that the state itself controls.
- **What a box can do as it rides:** nothing worth paying for. Three hours is too short.
- **What only Ohio could make:** I found nothing I can prove. My best guess is one product built across several cities, with parts sent every 10 minutes.

## Changes I ask for (`numbers.json`)

Three new rows: city leg $133, pays past 123 miles with one yard, and 15,462 trucks a day on I-71. One request: have the car engineer study a second, 53 ft car. I changed no existing number.

## Not checked

- The 630,000 tons of salt a year came from a search summary; the page would not open, so it counts as a guess.
- The end-to-end share of trucks is the weakest guess here. I found no count.
- The Rapid idea died on the number of cars alone. I did not check its bridges, wires or night hours.
- `load.json` now says 4,333 cars owned at 10,000 a day. The lead's note says 3,667. I used 4,333.
- I did not price driverless trucks on the yard runs, yard land or road ramps.
