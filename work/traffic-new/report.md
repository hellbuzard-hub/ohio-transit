# Does the line hold with the new freight?

**Yes, with the two free rules now on the sheet. Without them the hills by Mansfield fill first.** Earlier runs kept strings (up to 10 cars locked together) 26.5 seconds apart. That is for flat ground. Down a 3% hill it takes 71, by swarm-control's own stopping rule. On the real hills, 10,000 boxes a day plus the big flows falls to 94.2% within an hour of plan on a normal day. With both rules it is 99.6%.

**The rules.** Groups leave a port every 20 minutes, not 10, sorted by where they turn off. Cars hold 30 mph at six short downhill spots.

**For the controller, exactly.** On the first line, a string starts down a track only when it could stop behind the one ahead on that ground: 30 to 53 seconds behind its tail, track by track, not 26.5. Hold 30 mph, slowing down beforehand, going north at miles 150.3–150.8, 171.0–171.6 and 210.6–211.7, and south at 176.5–175.7, 162.0–161.5 and 150.3–150.2, counted from the south end.

**The cost:** 5.4 minutes on an average trip: 0.3 for the slow spots, the rest waiting for a group.

## One track shut, 8 to 10 am

Share within an hour of plan: average (worst of 8 days). Days, cars and track (Rickenbacker to New Albany) as in the first run, `work/lead/ten/load.py`.

| | First run, flat | Real hills, no rules | Real hills, both rules |
| --- | --- | --- | --- |
| 10,000 a day, 3,900 cars | 97.3% (95.8) | 91.3% (87.2) | **96.6% (94.6)** |
| 15,000 a day, 6,600 cars | 96.0% (95.0) | 83.2% (81.7) | **95.2% (94.3)** |
| Full list, first line alone, 2,220 cars | not run | 94.3% (93.1) | **95.7% (94.8)** |

- With the worst track shut instead: 88.7%, 83.1% and 94.3% with no rules; 95.8%, 94.5% and 94.9% with both.
- At 15,000, 5.4 points of the drop come from the junction rule settled since, not the hills.
- **Cars.** With the sheet's 4,333, one shut track still gives a day of 94.6%. With 4,667, no track gives a day under 95%.
- My full list is the older 4,679 a day. It has since been cut to 3,651, so this errs heavy.

## A normal day with the new freight, real hills

From the third row down, the whole line has both rules. The first line needs none.

| | First line, likely | First line, high | Whole line, big flows | And the sea line |
| --- | --- | --- | --- | --- |
| Boxes a day | 1,576 | 2,403 | 11,505 | 16,505 |
| On time: no rules, both rules | 99.9%, – | 100%, – | 94.2%, 99.6% | 51.0%, 99.3% |
| Cars owned | 622 | 1,289 | 5,756 | 6,511, plus 1,847 sea cars |
| Stands (loading spots) | 633 | 955 | 4,174 | 5,064 |
| Rickenbacker: stands, boxes in peak hour | 106, 45 | 189, 82 | 439, 186 | 682, 303 |
| Jeffersonville: the same | 102, 46 | 136, 64 | 247, 103 | 227, 110 |
| Busiest stretch, room used | Mansfield–Ashland, 44% | same, 49% | Ashland–Lodi, 71% | same, 91% |
| Longest junction wait | 3 min | 3 min | 7 min | 42 min |
| Empty miles | 20% | 10% | 7% | 26% |

## What breaks first

1. **The hill north of Mansfield, mile 171.** Full in the busiest hour at 10,000 a day. The two rules fix it.
2. **Rickenbacker's junction, once the sea line joins.** Without the rules, groups wait up to 4 hours. With them a normal day holds, but a shut track means 89.5%, and 80.1% on the worst day. More cars or a $26 million flyover don't help. Free fix: time the 12-hour sea run to arrive at night. Then it is 95.0%, 93.8% on the worst day, with 651 fewer stands.
3. **Jeffersonville to Rickenbacker, on the first line alone.** Shut for two hours it means 94.0%, under our 95%, and more cars don't help.
4. **Stands, if a day's train boxes all come out in one hour:** 770 more, 375 of them at Rickenbacker. Let them out through the day.

## Guesses and gaps

Guesses: a rush hour 2.5 times the average, 2 hours at a stand, 30% of sea boxes stopping at Rickenbacker, which paths cross there, most box counts. Left out: breakdowns, snow, hills on the loop (no heights yet), slow climbs (33 mph up 3%). The sheet's 71.7% for a 14.5-hour block is flat ground too, not rerun.

Every number and each track's gap: `traffic_new.json`, made by `traffic_new.py` (5 minutes).
