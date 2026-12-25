# Traffic: does it jam, and how many cars

**Answer.** At 6,000 boxes a day the line does not jam. With 2,100 cars working (about 2,330 owned) and one track blocked for two hours, 98% of boxes still arrive within an hour of plan. **Send cars out in groups every 10 minutes, not one by one.** It costs a box about 3 minutes, cuts air drag from 0.63 to 0.56 of driving alone, and clears the only jam at 15,000. The two weak spots are the city ends, which half of all boxes use, and today's named freight, which is too thin to form long strings.

| Done when | Result | `python3 check_traffic.py` prints |
| --- | --- | --- |
| 95% within an hour at 6,000, one track blocked 2 h | **Met**, for all boxes that day | "98.1% on average, 96.0% on the worst of 20 new days" |
| The same, only boxes due over that track | **Missed** | "93.2%" |
| One day runs in under a minute | **Met** | "0.2 s" |

I picked 2,100 cars because 1,900, enough for a normal day, missed (94.4%). It also misses on harder days: 92.9% if the rush is 3 times the average hour, 94.3% if freight is more lopsided, 81% with both, 91.5% if the block lasts four hours (`jams.py`).

## 1. The four cases

Likely, with low to high in brackets. The range comes from changing one guess at a time (`run.py`), with cars leaving when ready.

| Boxes a day | 92, named | 1,000 | 6,000 | 15,000 |
| --- | --- | --- | --- | --- |
| Miles run locked | 34% (8-54) | 45% (36-51) | 77% (65-80) | 84% (69-86) |
| Cars in a string | 2.5 (2.1-3.7) | 2.9 (2.5-3.3) | 5.1 (3.7-5.6) | 6.7 (4.2-7.1) |
| Air drag, share of driving alone | 0.87 (0.75-0.97) | 0.82 (0.79-0.86) | 0.63 (0.60-0.71) | 0.55 (0.54-0.66) |
| **Drag, groups every 10 min** | 0.88 | 0.80 | **0.56** | 0.48 |
| **Locked, groups every 10 min** | 32% | 49% | **85%** | 93% |
| I-71 share of box-miles | 49% | 53% (45-55) | 53% (45-54) | 53% (45-55) |
| Miles on our line | 106 | 135 (95-153) | 135 (95-153) | 135 (95-153) |
| Miles past the line's ends | 1.6 | 4.5 | 4.5 | 4.5 |
| The truck's own road miles | 103 | 122 (90-135) | 122 (90-135) | 122 (90-135) |
| Cars owned, 10% in the shop (guess) | 53 (40-58) | 420 (330-470) | 2,110 (1,670-2,440) | 5,110 (4,000-6,220) |

- The cars row is for a normal day (95% within an hour for the named freight, 97% for the rest). The blocked day at 6,000 needs 2,330.
- **The planner's table changes everything at the start.** It is nearly all one-way, so cars run 74 empty miles for every 100 loaded. Only 34 of the 92 boxes ride I-71 alone; the rest need lines not yet designed.
- The old bug is real. With the old rules and miles, my model gives 66% locked and 0.72 drag; the fixed old one gives 64% and 0.73. I did not find where the last two points come from.
- Drag is back at 0.56 for a new reason: timed groups, and strings that stay locked through a junction when they go the same way. If swarm-control splits every string at every junction, use 0.71 (without groups).

## 2. One track blocked for two hours

The worst place is Columbus South to Columbus North at 8 in the morning. About 215 cars wait, a line about 1.8 miles long, and there is room for it. Some 130 boxes come in over an hour late, the worst by 2.5 hours. Groups every 5 or 10 minutes do as well as leaving when ready (97.8% against 97.9%); every 20 minutes is a little worse (97.0%). I did not let cars run round the block on the other track, which should help.

## 3. What jams first at 15,000

- **First: the way out of Cincinnati toward Jeffersonville.** Cars leave one at a time and each needs its own 15-second gap. That track is 86% full in the busiest hour, and the worst wait is 55 minutes.
- **Groups every 10 minutes fix it:** 15% full, worst wait 8 minutes. No new track.
- **If every string splits at every junction, Columbus jams first:** 133% full from South to North, waits over an hour.
- With groups, the next limit is the track into Columbus South from the north: 59% full at 15,000, full at about 35,000.
- **Passing tracks:** none on the two-track lines, since every car runs at the same speed. The state's single track to Mingo Junction needs about 11 at 1,000 boxes a day, 36 at 6,000 and 68 at 15,000. At 6,000, a second track is likely simpler.

## 4. The city ends

About half of all boxes use one: Cleveland 34%, Cincinnati 25%. Minutes for the last miles (speeds and waits are guesses, `ends.py`):

| | Borrowed freight track, 20 mph | Truck from the last port | Our own line |
| --- | --- | --- | --- |
| Cleveland, 4.4 mi | 16, plus about 17 waiting | 44 | 6 |
| Cincinnati, 11.9 mi | 45, plus about 45 waiting | 59 | 16 |

**So borrow track at Cleveland and use trucks at Cincinnati, to start.** The waits assume one track taking turns, with no other trains on it. Real trains make it worse. The Cleveland link also carries the 9% of boxes passing through to the Turnpike; a truck there means two more slides. A 45-minute wait at both ends adds about 21 minutes to the average trip and 100 working cars. The runs above assume 10.

## 5. Empty cars, empty boxes and stands

- Big cities take in more than they send (20% each way, guess). So Cleveland, Cincinnati and Columbus end up with spare cars **and** spare boxes, and factory towns run short, Lordstown most. About 980 a day must go back at 6,000. **The two shortages match, so put an empty box on each car going back.**
- Empty miles are 10% of loaded miles at 6,000 (4 to 26), not 25%.
- **Stands:** about 2,400 at 6,000 if a box sits 2 hours, against the port engineer's 3,900, who counts the rush hour as if it lasted. Cleveland and Cincinnati need about 400 each, spread over many ports.

## 6. The moving map

`trips.json` is one day at 6,000 with groups every 10 minutes: 4,544 of the day's 7,599 moving boxes (3,815 full), 2,853 whole strings, 1.46 MB. Freight names are examples, not orders. When the leg number changes, slide the box to the end of the old leg first.

## What worries me

1. **The demand is a guess.** City size sets it, not orders. Real freight runs shorter; at 95 miles a trip, I-71's share falls to 45%.
2. **Cincinnati.** A 90-minute last leg on borrowed track eats the time the line saves.
3. **The start.** At 92 boxes a day there are few strings, and cars come back empty.

**Left out:** breakdowns, snow, weekday differences, meets on the single track inside the simulation, and running round a block. No new web pages were opened; every input is from the shared sheet, another agent's file or marked guess.
