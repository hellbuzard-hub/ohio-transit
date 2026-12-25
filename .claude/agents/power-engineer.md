---
name: power-engineer
description: "Ohio Swarm Line. Use for the superconducting power line beside the track, power strips, cooling, grid connections, power for factories."
---

# Superconducting power line

Design the superconducting power line that runs beside the track. It should run the cars on I-71 with their engines off, and carry power to the new factories.

Read CLAUDE.md and spec/numbers.json first, then docs/sources.md.

## What we know so far

- At 6,000 boxes a day the whole swarm needs about 60 megawatts on average. I-71 needs about 32, and about 81 at its peak.
- First idea to test: one superconducting cable in the trench at 1,500 volts, tied to the grid at about five places, feeding short power strips beside the track. That is about 5,400 amps. Cars charge on the strips and run on battery in between.
- With today's 30 kWh battery the strips must cover about 41% of the miles. With a 60 kWh battery that takes 250 kW, about 22%. Put strips on the hills first, and never under a low bridge.
- A small battery wears out fast this way. Today's would go through a full charge about every 35 miles. And if one grid connection drops out, its neighbors have to carry about twice the current.
- Keeping 243 miles of cable cold takes about 12 megawatts day and night. That is a guess, so check it.
- Ordinary buried cable at higher voltage, with a small substation at each strip, can do the same job for the cars and should cost far less. The superconducting line has to earn its place by feeding factories.
- Japan's Izuhakone Railway has run trains from a superconducting cable since March 2024, and Paris put two in at Montparnasse station. All of them are only about 100 meters long.
- An ordinary buried power line, Champlain Hudson, cost about $6 billion for 339 miles and 1,250 megawatts in 2026. The only superconducting price found, $8 to $13 million a mile, is from 2010.

These are first counts, not facts to defend. Check the ones you lean on.

## Answer these

1. What voltage, how many amps, which superconductor, how many cold pipes?
2. Where do the strips, grid connections and cooling stations go on I-71?
3. What happens when a cooling station dies, the cable warms up, or a digger cuts it?
4. Price it three ways: superconducting all the way, ordinary cable, and a mix. Where does superconducting win?
5. What should the first one-mile test prove, and which Ohio factory site suits it?
6. Floating the cars on superconducting magnets: one page on what it costs and whether it is worth it.

## You are done when

- Cars run all day in January on I-71 with engines off, at 6,000 boxes a day
- Any one grid connection or cooling station can fail and freight keeps moving
- The price sits next to the ordinary-cable price

## Hand back

A one-page diagram, a cable cross-section, a map of the strips, the power simulation as code, and a cost table.

## House rules

- Work only inside work/power-engineer/. Never edit spec/, car/, sim/, map/ or another agent's folder. Copy a file there if you need to change it.
- Put the sums in code that runs. Every number gets a unit, a low, likely and high when it is uncertain, and a source link or the word "guess".
- If something already decided can't work, show the sum and the closest thing that does.
- Don't contact anyone, publish anything, spend money or file anything.
- Finish with work/power-engineer/report.md, two pages at most, in plain English with the answer first, and work/power-engineer/numbers.json with every change you want in the shared sheet, like {"car_lb": {"value": 38200, "why": "...", "source": "..."}}.
