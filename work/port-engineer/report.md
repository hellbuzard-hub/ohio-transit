# Slide port report

**Answer.** Two low carts lift the box by the holes in its four bottom corners, pull it sideways off the car and set it on posts at the plant wall. No crane, and nobody takes part. A box takes about 2 minutes. The slowest ordinary case takes 4.4. The car can leave after about 1.2 minutes. Proven by sums only: nothing has been built.

| Done when | Result | Script and the line it prints |
| --- | --- | --- |
| 5 minutes a box | Met. 1.9 min off, 1.1 min on if the port is ready, slowest ordinary case 4.4 | `timing.py`, "PASS 5 minutes a box" |
| No crane, nobody in the way | Met by design, not tested | `check_port.py`, second line |
| Car stops within 1 in | Met. 99.9% within 0.51 in, worst of 20,000 was 0.56 | `dock.py`, "PASS car stops" |
| Works at 20 below | Sums pass. No cold test done | `check_port.py`, fourth line |

`check_port.py` runs all of it in 15 seconds.

## The six questions

1. **What moves the box?** Two carts on rails in an aisle beside the track, one past each end of the box. Each has a sliding arm with two steel pins that go into the corner holes. The arms lift 6.5 in, draw the box over the aisle, roll to a stand and set it down. The plant's 480 volt supply powers them: 39 kW at most, half a kWh a box. Rollers on the car lost: they add about 1,000 to 1,400 lb to every car (guess) and lean it 1.4 degrees.
2. **How is the car held?** It isn't. The box goes straight up, so the car only rises 1.7 in on its springs. **The port pushes on the car's frame with 0 lb.**
3. **How exactly must it stop?** Within 1 in, by reading a coded strip along the rail and creeping in. The port forgives more: 12 in off costs 3.5 seconds, because the carts go to the box.
4. **Ice, mud, dents?** The straight-up pull breaks the worst corner ice (13,500 lb, guess) inside the arm's rating. Pins are heated, air clears the holes, and a bent box gets three tries.
5. **People?** Fence, shutters, and scanners that let a car in but not a person. Everything stops within 1.3 seconds, which needs 9.3 ft of warning; there is 10.2. A lifted box cannot drop if the power fails. See `safety.csv` for all 19 dangers.
6. **A public port?** One siding, one machine, six stands beside a shared hall where vans bring pallets, and two places where the machine sets a box on a truck. About 87 boxes a day. See `public_port.svg`.

## What changes for everyone

- **Stands cost the money, not minutes.** A box sits about 2 hours while people fill or empty it (1 to 4, mostly a guess). So Ohio needs about **3,900 stands** (2,800 to 5,500), not 417 loading spots, and about 490 machines.
- **Cost per loading spot: $470,000** ($260,000 to $760,000), with its share of machine, slab, siding and doors. Many of those prices are guesses. All of Ohio: **$1.8 billion** (0.7 to 4.2). Per slide: $24 (5 to 123). The cost model uses $50.
- An hour less at the stand saves about 1,500 stands. Pairs of stands sharing a landing save $72,000 a stand.

## What I need from others

- **Car:** in the strip 240 to 253 in from mid-car, at both ends, nothing above the box floor line farther than 38 in from the center, and nothing more than 6.5 in above it nearer in. Box locks turn when the port calls and report back. Brakes stay on until the port says clear.
- **Power:** no live strip inside the port fence.
- **Line:** siding level within 0.2%, about 470 ft long for 8 stands plus room to line up, with track and cart rails on one 18 in slab.
- **Lock:** cars can stay locked together here. The arm leaves 32 in to the next box.
- **Factories:** the port moves an open-top box of loose iron or coke like any other. Tipping it out needs a tilting stand, which I have not designed.

## Outside the 5 minutes

The port calls a person if a corner hole is over 1 in out of place, a box lock will not open in three tries, the box is over 67,200 lb, someone is in the fence or the box, wind is over 45 mph, or a cart breaks. On the worst winter visit a stand three places away would take 5.4 minutes, so the port only books the stand in front of the car or the one next to it.

## Worries

1. **No standard tests a box lifted by its end holes.** Boxes are tested by their side holes at twice their load. My worst corner pull is 25,300 lb against a 67,400 lb design limit, but worn boxes need a real load test first.
2. **Clearing a jam is the most dangerous job.** The safety list gives three steps, and nobody climbs on.
3. **One machine serves eight stands.** If it breaks, the row stops. A stand-in truck is not priced.
4. **Only 40 ft boxes fit.** The 53 ft boxes common on American roads do not.
5. **Who pays for the stands?** $1.8 billion could sink the freight price. The money analyst should test it first.

Also here: `model3d.json` (3D port), `port_end.svg`, `port_plan.svg`, `numbers.json`.
