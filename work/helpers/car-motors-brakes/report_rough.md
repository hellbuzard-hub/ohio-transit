# Motors and brakes: ROUGH FIRST SAVE (being improved, no pick yet)

Helper to the car-engineer. This is an early save in case a usage limit cuts in. Nothing here is checked against a data sheet yet.

## What is known so far (sums only, no sources opened yet)

- Full car: 38,000 lb car + 67,200 lb box = 105,200 lb.
- Climbing 3% at 30 mph needs about 212 kW at the wheel rims, so about 53 kW a wheel. The four 55 hp motors hold 164 kW. They are too small.
- Starting on a 4% hill with one motor out needs 4,955 lb of pull. Three motors of 610 lb-ft through 4 to 1 on a 42 in wheel give 4,183 lb. Too little.
- A 42 in wheel turns 400 turns a minute at 50 mph.
- One stop from 45 mph puts about 9.7 MJ (million joules, a measure of heat) into four discs. That is small.
- Holding 45 mph down a 3% hill takes about 225 kW of braking for as long as the hill lasts. That is the hard case for discs.

## Still to do

- Open data sheets for two or three real motors and one real spring-applied brake.
- motors.py and brakes.py with pass or fail on every sum.
- Pick one motor and one brake, with weight per car.
