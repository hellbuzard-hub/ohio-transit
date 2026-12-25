# Blind check, December 25

**The design holds, and the big money numbers stand up.** I worked out all 28 questions from the inputs alone, froze them, then compared. **11 of 28 agree within 5% on every number (28 of 50 numbers).** I traced every other gap by running the sum. Nine things need fixing. Two matter: the battery claim rests on a rule nobody wrote down, and I-71 needs more boxes to pay for itself than the headline says.

## What to fix, worst first

1. **Three dead strips (14).** "Keeps 10.4%" is true only if every car slows to 35 mph near the dead strips. I found that rule only in the simulation's code, not on the sheet or in the log. I re-ran it with cars holding 45 mph: the worst car goes flat (-8.6%). Leaving port at 85% doesn't save it (-1.2%). Write the rule down.
2. **I-71 paying itself back (23).** The headline, 4,626 boxes a day, needs a port at both doors, but the line stops at the edge of Cleveland and Cincinnati. With swap yards it is 6,251, as the sheet's own note says. `extra_checks.py` uses 4,626 too. At 10,000 a day statewide, I-71 carries the miles of only 5,300 average trips, so **it does not pay itself back at the design traffic**.
3. **Two kinds of "likely" are mixed (20 to 25).** $276, 31% and $741 are the middle of random draws from lopsided guesses. $25.4 billion, $427 and 6,251 use the single most likely guesses. On the draws, I-71 needs about 7,500 boxes (4,400 to 14,400). On the most likely guesses a box costs $241, or $664 all in, and is 37% cheaper than a truck. "38% covered" divides one kind by the other: it is 35% or 45%. Pick one kind.
4. **Upkeep only, 585 boxes (23).** This leaves out paying back the ports and the city truck legs. With both, the lead's model gives 866.
5. **Cooling (15).** `check.py` says 243 miles but multiplies by 227. Right: 20.5 MW, not 19.2.
6. **Energy (11, 12).** `check.py` uses 1.35 kWh a car-mile and the money model 1.68. The lead's day-long simulation gives 1.50 on an average day. That makes 91 MW, 48 of it on I-71, not 82 and 44.
7. **Bump (9).** The sheet's sum, and mine, assume a soft spring. The lead's lock simulation acts as if it is seven times stiffer: 17,928 lb for two full cars at 1 mph, 21,552 when one joins nine. Still under 50,000.
8. **Reactors (26).** One down leaves 810 MW spare on average. With everything at its peak, the factory planner's file shows 143 MW short. The page just says "enough".
9. **Mill boxes (28).** My inputs say 3 in 10 tons ride in containers. The planner and the page use 4 in 10, over 350 days. On our 300-day year that is 342 or 457 a day, not 391.

## Side by side

| | Question | Mine | Theirs | Gap, % | Who is right |
|---|---|---|---|---|---|
| 1 | Loaded weight, lb | 98,684 | 98,684 | 0 | Same |
| 2 | Up 3%, two packs / one, mph | 45 / 32.7 | 45 / 33.4 | 0 / -2 | Same |
| 3 | Stop flat / downhill, ft; safe mph | 697 / 1,107; 36.5 | 697 / 1,066; 37 | 0 / +4; -1 | Same |
| 4 | Balance point, in | 77.8 | 77.8 | 0 | Same |
| 5 | Tipping wind, mph | 97 | 87 | +11 | Lead: safer push factor (1.35, mine 1.2; both guesses) |
| 6 | Top over rail / ground, ft; bridge room, in | 13.3 / 13.9; 14.9 | same | 0 | Same |
| 7 | Start on 4%; four / three motors, lb | 4,145; 11,661 / 8,746 | 4,648; 12,022 / 9,016 | -11; -3 / -3 | Lead: I left out 503 lb to get moving |
| 8 | Lock pull, lb | 10,066 | 9,474 | +6 | Me: air drag adds 592 lb |
| 9 | Push at 1 / 0.6 mph, lb | 6,598 / 3,959 | 6,598 / 12,063 | 0 / -67 | Lead's simulation, not either sum |
| 10 | String, ft; one track, boxes a day | 437; 15,514 | 437; same formula | 0 | Same |
| 11 | kWh a car-mile, alone / string | 1.64 / 1.23 | 1.73 / 1.35 | -5 / -9 | Neither: both leave out wind and cold |
| 12 | Line / I-71, MW; amps | 75 / 40; 26,500 | 82 / 44; 29,000 | -9 | Neither: 91 / 48; 32,300 |
| 13 | Strip miles, mild / coldest | 38 / 47 | 48 / 57 | -22 / -18 | Lead: a strip charges a car at 250 kW; my inputs said 500. 86 is enough |
| 14 | Charge left | 19% | 10.4% | +80 | Lead, at 35 mph only. I added 4.5 miles of truck leg and left out wind |
| 15 | Cooling, MW | 20.5 | 19.2 | +7 | Me |
| 16 | Cars; trip, hours | 3,286; 3.4 | 4,333; 3.5 | -24; -3 | Lead: I kept no spare cars for a blocked track |
| 17 | Stands | 4,167 | 3,620 | +15 | Lead: I counted the rush at both ends at once |
| 18 | Stuck car, average / worst, min | 52 / 67 | 52 / 67 | 0 | Same |
| 19 | Truck trip, $ | 514 | 523 | -2 | Same |
| 20 | Our cost, $ a box | 227 | 276 | -18 | Lead's inputs (more cars, more power); $34 of the gap is fix 3 |
| 21 | Boxes pay for all, $ | 651 | 741 | -12 | Same on most likely guesses (664) |
| 22 | Cheaper, swap yards / truck legs | 40 / 24% | 31 / 16% | +28 / +52 | Lead, as in 20; 37 / 21% on most likely guesses |
| 23 | I-71 payback / upkeep only, boxes | 6,084 / 785 | 6,251 / 585 | -3 / +34 | Payback same; upkeep, me |
| 24 | Bill / public, $ billion; each Ohioan, $ | 25.1 / 21.8; 60 | 25.4 / 22.0; 60 | -1 | Same |
| 25 | Public $ a box; share covered | 424; 48% | 427; 38% | -1; +27 | Dollars same; share is 35 or 45% |
| 26 | Spare, one reactor down, MW | 810 | 812 | 0 | Same, on average |
| 27 | Water spare, million gallons; pipe, in | 3; 45.8 | 3; 45.8 | 0 | Same: just enough |
| 28 | Mill / washer boxes a day | 342 / 556 | 391 / 556 | -12 / 0 | Settle the mill's share |

## One guess carries the savings

Trucks are taken to run 33% of their miles empty, a guess. The national average was 16.7% in 2024 (ATRI, from a search summary; the report would not open). At 16.7% the 31% saving falls to 17%, and I-71 needs about 10,000 boxes a day. **Below about 26% empty, the 25% target fails.** Also, 3,620 stands treats a town's ports as one pool. If each must cope alone in the rush, I get 4,200 to 5,000, or $8 to $19 more a box.

## Not checked

Prices and the traffic pattern, taken as given. The 4,333 cars: I read that simulation but did not re-run it. Dead strips: all 41 places with the hardest end-to-end cars, but a whole day of traffic at only two. No measured side-wind figure found for a single box. Interest while building, which the money report leaves out: three years of it lifts 6,251 to about 6,650.

My added values and their sources are in `answers.json`; the sums are in `trace.py` and `dead3.py`.
