# The catch-up bug in sim/swarm.c

**Answer.** The bug is real. At 6,000 boxes a day, a quarter of the cars counted as joining a string never reach it. With the full fix:

| At 6,000 boxes a day | As shipped | Fixed | Worst case at hubs |
| --- | --- | --- | --- |
| Miles run locked | 76% | **76%** | 60% |
| Cars in a string | 7.6 | **4.7** | 4.5 |
| Air drag, share of driving alone | 56% | **66%** | 77% |

Use 0.66 for `swarm_drag`. The locked share holds, but by luck: the false miles happen to match what those cars earn once they start strings of their own. I said earlier that 76% was too rosy. That was wrong. The drag and the string length were.

"Worst case at hubs" means every string splits into single cars at every hub, 15 seconds apart. The shipped code splits and re-forms strings in zero miles, so the truth lies between the last two columns. It also leaves out the miles before each hub where the gaps open.

## What is wrong

`main()`, the line that sets `wait_min`. It measures the gap from the last car that left (`tail_t`). But that car was itself running at 50 mph to catch up, so a follower at 50 never gains on it. The gap has to be measured from the string's front car (`lead_t`), which holds 45.

`close_string()` has three smaller slips. It uses the final string length for every mile, even before the later cars arrive. It charges catch-up miles for 45 mph air drag, not 50. And once the gap is fixed, it forgets that cars leaving a hub together are locked to each other while they chase.

## Proof, three ways

1. **Three cars** leave 0, 3 and 6 minutes apart on a 72 mile leg. Moved step by step, the second locks at mile 22.5 and the third at mile 45. The code counts both from mile 22.5.
2. **The code disagrees with itself.** At 6,000 boxes, 25% of the cars it counts as locked reach the hub after their own string. They hold 18% of the locked miles.
3. **A separate simulation** moves every car in small time steps and has no catch-up formula. Four runs gave 76 to 77% locked, 4.7 to 4.8 cars and 65 to 66% drag, the same as the fixed code. If cars really drove by the shipped rule, 66% of miles would be locked and drag would be 74%.

I first ran the untouched code. It gives the project's saved results exactly.

## The fix

Changing `tail_t` to `lead_t` alone is not enough. It gives 64% locked, too low, because of the third slip above. Take the lines marked AUDIT in work/auditor/swarm_audit.c, mode 2.

- `bash work/lead/cc.sh work/auditor/swarm_audit.c <scratch>/a.js`, then `node <scratch>/a.js 100 2`. Add `15` at the end for the worst case at hubs.
- `python3 work/auditor/swarm_test.py` runs proofs 1 and 3.

## Fixed results at every traffic level

| Boxes a day | Locked, shipped | Locked, fixed | Cars, shipped | Cars, fixed | Drag, shipped | Drag, fixed | Drag, worst case |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 300 | 20% | 19% | 2.4 | 2.2 | 92% | 94% | 94% |
| 1,000 | 43% | 42% | 3.5 | 2.5 | 80% | 85% | 87% |
| 3,000 | 65% | 66% | 6.1 | 3.5 | 65% | 73% | 80% |
| 6,000 | 76% | 76% | 7.6 | 4.7 | 56% | 66% | 77% |
| 10,000 | 82% | 81% | 8.6 | 5.7 | 50% | 61% | 74% |
| 15,000 | 86% | 84% | 9.2 | 6.4 | 47% | 58% | 72% |

## What it changes in the shared sheet

With `swarm_drag` at 0.66: 1.49 kWh a mile (was 1.39), 9.1 mpg (was 9.7), 64 MW on average (was 60), and 86 MW at the I-71 peak (was 81). "31% cheaper" stays 31%, because power is a small part of the cost. The 138 mile trip, the I-71 share and sim/legs_6000.csv don't change, since they depend only on routes.

## Still not real, and yours to settle

- **Hubs.** This now matters more than the bug: 66% drag or 77%, depending on how many cars have to split. Closing a 15 second gap takes 1.9 miles, on top of about 1.6 to open it.
- **Demand.** No empty cars, no rush hours, and no Akron or Canton among the 20 hubs.
- **Drag shares** of 0.8 for the nose, 0.5 for the tail and 0.3 between are guesses in the code, with no source.
