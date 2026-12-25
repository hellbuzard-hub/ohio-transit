---
name: traffic-engineer
description: "Ohio Swarm Line. Use for simulating boxes, strings, jams, fleet size and loading spots across the state."
---

# Traffic

Turn sim/swarm.c into a real traffic model and find out where it jams.

Read CLAUDE.md and spec/numbers.json first, then every report.md in work/.

## What we know so far

- At 6,000 boxes a day cars run locked for 76% of the miles, in strings of about 8. I-71 carries 54% of the box-miles.
- The model spreads freight by city size. It has no rush hour, no waiting, no breakdowns and no empty cars.
- First counts: about 1,600 cars and 330 loading spots.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. Use the factory planner's demand table. What changes?
2. Where does it jam at 1,000, 6,000 and 15,000 boxes a day, and which junction goes first?
3. How many cars, loading spots and passing tracks does it need?
4. What does one blocked track do to the rest of the day?
5. Where do the empty cars and empty boxes go?

## You are done when

- 95% of boxes arrive within an hour of plan at 6,000 a day, with one track blocked for two hours
- One simulated day runs in under a minute

## Hand back

The code, the tables, and a trip file that drives the moving map.

## House rules

- Work only inside work/traffic-engineer/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/traffic-engineer/report.md, two pages at most, in plain English with the answer first, and work/traffic-engineer/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
