*This helper was cut off by the usage limit. ChatGPT wrote this page from the helper's own notes (RESEARCH_SO_FAR.md), and the lead checked it by script against those notes: 0 numbers and 0 links are not in them. The helper's own rough page is report_rough.md.*

# Car stability on worn track

**The car has not been shown to stay safely on the track at 45 mph (guess).** The spring in the drawing is too stiff in the early twist check. With no box, the model shows that a wheel can lose its load.

A softer spring with two stages looks promising. But the full-box test still failed a sway check with badly worn wheels. The saved results are too short to tell whether the new spring solves the whole problem.

The track also matters. The proposed speed needs at least [Class 4 track](https://www.law.cornell.edu/cfr/text/49/213.9) under the freight speed rule.

## Key numbers

| Check | Value | Unit | Link | How sure |
|---|---:|---|---|---|
| Planned cruise speed | 45 (guess) | mph | — | Design aim |
| Planned catch-up speed | 50 (guess) | mph | — | Design aim |
| Class 3 freight speed limit | 40 | mph | [Federal rule](https://www.law.cornell.edu/cfr/text/49/213.9) | High |
| Class 4 freight speed limit | 60 | mph | [Federal rule](https://www.law.cornell.edu/cfr/text/49/213.9) | High |
| Class 4 track twist limit | 1¾ over less than 62 | in over ft | [Federal rule](https://www.law.cornell.edu/cfr/text/49/213.63) | High, subject to rule notes |
| Wheelbase asked about | 23 (guess) | ft | — | Script input |
| Later wheelbase choice | 28 (guess) | ft | — | Script input |
| Spring rate from drawing | 10,041 (guess) | lb/in | — | Calculated |
| Spring rate from stated drop under load | 8,588 (guess) | lb/in | — | Conflicts with drawing |
| Wheel load with no box | 9,500 (guess) | lb | — | Model input |
| Lowest wheel load in early no-box check | −143 (guess) | lb | — | Model result, signals loss of load |
| Proposed soft spring rate | 2,000 (guess) | lb/in | — | Proposed |
| Load where spring rate changes | 10,500 (guess) | lb | — | Proposed |
| Proposed stiff spring rate | 5,000 (guess) | lb/in | — | Proposed |
| Full-box checks passed at requested wheelbase | 25 (guess) of 27 (guess) | checks | — | Saved script output |
| Minimum wheel load cited in federal text | 15% for 5 or more | % of standing load, ft | [Federal text](https://www.govinfo.gov/content/pkg/FR-2013-03-13/html/2013-04679.htm) | Limit found, scope unclear |
| Sway limit cited in federal text | 0.3 for more than 2 | g, seconds | [Federal text](https://www.govinfo.gov/content/pkg/FR-2013-03-13/html/2013-04679.htm) | Limit found, scope unclear |

## What is still open

- **Spring and wheelbase.** The drawing and the stated drop under load give different spring rates. The later wheelbase choice also differs from the one asked about.
- **Track twist.** The early hand check used 2 in (guess) of twist, more than the [Class 4 limit of 1¾ in](https://www.law.cornell.edu/cfr/text/49/213.63). The hand and model sums also differ for the car with no box. Check it again at the track limit.
- **Sway and other failures.** The output cuts off before it gives the speed at which sway starts or names the other failed check. The longer wheelbase results are missing.
- **Dips, wind and curves.** The notes lack full results for dips at speed, crosswinds and side force on curves, with each load state.
- **Safety limits.** The full federal table and industry limits were not recovered. Check which rules apply to this car before making a final safety call.
