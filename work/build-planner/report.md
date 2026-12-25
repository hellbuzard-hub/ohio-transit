# Build plan

*December 25, 2026. Sums: `python3 build.py`, then `python3 check_build.py` (prints "6 of 6 checks pass" and three misses). Most prices and speeds are guesses, marked in the script.*

**Answer.** Start with 12 cars on a fenced 2-mile siding beside the state's own line at Conesville. Spend $9 million in 2027 on rigs, then vote. A line that can carry 10,000 boxes a day is likely ready in early 2046 (2041 to 2055), not 2041. It costs about $25 billion ($17 to $44 billion). **About $19 billion of that is track and cable built before the freight rides it: $6 billion for I-71, then $13 billion for the loop.** Only $5 billion can be bought as freight comes. We can name 92 boxes a day, so no digging on I-71 until 2,200 a day are under contract.

## Stages

| Stage | Likely dates (low to high) | Likely cost, $ million (low to high) | Go only if |
| --- | --- | --- | --- |
| 1. Prove it: 12 cars | 2027 to mid 2031 (2030 to 2033) | 106 (54 to 220) | gates A, B, C in `stage1_plan.md` |
| 2. Real freight on borrowed track: 53 cars | from mid 2034 (late 2032 to 2036) | 156 (95 to 262) | 100 boxes a day signed |
| 3. I-71 and farmland, 227 miles | dig late 2034, open 2039 (2036 to 2044) | 6,323 (4,522 to 11,176) for track and cable | 2,200 a day signed; 4,500 if the money is borrowed at 3.5%. Bids at $41.4 million a mile or less |
| 4. Loop, 443 miles, and two city ends, 25 miles | dig late 2039, open early 2046 (2041 to 2055) | 13,035 more for track and cable | 2,200 a day riding I-71 for 90 days, and 6,500 riding or signed in all |

All 17 stop rules: `stops.csv`. Month by month: `schedule.csv`. The law sets the pace: leave to test is about 3 years off, leave to dig on I-71 about 8. The loop waits for 90 days of real I-71 traffic. That puts the end about 2.6 years later than overlapping the two, and it guards $13 billion. The first superconducting mile ($60 million) needs its own vote after Gate A.

**Smaller first piece of stage 3:** Jeffersonville to Intel by Rickenbacker, 94 miles, about $2.3 billion. It has three ports and 66 of its miles are farmland. It pays its track back at about 1,600 boxes a day with no interest (rough). Build that first.

## Built once, or added with freight

| Boxes a day | Cars owned | Loading stands | Built once, $ million | Added with freight, $ million |
| --- | --- | --- | --- | --- |
| 1,000 | 420 | 515 | 19,358 | 959 |
| 3,000 | 1,185 | 1,205 | same | 1,866 |
| 6,000 | 2,333 | 2,240 | same | 3,293 |
| **10,000** | **4,333** | **3,620** | **same** | **5,222** |
| 15,000 | 7,333 | 5,350 | same | 8,129 |

- Order the next batch of cars, stands and power stations only when 80% of the last is in use.
- Your note said 3,667 cars. The lead re-ran the model at 10:10 under swarm control's rules and it now says 4,333. I use that.
- With a track blocked for two hours, 10,000 a day passes: 97.3% within an hour of plan, 95.8% on the worst day. **15,000 just misses:** 96.0%, and 94.96% on the worst day against a goal of 95%.
- Power for 10,000 (43 strips, 10 grid connections of 50 MW) is the lead's design. Its test was still running, so these power costs may move.

## Materials for the 10,000 stage

806,000 tons of steel: 359,000 rail, 272,000 rebar, 94,000 bridges, the rest cars and ports. 4.2 million cubic yards of concrete. 17,332 wheels, 19,065 motors with spares, 10,100 tons of aluminum cable wire. Full table with links: `supply.csv`.

**A page shows Ohio can supply 3 of 11 items:** [rebar from Nucor, Marion](https://www.steelorbis.com/steel-news/latest-news/nucor-announces-85-million-modernization-of-ohio-bar-mill-977848.htm) (over 400,000 tons a year; we need 30,000 in the busiest year), [steel coil, but not plate or tube, from North Star, Delta](https://www.steelmarketupdate.com/2022/08/15/bluescope-cranking-up-north-star-hrc-expansion-eyeing-cr-and-coated), and [transformers from Westrafo, Trotwood](https://www.jobsohio.com/newsroom/news-press/italian-energy-industry-leader-westrafo-opens-its-new-manufacturing-facility-in-the-united-states).
- **Rail can't come from Ohio.** [Two US firms are left](https://www.freightwaves.com/news/just-two-u-s-makers-of-critical-railroad-material-left-after-plant-closure). The nearer mill is in Columbia City, Indiana.
- [Groveport makes railroad wheels](https://www.career.com/job/amsted-rail-griffin-wheel/eaf-operator/j202604291250023256495), but I found no output number.
- The motor on the drawing isn't made in Ohio. I didn't find an Ohio source for axles or cable.

## Who builds the cars

**No Ohio plant I found builds new freight cars.** Union Tank Car in Marion [upgrades old ones](https://columbusregion.com/press-release/union-tank-car-company-to-open-second-columbus-region-facility-double-workforce/). The best start is a new assembly shop near Springfield, where [1,341 truck plant workers](https://spectrumnews1.com/oh/columbus/news/2026/07/30/international-motors-layoff-springfield) were due to lose their jobs in October 2026. The plant itself was being sold to Roshel, so don't count on the building. At 750 cars a year (3 a workday) it needs about 660 people (412 to 1,154) and fills the 10,000 fleet in under 6 years.

## Workers

About 4,200 on site for I-71 (2,800 to 5,500), 5,600 for the loop (3,800 to 7,400), and 1,400 to run it (all guesses). By trade: `jobs.csv`. I did not check training sites.

## With the highway open

- 66 miles are farmland, away from traffic.
- 40 miles have an 84 ft middle, with 22 ft free on each side of the track bed. Work goes on behind a barrier.
- 116 miles have 54 to 60 ft, with only 7 to 10 ft free. Concrete and rail must come in by night with one lane shut.
- Nights with lanes shut: four flyovers, crash walls at up to 110 bridges, and the port exits.

## What worries me

1. **$19 billion comes before the freight.** Without interest the whole track pays back at about 6,500 boxes a day, and at about 13,700 if borrowed at 3.5%. That sum uses the sheet's old 31% saving; the money analyst should redo it.
2. **Breakdowns.** 10,000 boxes means 1.5 million car-miles a day. One breakdown in 100,000 miles is still 15 dead cars a day. 12 cars can't prove even that.
3. **The railroad can say no.** Its lease runs to 2062.
4. **Stage 1 costs over twice the old high guess** of $40 million. People are the biggest part.

**Left out:** land and host prices at the city ends, a price check on test cars, replacing worn cars, and a real route for the 443-mile loop (I used the I-71 average per mile). Nobody was contacted.
