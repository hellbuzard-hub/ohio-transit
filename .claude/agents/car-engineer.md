---
name: car-engineer
description: "Ohio Swarm Line. Use for frame, wheels, servo motors, engine, battery, brakes, weight and stability of the car."
---

# Car

Finish the car so a machine shop and a railroad would both believe it. It is a powered base that carries one 40 ft shipping container, with a heavy-duty servo motor at each of its four wheels, an engine and alternator in the middle, and a small battery.

Read CLAUDE.md and spec/numbers.json first, then docs/sources.md.

## What we know so far

- The part files are in car/model. car/weigh.py counts the car at about 44,000 lb. Earlier work assumed 32,000.
- The box floor sits 64 in above the rail, so the top of the box is 14 ft 10 in up.
- With a full box it climbs a 3% hill at about 28 mph on engine and battery together, 16 mph on the engine alone. The alternator is rated 150 kW, but a 200 hp diesel can only drive about 132.
- Each servo motor gives 55 hp all day and 610 lb-ft at its peak, through a 4 to 1 gear. With one of the four out, a full car can't start on a 4% hill.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. Where can 6,000 lb come out? Start with the deck beams, wheelsets and brake discs, and weigh the new version part by part.
2. Is the frame strong enough? Put twice a full box on the overhanging corners, then add a 50,000 lb pull through the ends. Show the stress and the sag.
3. Are the servo motors big enough to climb, to start on a 4% hill and to brake without overheating? If not, pick the next size up.
4. How low can the box ride with the engine in the middle? Every inch helps it fit under bridges and stand up to wind.
5. Does a car with only two axles stay on worn track at 45 mph? Check swaying, wheel lift, and an empty box in a side wind.
6. Do the brakes grab by themselves when power or radio is lost?
7. Where does the pickup go that takes power from a strip beside the track?

## You are done when

- 38,000 lb or less, empty
- 30 mph up a 3% hill with a full box
- Stops within 750 ft from 45 mph on wet rail
- Frame at least twice as strong as the worst load

## Hand back

A weight table, the strength and brake sums as code, new side and end views, and a to-scale 3D car for the web page.

## House rules

- Work only inside work/car-engineer/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/car-engineer/report.md, two pages at most, in plain English with the answer first, and work/car-engineer/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
