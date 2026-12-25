# From the lead: how to settle wave 1

**Read these too, not only the six engineers' reports:** work/auditor/start.md, start2.md and swarm_bug.md; work/helpers/*/report.md; work/lead/from_chatgpt.md (leads, not sources).

## What counts as proven

A design result goes into spec/numbers.json only if its script runs now and prints that number. Put the script's path in the note. If a target is missed, leave it red and say by how much. Never type in a result to turn a target green.

Leave spec/check.py and the 12 targets as they are. The stricter tests go in a file of their own, spec/extra_checks.py, which the lead writes after this step.

## Decide these with a sum

1. **Floor height.** 73 of 235 bridges are too low for a 64 in floor on slab track, and 3 for a 46 in floor (work/helpers/line-bridges/count.py prints every height between). Car, port, lock and bridges must all use the same number.
2. **Motors and the hill.** 30 mph up 3% needs 212 kW at the wheels at 105,200 lb. The motors must hold that for the longest hill on the route, not for a minute.
3. **Battery.** The size power needs, against the weight the car can carry.
4. **Lock.** Its height, its pocket in the frame, and a shape that works on the lowest floor.
5. **Weight.** Count everything: locks, bigger battery, bigger motors, power pickup, bearings. If it is over 38,000 lb, say so.
6. **Track price.** Use line-engineer's price built from quantities, not the unsourced $10 to $25 million. A planned Utah freight line is $27 million a mile and the Las Vegas line in a highway median is $99 million.
7. **Air drag in a string:** 0.66, not 0.56 (work/auditor/swarm_bug.md). The traffic engineer confirms it in wave 2.

## Say these out loud in work/log.md

- "31% cheaper" leaves out the line. With track and cable a box costs about $842 against $532 by truck at 6,000 boxes a day. It covers the line only from about 15,000 to 18,000 a day (work/auditor/start2_check.py, re-run by the lead).
- Stopping down a 3% hill with a slow brake takes 1,066 ft. On leaves it could be about 1,373 ft on the flat.
- Ohio law asks for 21 ft above the rail under a bridge built over a track. Whether that reaches old bridges is open.
