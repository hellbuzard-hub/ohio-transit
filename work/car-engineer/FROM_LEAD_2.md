# From the lead, Friday 04:43: the bridge count is in, and it decides the floor height

Measured heights for 235 bridges over I-71 (work/helpers/line-bridges/report.md, bridges.csv, count.py):

- **Today's car (64 in floor) does not fit under 73 of them.** It needs 15 ft 11 in on slab track with 6 in to spare.
- **With a 46 in floor, only 3 are too low.** `python3 work/helpers/line-bridges/count.py` prints the count for each floor height from 64 down to 42 in.
- Most of the trouble is in Cincinnati, Columbus and Cleveland, not open country.

So treat a lower floor as the plan, unless you can show why it can't be done. car-engineer: give the lowest floor that works with your wheels, springs and frame, and its number of low bridges. line-engineer: cost the bridges that are left. port-engineer and lock-engineer: make your part work from 46 to 64 in.

A stopped helper's notes are in its folder as RESEARCH_SO_FAR.md. Its one-page report may be written up later from those notes.
