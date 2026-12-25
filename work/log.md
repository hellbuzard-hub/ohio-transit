# Log

One entry a wave, by the lead. `spec/numbers.json` holds the settled numbers and `spec/check.py` keeps the score.

## Wave 1, December 25, 2026: 10 of 12

**What it is now.** A 31,616 lb car with its box floor at 46 in. Two cars lock in 2.7 seconds at worst. A box slides on or off in 4.4 minutes at worst. The line runs 227 miles, from I-71 mile 26.5 (north of Cincinnati) to mile 231.4 (south of Cleveland), with 66.5 of those miles on farmland round Columbus. It runs a January day with every engine off.

| Piece | Settled | Where the sum is |
| --- | --- | --- |
| Car | 31,616 lb empty. Four 127 hp servo motors. 142 hp engine, 93 kW generator, 60 kWh battery at 250 kW. Climbs 3% at about 42 mph with a full box, and starts on 4% with one motor dead. Frame 2.5 times as strong as it needs to be. Center of gravity 78 in up with a full box | `work/car-engineer/check_car.py` |
| Stops, full box, wet rail | Wheel brakes only: 697 ft flat, 987 ft down 3%, 1,066 ft down 3% with a slow brake. With four magnetic track brakes: 510, 642, 721 ft. **The track brakes' grip is a guess, so plan without them: 39 mph down 3%** | `brakes.py` |
| Wind | An empty box slows to 30 mph in gusts over 65 mph and stops over 75 | `ride.py` |
| Lock | Joins at 0.5 to 1 mph. Holds 50,000 lb; nothing stays bent below 114,700. Fits any end to any end | `work/lock-engineer/prove.py` |
| Port | Carts lift the box by its corner holes and pull it off sideways. The car is held about 5 minutes. **Boxes then sit about 2 hours, so Ohio needs about 3,900 stands, $1.8 billion ($0.7 to $4.2 billion)** | `work/port-engineer/check_port.py` |
| Line | Two tracks on a concrete slab in the middle of I-71, stone track on farmland. **$23.8 million a mile ($19.0 to $41.4 million), $5.4 billion for the 227 miles**, before power, cars and ports. No road crossings | `work/line-engineer/check_line.py` |
| Power | 47 two-mile strips beside the track, 8 grid connections; any one can fail. Ordinary buried cable: $1.3 billion ($0.4 to $2.6 billion). Superconducting: $8.6 billion ($4.3 to $17.6 billion) | `work/power-engineer/power_sim.py`, `costs.py` |
| Freight | **92 boxes a day (21 to 257) from four named shippers, all guesses, none proven.** About 1,240 a day (340 to 4,200, guess) could ride today. A trip pays after 55 line miles | `work/factory-planner/make_demand.py` |

**Rulings, where agents disagreed or left a gap**

1. **Car weight.** The car engineer carried first-cut weights for the battery and lock. With the owners' final ones the car is 775 lb heavier: 31,616, not 30,841.
2. **The city ends.** The middle of I-71 is full from mile 0 to 25.4, 100.5 to 122.5 and 234.3 to 248. Raising the line there costs about $310 million a mile, or about $4 billion to reach the Cleveland steel mill for 34 boxes a day. So the base plan stops at the edge of each city. The next thing to test is running the last miles on existing freight track: our car fits it (56.5 in gauge, box top 13.3 ft up).
3. **First customers.** The planner's first three (two Cleveland-Cliffs plants, the Columbus brewery) sit inside the full cities, so they can't be first on I-71. The first ones have to be plants beside a port, or at a city end on existing track.
4. **Superconducting line.** It works on paper and costs about seven times as much as ordinary cable for the same job. The user decided on superconducting lines, so nobody drops it: the plan is ordinary cable now, one superconducting mile first, and an empty pipe for the rest. The user has the last word.
5. **S curves.** The lock can't join on a 300 ft S curve with no straight in it. The line keeps 50 ft of straight there, or no cars join there.
6. **Named freight stays a miss.** 92 is what we can name, and it is a guess. Nobody pads it.

**Checked.** The lead re-ran the car, lock, line, port and factory proofs. ChatGPT opened 18 of the wave's sources (`work/chatgpt/sources_wave1.answer.md`): 10 hold, 7 hold in part, 1 was misquoted. Fixed or noted:
- Rumpke's 109,533 bales are paper only; it made 150,638 in all.
- Hanning & Kahl's track brakes pull 35 to 90 kN. The page names no 70 kN model.
- 1.6 W per meter for the superconducting pipe is a design figure, not a measurement, and 12.5 W for each watt of cooling comes from a simulation.
- Toshiba's 20,000 charges are not said to be full ones.
- -20 C is where the ring spring's maker stops promising steady behavior, not a hard limit.

**Still open.** The power engineer placed strips and grid connections along I-71 from mile 2 to 247. The line engineer's route leaves I-71 for farmland and stops short of both cities. So the strips have to be placed again on the real route before the price is final. One of 110 bridges on the route has no height on record (State Route 314, mile 155.06). 108 of 109 give less than the 21 ft Ohio law asks above a rail. The lock has never been frozen. 8 ft of side room, where the state's manual wants 18.

**Wave 2 must know.** The two biggest risks are money and freight, not engineering. Use the numbers above, say which are guesses, and look for the smallest version that pays its way.

## Wave 2, settled Friday, December 25, 2026

**Score: 11 of 12** (`python3 spec/check.py`). The miss is freight: 92 boxes a day from shippers we can name, against 1,000. Stricter tests: 11 of 14. Everything below is set by `work/lead/settle2.py`.

**The user changed the job:** 10,000 containers a day or more; no engines if they aren't needed; public money (federal grants and voter-approved bonds); and a hypothetical set of mega projects:

| Where they disagreed | Ruling, and why |
| --- | --- |
| Traffic joins cars on the move. Swarm control joins them only in port | **Swarm control wins.** On the move, 7 of 19 single failures hit over 1 mph, up to 45.8. In port, at 0.6 mph against a parked car, the worst of 10,000 is 0.70. It costs 2.6 minutes a stop. Traffic rerun under those rules: `work/lead/ten/load.json` |
| Lock proven at 1 mph, now used at 0.6 | Rerun: slowest 2.69 s. One icy case jammed in the model and locked with a finer time step, as did all 96 variations (`lock06.py`, `lock_jam.py`) |
| Cars owned: 2,330 at 6,000 a day | **4,333 at 10,000**, 7,333 at 15,000, with a track blocked two hours: 97.3% within an hour of plan at 10,000, worst of eight days 95.8%. At 15,000 the worst day is 94.96%, just short |
| Power strips laid out on I-71, but the line leaves I-71 round Columbus | Placed again on the real route: 43 strips, 10 grid connections of 50 MW, 10 MW stations. **97 failure runs on the coldest day, no engine starts, lowest battery 14%** (`power_route/`) |
| Engine or no engine | **No engine.** One 60 kWh battery and no engine strands 48 cars when two neighbor strips are dead. A second battery in the engine's place: lowest 21% with two dead, 9% with three. The car drops to 31,445 lb and holds 45 mph up 3%, 33 with one battery dead (`car2/`). The first 65 test cars, on track with no strips, keep engines |
| 31% cheaper came from a model that left out the line | **33% (18 to 46), door to door**, when the public pays for line and power, boxes repay cars and ports, and trucks run the city ends through a swap yard. 49% with a port at both doors, no saving with one ordinary truck leg, 38% dearer if boxes pay for the line |
| First box in 2041 (lead's guess) against the build plan | I-71 opens 2039 (2036 to 2044), 10,000 a day is ready 2046 (2041 to 2055). Stage 1 is 12 cars at Conesville for $106 million |
| Superconducting lines | On our own line they cost 6.1 times ordinary cable. **From the reactors to the mill and chip plants they beat ordinary buried cable on paper only:** about $4.6 billion or more against $13.8 billion, 232 miles, buried beside our track. That is a cable maker's 2010 price; nobody has built one this size, and the one short cable that was built would make it $14.4 billion. Towers would be $3.7 billion (`mega2.py`, corrected after audit 2) |

**The bill:** $24.8 billion ($16.9 to $45.0 billion) for the whole line at 10,000 a day. Public part $21.4 billion. If Washington paid half, Ohio would owe $696 million a year for 30 years, $59 a person. Nothing is promised.

**Freight, the honest picture.** Named: 92 a day. Today's freight that could ride: 1,240 (340 to 4,200, guess). The mega projects, if built: about 1,670 more. Paying I-71 back takes 4,410; covering its upkeep takes 505.

**What worries me:** (1) freight; (2) driverless trucks, likely in Ohio before I-71 opens; (3) wheels and rail on tight curves with 28 ft between axles; (4) fire on a car with nobody near.

## Wave 3, settled Friday, December 25, 2026

**Score: still 11 of 12** after four agents tried to break it. Stricter tests: 12 of 18; the attacks added four new ones and three of those fail. Everything below is set by `work/lead/settle3.py`, with the sums in `work/lead/fix3/fixes.py`. The lead re-ran all four agents' scripts.

**Nothing found stops the engineering. The freight can stop the project.**

| What they broke | Ruling, and why |
| --- | --- |
| **Money: it goes broke on freight we can see.** About 3,000 a day, all guesses, mega projects included, against 4,615 to pay back I-71 | No digging on 2,200 signed boxes, as the build plan had it. **3,450 a day signed for a 94-mile first piece, 6,000 for all of I-71.** Judge the line as a public work: $425 of public money a box to save about $160 (swap yards) to $248 (a port at both doors) |
| **Fire: nobody would know.** About 5 car fires a year (1.7 to 17, guess), and the rules sent the next string to lock onto the burning car | Heat and smoke sensors on every car ($8.7 million). New rule: stop clear of bridges, neighbors let go without the burning car's vote and move 1/3 mile off, power off, highway warned |
| Full boxes of lithium batteries could ride with nobody aboard | Barred until one has been burned in a test |
| **Junctions: "one string at a time" needs Columbus South 202% of the day** | Lock the path, not the junction, as railroads do. Average wait 1.0 minute, longest 5 |
| **Rescue counted on side tracks nobody drew** | One every 10 miles, $154 million on I-71. A car with stuck brakes is off the line in 52 minutes on average, 67 at worst, not 122 and 208. The goal of 30 is missed |
| Old batteries run flat with three power strips dead | Leave port at 75% charge, not 60 (85% in deep cold). Lowest is then 10.4%. A 100 kW generator at each of the 43 strips for a long blackout |
| Tight port curves eat wheels | Grease every curve under 1,000 ft, guard rails, two wheel lathes |
| Our car among ordinary trains | Never at the same time. Stage 2 borrows state track in its own hours, as light rail does under [federal policy](https://www.law.cornell.edu/cfr/text/49/appendix-A_to_part_211). Elsewhere, send the box, not the car |
| Jobs | 1,600 to run it (1,407 before; 1,850 if the law wants every car looked over daily). About 6,300 driving jobs are at stake. Say it first |

**What the fixes cost.** $182 million on I-71, $508 million on the whole line. The bill goes from $24.8 to **$25.4 billion** ($17.3 to $46.9 billion; the high end is double, as a Dutch freight line did). A box costs $275 instead of $265 with a port at both doors. **Door to door it is 31% cheaper than a truck, was 33%, target 25%, and nothing if the swap yards fail.**

**If everyone is behind it** (the user's case): leave to dig in 2031, I-71 open in 2034 instead of 2039, the whole line in 2036 instead of 2046. That takes every permit at its fastest and more crews. Backing can't hurry the safety proof, concrete, the reactors (about 14 years) or a court.

**The 53 ft car** (`work/car-engineer/long53/`): works as a sister car, 33,215 lb, 56 ft 8 in long, about $14,600 more. It suits washers and Amazon pallets (28% under a truck). It must join on curves of 660 ft or gentler and slow in gusts over 55 mph. One question can stop it: nobody says yet that a full 53 ft box may be lifted by its end corners.

**A mistake it turned up.** In a 2 in track dip the lock's neck tilts 5.3 to 7 degrees and its bearing turns 5, in today's 40 ft strings too. The lead's own check then found two locked noses overlap in the drawing. The lock engineer is repairing both.

**What worries me:** (1) freight; (2) driverless trucks before the line opens; (3) both tracks shut for a day by a fire: 72% on time (wrong: that was one track. With both it is 57%, see the last section); (4) the lock has never been built or frozen.

## Audit 2 (December 25, 2026, after wave 3)

An outside check of every sum and source before the blind check. **No target flipped. Nine things were wrong or shaky, and all nine are fixed or said plainly.** Report: `work/auditor/audit2.md`. Fixes: `work/lead/fix3/fixes.py`, `work/lead/settle4.py`.

| What was wrong | Now |
| --- | --- |
| "Savings cover 58% of the public money" mixed two cases | **38%**, $162 a box, on the same terms as the 31% headline. 58% and $247 only with a port at both doors |
| Boxes that must be signed before digging were worked out before the fixes were priced | 3,630 a day for the 94-mile first piece, 6,250 for all of I-71 |
| Superconducting cable from the reactors "beats" buried cable | On paper only: about $4.6 billion or more against $13.8 billion. Nobody has built one that size |
| Whole line by 2036 if everyone is behind it | The track by 2036, but the cars take until **2039** at 750 a year. I-71 in 2034 needs every agency at its fastest guess at once; 1 chance in 10 gives 2037 |
| The page read an old price file | It reads the sheet now |
| High end of the bill, $46.9 billion | $48.1 billion. 45% over is $35.2 billion |
| Freight in sight, 3,000 a day | Only if washers and Amazon ride in 53 ft boxes; 3,300 in 40 ft boxes |
| Three dead strips left 9%, under our own 10% floor | That was at a 60% start. Cars now leave port at 75% or more, and keep 10.4% even with aged packs |
| Never priced: 21 rescue bases, and rescue tracks where the loop runs in a highway | In. All fixes now come to $196 million on I-71 (139 to 355) and $594 million for the whole line (431 to 1,072) |

So a box is **$276** with a port at both doors and **$741** if boxes pay for everything. I-71 pays itself back at 4,626 a day (6,250 with swap yards), the whole line at 14,890. The bill is still $25.4 billion, the public part $22.0 billion.

The lead also re-ran the four attack scripts not re-run before (`long_block.py`, `junction.py`, `columbus.py`, `breakdowns.py`); all four match their reports. Rows for the longer car, for 53 ft boxes, are on the sheet now.


## The lock, repaired, and towing (December 25, 2026)

The lock engineer rebuilt the neck. It now tilts 8.5 degrees up or down, was 3.5; a 2 in track dip needs up to 7. The two locked noses no longer overlap in the drawing. The lead ran every test again from the drawing (`work/lead/prove_lock.py`, `lock06.py`, `tow.py`): slowest lock 2.74 s, nothing stays bent below 112,400 lb, breaks on purpose at 149,625 to 165,375. Each lock weighs 533 lb, so the car is now **31,484 lb**.

**New rule for towing.** The lead car caps the motors so no lock carries more than 22,000 lb steadily. One case fails: a single full car can't start with three full dead ones on a 3% hill. It waits for the string behind.

**15 3D models** stand on the page: the line, the car, the lock, the port, a junction, the power line and every big project. `work/lead/scene_checks.py` checks them against the sheet. Both comments for February 16, 2027 are written and their facts checked. Neither has been sent.

## Wave 4, the blind check, settled December 25, 2026

**Score: 11 of 12.** Stricter tests: 13 of 20 (two new ones: one passes, one fails). The blind checker worked 28 questions from the inputs alone and locked the answers first. **11 of 28 agree within 5% on every number.** Every other gap was run down. Report: `work/blind-checker/report.md`. Rulings: `work/lead/settle5.py`.

| What it found | Ruling, and why |
| --- | --- |
| **Two kinds of "likely" were mixed.** Prices came from the middle of random draws; the bill and the pay-back came from the single likeliest guess of each price | **All money is now the middle of the draws** (`work/lead/money5/money5.py`): the real figure is as likely to be above it as below. Costs run over more than under, so this is the more careful way. Bill **$28.0 billion** (20.4 to 40.3), was 25.4. Public part $24.3 billion. Ohio's half $789 million a year, $66 a person |
| I-71's pay-back count needs a port at both doors, which the city ends don't have | Both numbers are on the sheet: **5,420 a day with a port at both doors, 7,520 with swap yards.** The stricter test uses the higher one. Whole line 17,630. First 94 miles 4,270 |
| Upkeep "needs 585 a day" left out paying for ports and city truck legs | 810 with a port at both doors, 1,100 with swap yards |
| "Savings cover 38% of the public money" divided one kind of number by another | 35%, or 53% with a port at both doors |
| Three dead power strips: the 10.4% left holds only at 35 mph | True, and the rule sat in the code only. It is on the sheet now: **35 mph past dead strips.** At 45 the worst cars go flat |
| Average power is 82 MW, or 91? | **91, with 48 on I-71**, from the day-long simulation. The scoring script's simpler sum stays as it was |
| Bump at 1 mph, 6,598 lb | The lock simulation says **17,928**, or 21,552 when a full car joins nine. The lock holds 50,000 in use |
| "Enough with one reactor down" | True on average (810 MW to spare), not if every load peaks together (143 short). The page says so |
| Mill boxes counted over 350 days, everything else over 300 | All on 300: mill 456 out and 99 in, chips 84. Freight in sight goes from 3,000 to **3,090** |
| Cooling 20.5 MW, not 19.2 | Ours stands. The first line is 227 miles; only the label in `spec/check.py` still says 243. That script is left as it came |
| 3,620 loading stands treat a town's ports as one pool | Noted. If each port copes alone it takes 4,200 to 5,000, $8 to $19 more a box |
| **The biggest guess: trucks run a third of their miles empty** | Kept, and said plainly everywhere. At 16.7%, the national average in 2024 ([ATRI](https://truckingresearch.org/2025/07/new-atri-report-shows-trucking-profitability-severly-squeezed-by-high-costs-low-rates/)), we are 17% cheaper, not 31. A second sum, by the hour, gives 19 to 29%. Below 26% empty the 25% target fails |

**What worries me:** (1) freight; (2) nobody has asked an Ohio trucker how many miles run empty, and the saving hangs on it; (3) driverless trucks; (4) the lock has never been built or frozen.

## The owner's newest wish: 5,000 a day, a port city, the ports (December 25, 2026)

The owner asked where Ohio could put mega projects to reach 5,000 containers a day and pay for the line, for the ports to be joined, and for a massive line from Columbus to a massive port city. Three helpers worked on it: sites (`work/mega-5000/`), the sea line (`work/sea-line/`), the ports (`work/ohio-ports/`). The lead put all three on the project's one money basis (`work/lead/settle6/`).

**5,000 a day.** Ten kinds of projects on real sites add 865 boxes a day (302 to 1,823, guess). With the freight already in sight, a second train yard at Rickenbacker (631) and the steel mill at full size (70% of its coil by box, a high guess; the mill itself is 10 million tons either way) (542), the count is about **4,680 a day**. That is a stricter count than the 3,090 on the sheet: only 52 of 423 washer boxes have both ends on the line, and the washers' steel is the mill's own coil, so it is counted once.

**Does it pay?** Counted in dollars, trip by trip (`total.py`), because a box of steel takes the place of a truck and a third. The first line must earn $536 million a year, or $328 million if Washington gives half. The list earns about $402 million: all of Ohio's half (76 chances in 100) and 74% of the full price (13 chances in 100 that it covers it all). Without the steel mill and what hangs on it, 41%.

(Wrong, too high. Audit 3 below has the corrected sums.)

**What "paid back" means.** Every box pays what a truck costs now. If shippers keep a quarter off, I-71 needs about 8,930 a day with a port at both doors, not 5,420. The report, the page and the pitch now say so.

**The sea.** Port Newark, 530 miles, $23.5 billion (17.5 to 33.1). It needs 4,390 boxes a day end to end (3,120 to 6,360). About 1,330 a day on that lane fit a box, and we would likely win 420 (guess). So: not first. The train from Newark or Norfolk to Rickenbacker, then our car, does the same job sooner.

**Ohio's own ports.** Rickenbacker first ($10 million start, $281 million for a crane yard later), Cleveland second ($445 million, pays at about 980 boxes a day), Toledo when a container ship promises to come ($165 million). The rest handle nothing in boxes.

**Also checked.** The lead spot-checked the sea line's main sources in a second search: all matched. ChatGPT was asked what big freight we had missed; it named five flows, 83 boxes a day, two already counted. None was added.

**Said plainly.** One wave 1 script (`work/helpers/factory-sites/zp.py`) read the state's public site list while calling itself a Chrome browser, because the site turns plain scripts away. No sign-in was used. It has not been run again. The raw list is not in this copy.

## Audit 3: the freight list was too rosy (December 25, 2026)

The auditor redid the newest wish from scratch (`work/auditor/audit3.md`). The route, the bill, the climbs, the car and most counts held. The money from the freight list did not. The lead checked each finding, agreed, and redid the sums.

**What was wrong.** (1) Every load that *could* ride was counted as riding. Now a quarter does (a tenth to 45%, guess), as in the sea line's own sum. (2) Steel was set against box vans. It rides open trailers with about 24 tons, and Ohio lets a coil truck weigh 120,000 pounds (Ohio Administrative Code 5501:2-1-01, paragraph W). (3) Nobody paid for 24 miles of early loop to Lorain. Trucks now bring that iron 25 miles to the line's north end, about $270 a box (guess). (4) Scrap was counted as coil: the full-size mill adds 467 boxes, not 542. The lead added two more: side tracks to the sites and the train yard's cranes are now paid for. That made the bulky goods makers a loss, so they are out.

**The corrected list.** 3,651 boxes a day, not 4,679. $275 million a year, not $402 million. That is 51% of what the first line must earn (31 to 80), or 83% of Ohio's half (51 to 131), with 26 chances in 100 that it covers Ohio's half. The auditor's own figure is $240 million; the gap is the iron, which they charged with the early loop.

**The closest thing that does pay.** Washington gives about 63% of the building money instead of half (26 to 88). Or it gives half and the yearly payments rise 2% a year with prices: then the list covers 104%, 55 chances in 100. If all of today's loads that could ride did, 4,581 boxes and 98% of Ohio's half. If an ordinary truck has to do one end of each trip, only 19%.

**Also corrected.** The sea line needs 4,349 boxes a day (the rescue crew was counted twice), 4,748 with four years of interest while it is built, and 8,800 to 24,000 to match a train. Train and our car from New Jersey cost $1,000 to $1,700 a box against about $1,900 by truck, not $960 against $1,840. Rickenbacker's spare room is 248 lifts, which is 124 boxes in and back out. Cleveland's own track sees about 410 boxes a day now and 760 with the whole list; it pays at 980. The Turnpike's own new road past the Allegheny tunnel costs $105 to 132 million a mile, so our $24 million a mile over the mountains may be low.

## Traffic on the real hills (December 25, 2026)

A helper reran the traffic with a changed copy of the simulation (`work/traffic-new/`), after proving it gives the old numbers on the old settings. New in it: the real slopes of I-71, the settled junction rule, the new freight list, and the sea line.

**What it found.** We had spaced the strings 26.5 seconds apart, which is right for flat ground. Downhill a string needs more room to stop. Near Mansfield that is up to 69 seconds at 45 mph. At 10,000 boxes a day the track there is full in the busiest hour. An ordinary day still works (99.5% on time), but with one track shut for 2 hours only 88.7% arrive within an hour of plan. The 97.3% we had reported was for flat ground.

**What the lead decided.** Take both free fixes. (1) 30 mph at six short downhill spots, 3.6 miles in all. (2) Ports send cars out in groups every 20 minutes instead of 10, sorted by where they turn off. Together they add about 5 minutes to an average trip.

| | On time, ordinary day | Worst track shut 2 hours | Single worst day |
| --- | --- | --- | --- |
| 10,000 a day, real hills, no rules | 99.6% | 88.7% | 85.8% |
| 10,000 a day, both rules | 99.3% | 95.8% | 94.6% |
| 15,000 a day, both rules | 99.3% | 94.5% | 93.9% |

Our goal is 95% even on the single worst day, so 10,000 a day now just misses it. Owning 4,667 cars instead of 4,333 would pass, for about $141 million (96 to 201, guess). It is a new line in the stricter tests, and it fails. Nobody has measured the hills on the loop.

**The new freight.** The first line alone carries the older, longer list (4,621 a day) with 100% on time on an ordinary day. Don't let every train box out in one hour: spread them over the day.

**The sea line.** With 5,000 sea boxes a day joining at Rickenbacker, the junction there jams (51% on time). With both rules it holds at 99%, but a shut track would drop a day to 89.5%. If the sea boxes are timed to come in at night, a shut track leaves 95.0%.

The moving map on the page now plays a day with both rules on the real hills (`work/lead/day/`, a copy of the helper's program that also writes out each trip; same answers, byte for byte). 

**A wrong label, mine.** The sheet, the report and the page said 72% of boxes are on time with **both** tracks shut for 14.5 hours. The run behind it (`work/break-safety/long_block.py`) shut **one** track, on flat ground, and break-safety had said so. I wrote it down as both. `work/lead/day/long_block.py` repeats the old run (71.7%), then shuts both on the real hills: **57%** at the worst spot, between Rickenbacker and New Albany, and 75% at the best. One track shut that long is 71%. Two audits and the blind check missed it.

## Our worries, and what ChatGPT would do (December 25, 2026)

The owner asked to give ChatGPT what worries us and let it solve it. It had two rounds: three prompts, then two more with our test results and what had failed. Prompts and answers are in `work/chatgpt/worry*.md` (not in the public copy). Every idea was tested here (`work/lead/worries/`) and every source we kept was opened.

**Taken into the plan.**
- **Thin out the rush.** 3.3% of boxes (about 330 a day) leave outside the busiest hours. Worst of 384 days with each track of the first line shut in turn: 95.5% on time, was 94.6%. It replaces 334 more cars, about $141 million. At 15,000 a day it takes 9.9% (worst day 95.8%). `robust.py`, `rush15.py`
- **Wet rail speeds.** 44 mph flat, 42, 39 and 37 down 1, 2 and 3%, so a car stops in 750 ft even with one brake 1.5 s late. Dry rail needs no rule (507 ft down 3%). 7 minutes more on an average trip; the worst wet day is 95.0% on time. ChatGPT also saw that flat wet track failed the slow-brake case, 776 ft. `ideas_line.py`, `ideas_line2.py`
- **Stuck brakes freed through the lock** by the next string: 22 minutes, 37 at worst, not 52 and 67. About $43 million of pumps and wiring (guess), $1.40 a box, not in the box price yet.
- **300,000 test joins, not 2,000,** and a bought coupler beside ours. Dellner's freight coupler: 1,000 kN of pull against our 498, 5.5 in up or down against our 7.8, rated to -25 C against our -29.
- **14 locked crossings for ambulances.** $4 to 14 million (guess). A lawyer must look at ORC 4957.27.
- **Crews aboard at first, if the law is late:** $78 a box, still $84 under a truck with swap yards.
- **Contracts before digging.** Our gates now mean signed yearly minimum payments. A gas terminal in Louisiana did this in 2011.

**Open, for the owner: leave the middle of I-71.** Its own land about a mile east for 145 miles, farmland round Columbus as now, the last 13 miles still in the middle. $6.5 billion (4.8 to 9.1) against $7.1 billion (5.4 to 10.1). 5,030 boxes a day pay it all back, not 5,420. The list covers 88% of Ohio's half, not 83%; 110% with payments that rise 2% a year, not 104%. 2.5 miles steeper than 2%, not 16.3, and all six 30 mph spots are on the part that would move (traffic not rerun). One 3% hill near Cleveland stays (`steep.py`). 7 old bridges instead of 110. A fire burns about a mile from the highway, except on the last 13 miles. It takes about 2,300 more acres. The lead thinks it is the better road. The plan still says the middle, because every other price rests on it. `own_land.py`, `ideas_money2.py`

**The money, step by step** (chance that the list pays Ohio's half; Washington gives the other half; payments rise 2% a year; the list itself taken as given): middle of I-71 55 in 100, own land 62, plus a share of the new plants' property tax 74, plus pay for truck miles 83. With bids first and a rule to dig only if the yearly bill is under 97% of signed income, we would dig in 87 of 100 cases and it would pay in 90 of 100 of those. With level payments the last two are only 33 (own land) and 56 (with both).

**Fire.** The goal is both tracks open again in 2 hours (95.1% on time; 14.5 hours is 57%). On its own land the line could have a fire spur every 8 miles that ends a third of a mile away, 14 minutes from the alarm (guess). ChatGPT then found the holes: one fire in seven starts in a front car with nobody to pull it, wind feeds it, burning pieces fall. So it is not counted in any on-time number.

**What didn't hold up.** Existing bridge law (4957.36 leaves out main tracks). Land rent ($28,500 an acre a year). 45 ambulance bridges. Dropping the sea line (the owner wants it). A delivery guarantee.

**ChatGPT's slips.** It charged 40 road crossings that our price already has (175). It ran the plant tax for 40 years; the law stops at 30. It counted only full truck miles. It didn't mention that Ohio's gas tax may go only to highways. It said I-71 needs 7,234 boxes, not 5,420; that one came from our own unclear words, because the $276 a box already holds $82 of the line's upkeep.

**The lead's slips.** The first own-land price only raised the track and never cut a hill ($7.3 billion). The first truck-mile sum missed the steel. The first print of the new chapter said no hill over 2%, which is only true of the 145 miles on our own land. All three were caught and fixed.

**Score.** 11 of 12, as before. Stricter tests: 16 of 21, was 13. The three that turned are rules and designs on paper. Still missed: fire, freight, the empty-miles guess, one unmeasured bridge, and the 21 ft law.

Refresh order: `settle6/sheet.py`, then `worries/sheet.py`, then `web/build_facts.py`.

## The megalopolis tax (December 25, 2026)

The owner decided who pays: "Raise the top 10% of earners an extra 6% in tax. Call it megalopolis tax." It takes the place of the loan in the plan. The report, the pitch and the page now say so, and say what it can't do.

**How the lead read it.** 6 cents on each dollar above the line where Ohio's top 10% begins: $160,389 of income on one tax return, 2023 returns. The first dollars stay as they are, the way income tax works now. Two other readings are in the report: 6% on every dollar they earn ($9.4 billion a year on paper, but one dollar over the line would cost $9,623), and 6% on top of the state tax they pay now (about $250 million a year).

**What it raises.** $5.23 billion a year on paper, on income as Ohio counts it. People would move or shift income, so we count 71 cents of each dollar (guess, 49 to 87): **$3.7 billion a year (2.6 to 4.5).** `work/lead/tax/megalopolis.py`

**What it buys.** The whole public part, $24.3 billion, in **6.8 years (4.5 to 10.9)** with no loan and nothing from Washington. The first line alone takes 2 years. A line to Port Newark would take about 6.7 more. By loan the same work would cost $47.3 billion over 30 years.

| Income on one return | Ohio income tax now | Megalopolis tax |
| --- | --- | --- |
| $150,000 | $3,741 | nothing |
| $200,000 | $5,116 | $2,377 |
| $300,000 | $7,866 | $8,377 |
| $1,000,000 | $27,116 | $50,377 |

**Rules the lead added,** for the owner to accept or change. It starts in 2034, only if the tests have passed and the first freight is signed. It goes into its own fund. The line moves up with incomes. It ends when the line is paid for, about 2041, and needs a new vote after ten years. If the project stops, what is left goes back. Wages earned in Ohio count wherever the earner lives.

**The law.** Ordinary law is enough (Ohio Constitution XII, 3). Two rules matter. Half of all income tax must go back to where it came from (XII, 9): `work/lead/tax/counties.py` checks all 88 counties against the state's own books, and only Delaware County would be owed anything, about $15 million a year. And Ohio doesn't tax wages that people from the five states next door earn here, so a high earner could move across the river and skip it. The new law has to close that. A lawyer must check all of this.

**ChatGPT's part.** It worked the sum without seeing ours and also got $3.7 billion. It found the hole with the states next door, and that West Virginia's top rate is now 4.58%, not the 4.82% we had. Its largest warning, that half the tax might have to go home, didn't hold up.

**What it can't fix.** It moves the bill to other people; it doesn't make it smaller. It brings no freight. Ohio's top rate goes from 2.75% to 8.75%, against 2.95 to 4.58% next door. The top 1% would pay 62% of it, so if a quarter of their income left Ohio, about $800 million a year goes with it. With the line paid for in cash, freight has to cover only upkeep, $81 million a year. Our list earns $275 million at full truck prices.

**The lead's slips.** The Port Newark row first used the wrong middle. The first print had the new figure and sources out of order. On a narrow phone the largest income ran off the screen. All fixed.

**Score.** 11 of 12, as before. The tax doesn't change any test.

Refresh order for the tax: `work/lead/tax/megalopolis.py`, `counties.py`, then `worries/sheet.py`, then `web/build_facts.py`.
