# Bridges over I-71: measured heights

*Written by the lead from the helper's finished table. Run `python3 work/helpers/line-bridges/count.py` to see every count below.*

**Answer.** 237 bridges cross I-71's main lanes and 235 have a recorded height. **73 of them are too low for today's car**, which needs 15 ft 11 in: slab track 7 in, floor 64 in, box 114 in, 6 in to spare. With the car's floor at 46 in, only **3** are too low. Lowering the car is worth far more than raising bridges.

| Needed under the bridge | Bridges too low | In open country |
| --- | --- | --- |
| 15 ft 11 in: today's car | 73 of 235 | 10 |
| 14 ft 5 in: the same car with a 46 in floor | 3 of 235 | 0 |
| 21 ft 7 in: Ohio's 21 ft above the rail, on slab track | 226 of 235 | 93 |
| 23 ft 7 in: the national 23 ft rail figure, on slab track | 229 of 235 | 93 |

**Where today's car does not fit:** Cincinnati 33 of 59 bridges, Columbus 18 of 34, Cleveland 12 of 26, open country between them only 10 of 116.

**The three lowest:** 13.98 ft, ramp at State Route 176 in Cleveland (mile 246.7). 14.01 ft, Third Street in Columbus (mile 107.3). 14.40 ft, Smith Road in Cincinnati (mile 6.7).

**Sources.** Ohio DOT's bridge list and the federal bridge inventory (June 20, 2025). Each row of bridges.csv has both links. The two agree within 0.11 ft on 217 of 218 bridges. Ohio's file drops everything past a tenth of a foot, so a true height can be up to 1.2 in more.

**Careful.** These heights are to the travel lanes, not the middle of the highway, where the track might go. The ground there can be higher or lower. Ramps and side roads are left out. Two bridges have no height on record.
