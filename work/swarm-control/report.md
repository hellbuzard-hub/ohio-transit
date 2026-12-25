# Swarm control

**It passes, but not by joining on the move. The hardest hit in 10,000 joins, splits and merges, with a failure in 19 of every 20, was 0.70 mph.** The rule that does it: cars lock and unlock only in a port or side track, at a walk, against a parked car. At speed, every string keeps enough room to stop behind a wall.

| Done when | Result | Proof |
| --- | --- | --- |
| Nothing over 1 mph in 10,000 | **PASS, 0.70 mph.** Worked worst corner: 0.95 | `python3 swarm_sim.py`, line "worst_hit_mph" (37 s); `ops.py`, "corner" |
| Loses any one computer site or mast, keeps moving | **PASS.** 23 sites lost in turn, 24 of 24 strings arrive. No dead spot after losing any one of 1,220 masts | `network.py` |
| Loses everything, stops safely | **PASS.** All stopped within 15 minutes, none touch | `network.py`, "every mast and computer lost"; `tests.py` |
| Dead car cleared in 30 minutes | **PASS at 22 only if** its brakes can be let off through the lock. **52 by hand: a miss** | `ops.py`, "dead car" |

## Why not join at 45 mph

I gave the moving join every protection in the lead's note: a front car held to gentle braking, one timed brake order, both cars braking the moment the link drops. Seven of 19 failures still hit over 1 mph.

| One failure, cars 0 to 50 ft apart at 45 mph | Hardest hit |
| --- | --- |
| Front car stops dead (hits something) | 45.8 mph |
| Front car's motor drives backward | 9.6 |
| Front wheel locks and slides | 6.8 |
| Front brakes slam on | 4.7 |
| Back car thinks it is half as heavy | 2.4 |
| Back brakes 1.5 s slow | 2.2 |
| Back motor runs away | 1.4 |

No software fixes the first one. This keeps "lock together for the long run and split off at their stops". It drops only the rolling catch-up. European researchers' [first stage](https://pmc.ncbi.nlm.nih.gov/articles/PMC8917185) of trains that couple by themselves also joins at a standstill.

## What it costs

- **Time: 2.6 minutes for each stop** to drop a block and pick one up, 1.4% of a 138 mile trip; 1.1 to drop only.
- **Room: one string every 33 seconds on the flat, 77 down 3%.** With tens that is 1,085 and 465 cars an hour each way. I-71 at 6,000 boxes a day needs about 169 at the peak (peak is a guess). Not the bottleneck.
- **Parts: one new one on the car,** a resistor that caps the motors at 1,000 lb of push for the last 60 ft. Without it a runaway motor hits at 8.5 mph.
- **Masts: one every 300 m.** Over 99% of [Utah's road tests](https://transportationtechnology.utah.gov/udot-range-of-reception-dsrc-c-v2x-report-final-2) of this radio reached farther. Not priced.

## The questions

The rule book is `rules.md`. In short: spacing is a wall rule; strings are built in blocks, next stop at the back; a car that loses touch runs to the end of its lease (track proven clear and promised to nobody else) and stops; a computer site every 10 miles gives out junctions about 0.6 mile ahead; messages are signed and can only make a car more careful; one person can stop things but not wave them through.

## Does the test bite?

Yes (`swarm_sim.py --more`). Plan on better brakes: 27.3 mph. Trust one position source: 41.8. Two failures at once: 6 hits over 1 mph in 5,000, hardest 20.6. So this is proof against one failure, not two.

My first runs were wrong and looked perfect: no hits, because no car ever reached the other. The script now prints how many joins touched and how many merges got through.

## What worries me

1. **The margin at the end is thin.** The motor switch must open in 0.2 s. At 0.3 s the worst corner is 1.01 mph. That time is a guess until someone tests the part.
2. **Very slick rail.** I cover grip down to 0.05. The UK figure for leaves is 0.03, and on a 3% hill no wheel brake holds that. The line needs sand, a grip check by each string, or to stop.
3. **Hidden shared faults.** The same bug in both computers, or snow over radar and laser together, is two failures by my count and one in real life. Use two makers.
4. **The model is mine.** Cars move along a line; no derailments, no side forces, and joins are one car to one car. Failure counts are not accident rates. Three failures (hook, hook that won't catch, front car faults in a join) barely matter in the main table because the front car is parked; the hook at 45 mph has its own 4,000 trials, 0.26 mph.
5. **Radio law.** The band's top 10 MHz is held for [public safety](https://www.law.cornell.edu/cfr/text/47/90.377), and that page still shows the older radio's rules. Whether a state freight line may use it is a question for law-and-permits.

## For the others

- **Lead:** `switch_gap_s` goes from 15 to 26.5, up to 71 down 3%. All changes are in `numbers.json`.
- **Traffic:** drop the 50 mph catch-up. Strings form in port and leave together. Add 2.6 minutes a stop.
- **Car:** add the creep resistor, a 0.2 s motor switch, and a brake pump that runs off the lock's 800 V.
- **Lock:** 0.6 mph in snow too, then push while touching. Please check it catches.
- **Line:** side tracks flat to 0.2% and long enough for a 1,934 ft stop plus the string, or slow down on the main; one every 5 miles; axle counters; junctions on 1% or less.

**Left out:** string-to-string joins, prices, a hacking test, live map positions (the lead gave those to traffic).
