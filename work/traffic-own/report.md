# Does the line still run on time on its own land?

**Yes. The slow spots go: 45 mph everywhere. Groups every 20 minutes stay, but only from 6 to 11 am and while a track is shut.** The new land hardly changes how many boxes are on time. But 8 am is not the worst hour to lose a track, on the old line either. Between 9 am and 1 pm, moving 3.3% of boxes out of the rush is too little. It takes about one in ten.

| 10,000 boxes a day, 3,900 cars working | Old line | New line, old rules | New line, new rules |
| --- | --- | --- | --- |
| Slow spots (30 mph) | 6 | 0 | 0 |
| Most seconds needed from tail to nose | 53 (69 at 45 mph) | 52 | 52 |
| On time, ordinary day | 99.4% | 99.4% | **99.7%** |
| Worst track shut 2 hours at 8 am | 96.4% (95.5) | 96.5% (95.6) | **97.2% (96.5)** |
| The same at the worst hour | 95.2% (93.8) | 95.3% (93.6) | **96.2% (95.3)** |
| The same at 8 am on wet rail | 96.2% (95.0) | 96.3% (95.3) | **97.0% (96.2)** |
| Both tracks shut 14.5 hours, worst spot | 58.5% | 58.6% | **60.6%** |
| Minutes from ready to unloaded | 218.2 | 217.7 | **214.2** |
| Minutes more on an average trip when wet | 7.4 | **9.7, worse** | 9.7 |

On time: within an hour of plan. In brackets: the worst single day. The old line was tried at 8 and 10 am only. **Old rules:** 3.3% of boxes moved, groups every 20 minutes all day. **New rules:** 9.9% moved; groups every 20 minutes from 6 to 11 am and from a track shutting until 4 hours after it opens, else every 10. Picked on 24 random days, checked on 24 others: none of 1,680 days with a track shut fell under 95%.

**What got worse**
- **Wet rail.** More of the line falls 1 to 2%, so cars slow more often. Still, the worst of 768 wet days is 95.2%.
- **Power.** A full car uses 6% more, an empty one 2%. The line climbs 5,974 ft going north, not 4,281. The power strips need a new run on `own_grade.csv`.
- **Cost.** The new pieces missed the old line by up to 120 ft, and slopes inside curves reached 3.8%. Fixing both adds **$43 million (34 to 97)**.
- **One close call.** The dip at mile 216.9, near Cleveland, needs 58.3 seconds from nose to nose; our limit is 60. If it is 0.2% steeper than measured, or all ten cars carry 53 ft boxes, it goes over.

**What still fails**
- Both tracks shut 14.5 hours: only 6 boxes in 10 are on time.
- 15,000 a day: fine at 8 am (96.6%, worst day 96.0). At 10 am, 8 of 384 days fall under 95%, and 1 still does with 16.5% moved.

**Factories, old freight** (840 boxes a day, part of the 10,000). On time 99.7%; worst track shut at 10 am 96.2% (95.4). They need 200 cars (278 if goods and parts can't share), inside today's 4,333, and 138 loading spots at the parks plus 112 at the far ends. A park of eight can have a port at each door without blocking the main line, if strings stop only on its own side track: 2,371 ft, and one exit has 2,640. Longest wait at its junction: 3.6 minutes. It takes 60 to 70% more spots. Three new exits cost **$20.5 million (16.6 to 34.9)**, which the factory money leaves out.

**Factories, new freight** (767 boxes a day). Still passes: 99.8%; worst track shut at 10 am 96.4% (95.7). At Morrow, with ten factories, ports at every door (81 spots) and a swap yard (18 spots and yard trucks) run equally well. Ports look cheaper: $27 a box (14 to 47) against $68 (4 to 133). They win if a yard truck trip costs over $21; we guess $62.

**Guesses and limits.** The ground at the joins is blended, not measured. The swap yard's half-hour stay and $60 of waiting a trip are guesses. Wet days are judged against a slower plan. Breakdowns count only as shut tracks. By a stricter count the fleet should be 4,667, on either line. No town, mill or company has agreed to any of this.

Every number is in `results.json`. Run order: `own_profile.py`, `rules.py`, `day_runs.py`, `factories.py`, `fresh_days.py`, `results.py`.
