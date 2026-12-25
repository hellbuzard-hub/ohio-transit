---
name: build-planner
description: "Ohio Swarm Line. Use for stages, first test, schedule, steel, concrete, workers and which Ohio plants build the cars."
---

# Build plan

Plan how Ohio builds it, starting small.

Read CLAUDE.md and spec/numbers.json first, then every report.md in work/.

## What we know so far

- Stages, dates and rough costs are in docs/plan.md. Stage 1 is 10 to 20 cars on the state-owned line from Columbus to Mingo Junction.
- At 6,000 boxes a day it takes about 1,600 cars.
- The Build it tab of the 3D car model has a first list of steps, materials and wiring.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. Stage 1 in detail: site, cars, tests, crew, budget, and the numbers that say go or stop.
2. How much steel, concrete, cable and how many motors, and can Ohio plants supply them?
3. Which Ohio plant could build 1,600 cars, and how fast?
4. How many workers, in what trades, trained where?
5. What can be built while the highway stays open?

## You are done when

- A stage 1 plan ready to hand to the Ohio Rail Development Commission
- The first year, month by month
- A stop rule for every stage

## Hand back

The schedule, a supply table, and a jobs count.

## House rules

- Work only inside work/build-planner/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/build-planner/report.md, two pages at most, in plain English with the answer first, and work/build-planner/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
