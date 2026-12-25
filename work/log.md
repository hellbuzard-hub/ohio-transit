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

**The user changed the job:** 10,000 containers a day or more; no engines if they aren't needed; public money (federal grants and voter-approved bonds); and a hypothetical set of mega projects: four reactors at Perry, a 10-million-ton steel mill, eight chip plants, Whirlpool four times bigger with motors and consumer goods, Lockheed Martin and RTX near Toledo for military goods (Tomahawks must be able to ride), Amazon centers and factories, and a water reuse system.

| Where they disagreed | Ruling, and why |
| --- | --- |
| Traffic joins cars on the move. Swarm control joins them only in port | **Swarm control wins.** On the move, 7 of 19 single failures hit over 1 mph, up to 45.8. In port, at 0.6 mph against a parked car, the worst of 10,000 is 0.70. It costs 2.6 minutes a stop. Traffic rerun under those rules: `work/lead/ten/load.json` |
| Lock proven at 1 mph, now used at 0.6 | Rerun: slowest 2.69 s. One icy case jammed in the model and locked with a finer time step, as did all 96 variations (`lock06.py`, `lock_jam.py`) |
| Cars owned: 2,330 at 6,000 a day | **4,333 at 10,000**, 7,333 at 15,000, with a track blocked two hours: 97.3% within an hour of plan at 10,000, worst of eight days 95.8%. At 15,000 the worst day is 94.96%, just short |
| Power strips laid out on I-71, but the line leaves I-71 round Columbus | Placed again on the real route: 43 strips, 10 grid connections of 50 MW, 10 MW stations. **97 failure runs on the coldest day, no engine starts, lowest battery 14%** (`power_route/`) |
| Engine or no engine | **No engine.** One 60 kWh battery and no engine strands 48 cars when two neighbor strips are dead. A second battery in the engine's place: lowest 21% with two dead, 9% with three. The car drops to 31,445 lb and holds 45 mph up 3%, 33 with one battery dead (`car2/`). The first 65 test cars, on track with no strips, keep engines |
| 31% cheaper came from a model that left out the line | **33% (18 to 46), door to door**, when the public pays for line and power, boxes repay cars and ports, and trucks run the city ends through a swap yard. 49% with a port at both doors, no saving with one ordinary truck leg, 38% dearer if boxes pay for the line |
| First box in 2041 (lead's guess) against the build plan | I-71 opens 2039 (2036 to 2044), 10,000 a day is ready 2046 (2041 to 2055). Stage 1 is 12 cars at Conesville for $106 million |
| Superconducting lines | On our own line they cost 6.1 times ordinary cable. **From the reactors to the mill and chip plants they beat ordinary buried cable:** $5.6 to $14.4 billion against $13.8 billion, 232 miles, buried beside our track. Towers would be $3.7 billion (`mega2.py`) |

**The bill:** $24.8 billion ($16.9 to $45.0 billion) for the whole line at 10,000 a day. Public part $21.4 billion. If Washington paid half, Ohio would owe $696 million a year for 30 years, $59 a person. Nothing is promised.

**Freight, the honest picture.** Named: 92 a day. Today's freight that could ride: 1,240 (340 to 4,200, guess). The mega projects, if built: about 1,670 more. Paying I-71 back takes 4,410; covering its upkeep takes 505.

**What worries me:** (1) freight; (2) driverless trucks, likely in Ohio before I-71 opens; (3) wheels and rail on tight curves with 28 ft between axles; (4) fire on a car with nobody near.
