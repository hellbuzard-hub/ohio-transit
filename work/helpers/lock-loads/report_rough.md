# Lock loads: SECOND ROUGH CUT (loads.py runs; numbers below are from its first run and will move a little)

**Answer so far:** 50,000 lb is not too high, as the old sums (10,700 and 16,700 lb) made it look. It is about right for planned running only if the lock has about 2 in of give and joins stay at 1 mph. Faults go past it, up to about 66,000 lb, which is inside the 100,000 lb no-bend reserve.

First run of `python3 work/helpers/lock-loads/loads.py` (lock guessed at 25,000 lb per in, 0.25 in slack):

| Case | Peak pull, lb | Peak push, lb |
| --- | --- | --- |
| Normal hard stop, half the string 15% strong and 0.2 s early | 22,600 | 23,700 |
| Emergency stop, spring brakes not matched to load, full cars with no-box cars | 55,200 | 55,500 |
| One car with no brakes (emergency stop) | 41,800 | 42,400 |
| Brakes grab on one car at 45 mph (today's brake) | 15,600 | 15,800 |
| Tow three dead cars up 3%, motors flat out | 21,100 | 21,100 |
| Middle lock lets go at 45 mph down 3%, then emergency stop | 5,900 | 54,400 |
| Join at 1 mph | 24,600 | 40,000 |
| Join at 2 mph | 47,100 | 65,700 |

- Joining depends on stiffness, not slack: peak = closing speed x square root of (stiffness x weight).
- Stops depend on brakes not matched to load, on timing, and on slack.

Still to do: timing and brake guesses as a table, sources, final wording.
