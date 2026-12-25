# Lock engineer: the lock

## Repair, December 25

**All three faults are fixed on paper. Each lock gains 18 lb, so a car gains 36.** Nothing has been built.

| Pass mark | Result | Script |
|---|---|---|
| Neck tilts 8.5 degrees with full side swing (12) and nothing touches | PASS in 75 positions, spring in, at rest and out. First touch at 10 degrees | clash.py |
| Guide lip takes 7.8 in | PASS, 8.1 in. Steady push 724 lb (hand sum, friction 0.3) against 1,000 allowed. 162 of 162 timed cases come level | height.py |
| No overlap over 0.02 cubic in, hooks shut and at 15, 30 and 50 degrees | PASS in 21 positions; the lead's script also prints none | clash.py |
| Locks in 3 s at 0.6 mph | PASS for 21 of 22, slowest 2.64 s (was 2.69). The 300 ft S curve still never locks | lock06.py |
| Works at 50,000 lb, twice that in reserve, neck at 8.5 degrees | PASS. Nothing stays bent below 112,400 lb (was 114,700) | strength.py |

**What was wrong**
- **Tilt.** Worse than reported. In my 3D part the eye (the ring at the end of the neck) hit the fork at about 3.5 degrees, not 5.
- **One more I found.** With the ring spring pushed in its full 3 in, the fork and eye ran into the housing cap, and the pull rod ran 1.5 in into the car's plate.
- **Clashes.** As the lead listed.

**What changed**
- **Bearing:** the SKF GEH 60 ES-2LS from the repair order ([maker's sheet](https://docs.rs-online.com/dc49/A700000016246613.pdf), not reopened by me). The eye is 5.8 in across. The fork is longer with a round back end that slides into the cap. The pull rod no longer moves back on a push. Small rubber pads limit how far the nose can roll.
- **One lip, not two.** The higher car's bottom lip always lifts the lower car's peg, so the top lip was never needed. It was the part cutting into the servo and power head, and it is gone. The bottom lip is longer and wider.
- **Peg:** a slot in its outer wall lets the other car's hook sweep past.
- **Sized up for the lean:** flange 1.25 in thick (was 1), eight 7/8 in bolts (were 3/4).

**Does the lean lift a bare car?** Not standing still. At 8.5 degrees, 50,000 lb leans 7,390 lb, and the end axle keeps 45% of its load. It would lift at 90,482 lb. But in a dip at 45 mph a wheel is already down to 51%, so **the limit should be 37,000 lb with the neck at 8.5 degrees** (45,000 at 7).

**A new problem, not from this repair.** The shared sheet now has stronger motors. Flat out, towing three dead full cars up 3%, they put 72,861 lb through a lock that works at 50,000 (it was 24,914 with the old motors). Hold motors to half their peak while any car is dead: 27,399 lb. An emergency stop with unmatched brakes is now 65,275 lb.

**What still worries me**
- **Height and side together are not simulated.** 2.50 s is a sum: 1.35 s to come level plus 1.14 s for a straight, icy join. Add a big height gap to a frozen hook and it would pass 3 s. At full height gap the lip finds the peg only from 8.3 in out of line one way to 5.4 in the other, by hand sum.
- **The neck support spring** (100 lb per in) is a guess. Over 138 the car can't push hard enough at friction 0.3.
- **The model can jam falsely.** Three of 26 join cases sank too deep and were run again with half the time step; all three then behaved as before. Frozen hooks on live cars now lock in 13 of 16 cases, was 14.
- The 12 degree side stops are in the sums but not drawn as a part. The bearing's sideways strength and grease at 20 below are unchecked.

## The lock, as first reported (numbers updated)

**It works on paper, with limits. At 1 mph two cars lock and prove it in 1.3 to 1.9 seconds, or 2.74 at worst with a frozen hook.** It holds 50,000 lb with more than twice that in reserve. Nothing has been built or frozen, so the cold is not proven.

**Three true misses:**
1. It never locks on a 300 ft S curve with no straight between the bends.
2. At 0.25 mph on the tightest curve it takes 3.56 s.
3. A dead car with no power and a hook frozen part open doesn't lock: 0 of 8 cases. A worker must free the hook first, from the side.

| Done when | Result | Script and the line it prints |
|---|---|---|
| Locks in 3 s at 1 mph or less | PASS for 21 of 22 cases at 1 mph; misses 1 and 2 | join.py, "LOCK TIME", "MISS" |
| Holds 50,000 lb, twice that in reserve | PASS. Nothing stays bent below 112,400 lb. Breaks on purpose at 149,625 to 165,375 | strength.py, "HOLD" |
| Works at 20 below with packed snow | **Not proven.** Ice is simulated, snow is one sum; miss 3 | join.py --iced, "ICED HOOK"; sums.py |
| Nobody stands between two cars | PASS by my own reading of 28 ways to fail. No script can prove it | failures.csv |

`python3 work/lock-engineer/prove.py` runs them all in about six minutes.

The lead's slow case (full car into a bare one, straight track into a 300 ft curve, ice) takes 1.91 s. It then held a 50,000 lb pull that bounced to 67,475.

**What it is.** Every car end carries the same nose: peg on the right, cup on the left. Inside, a steel hook plate turns on a pin, and a link on one side of it drops into the other car's hook. It is the [Scharfenberg](https://en.wikipedia.org/wiki/Scharfenberg_coupler) lock from passenger trains plus a servo motor. See `lock.svg` and `steps.svg`.

## The six questions

1. **Finding center.** A side horn and a sloped lip steer the noses together, and each nose swings on its own pivot. It takes in 6.0 in sideways and 8.1 in of height, and was tested to 8.3 degrees of angle. The line needs 5.6 in, 7.8 in and 8.3 degrees. Any end fits any end.
2. **Staying shut, letting go.** The two arms of the hook plate are equal, so a pull turns nothing. With the power off, springs and shape alone held 50,000 lb. A servo then turns a block behind each hook. If one car opens by mistake, the other's block still holds. Two servos open it under 16,000 lb of pull. With one broken, the cars push together and the other opens both hooks. With both dead, a worker pulls a lever on the side of each car, 34 lb.
3. **The way the pull goes.** Hook, pin, neck rod, spring, eight bolts, then the car's two side beams. At 50,000 lb the beams stretch 0.016 in. The box's corner locks have about 0.2 in of play (guess), so the box carries none of it.
4. **Power and data.** Yes: 800 V and 200 A (guess), 160 kW, plus data. That covers one dead car's 93 kW engine, not a whole string.
5. **Ice, half-closed, stuck.** A join counts only after four checks: each hook feels the other's bar, the plate reads shut, the block reaches its end, and the cars tug. In 58 simulated joins none was called locked and then let go. A hook frozen shut still locks. One frozen part open locked in 13 of 16 cases, so each car must swing its hook and read it shut before every join. Snow rammed in the cup needs 5,580 lb; a 1 mph bump gives at least 11,161.
6. **Rescue.** Another swarm car is first choice. An ordinary locomotive wears a 293 lb adapter (guess) in its own coupler, fitted in the yard, then rolls up and locks by itself. Our lock sits 30.9 to 35.5 in up; ordinary couplers [sit at 31.5 to 34.5](https://www.law.cornell.edu/cfr/text/49/231.31). One adapter per hub.

## Loads on one lock (`loads.py`, ten of the new 30,841 lb cars)

| What happens | Pull, lb | Push, lb |
|---|---|---|
| Normal hard stop | 13,771 | 14,091 |
| Five full cars join five at 1 mph | 20,138 | 24,131 |
| Tow three dead cars up 3%, motors held to half | 27,399 | 27,399 |
| Emergency stop, brakes matched to each load | 18,410 | 18,723 |
| Emergency stop, same brake force on every car | **64,615** | **65,275** |

Bold is over 50,000 but well under 100,000. The springs soak up a hit of 2.1 to 4.1 mph. Above that a tube made to fold gives way at about 110,000 lb (guess) and saves the frames up to 6.0 to 11.6 mph.

A bare car stands 60,120 lb of push on a 300 ft curve before a wheel could climb ([side-force limit](https://www.govinfo.gov/content/pkg/FR-2013-03-13/html/2013-04679.htm)). On an S curve it stands only 46,488. The unmatched emergency stop is over both.

One lock weighs 533 lb (475 to 600, guess). Steels: [Grade E castings](https://patents.google.com/patent/CA2748641A1/en) and [4340 forgings](https://westyorkssteel.com/blog/en24-steel-information-strength-in-steel-for-over-100-years). Servo: a [48 V, 750 W motor](https://www.leadshine.com/product-detail/ELVM8075V48FH-M17-HD.html) through 171 to 1 gears.

## What I got wrong and fixed

- **Neck too long.** At 57 in, two noses out of line jam like a bent knee. 35 in straightens.
- **Face springs too stiff.** With ice on them, a hook frozen part open almost never caught on straight track. Now 4,000 lb per in, not 10,000.
- **My simulation was too kind.** Frozen hooks crept shut by themselves, and the slow-case cars started already touching, so the clock started late. Both fixed, and runs where parts pass through each other no longer count.

**Helpers.** Precedents said a servo must aim the lock on a 300 ft curve: true for the long neck only. Loads guessed 40,000 lb for a 1 mph join; its own model gives 24,131 with my two 3 in springs.

## What I need from others

- **Car engineer:** drill the eight lock bolt holes for 7/8 in bolts, and add 18 lb an end. Match the spring brakes to the load. Frame: no break below 170,000 lb of pull (checked to 150,000 so far), no lasting bend at 120,000 of push. A sling point near y = 240 for 1,000 lb (guess).
- **Line engineer:** 50 ft of straight inside every 300 ft S curve, or mark it no-join. No tighter curve where cars join.
- **Swarm control:** hold motors to half peak while any car is dead. Join at 0.5 to 1 mph, at 1 in snow. Swing each hook first. Open only when both cars agree.
- **Power engineer:** 1 kW per lock for half an hour before a join in frost (guess).

## What worries me

1. **Cold.** The ring spring's maker [stops at -20 C](https://machinedesign.com/archive/article/21812581/friction-springs-put-a-damper-on-things); 20 below is -29 C. The servo has no cold rating. The [hardest snow I found tested](https://www.cambridge.org/core/product/D592A1275EF0FBFA1F1754ACBF2AB0A8/core-reader) was no colder than -17 C. Build one pair and freeze it.
2. **Thin margins.** 0.4 in to spare sideways, 0.3 in up and down.
3. **The model is flat.** It looks from above; height is a separate model (height.py). Friction and ice grip are guesses.
4. **Wear.** 10 to 16 joins a day (guess), never life-tested. A licensed engineer must check strength, welds and a crash.
