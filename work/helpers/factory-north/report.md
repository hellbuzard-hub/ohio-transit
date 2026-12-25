# Factory-north: named shippers at the eleven northern hubs

**Answer: 0 boxes a day are proven hub to hub. 8 a day are a fair guess with both ends near the line, from a plant that is not open yet. 35 more are guessed, with one end 8 to 9 miles off the line. Another 424 a day of real freight was found and left out.** The target is 1,000. I could prove what most plants make and that they are open. For none could I prove both how much moves and where it goes between two of our hubs.

Proof: `python3 work/helpers/factory-north/boxes.py` (300 days a year, at most 29 tons a box) prints `flows.csv: columns OK: ...`, `flows.csv: hub names OK: 1 of 1 rows use names from sim/swarm.c`, `ON THE LINE (flows.csv): SOURCED 0.0 boxes a day | GUESS 8.0 boxes a day (low 3.0, high 15.0)` and `ONE END OFF THE LINE (off_line.csv): SOURCED 0.0 boxes a day | GUESS 35.2 boxes a day (low 8.4, high 96.7)`.

| From, to | Boxes a day | Shipper and freight | Proven by a page I opened | Guessed |
| --- | --- | --- | --- | --- |
| Toledo to Findlay | 8 (3 to 15) | Whirlpool parts, new Perrysburg plant to its Findlay plant | The route: parts "will be sent to other facilities in Findlay and Marion" (WTVG, April 10, 2026) | Boxes a day. **Not open yet**, no date given |
| Cleveland to Columbus South, **off the line** | 29 (7 to 82) | Cleveland-Cliffs steel coil to its own coating line | Columbus coats coil "supplied by other Cleveland-Cliffs facilities" and can coat 441,000 tons a year (2022 table) | Cleveland's half, one 25 ton coil in a box. The mill is 9 miles past the end of the line as drawn |
| Cincinnati to Elyria-Lorain, **off the line** | 6 (1.5 to 15) | Ford transmissions, Sharonville to Ohio Assembly in Avon Lake | Ford lists Sharonville among plants "that support Super Duty production" | Trucks built, that Sharonville feeds Avon Lake, 60 in a box. Avon Lake is 8 miles off the line |

The Cleveland row and factory-south's Middletown row split one coating line half and half. Raise one, lower the other.

## Found, but left out (left_out.csv)

- **Loose bulk, 134 a day.** Cleveland-Cliffs iron briquettes, Toledo to Cleveland (43) and Middletown (33): 1.6 million metric tons made in 2025, split guessed. Its coke, Warren to Cleveland (58). They need open-top or tipping boxes. Ask the port-engineer.
- **The long way round, 32 a day.** The line is a ring. Whirlpool washers, Clyde to its Columbus warehouse: 199 miles by line, about 122 by road (guess). Dishwashers, Findlay to Columbus: 175 against 114. Cliffs stainless, Mansfield to Coshocton: 140 against 60. Past 1.45 times the road miles a truck is cheaper ($532 against $367, sim/costs_result.txt). The closest thing that works is a leg from Findlay through Marion to Columbus, about 100 miles (guess). It also reaches Whirlpool's Marion plant, up to 22,000 dryers a day.
- **Far end unknown or outside Ohio, 258 a day.** First Solar panels (104), Illuminate USA panels at Pataskala (50), JSW coil (36), Goodyear tires (26), Ultium cells (26), Port of Cleveland (17).
- **Already on rail, not counted.** The state-owned line carried "nearly 100,000" rail carloads in 2025. The state's May 2026 packet (pages 70 to 72) names its customers: Packaging Corporation of America, Wiley, Belden Brick, Plaskolite, Bimbo, 84 Lumber, US Lumber, Smart Sand, Interstate Waste, Ohio Condensate, Midwest Terminals, Zemba, National Lime and Stone. No amounts or ends. The railroad asked to stretch its lease from 2037 to 2062, and a September 2026 packet shows the vote passed.

## The plants, as of December 2026

- **Cleveland-Cliffs** (2025 annual report): all open. Cleveland 3.5 and Mansfield 0.5 million tons of raw steel a year. New $150 million line at Coshocton.
- **Whirlpool:** Clyde makes "more than four million washers a year". Findlay is open.
- **Ford Ohio Assembly:** open. The electric van due in 2026 was dropped. A gas and hybrid van starts in 2029 (Ford, December 15, 2025).
- **Goodyear Findlay:** open, up to 23,000 tires a day. **JSW Mingo Junction:** open. **Jeep Toledo:** new truck in 2028. Cars don't ride in boxes.
- **Ultium Cells, Warren:** shut January to August 2026. December state not confirmed.

## Could not find

- Any shipper in Dennison itself. Output of Owens Corning Newark, McWane Coshocton, Gorman-Rupp Mansfield, Whirlpool Findlay or Ford Ohio Assembly.
- Where JSW coil, Goodyear tires and solar panels go. Whether the Lordstown SoftBank and Foxconn plant runs. Whether Whirlpool's Columbus warehouse (a 2008 page) is still open.
- Would not open: Cliffs fact sheets and Argus on JSW (403), the Toledo Blade on Clyde, WFMJ on Lordstown (429). One search hit carried text telling the reader to ignore its instructions. I did not use it.
- My guesses to settle: plant map points typed from memory, road miles as straight line times 1.2, pieces in a box.

Files: flows.csv (1 row, safe for the traffic model), off_line.csv (2 rows, each needs a spur), left_out.csv (12 rows), boxes.py, numbers.json (no change to the shared sheet). Links are in the CSV files. The rail packet: https://dam.assets.ohio.gov/image/upload/rail.ohio.gov/meetings/2026-05-19-Packet.pdf
