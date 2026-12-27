# Two branches in place of the loop: what it does to every sum

**The branches halve the bill and pay their own way. The price: no way round when both tracks are shut, more boxes that must wait out the rush, and a thinner win over trucks.** "The whole line" now means 338 miles: the first line, Cleveland to Toledo, and Jeffersonville to Dayton. Same 60,000 draws and money rules as before. Many inputs are still guesses. Ranges hold 9 in 10, dates 8 in 10.

| | With the loop | With two branches |
| --- | --- | --- |
| Whole bill, ready for 10,000 boxes a day | $27.0 billion (19.5 to 38.7) | $14.2 billion (10.1 to 20.2) |
| Public money in it | $23.2 billion (17.0 to 33.6) | $10.5 billion (7.6 to 15.1) |
| Years of the tax | 6.5 (4.3 to 10.4) | 2.9 (1.9 to 4.7) |
| Upkeep a year | $249 million (179 to 334) | $121 million (87 to 162) |
| What the freight we can count earns a year | $374 million (257 to 512) | $314 million (213 to 433) |
| The loop's, now the branches', own account each year | $49 million short (115 short to 13 left). Pays its way in 10 of 100 draws (7 counted town by town, as the branches are) | $19 million left (5 short to 44 left). Pays its way in 90 of 100 |
| Cheaper than a truck at 10,000 a day, swap yards | 31% (15 to 44) | 27% (10 to 41) |
| Year 10,000 boxes a day can ride | 2047 (2039 to 2057) | 2043 (2039 to 2050) |
| Boxes that must leave the rush | 9.9% | 16.5% |
| On time with both tracks shut 14.5 hours | 61% (59 to 77) | 42% (41 to 87) |

## Better

- **Counted freight goes further.** It earns 2.6 times the whole line's upkeep, not 1.5. On its own trips it is 16% cheaper than a truck (−3 to 33), not 0%.
- **Fewer boxes pay everything back:** 7,910 a day, not 16,930, with a port at both doors.
- The fleet stays at 4,333 cars, and the first line's own sums hardly move.

## Worse

- **One box in six must leave the rush, not one in ten.** One in ten leaves 36 of 624 days under 95% on time at the worst hour. With one in six, none of 3,744 days is. No shipper has been asked.
- **The 25% goal only just holds.** It fails if trucks run less than about 31% of their miles empty. With the loop the limit was 26%.
- **552 fewer boxes a day on the list:** 3,970. Six towns have no track. Of the 92 boxes a day from named shippers, 35 still have track at both ends. The sheet's note says so now.
- **The first line needs 13 grid connections, not 10.** Almost every branch box rides on it. With ten, one failure can overload a cable (876 amps, limit 550). Three more cost $94 million (50 to 235), from about 6,500 boxes a day.

## Each branch alone

- **Toledo pays its way in 95 of 100 draws**, with $19 million a year left. It costs $2.8 billion to build (2.0 to 4.0).
- **Dayton doesn't: 25 of 100, $2 million a year short.** It costs $495 million (354 to 698) for 158 boxes a day.
- **Both ports stop short of downtown**, Dayton's by 15.6 miles and Toledo's by 10.4. The money model paid nothing for that, at Toledo as well. Now every box to or from the two cities pays a truck trip: $6.4 million a year at Dayton, $9.0 million at Toledo (guess).
- **What could sink them:** they pay in only 32 of 100 while the mill makes 3 of its 10 million tons, and in 57 if Lorain's iron stays on trucks.

## What still fails

- `spec/check.py`, not touched: 11 of 12 before and after. We can name shippers for 92 boxes a day, not 1,000.
- `spec/extra_checks.py`: 23 of 35 before, 24 of 35 after, also with `--proofs`. New: the branches pay their own upkeep. The 11 that fail:
  - 9 in 10 boxes on time even with both tracks shut 14.5 hours: 42%. No way round.
  - The freight we can see today pays for I-71: 3,090 boxes a day in sight, 4,760 needed. (Corrected by the lead on December 26: this still counted the loop's towns. With our track at both ends, and cheaper than a truck, it is 2,150. See `work/lead/legs/after.py`.)
  - 25% cheaper even if trucks run only a sixth of their miles empty: 11% (was 16%).
  - 25% cheaper with the boxes we can count: 16% (was 0%). Too few boxes share the upkeep.
  - The freight list pays Ohio's half at even odds or better: 98% of it, chance 48%. About a coin toss, as before.
  - Six about the China goods and the mill, which the branches don't touch: the prices Canada really paid (5 of 7 goods win), the average American's door (−4 to +6%), a court striking down the newest import tax (3 of 7), Vietnam copying the factories (0 of 7), side income paying the mill's people (23% chance), anybody using the mill's steel (3%).

`refresh.sh` runs from start to end with no failure, in my copy and in the project. After your own refresh at 04:28 the project's sheet is byte for byte mine.

## Yours to decide

1. **The starting rule.** It counts both branches together: signed boxes must bring $40 million a year, about 660 boxes a day. Counted alone, Dayton would probably never be dug.
2. **A fourth cost.** You named three that the measured price leaves out. I added land fights, drains, streams, noise and cut-off farmland, because the first line pays them too: $238 million (147 to 364). `OWN_LAND_EXTRAS = False` in `work/lead/legs/plan.py` drops it. Even with it, the branches' likeliest price is $3,038 million, close to the $3,000 million of the route report's recipe. I priced power part by part, because your price a mile already held some side costs.
3. **The rush.** One box in six is my rule for the sheet. If you keep one in ten, say that 36 of 624 days miss 95%.

Not in my numbers: your $23.1 million for five small roads on the first line, and a run with 5,000 sea boxes a day on the branches. The branches' power strips, stations and grid connections have no places yet. I counted them at the first line's number a mile (guess).

**A slip of mine.** I wanted to try my files out in a scratch copy. One copy step failed, and the rest of the command ran in the real project. From 04:27:55 to 04:28:38 it ran seven of your old scripts there: mill, beat, reach, marks, dates, factories_first and route. Your own refresh then wrote all their results anew. I compared every one with my copy: only clock times differ. I repaired nothing outside my folder, and nothing seems to need it.
