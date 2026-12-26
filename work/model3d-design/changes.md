# 3D design: what is ready and what changed

## Copy these to web/ (December 25, 20:36)

All of them were made from the files that stood in web/ at 20:12.

1. `scenes-design.js` and `fixed/world.js`, together. They hold the wide view of the research center. One without the other changes the picture only halfway.
2. `fixed/scenes-line.js`: names of the cut-open track.
3. `fixed/scenes.js`: the steel mill's boxes a day.
4. `fixed/scenes-plants.js`: the chip plants' boxes a day, and names in the nuclear and defense models.
5. `fixed/scenes-more.js`: the farm road's earth bank, and names of the two cars and the factory port.
6. `fixed/scenes-sea.js`: the fan house on the mountain tunnel.

`fixed/stage.js` and `fixed/scenes-ohio.js` are already in web/, the same byte for byte.

## Changes since 20:12, most important first

| File | Scene | What | Why |
| --- | --- | --- | --- |
| scenes-design.js, world.js | lab | On wide screens the opening view now takes in the whole test loop, with room above it. The view is a little lower (tilt .32, was .38). A model can now carry a list called `broad`: the points a wide screen must show. Models without it behave as before | The far side of the loop was cut off by the top edge |
| scenes-line.js | track | All names moved 6 feet | The model is slid 6 feet sideways to sit in the middle, but its names were not. Every dot stood beside its part: "Power strip" lay on bare concrete, "Liquid nitrogen" on the red floor |
| scenes-more.js | farm | The road that goes over the line now has one smooth earth bank under each ramp, closed beside the bridge wall | The bank was a row of separate plates hanging in the air |
| scenes-sea.js | tunnel | A concrete base under the fan house, down to the ground | The front of the house hung about 50 feet above the ground |
| scenes.js | steel | "Our port": 456 boxes a day out and 99 in. It said 391 and 85 | spec/numbers.json, note of freight_in_sight: counted over 300 days, not 350 |
| scenes-plants.js | chips | "Our port": 84 containers a day. It said 70 | Same note |
| scenes-plants.js | nuclear | "Superconducting line south" points at the cold house where the line starts | Its dot lay on a cooling tower that hides the line |
| scenes-more.js | port | "Yellow line" points at the open left end of the line | Its dot lay on the yellow box, and on phones it touched the next dot |
| scenes-more.js | cars | "40 ft box", "53 ft box" and "The same box on a truck" moved along their boxes | One line ran through another name's dot |
| scenes-line.js | track | "Superconducting cable in its pipe" points at the big cable in front. One sentence added: "The white pipe in the ground is its true size." | Its dot covered the dot of "Empty pipe" on every screen |
| scenes-plants.js | nuclear | "Cooling towers" points at the tower on the right | On phones its dot covered the dot of "Double fence and gate", and on wide screens the name stood on white steam |

## Changes that are already on the page

| File | Scene | What and why |
| --- | --- | --- |
| stage.js | all | The still picture was drawn with 16 bits of depth, so thin layers far away could flicker through each other. It now uses 24 bits where the browser can. The front edge of the view also sits closer to the model, which makes depth finer again |
| stage.js | all | After a tap on a small part of a big model, the first drag threw the camera back out (steel mill: to 340 ft). You can now stay as close as 120 ft |
| stage.js | all | A model that is framed off its middle now turns round the part you look at |
| scenes-ohio.js | ohio | Small copy of the research center at its true place, with the name "Public research center" |
| scenes-ohio.js | ohio | On phones the lines of "Automated factories" and "Whirlpool" crossed, and the line of "Amazon" ran through "Dayton". Two names moved |

## Triangles

| Scene | Still | Moving | Names, wide / phone |
| --- | --- | --- | --- |
| millinside | 75,480 | 0 | 12 / 7 |
| robots | 32,512 | 3,944 | 12 / 9 |
| firespur | 36,694 | 89,012 | 12 / 8 |
| lab | 157,828 | 10,112 | 16 / 6 |

The biggest model on the page is the steel mill, 272,856. farm is now 58,518 (was 58,466) and tunnel 113,518 (was 113,508). The other fixes only move names or change words.

## How it was tested

- On the real page (`page.html`, built from web/ plus these files) in Edge. At 1280 x 800 and 390 x 844: lab, millinside, robots, firespur, ohio, track, cars, port, nuclear, hangar, farm, tunnel. At 1280 x 800 only: steel, chips. No name was hidden. The console shows one message, "ResizeObserver loop completed with undelivered notifications". The page gives it with every model, and it does no harm.
- The names of lab, track, cars, port, nuclear, hangar, farm and tunnel were also laid out by script on 7 wide and 10 phone screens.
- `work/lead/scene_checks.py`, run on a private copy of web/ with these files in it, says "all good".
- ohio, factorypark, factoryinside, beside, cars, port and steel were also looked at from close by, name by name. Nothing floats, cuts through or flickers there that I could see.
- Every other model was looked at once from close by at each of its names, in small pictures. That is how the farm road and the fan house came out. Corners with no name on them were not all visited.

## Seen, not fixed

1. **Phones: many older models fill only about 40% of the height.** Turning their `tall` view to about -0.40 (or -2.74) would draw them bigger, by sums: hub 1.25 times, seaport 1.23, tunnel 1.22, farm 1.21, lakeport 1.20, port and chips 1.18, nuclear and water 1.15, hangar and parcels 1.14, washers 1.13, steel 1.12, factoryinside 1.10. Line, track, cars, swap and control gain too. Every name has to be checked again after a turn, so I left it.
2. **track on phones:** 12 names are too many for a small screen. No name covers another, but the line of the big cable passes behind "Superconducting tape", and two lines at the cable lie on top of each other. Hiding three or four names on phones would clear it.
4. **nuclear, wide:** the steam leaves the top of the picture, and "Switchyard", "Double fence and gate" and "Superconducting line south" still stand partly on white steam. A thin dark edge round all names would help.
5. **chips on phones:** the dots of "Clean floor", "Pumps and pipes" and "Fans and filters" touch. **parcels on phones:** "Robots and shelves" and "Packing floor" touch.
6. **Lines that cross on phones:** cars (one pair on small phones), water (steps 1 and 2), steel (one line runs behind "Hot strip mill"), factoryinside (one pair), farm (three), nuclear (two).
7. **ohio:** on phones the line of "Lockheed Martin and RTX" runs behind "Toledo". Four other spots did not help; a shorter name would. On wide screens the line of "Steel mill" passes very close to Dayton's dot.
8. **line:** the dot of "Radio mast and computer hut" stands a little to the right of the mast. **beside:** a passing string can cover the dot of "Service road" for a moment.
9. **seaport, lakeport:** the skyscrapers behind are cut off at the top on wide screens.
10. **Bare ground:** cars has a big empty plate; steel, parcels, water and hangar have wide stretches of plain gravel.
11. **swap:** a thin yellow line painted on the truck lanes shows only in pieces.
12. **lab at 320 x 375, the smallest screen tried:** two lines cross.
