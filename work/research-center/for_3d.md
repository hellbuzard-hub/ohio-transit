# For the 3D modeler: the research center

An idea only; nobody has agreed to it. Sizes and places are guesses that `center.py` checks: nothing overlaps, everything is inside the fence, floor areas match the sheet. The floors here add up to 295,000 square feet, the likely size of each room. The report's 320,000 is the middle of the range, because rooms tend to grow.

**How to read places.** Zero is the middle of our line where it passes the center: 39.63965, -83.52355. **x** runs up the line toward Cleveland, which points 65 degrees from north. **y** runs away from the line, to the south-southeast. All in feet. Size is along x, then along y, then height.

**The yard** is a fenced rectangle, 1,100 ft along the line and 1,800 ft deep: x -550 to 550, y 110 to 1,910. Flat farmland all round.

## Labels in the yard

| Label | Center x, y | Size | What it looks like |
| --- | --- | --- | --- |
| Robot hall | 100, 330 | 400 x 250 x 45 | The biggest building. Flat roof, a long glass strip on the visitor side. Inside: four short lines of robot arms, one sewing sofas |
| Our line's port at the wall | 0, 165 | 120 x 60 x 25 | Two loading stands built into the robot hall's line-side wall. A car pulls up, the box slides in. No crane |
| End of the superconducting mile | 420, 165 | 60 x 40 x 20 | Small plain building. The chilled cable comes up out of its trench beside our line and goes in here |
| Cable bench and cold plant | 420, 330 | 75 x 200 x 35 | Two white nitrogen tanks stand beside it, 12 ft across and 40 ft tall |
| Open workshop and visitor hall | 150, 550 | 300 x 100 x 30 | The friendly one: glass front, big doors, a glass bridge to the robot hall 45 ft away |
| Visitor gate and car park | 400, 770 | 260 x 300 x 0 | About 250 cars, some trees. A 606 ft drive leads from the gate at x 545, y 760 to Lampe Road |
| Control room, hacking lab and offices | 100, 680 | 250 x 70 x 30 | Two floors, a radio mast 100 ft tall at one end |
| Lock and car hall, with a cold room | -480, 760 | 100 x 300 x 40 | The test track runs straight through it, doors at both ends. The cold room is a white box inside, 40 x 80 ft |
| Car shed | -400, 1,080 | 60 x 280 x 25 | Open sides. Two side tracks for the 12 test cars |
| Clean room (filtered air, for chips) | -200, 700 | 100 x 150 x 40 | No windows, large air ducts on the roof |
| Mold and parts shop | -60, 920 | 200 x 125 x 35 | Saw-tooth roof |
| Steel and water bay | 170, 1,010 | 200 x 125 x 60 | The tallest hall. Three round water tanks outside, 30 ft across and 20 ft tall |
| Power station | 440, 1,120 | 150 x 150 x 40 | Fenced, gravel, transformers, one row of poles coming in |
| Battery lab | 0, 1,700 | 200 x 100 x 25 | Stands alone, 508 ft from any other building. Thick walls, light roof |

## Labels outside the yard

| Label | Where | What it looks like |
| --- | --- | --- |
| Test loop | Center at x -903, y 6,191. Two straights of 1,000 ft joined by two half circles of 2,144 ft radius, tighter than any curve on the line (3,101 ft). Its long way is turned 100 degrees from x, so it points almost straight away from our line | A 2.93-mile oval, single track on stones, fence 100 ft outside it. Farm fields stay inside. Show one string of 10 cars, and 2 more coming up to join |
| Battery fire cell | The very middle of the loop | A concrete room 60 x 60 x 30 ft, open on one side, with a wall of six big fans, a smoke cleaner with a 50 ft stack, and a covered basin 100 x 100 ft for the dirty water. Nothing else near it |

That makes 16 labels.

## Draw these too, no label needed

- **Our line:** two tracks at y 0.
- **Our own siding:** leaves the line on the right, runs at y 125 past the port, then curves with a 400 ft radius and heads away from the line at x -480, through the lock and car hall.
- **Track to the loop:** from x -480, y 1,905 to x -189, y 3,649. That is 1,768 ft. It joins the loop in a wide curve.
- **Road bridge:** Lampe Road goes over that track at x -434, y 2,180. Two lanes, 40 ft wide, 23 ft of room under it, long grass ramps.
- **The cars:** 43.7 ft long over the bumpers. Each carries one 40 ft box, 8 ft wide and 9.5 ft tall.
- **Neighbors:** no home stands inside the fence. The nearest is 646 ft outside it, toward Lampe Road. Leave the farms around it as farms.
- The map point for the label is 39.63791, -83.52248. The fence is the outline in `site.geojson`.
