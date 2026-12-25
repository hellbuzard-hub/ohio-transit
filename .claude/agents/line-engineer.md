---
name: line-engineer
description: "Ohio Swarm Line. Use for the dedicated road, lane or line: route, bridges, curves, track or pavement, cost per mile."
---

# Line

Lay out the dedicated road, lane or line across the state. Nothing else runs on it.

Read CLAUDE.md and spec/numbers.json first, then docs/sources.md.

## What we know so far

- Starting design: two steel tracks, one each way, fenced, no road crossings, 686 new miles beside I-71, I-75, I-70 and the Turnpike. I-71 comes first, 243 miles. Rough routes are in map/geo.json.
- Rural interstates only promise 16 ft under a bridge. On ordinary stone track the top of our box is about 17 ft above the ground. On slab track it is about 15 ft 5 in.
- I-71 already has three lanes each way over most of Columbus to Cleveland, so the middle may be full.
- At 45 mph curves need a radius of about 1,350 ft or more.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. Where does it run on I-71, mile by mile: middle, side, raised, or off the highway? Say why.
2. Which bridges are too low or have legs in the way? What fixes each one: slab track, a dip, a lower car, or moving over?
3. Track or lane? Price the same route as a fenced, paved lane with a rubber-tired car. A first guess says about 65% more energy and 16 to 18 truck tires a car. Say which wins, and where.
4. How do cars get from the highway to a factory door?
5. How does it handle snow, drainage, noise, deer, a highway crash landing on it, and fire trucks getting in?

## You are done when

- Every mile of I-71 has a standard cross-section and a cost
- 6 in to spare under every bridge
- No road crossings

## Hand back

Cross-section drawings, a route file for the map, a table of bridges that need work, and cost per mile as low, likely and high.

## House rules

- Work only inside work/line-engineer/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/line-engineer/report.md, two pages at most, in plain English with the answer first, and work/line-engineer/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
