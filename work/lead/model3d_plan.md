# The big 3D model: plan (the user's last step, asked for three times: "clean and detailed, nothing missed", "all needs to be 3D rendered and modeled")

**What it is.** A new section on the page, "The whole plan in 3D", in `web/world.js`, loaded when it scrolls into view. First view: Ohio as a thick slab with the line, moving strings and a miniature of every site. Tap a site (chips under the stage, or its card in the mega list) and the camera drops into that site's own scene, true to scale, 1 unit = 1 foot. Drag to turn, pinch to zoom, names on or off, slow turn when idle, off when reduced motion is set.

**Look.** An architect's scale model: matte paper-white and warm grey buildings, the page's rust red and orange only as accents, blue for water and power, soft green trees, dark ink machines. Soft shadow from one sun, light sky, a dark blurred skirt under each building so it sits on the ground. No textures but small drawn ones (road lines, windows, box names).

**How.** One small kit of parts, all merged into a few meshes with colors on the corners (under 15 draws a scene, under 150,000 triangles, so a phone can turn it): shed(with bays, doors, dock doors, roof vents, stripe windows), tower, tank, stack, cooling tower (curved), pipe rack, conveyor, gantry crane, switchyard, transformer, pond, clarifier, road, parking with cars, truck, tree, fence, light pole, person, our car with its box (from work/lead/car2), string, track slab with strip and fence. Repeated things are instances. Labels have a dot on the part, a thin line, and sit round the edge so they never cover the model. Do the same for the car's "Look inside" view, whose labels crowd it now.

**Sizes:** `work/chatgpt/model3d_parts.answer.md` (sheet of parts with sizes, G = guess). Ours: `work/factory-planner/mega.md`, `work/lead/mega2.py`, engineers' numbers.json.

**Scenes, and what must be in each**
1. Ohio: slab, lake, five cities, line, strings moving, every site in small, pipes and power trunk drawn in.
2. The line in I-71: six lanes with traffic, barriers, two slab tracks, strip, shoe, fence, mast, bridge overhead, a string of five at speed.
3. The line on farmland: side track, junction, power strip station (10 MW), grid connection with switchyard and transformers.
4. Track cut open: rail, clip, slab, base, two 34.5 kV cables, empty pipe, superconducting cable shown layer by layer.
5. Factory port: carts, stands, box sliding off, dock doors, people behind the guard line (from the port engineer's model).
6. Swap yard and handoff port at a city edge: trucks, stands, a 53 ft box and the longer car.
7. Nuclear, Perry: four AP1000 (shield building, auxiliary, turbine hall, transformers), four cooling towers with steam, switchyard, intake and outfall in Lake Erie, used-fuel pad, fence, gatehouse, trunk leaving south.
8. Steel, Jeffersonville: scrap yard with cranes, melt shop with furnace and electrodes glowing, caster, tunnel furnace, hot mill, cold mill, galvanizing tower, baghouses, coil store, slag, water plant, substation, rail yard, our port.
9. Chips, New Albany: eight fabs, one cut open to show the clean room, filters and sub-floor; utility buildings, gas towers, ultrapure water, reuse plant, wafer plant, offices, parking, trees.
10. Whirlpool, Clyde: today's plant and three more like it, motor shops, other goods, docks, test tower, port.
11. Lockheed Martin and RTX near Toledo: two plants making military goods, guarded gate, loading place with an earth bank round it, a Tomahawk box opened to show the canisters, the guarded string.
12. Amazon: one center (3 million sq ft, five floors), the own-brand factory next door, vans, truck yard, port with 53 ft boxes.
13. Water: Columbus reuse plant (filters, membranes, ultraviolet), pumps, pipes to the mill and the chip plants, clean-water tanks, lake intake for the lake side.
14. The car, inside and out, and the lock closing (already there: car3d.js).
15. Control room and a mast with its computer hut.

**Also:** still renders of every scene (headless Edge, 2400 px wide) for the report and the pitch. Check each scene at 390 px and 1100 px, look at every picture, count triangles, and test on the page before it goes up. Call the artifacts guide (topic design) before writing it.
