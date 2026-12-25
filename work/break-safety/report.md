# Break the safety: ROUGH DRAFT, saved early (work in progress)

State of play, so a rerun can pick up. Nothing here is proven yet; the sums go in safety_sums.py.

Seven attacks, first look at the starting design:

1. **Seeing against stopping.** The car needs 697 ft to stop on a good day, 987 ft down a 3% hill. A scanner of the size in car/model sees a dark-dressed person at roughly 650 ft in clear air. To check: data sheet, sight on a 1,350 ft curve, snow.
2. **A dead car is silent.** Cars only know about cars that talk. The scanner and the radio share one 9 lb housing (car/model/scanner.part.txt), so one knock takes both.
3. **Highway and line share a ditch.** Median hits per mile per year on Ohio's own cable barrier would give the count. Live 1,500 V strip between the tracks.
4. **Fire.** No smoke or heat sensor anywhere in car/model. No rule on what may be in a box. The first test site named by the power helper is a battery plant.
5. **Firefighters and live power.** Strip is 62 in from track center, between the tracks.
6. **Hacked car.** Cutting the strip does not stop it: it carries 80 gallons.
7. **Port.** Normal slide looks safe with ordinary guards. The danger is clearing a jam.

Next: open sources, write safety_sums.py, rank by expected deaths a year against the trucks it replaces.
