# Lock precedents: copy Europe's freight head, not the American knuckle

**Answer.** Copy the head Europe picked for its freight wagons: a Scharfenberg type (German, 1903) with a cone and a cup on each face and a spring-loaded hook plate behind. Make ours smaller, let the servo turn the hook, and add heavy power contacts. Facts and links: `couplers.csv` (7 couplers, 4 rescue adapters). Sums: `couplers.py`.

| | Pull, no lasting bend | Finds its center | Joins at | Weight per end | Lets go |
| --- | --- | --- | --- | --- | --- |
| Europe's freight coupler (EU spec) | 224,809 lb; breaks on purpose near 337,213 | 8.7 in sideways, 4.9 in up or down | 0.37 to 7.5 mph | 838 to 1,058 lb | motor in 3 s, or 34 lb by hand at the side |
| Voith CargoFlex (the same, on sale) | 224,809 lb | 10.8 in, 5.5 in | 0.37 to 7.5 mph | 1,069 lb | hand; motor optional |
| Scharfenberg Type 10 (passenger) | 224,809 lb | 8.7 in, 4.9 in | under 1.9 mph | 1,047 lb whole unit | same latch |
| American knuckle (a swinging jaw) | jaw holds 650,000 lb | 4 in | 4 mph at most | jaw 78 to 88 lb | side lever, after the cars are pushed together |

**Copy**
1. The cone-and-cup face. It reaches 8.7 in; our car ends swing out 7 in; the knuckle reaches 4 in.
2. An arm that swings 17 degrees sideways and 6 up and down, then centers itself.
3. Springs that hold with no power, a 34 lb hand release at the side, a 480 W motor that opens in 3 s.
4. A planned break point at 1.5 times the no-bend load, so the lock fails before the frame.
5. A "do not join" setting, a flag seen from the side, a sensor on the hook plate.
6. A heater, covers, and a cold-room test with ice on the head.

**Do not copy**
1. The knuckle's hand work: open the jaw, shove the arm over, step in to join the air hoses.
2. Europe's power line: 50 W per wagon. Our computers take 100 times that; 132 kW at 800 V is 165 A.
3. Latching by bump alone. Europe promises a join only from 0.37 mph; we join at 1 mph or less, so let the servo turn the hook.
4. Hands on tight curves. Europe joins by itself down to a 492 ft radius; tighter, a person may have to aim the head. Ours is 300 ft, so the servo must aim.
5. European size: 4.5 times our 50,000 lb. Scaled by strength (a guess) ours is 373 to 476 lb per end; the 450 lb first cut fits.
6. Letting go under pull. None is built to: more pull holds the lock harder. Have each car drive the pull to zero first.

**Rescue.** Matching coupler height is not enough: Britain needed an adapter and a brake link box to join a knuckle to this kind of head. One person can carry a 51 lb adapter (Voith; Europe's limit is 55 lb). Dellner's is rated 67,443 lb, 1.35 times our load. A two-way coupler built into a locomotive adds about 2,205 lb per end.

**Cold.** 20 below (F) is -28.9 C. Europe tests 3.9 C warmer, with 0.12 in of ice, not packed snow. Makers rate heads to -40. Austria's 2026 trial (5 F, 7.9 in of fresh snow) reported no failures. We still need our own packed-snow test.

**Check (a guess).** Scharfenberg trains stay under 1,000 tonnes on 224,809 lb heads. By that ratio our 504 tonne string wants 113,392 lb with no bend, not 100,000.

**Could not find.** NGT CARGO's coupler size, weight, strength or speeds: DLR publishes none, and its pages disagree on whether it carries power. Whole American coupler weight, slowest joining speed, ice tests. Cold-room results. Prices, except Europe's: 5,000 euro a coupler (EU study), 27,500 to 45,000 a wagon (trade press).

**Proof.** `python3 work/helpers/lock-precedents/couplers.py` writes the CSV, reads it back and prints `CHECK    links: 85 filled cells, 85 with a link, 0 without; 80 left blank (nothing found)`. Every number here is in a line it prints or a CSV cell. Nothing in spec/numbers.json needs to change.
