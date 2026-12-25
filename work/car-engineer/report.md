# Car engineer: the new car

**The car meets all four targets on paper.** It weighs 30,841 lb empty against a limit of 38,000. Two things need care. Stopping downhill on wet rail depends on a brake whose grip is still a guess. And an empty box must slow down when gusts pass 65 mph.

`python3 work/car-engineer/check_car.py` runs every sum in about 15 seconds. It prints these four lines, then every line that fails.

| Done when | Prints | Script |
|---|---|---|
| 38,000 lb or less, empty | PASS, 30,841 lb (29,299 to 34,542; the range is a guess) | weigh.py |
| 30 mph up a 3% hill, full box | PASS, 41.6 mph | motors.py |
| Stops in 750 ft from 45 mph, wet rail | PASS on the flat, 697 ft. Downhill, see 6 | brakes.py |
| Frame twice as strong as the worst load | PASS, 2.53 times, 19,780 psi | frame.py |

**1. Where the weight came out** (lb). 14,839 lb is gone, not 6,000.

| Group | Old | New | What changed |
|---|---|---|---|
| Frame | 16,615 | 9,884 | Two hollow side beams outside the wheels. Axles 28 ft apart, not 23, so the ends hang over less |
| Wheels, axles | 8,105 | 5,113 | 33 in wheels, not 42 |
| Engine, power | 6,550 | 4,973 | A [142 hp engine](https://www.cat.com/en_US/products/new/power-systems/industrial/industrial-diesel-engines/1000022861.html), even with twice the battery |
| Motors, gears | 3,258 | 2,034 | Smaller motors, 9.5 to 1 gears, now inside the wheels |
| Springs, bearings, arms | 3,166 | 2,040 | Lighter arms. Springs soft for an empty car, stiff for a full one |
| Brakes | 3,063 | 2,346 | Smaller discs. Includes 720 lb of track brakes (guess) |
| Locks, pickup, plows, sensors, covers | 2,456 | 2,166 | |
| Wiring, welds, paint: 8% (guess) | 2,467 | 2,285 | |

Of the new weight, 2,802 lb is from makers' pages, 19,648 counted from the shapes, 2,840 from other engineers and 5,552 guessed.

**2. Frame.** With twice a full box on the overhanging corners and 50,000 lb through the ends, it is 2.59 times under yield (where steel bends for good) in a pull and 2.53 in a push. 100,000 lb bends nothing. 150,000 lb doesn't break it. Under a full box the corners sag 0.42 in and the middle rises 0.44 in. Weld ends, bolt holes and a crash are not covered. A licensed engineer must do those.

**3. Motors.** The old 55 hp motors held 164 kW of the 212 kW the climb needs. I picked four [Cascadia SS-250-115](https://18ee8201-0d88-4084-82c8-3d41854c8186.filesusr.com/ugd/c4c070_212f3e832f4f4ac18a15605e7b51ff69.pdf) servo motors, 127 hp each all day at climbing speed. They start a full car on a 4% hill with one dead. I-71's longest climb of 2% or more is 1.3 miles, and the hottest motor reaches 35% of its all-day rating. Weak spots: a lone full car drops to 41 mph for up to 4 of the 248 miles. With a flat battery it manages 12 mph up 3%.

**4. Floor height: 46 in.** About 42 in is the lowest that works, because of the engine. That adds 1,865 lb of steel and saves one bridge. At 46 in, 3 of 235 bridges over I-71 are too low, against 73 today (work/helpers/line-bridges). Setting the track 5.2, 4.9 and 0.2 in lower clears those three. This needs slab track. On stone track it is still 73.

**5. Ride.** I rolled the car over dips, twists and low joints in a model. On class 4 track, which the [law requires](https://www.law.cornell.edu/cfr/text/49/213.9) above 40 mph, every wheel keeps at least 51% of its load (limit 10%). Sway can't start below 67 mph, even on badly worn wheels. Factory curves need class 2 track or better. **A true miss:** in the stricter wind test (moving at 45 mph, 10% of load left) an empty box reaches 65 mph, not 75. Rule: slow to 30 mph in gusts over 65, stop over 75. Parked, it tips at 87.

**6. Brakes.** Springs squeeze them on and oil pressure holds them off. Losing power, oil, radio or the computer puts them on, even with one of the two release valves stuck. With both stuck and the power gone they stay off, so the car must test both at every start.

| Full box, wet rail | Wheel brakes only | With 4 track brakes |
|---|---|---|
| Flat, 45 mph | 697 ft | 510 ft |
| Down 3%, 45 mph | **987 ft** | 642 ft |
| Flat, 50 mph | **857 ft** | 626 ft |
| Flat, 45 mph, brake 1.5 s slow | **776 ft** | 589 ft |
| Down 3% and 1.5 s slow | **1,066 ft** | 721 ft |

Bold misses 750 ft. Wet rail grips at 0.10 of the weight ([UK accident report](https://www.era.europa.eu/system/files/2023-08/070108_R252006_Prt.pdf)), so no wheel brake can do better. A track brake is a magnet that drops and rubs on the rail, so it needs no wheel grip. The [maker](https://railway-news.com/download/brakes-with-a-system-hanning-kahl/) gives its 70 kN pull. How hard it rubs is a guess: I used 0.07, and it needs 0.062. Until that is tested, hold 39 mph down 3%, or 37 if a brake may be slow. Wet leaves miss even with track brakes: 804 ft flat, 1,197 ft down 3%.

**7. Pickup.** One arm on each side, at opposite corners, bolted to the axle housing so it doesn't bounce. It touches the strip from below, 62 in from the middle of the track and 10 in up, and folds inside the 96 in width.

**A heavier box.** A 79,366 lb box can ride. The frame holds 2.25 times, it climbs 3% at 38 mph, and a wheel carries up to 31,520 lb of its [32,875 lb limit](https://ldz.lv/sites/default/files/iepirkumi/Wheel%20metal_2.pdf) with 60% of the load at one end. The car should weigh each box and refuse anything worse. The line engineer must agree to that wheel load.

## Where I differ

- **Shared sheet:** the scripts write every change into `numbers.json`. On a scratch copy they move the score from 4 to 7 of 12.
- **Lock engineer:** a full car's lock sits 32.2 in up, not 32.75. Two cars can differ by 4.3 in.
- **Power engineer:** the smaller engine makes 93 kW, not 132.
- **Helpers:** both were cut off before picking a motor or proving the ride. I finished both from their scripts.

## What worries me

1. The track brakes' grip. Test one on wet rail before trusting any downhill stop.
2. 18% of the weight is guessed. Even 12% over, it is under 38,000 lb.
3. The snow plow rides 6.2 in up with no box on. The [locomotive rule](https://www.law.cornell.edu/cfr/text/49/229.123) allows 6.

Also here: `views.svg`, `model3d.json`, `weights.csv`.
