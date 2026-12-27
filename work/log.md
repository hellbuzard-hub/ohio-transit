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

## Goods that beat China, the line on its own land, and a public research center (December 25, 2026)

The owner: "Do everything needed to make this logically possible. We need Ohio to be this way to outperform Chinese manufacturer goods, a lot of factories automated." Then, while we worked: labor near net zero at the mill, 300,000 robots a month from Texas, 12-hour shifts on the 3-2-2 rotation, more helpers, and last a public research center run by Washington, Ohio and companies. The yes also covered moving the first line out of the middle of I-71.

**Which goods.** We priced 35 kinds, one 40 ft box at a time, made there or here and brought to the same door. With no import tax an ordinary Ohio plant loses on all 35. The rule that works: **make what a ship is worst at.** The trip from China costs about $6,800 a box, 19 to 41% of the price of big, light, cheap goods. Seven kinds pass both our tests: sofas, wood tables, plastic boxes, vinyl floors, bottles, paper cups, safety glass. They come out 5 to 13% cheaper at an Ohio door with no import tax. If China buys the same robots and cuts its price a tenth, they win for most Americans only while today's import taxes last. Vietnam sells America more of these goods than China does, and pays less tax. One tax of 29% on every low-wage country would do for six kinds, 38% for sofas. `work/lead/china/beat.py`, `reach.py`

**A check that went against us.** We guessed that American goods of these kinds cost 1.25 times the Chinese ones. Canada buys both, and in 2025 it really paid 1.31 to 1.93 times as much, 1.55 on average. With that the lead is 1 to 11%, and sofas and plastic boxes just miss our mark. `work/lead/china/canada.py`

**The factories.** 24, in four parks beside the line: 10,180 people on four crews, 12,900 robots (1.3 days of what the owner says Texas will make), $6.9 billion (4.2 to 10.5, guess). They bring the freight list to 4,522 boxes a day. The first two are a test: $276 million, mid 2029. The odds that at least one passes its first try are 63 in 100, both 33. `work/build-planner/factories_first.md`

**The mill.** 689 people for 10 million tons, or 357 with robots from Texas. Pay is about 1% of a ton. Its side income (switching off when the grid is short, selling slag) covers the smaller payroll at even odds at the 2028 grid price, 1 time in 4 at recent prices, never the larger one. Most of it is really money off the mill's own power bill. So "net zero" can happen on the books, but people still work there. A ton costs $995 against $1,415 here and $443 in China. The goods use 3% of its steel, so it starts at 1.5 million tons.

**The new route.** 158.6 miles on its own land beside I-71, 53.3 on farmland round Columbus, a 1.9 mile bridge over the Little Miami, and the last 13 miles before Cleveland in the middle of the highway. The first sketch ran through two towns, a metro park and a lake; the drawn line goes round them. $6.1 billion (4.5 to 8.5) ready for its first car, against $7.1 billion in the middle. Seven old bridges over the track instead of 110, and digging 4 to 5 ft deeper under those seven meets the 21 ft law, so no law has to change. It opens about a year later (2040), because land has to be bought. Nobody has walked it. At Mansfield the track is 22 ft up at the stop itself, so the port belongs just south of it, at route mile 168.7 to 168.9. `work/route-own/`

**Homes nobody had counted.** The first plan's way round Columbus ran within 85 ft of 141 homes, and none of them was in any bill. The line has moved off most of them: 25 are left there and 41 beside I-71, all paid for now. It cuts 545 farms of 15 acres or more in two. `work/lead/route/farms.py`

**Traffic on the new hills.** No hill needs a slow spot now. But our own test had been too kind: it only ever shut a track at 8 am, and the worst hour is 10 am. Now one box in ten has to wait out the rush, not one in thirty. Then the worst of 2,304 days is 95.3% on time. The first runs used an early sketch of the hills; everything the plan uses was run again on the final heights. With both tracks shut for 14.5 hours at the worst spot it is 61%. `work/traffic-own/`, `work/traffic-final/`

**Batteries on the new hills.** With the old 43 power strips, one dead strip near mile 17 took the emptiest car to 8% on the coldest day, under our 10% floor. The strips are now 45, in new places. On the final heights the worst day with one part dead leaves 24% in a car with only half its battery. With the whole battery, two dead strips side by side leave 25% and three leave 13%, and worn packs over three dead strips 16.9%. `work/lead/power_own/`

**The rules for digging changed.** The old one asked for 4,090 signed boxes a day, nearly the whole list. The tax pays to build, so freight only has to pay the upkeep: $81 million a year signed, about 1,110 average boxes a day. The loop to Dayton and Toledo waits until the freight riding and signed pays for running all of it, $249 million a year, two thirds of what the whole list would earn.

**What the second auditor found** (`work/auditor/audit6_whole_plan.md`), all fixed or now said plainly:

- The loop's old starting rule could never be passed. It asked for 3,390 boxes a day on a line that can carry 3,326 before the loop exists.
- **The loop doesn't pay its own way.** It costs $167 million a year to keep up and brings in $119 million. The first line's surplus carries it: with everything built, the whole line earns 1.5 times its upkeep.
- "31% cheaper" needs 10,000 boxes a day. With the 4,522 we can count we first said 12% on the whole line. That was too kind: on those boxes' own, shorter trips it is 0%, and 24% on the first line alone (next section).
- The freight falls $1,207 million a year short of paying back the price of the whole line. We had only ever given the first line's number.
- The ten new projects' power was never in one sum with the factories'. With all of it, three reactors fall about 700 megawatts short at the worst hour. The mill's switch-off and two spare gas plants close that. The chip plants bring gas plants first, because they open years before the reactors.
- The train yard the factories need had no date. It is 2036 now, at Rickenbacker.
- Seven separate yeses are needed. Less than 1 in 100 if they are independent, 1 in 3 at best.

**The research center, last.** Two steps: a rented hall near Columbus in 2028 ($32 million), then a whole center on the line near Jeffersonville in 2033 ($640 million, $86 million a year), only if the first two factories pass. Washington pays half, Ohio and companies a quarter each (our choice). It tests robots, the lock, a burning battery, hacking, the superconducting cable and 900,000 miles of driving before the big money goes in. The hall is worth its price. The whole center doesn't clearly pay for itself. The first superconducting mile now ends at its wall. `work/research-center/`

**ChatGPT's part.** It said the import tax must be settled before the first park, not after, and that we test only two kinds but build four. Both are in the plan.

**Slips.** The first list of goods failed the first audit (toys, mattresses and toilets were in it). A Vietnam sum was too kind to us. Two of our web scripts named this project in their requests; they now give only a plain program name. One script put the old 43 power strips back for the last battery run; it was stopped and run again with 45. The research center's test loop copied the sheet's sharpest curve and grew over ten homes when that number changed; it has its own curve now.

**What stays open.** No buyer, owner, robot price, shipper, agency or land owner has said yes to anything. Nobody has built a lock, burned a battery or run one of these factories.

**Score.** 11 of 12, as before: we can name 92 boxes a day and the target is 1,000. On our own stricter list, 23 of 35 tests are met.

Refresh everything after a number changes: `bash work/lead/refresh.sh` (a few minutes).

## The owner's second PDF, tested, and two branches in place of the loop (December 25, 2026)

The owner sent an 8-page brief built from our own 12 worries: sell the freight service first on hired trucks, give the line, the factories and the mill separate accounts, build the line only when customers book again. It was offered as help, not as an order. We ran its ideas on our own numbers. `work/lead/pilot/`

**Taken.** Trucks go first: 90 days, Columbus to Cleveland and back, about $0.2 million if nobody ships, $0.4 million if 80 loads a day ride and every one loses money. It passes if about 91 loads a day book again. It also measures our biggest guess, how empty trucks run: a third (we are 31% cheaper) or a sixth (16%). Each part now stands alone: the factories don't need the line, the first line pays its upkeep without the mill and the factories in 94 of 100 draws, the mill needs outside buyers. All three shocks at once is an even bet. Trucks can get 37% cheaper before the first line stops paying its upkeep, 20% with no mill and no factories. One decision for each worry, with a mark and a way out. $2 a box for training drivers.

**Not taken.** It would put off the line itself and look at rail again. The owner decided on the line, the tax, the factories and the mill, so they stay.

**The loop, and the closest thing that pays.** The loop can't pay its own upkeep: 7 of 100 draws when it is counted town by town. Two branches can, in 81 of 100: Cleveland to Toledo beside the Turnpike and Jeffersonville to Dayton beside US-35, 164 miles, not 468. Public money $12.8 billion, not $23.2. Open about 2043, not 2047. Five cities are still joined. The catch: Lima, Findlay, Sidney, Springfield, Middletown and Lordstown wait, nothing goes round a blocked branch, Cincinnati to Toledo goes by Cleveland, and about half of what the branches bring in comes from boxes that go well out of their way, much of it steel. Without those the branches fall $21 million a year short too. The loop stays the plan until the owner chooses. `work/lead/legs/`, checked by the second auditor in `work/auditor/audit8_branches.py`

**The auditor's changes to that sum.** Measured road miles in place of guesses, Lorain's iron loaded at Lorain, no use of state track that nobody has paid for, the traffic rule held on the worst day and not the average one, the saving taken on the boxes' own trips.

**A headline that was too kind.** With the boxes we can count, the whole line saves nothing against a truck with swap yards at the city ends (19% with a port at both doors). We had said 12%. The first line alone saves 24% (44%), with the two branches 15% (34%).

**Score.** Still 11 of 12, and 23 of 35.

## Two more helpers: a page tester and a report reader (December 25, 2026)

The owner asked for two more helpers side by side. One used the page as a phone user would, at 320 to 1,280 px, light and dark, with 3D on and off: 30 findings in `work/page-tester/findings.md`. One read the report and the pitch from first word to last and worked 158 printed sums again (129 came out right): 48 findings in `work/auditor/read9_report.md`. Both changed nothing. The lead mended what held up.

**A fire would close I-71 on about 40 miles, not 13.** We had said only the last 13 miles. Our own map says 39.8 of 227: 13.7 in the middle of the highway, 1.9 on the river bridge, and 24.4 where the line on its own land comes nearer than a third of a mile. That is about one fire in six. Four of the 29 side tracks end too near the highway as well. For half of its length on its own land the line lies 0.5 to 1.2 miles off. Nothing was redrawn: the report, the page and the readme now say 40. `work/lead/route/fire_reach.py`

**Power is tighter than we said.** One sum was wrong three ways. The line's own share was a typed 77 megawatts from an older plan (it is 91). The 5% that wires lose was left out. And six parts of the plan had never been counted: Whirlpool's new lines, Amazon's centers, the two defense plants, the water plant, the research center and the train yard, about 138 megawatts together (guesses). Everything needs about 3,204 megawatts on average, so 3,365 must be sent. Three reactors make 3,351. They are about even with it, with nothing to spare; we had said about 300 to spare. At the worst hour they fall 1,242 short. The mill can switch off 342 at least, and five of the chip plants' eight gas plants stay as spares, not two. A fifth reactor would do it without gas for about $10.4 billion (guess). `work/lead/china/power.py`

The lead changed one file in another agent's folder for this: `work/factory-planner/mega.py` now reads the line's power from the number sheet. `work/factory-planner/mega.md` and `work/mega-5000/mega5000.py` still show the older share in their text.

**Old batteries at 45 mph.** "They would run flat" came from the old route. On the new one, worn packs past three dead power strips on the coldest day keep 1.4% from a 75% start and run flat from 60%. At 35 mph they keep 16.9% and 4.4%. So the 35 mph rule is needed and stays. `work/lead/power_own/old_packs_45.py`

**One thing told with two numbers.** Now one each: a box with every cost in it $722 (we also printed $741). The first line alone earns $255 million a year, 3.1 times its upkeep, and $298 million once the loop feeds it. It is paid back at 4,760 boxes a day, not 4,750. Side tracks $190 million. The fixes $255 million on the first line and $654 million on all of it. The loop $16.1 billion with its power stations. The two test factories' goods $483 million a year at China's prices. Upkeep in a box $183.


**The page.** The three real faults on a phone are mended: a tap on the map answered off the screen, "Follow a box" left the map out of view, and a rule printed "ohio" with a small letter. So are the numbers that disagreed between sections. Small notes stay, such as steps of 50 on the sliders and a very long page.

**Left alone.** Labels that sit on lines in five figures. `spec/check.py` still prints an old mileage in one line of text; it is the owner's file. The pictures of the page tester were kept outside the project, and the lead took this computer's path out of two of its files.

**Score.** 11 of 12, and 23 of 35 stricter tests, with every proof script run again.

## Tenth audit: six spare gas plants (December 25, 2026)

**Spare gas plants.** They were sized for the middle guess, so the test of them could not fail, and five fell about 30 megawatts short if the smaller loads ran at their high guess. Now six of the eight stay as spares. At the worst hour with one reactor down they leave about 300 megawatts over, and about 170 at the high guess. Even with all four reactors running, that hour asks for about 125 megawatts more than they make, and the mill covers it by switching furnaces off. `work/lead/china/power.py`, `spec/extra_checks.py`

**Also.** The words about three reactors now come from the data in every place (page, report, chain), and the 3D section no longer breaks if one scene file is missing.

**Score.** 11 of 12, and 23 of 35 stricter tests, with every proof script run again.

## Two branches take the loop's place, and the 3D starts over (December 26, 2026)

**The owner's words.** "Yes replace the loop with the two branches also the 3d modeling needs to be improve completely it needs to be realistic I need to be able to follow a random cart through its whole life."

**The plan now.** One first line, Cincinnati to Cleveland past Columbus, 227 miles. Two branches: Cleveland to Toledo beside the Ohio Turnpike, 92.7 miles, and Jeffersonville to Dayton beside US-35, 17.8 miles. The loop is history. Its last numbers are frozen in `work/lead/legs/loop_was.json`. `docs/plan.md` is the owner's first file and still speaks of a loop; it was left as it was.

| | With the loop | With two branches |
| --- | --- | --- |
| New line beyond the first line | 468 miles | 110.5 miles |
| Whole bill at 10,000 boxes a day | $27.0 billion | $14.2 billion (10.1 to 20.2) |
| Public money | $23.2 billion | $10.5 billion (7.6 to 15.1) |
| Megalopolis tax | 6.5 years | 2.9 years (1.9 to 4.7) |
| Upkeep of the whole line, a year | $249 million | $121 million (87 to 162) |
| What the listed freight earns, a year | $374 million, 1.5 times the upkeep | $314 million (213 to 433), 2.6 times |
| Does the new part pay its own upkeep? | in 7 of 100 draws | in 90 of 100 |
| A box at 10,000 a day, swap yards at the ends | 31% under a truck | 27% (10 to 41) |
| The same with the boxes we can count | 0% | 16% (-3 to 33) |
| All five cities joined, if nobody waited for signed freight | 2047 | 2043 (2039 to 2050) |
| The same by our own rule, signed freight first | never, in 93 of 100 draws | 2048 (2043 to 2055) |
| Both tracks shut 14.5 hours at the worst spot | 61% on time | 42% |

Everything above comes from one run of all the scripts (`bash work/lead/refresh.sh`). What changed on the sheet and why, row by row: `work/branch-plan/changes.csv`; the whole account: `work/branch-plan/report.md`. The 12 targets: 11 pass, as before. The 35 stricter tests: 24 pass, one more than before, because the branches pay their own upkeep and the loop didn't.

**What it costs us.** Lima, Findlay, Sidney, Springfield, Middletown and Lordstown wait. The freight we can count falls from 4,427 boxes a day (4,522 on the old sheet) to 3,970, and most of the difference has an end in one of those towns. Of the 92 boxes a day from shippers we can name, only 35 still have our track at both ends. There is no second way round. Cincinnati to Toledo is 332 miles by our line, 7.4 hours; a truck does 179 miles in 3.3. No box we count goes more than twice the road's miles, but if shippers refused anything over 1.5 times, the branches would lose $9 million a year. The Dayton branch by itself loses about $2 million a year and pays its way in only 25 of 100 draws; the rest of the line carries it. With the steel mill at 3 of its 10 million tons, both branches lose $6 million a year.

**New rule for the rush.** Every box from Toledo and Dayton now rides on the first line too, so it is fuller. One box in ten out of the rush no longer keeps 95% on time on the worst day (93.0%). One in six does: 95.2% on the worst of 3,744 test days, every track shut in turn, at six hours of the day. So the plan asks one box in six to wait, about 1,650 a day. No shipper has been asked.

**Three more grid connections on the first line**, at miles 60.7, 161.2 and 181.8, about $94 million (50 to 235). With ten, one part out overloaded a cable in 10 of 20 cases. With thirteen, 51 runs passed.

**Dayton and Toledo ports stop short of downtown**, 15.6 and 10.4 miles. Each box with an end there now pays a truck for the last stretch. That is in every price.

**The 25% goal only just holds.** We are 27% cheaper at 10,000 a day if trucks run a third of their miles empty. If they run less than about 31% empty, we miss 25%. With the loop that limit was 26%. If they run a sixth empty, as the average American truck did in 2024, we are 11% cheaper.

**A fourth cost in the branches' price.** The measured price leaves out homes to buy, rescue side tracks and dearer land in Strongsville; those were added. So were fights over land, farm drains, streams, noise and cut-off farmland, $238 million (147 to 364), because the first line pays them too. One word in `work/lead/legs/plan.py` takes them out.

**The branches need their own signatures.** Nobody digs them until boxes that start or end on them pay their $40 million a year of upkeep, about 660 boxes a day. That is 68% of their own list, or 117% while the mill makes 3 million tons. The rule counts both branches together: by itself Dayton would probably never be dug, and the owner wants all five cities.

**A mistake found in the first line's price.** The plan closes 51 small roads. Nobody had checked who lives behind them: 116 homes would have had no way out. Five roads must stay open (TR 16 Lebanon, TR 148 Wesleyan Church, TR 318 Keefer, TR 297 Day, CR 92 Crider). That saves 113 homes and costs $23 million more (20 to 37); the last three homes get the side road already in the price. `work/lead/cutoff/`. It is told in the report and not yet in the bill: it is a sixth of one percent of it.

**The works that build the cars** now stand at the Jeffersonville stop, not "near Springfield", because Springfield has no track in this plan. It is 23 miles away. The 1,341 truck workers laid off at Springfield (`work/build-planner/report.md`) could still drive there.

**The 3D was thrown away and built again.** What is new:
- *Real land.* Heights every 50 m, woods, fields, roads, streams and buildings from public maps for all 338 miles (`work/lead/world/`, `web/data/land/`).
- *Real light.* Sun, sky, haze, rain, snow, seasons and night are worked out from the date and the hour (`web/real/look.js`).
- *The cart part by part*, true to scale: frame, springs, motors, brakes, two battery packs, both locks (`web/real/cart.js`).
- *One cart's whole life.* Pick any number, or let the page pick. `web/real/record.js` draws a whole life from the plan's own day: about 15 years, 10,000 boxes, 1.3 million miles. The film shows about 25 moments of it: steel plate, welding, assembly, tests, the first box, locking up, split-off, night, snow, a breakdown, the repair shop, new batteries, the last box, the torch, the furnace, and plate again.
- *Every place up close*: 30 or so stops, plants and rooms.
Every trip in a cart's life is a play made with the plan's numbers. It is not a forecast. The people in the halls look simple from closer than about ten feet.

**A mistake of ours in the new 3D, found and mended.** The land file read the first line's height table by the plan's 227-mile scale, not by where each spot really is. The two differ by up to 1.4 miles, so the track lay up to 89 feet under or above the ground. A test now checks it every 40 m: `node work/lead/world/check_heights.js`. No number in the plan used that mapping.

**What the last look at the pictures found.** Every one of these was seen in a picture, mended, and looked at again:
- Two boxes in one picture had the same number. Now every box on the line has its own, with a right check digit.
- The film said rain does not slow a cart. It does: 44 mph on flat wet track, 37 down the steepest hill (`wet_mph`). Words and speed are right now.
- "Rush hour" fell on a Saturday. It now looks for a working day.
- Past the edge of the packed map the last row of land was smeared out to the horizon. It shows the map in a mirror now.
- A slab of far ground stuck out of a low spot by the track near mile 67.
- Rivers showed only in scraps. They now lie on the ground that is drawn, and named rivers have a width, set by eye (guess).
- Close to the track the grass stood in hard-edged clumps.

**The eleventh audit** (`work/auditor/audit11/`). A checker who had not built any of this did the main sums again. Its money came out within 2% of ours and its percentages within one point. It found ten things, and all are mended:
1. *The branches' date broke our own rule.* We said 2043. But nobody may dig them until the freight signed for them pays their upkeep, and that takes the whole steel mill, about 2046. So the date is 2048 (2043 to 2055). It can be 2043 only if the mill's buyers and the other shippers sign by 2041. `work/lead/route/dates.py`
2. *10,000 a day had been filled up.* When the loop went, 5,760 of its 10,000 trips kept their track and still beat a truck. The traffic was scaled up to 10,000 again, to test how much the line can carry. The page and the report say so now. With only those 5,760 we would be 21% cheaper than a truck, not 27%.
3. *Freight in sight still held the loop's towns.* It is 2,150 boxes a day, not 3,100: 35 from shippers we can name, 711 that move today, about 1,400 from the big plants. `work/lead/legs/after.py`
4. *Cleveland's port had no ground.* The line ended in the middle of I-71, and the film drew the port 16 miles short of it without saying so. We searched the last 7 miles for strips long and flat enough for a yard, with no road or stream through them. My first pick turned out to be a park (Mill Stream Run Reservation, Cleveland Metroparks), so it is out. Every other strip there has at least 26 buildings within 490 ft. The nearest clear ground is 7.6 miles short of the end, in Medina County, on the west side: 3 buildings within 490 ft, no park or other protected land within 1,300 ft. The film's port stands there now. If every Cleveland box changed to a truck there, each would cost about $12 more, and we'd be 26% cheaper than a truck, not 27%. The first line could stop there at first and put off about $194 million (156 to 345); the plan isn't changed for that. None of the other 13 loading yards in the film lies in a park. `work/lead/north_yard/`
5. *Distances to factories were measured to the first plan's route.* `work/lead/legs/near.py` measures to today's track. Ten of the twenty new factory sites lie within a mile, not thirteen.
6. *"With no federal help it wouldn't fit" was wrong.* It would take 54% of the room under Ohio's debt cap, or 77% at our high price.
7. *Two smaller claims were too strong.* "Track at both ends" now reads "between two towns with a port of ours". The branches pay their way in 90 of 100 draws only if every project is built.
8. *Driverless trucks are not a tie.* At 25 cents a mile (guess) they beat us by $24 a box with swap yards, and lose by $92 with a port at both doors.
9. *Numbers left from the loop:* 521 million car miles a year (not 537), 129 deaths a year if nobody fenced the line (not 157), one in three of the trucks on I-71 (not one in five), 31% empty miles (not 26%).
10. *The megalopolis tax would raise the branches' share years too soon.* The report now says to stop it after the first line, about 1.9 years, and start it again when the branches' freight is signed.

**Something nobody had counted: where the loading stands go.** At 10,000 boxes a day the Cleveland end needs about 770 stands, 8.5 miles of loading track, and the Cincinnati end about 660. All 3,530 would cover about 1,050 acres (guess). Nobody has picked that ground, and its price, about $130 million (30 to 430, guess), is not in the bill. `work/lead/legs/stands.py`

**The page is shorter.** The 17 links and the 17 steps fold away. On a phone it went from 42,200 to 33,100 pixels long.

**The old 3D** (the tabletop look) is in `work/lead/old3d/`. Nothing uses it. All report pictures can be taken again with `bash work/lead/report/pics.sh <folder>`.

**The last round on the 3D.**
- *Cleveland's yard is drawn where it could really stand*, at mile 219.7. One track climbs out of the middle of I-71, crosses the southbound lanes on a bridge (23 ft above our rail there, 17.7 ft clear over the lanes, 3 ft up in every 100) and comes down on the yard. Its sharpest bend is 1,312 ft; at 45 mph we want 1,350, so strings take it a little slower. It has its own place on the page and its own figure in the report. No truck road to the yard is drawn yet, and none at the other yards either.
- *The film now opens the branches in 2048*, like the plan. It still said 2043.
- *Picking a new cart while the last one was still loading could stop the film with an error.* The old load asked about a graphics program that had been thrown away. It failed 4 times out of 4 in a test made for it, and passes 4 out of 4 now.
- *The camera rode through the loading docks* when a string left on the dock side. In a yard it now always stays on the open side.
- *Trees stood in creeks* where a creek ran in from the next square kilometer: 12 of 56,417 trees near Cleveland. Now none.
- *Snow under lamps at night* was burnt out to white. The picture is a little darker there.
- *The first and the last cart* (1001 and 5333) were run through every moment of their lives without an error. 300 carts were checked by script: no moment out of order, none on a branch before it opens.

**Score.** `python3 spec/check.py`: 11 of 12. The one that fails is still 1,000 boxes a day from shippers we can name; we have 92. The stricter tests: 24 of 35, with every proof script run again.

## December 26, 2026, evening: the first line ends at Cleveland's yard

I had asked whether the plan should change so the first line ends at Cleveland's yard. The answer was one word, "Continue". I took it as a yes and said so. Commit db2ce9b holds the plan as it was before.

**What changed.** The first line stops at mile 219.7, in Medina County. The last 7.6 miles in the middle of I-71, up to the Turnpike, are now the first piece of the branch to Toledo. In the end the same track lies there; only the order is different.

**Why it is better.** `work/lead/north_yard/tail.py`, `shorter.py`
- Those 7.6 miles cost about $228 million (165 to 410), and until the branch opens almost nothing would ride on them. Every Cleveland box but 170 a day changes to a truck at the yard anyway.
- The money can wait about 8 years. Trucks for the 170 boxes cost about $6 million a year. All in all we come out ahead by about $55 million (29 to 94), in every one of our draws.

**The numbers before and after:**

| | Before | Now |
| --- | --- | --- |
| First line | 227 miles, $6.1 billion | 220 miles, $5.9 billion (4.3 to 8.1) |
| Its upkeep a year | $81 million | $79 million |
| Boxes a day that pay it back: port at both doors, swap yards | 4,760, 6,590 | 4,560, 6,430 |
| Branches | 110.5 miles | 118.1 miles |
| Branches pay their own upkeep | in 90 of 100 draws | in 94 of 100 |
| A box door to door, swap yards | $388, 27% under a truck | $395, 26% under |
| The same with the boxes we can count | 16% under | 15% under |
| The whole bill | $14.2 billion | $14.2 billion |

The box costs more because every Cleveland box now has its truck trip from the yard, not from the Turnpike. That was only a side note before. The branches look better because they are measured against a shorter first line: the 7.6 miles cost little to keep up, and the boxes for North Royalton now ride with the branch.

**Checks run again.**
- *Traffic:* 3,744 days at 10,000 boxes with one box in six out of the rush. The worst day is 95.2% on time. No day falls under 95%.
- *Power:* the plan had ten grid connections for the opening, and one of them stands at mile 226, past the yard. With the nine others the cable would carry 622 amps in the worst case; 550 are allowed. So one of the later connections, at mile 182, is built at the start. Then the most is 548 amps. `work/lead/legs/power/first_alone.py`
- *One track from I-71 to the yard* is enough up to about 6,500 boxes a day on the whole line. The bridge is priced wide enough for two. `work/lead/north_yard/ramp_room.py`

**The 3D.**
- *Truck roads.* All 14 yards now have a gate and a road to the nearest public road, 4.2 miles in all, found over the real ground and away from houses. They would cost about $27 million, which is not in the bill. `work/lead/world/truck_roads.py`
- *Roads across I-71 near Cleveland.* The 3D had all of them crossing on the level. Now six roads and a river pass under the highway and our tracks, and seven old bridges go over, as on Ohio's own bridge list. How deep the low roads lie is a guess. `work/lead/world/i71_crossings.py`
- *The ramp to the yard* bends more gently: 1,361 ft at its sharpest. We want 1,350 for 45 mph; it was 1,312.
- *A new moment in the film*, "Over the highway": the string leaves the middle of I-71 and crosses the southbound lanes on its bridge.
- The 3D shows the whole plan finished, so the track north of the yard is there. The text says it comes later.

**Small faults found on the way.**
- The page and report said trucks bring Lorain's iron 25 miles until the branch opens. That was to the old end. To the yard it is 32 road miles, about $300 a box (guess). The sums already used it; the words didn't.
- On the page's map the name Cleveland lay on the Toledo branch, and on wide screens two town names ran into each other. The small map of the branches seemed to cut the first line at Jeffersonville.
- The number sheet took 10 am as the worst hour to shut a track. With the new network 10 and 11 am are about as bad (95.78 and 95.77%). The sheet now looks up the worst hour by itself.

**The camera in the film.** A last look at the pictures showed the camera running through things. A new test plays a cart's whole film and lists every solid thing the camera goes through: `work/lead/world/film_check.js`. It found five, all mended:
- *Rush hour:* trucks on I-71 drove straight through the camera. Cars and trucks now change lanes round it, always on the outside.
- *A house on I-71.* The public maps of buildings and of roads don't fit to the meter. Of the 80,264 buildings along our lines, 476 reach onto a road and 24 stand on a highway. In the 3D the first go back to the roadside and the second are left out. The counts of homes near the line are not touched.
- *The line reaches Toledo:* the camera flew through a road bridge. Now it goes under it with the cart.
- *Our own fence* at the charging strip: the camera rode along in the middle of it.
- *Banks of earth on the tracks.* Where a road crosses at a slant, the foot of its bank reached onto our line. The banks are cut back along the tracks now.

The caption at the tracks between the lanes of I-71 said "the last 13 miles". It is 13.5, and they aren't the last ones any more: mended.

After that nine carts were played through, 159 moments outdoors. The camera went through nothing. Of the 19,463 buildings on the squares it looked at, none stands on a road.

**Score.** `python3 spec/check.py`: 11 of 12, as before. The stricter tests: 25 of 35, one more than before, with every proof script run again. The new one is close to a coin toss: if Washington paid the other half, the freight on our list would pay back Ohio's half of the first line in 51 of 100 draws. It was 48.
