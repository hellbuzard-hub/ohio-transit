# Car stability: does a two-axle car stay on worn track at 45 mph?

**ROUGH FIRST SAVE. Hand sums only, not yet run in stability.py and limits not yet opened. Will be replaced.**

**Early answer.** Not with the springs in the model today. The coil spring drawn in car/model/coil_spring.part.txt works out near 10,000 lb per inch. On a 2 in track twist over the 23 ft wheelbase that takes about 10,000 lb off one wheel. A car with no box has only about 9,500 to 11,000 lb on each wheel, so one wheel goes to zero. The fix is a much softer spring (or a second, soft stage for the empty car), not more axles.

Still to do: hunting sum, dips at speed, wind, and side force on curves, each with its limit and a link.
