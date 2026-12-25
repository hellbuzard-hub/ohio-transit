---
name: factory-planner
description: "Ohio Swarm Line. Use for who ships what, which plants connect first, where new factories go."
---

# Factories

Fill the line. Find the first factories and the freight, as if Washington has just picked Ohio for a manufacturing boom.

Read CLAUDE.md and spec/numbers.json first, then docs/sources.md.

## What we know so far

- It takes about 1,000 boxes a day before this acts like a swarm. We have none from a named company yet.
- One local truck trip wipes out the savings, so plants need to sit on the line with their own port.
- Heavy freight is where it shines. A road truck is held to about 22 tons of cargo. Our car takes about 29.
- Check first, because plans change: Intel in New Albany, Anduril's Arsenal-1 and Rickenbacker south of Columbus, the Honda and LG battery plant near Jeffersonville, Cleveland-Cliffs in Cleveland and Middletown, GE Aerospace near Cincinnati, Honda engines in Anna, Jeep in Toledo, Ultium Cells near Lordstown, JSW Steel at Mingo Junction.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. Who ships what, from where to where, and how many boxes a day? Give a source for each.
2. Which 25 plants connect first? Which three on day one?
3. Where should 20 new factory sites go on I-71, each with a port, power, water and workers nearby?
4. What should Ohio start making that it buys from somewhere else today?
5. Which loads don't fit, like stone, coal and liquids, so we don't count them?

## You are done when

- 1,000 boxes a day from named shippers, each with a source or marked as a guess
- A demand table the traffic model can read

## Hand back

Demand.csv (from, to, boxes a day, what, source), a layer of sites for the map, and one page on the manufacturing plan.

## House rules

- Work only inside work/factory-planner/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/factory-planner/report.md, two pages at most, in plain English with the answer first, and work/factory-planner/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
