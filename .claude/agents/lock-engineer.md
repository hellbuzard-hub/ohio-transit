---
name: lock-engineer
description: "Ohio Swarm Line. Use for the lock that joins two cars: shape, servo drive, strength, release and rescue."
---

# Lock

Invent the lock that joins two cars. Today each end has two bumpers, a tow eye and nothing that locks. Drive it with a servo motor.

Read CLAUDE.md and spec/numbers.json first, then docs/sources.md.

## What we know so far

- Worst loads found so far: about 10,700 lb towing three dead cars up a 3% hill, and about 16,700 lb when one car has no brakes in a hard stop. Design for 50,000 lb.
- Two full cars that meet at 1 mph peak at about 5,600 lb on the 4 in bumpers.
- In a tight factory curve (300 ft radius) the car ends swing out about 7 in and two cars meet at about 8 degrees.
- Ordinary American freight couplers sit 31.5 to 34.5 in above the rail. Our tow eye is at about 52 in.
- Good places to start: Scharfenberg couplers, Europe's digital automatic coupling, and the German NGT Cargo wagons, which are designed to drive themselves and couple on their own.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. What shape finds its own center when cars are high, low, tilted or out of line, and works whichever way round the car is?
2. How does it stay locked with the power off, let go under load, and open by hand when everything is dead?
3. How does the pull go through the car frames and never through the container?
4. Can it pass electricity and data, so the string carries a car whose engine died?
5. What happens with packed ice, a half-closed lock or a stuck one?
6. How does an ordinary locomotive rescue a dead car?

## You are done when

- Locks in 3 seconds at 1 mph or less
- Holds 50,000 lb with twice that in reserve
- Works at 20 below with packed snow
- Nobody ever stands between two cars

## Hand back

The lock as a 3D part on the car, a drawing with sizes, a load table, and a list of every way it can fail and what happens next.

## House rules

- Work only inside work/lock-engineer/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/lock-engineer/report.md, two pages at most, in plain English with the answer first, and work/lock-engineer/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
