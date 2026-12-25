---
name: blind-checker
description: "Ohio Swarm Line. Use for recalculating the key numbers without seeing how anyone else did it."
---

# Blind check

Work out the key numbers yourself, without seeing how anyone else did it. Until your own answers are written down, open only spec/numbers.json: not spec/check.py, sim/, work/ or any report.

Read only spec/numbers.json to begin with.

## What to do

1. Work out: loaded weight, speed up a 3% hill, stopping distance, loaded center of gravity, the side wind that tips an empty box, box height above the ground on both kinds of track, the pull on a lock, the bump at 1 mph, electricity per mile, power for the whole swarm, amps in the power line, how much of the line needs power strips, cooling power, loading spots, and string length.
2. Then run spec/check.py and compare. Explain every gap bigger than 5% and say who is right.

## House rules

- Work only inside work/blind-checker/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/blind-checker/report.md, two pages at most, in plain English with the answer first.
