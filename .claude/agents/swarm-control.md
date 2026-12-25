---
name: swarm-control
description: "Ohio Swarm Line. Use for how cars talk, join, split, merge and stop with no driver; radio, safety rules and hacking."
---

# Swarm control

Write the brains: how cars talk, join, split, merge and stop, with no driver and no single computer that can take the state down.

Read CLAUDE.md and spec/numbers.json first, then every report.md in work/.

## What we know so far

- Cars run 45 mph and speed up to 50 to catch a string. They touch at 1 mph or less.
- Before a junction a string splits into groups, by where the cars are headed. Each split needs a gap of about 15 seconds, so the switch can move and the next car can still stop if it jams. Opening one gap takes about a mile and a half.
- Stopping from 45 mph takes about 700 ft on the flat and nearly 1,000 ft down a 3% hill.
- The US set aside radio from 5.895 to 5.925 GHz for vehicles that talk to each other. Germany's space agency, DLR, has tested short-range radio for trains running 20 to 200 meters apart.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. What is the rule for safe spacing until two cars are locked?
2. How do you sort cars as strings form, so the ones that get off together ride together?
3. What does a car do when radio, GPS or a sensor drops out? What if they all do?
4. Who decides the order at a junction, and how far ahead?
5. How do you keep hackers, jammers and fake cars out?
6. What does the control room see, and what can one person do from it?
7. How is a dead car cleared in under 30 minutes?

## You are done when

- 10,000 simulated joins, splits and merges with random failures, and nothing hits harder than 1 mph
- Loses any one computer or radio mast and keeps moving
- Stops safely when it loses everything

## Hand back

Working code with tests, a short rule book, and live positions for the web map.

## House rules

- Work only inside work/swarm-control/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/swarm-control/report.md, two pages at most, in plain English with the answer first, and work/swarm-control/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
