# The first superconducting mile

**Build it beside I-71 at Honda's battery plant in Jeffersonville, mile 67. Run it for two years next to ordinary cable, so nothing stops if it fails. Likely cost $60 million, from $40 to $97 million (guess).**

A superconducting cable is kept so cold, in liquid nitrogen, that current flows with no loss. The longest in service that I found is [1.2 km, in Shanghai](https://www.chinadaily.com.cn/a/202112/23/WS61c3c8a2a310cdd39bc7cfde.html). The one built for trains, in Paris, is [60 m](https://snf.ieeecsc.org/files/ieeecsc/slides/Berger%20annotated%20presentation.pdf). Ours would be the first full mile, and the first to feed moving freight.

## What it must prove

| It must show | Pass mark | Why that number |
| --- | --- | --- |
| It carries the current | 12,000 amps at 1,500 volts for 72 hours, under 1 volt lost | What one cable must carry in a January rush if the other is cut (cable.py). The hours and the volt are guesses |
| It works half warm | 8,700 amps at 78 K (minus 319 F) | How warm it gets beside a dead cooling station (cable.py) |
| It stays cold cheaply | 1.75 W of heat a meter into each pipe. 60 W at the plug for each meter of line. In July and in January | Real pipes leak [1.6 to 1.9 W](https://indico.cern.ch/event/663949/sessions/275479/attachments/1709921/2756321/Noe-Cables-2018-08-31-print.pdf). 60 W a meter is 23 MW for all of I-71 |
| It rides out a dead cooler | Full current for 3 hours with pump and cooler off, then 7 days on liquid nitrogen from trucks | My sum says 35 hours to warm by 10 K. The test should not have to trust that |
| It survives a short and a cut | Full current 1 hour after a dead short. Back 14 days after we cut it and splice it | Guesses |
| It feeds cars in ice | 250 kW into each of two cars at 45 mph from a quarter-mile strip, all winter | The car's pickup. Third rail and ice is the thing the [federal report](https://www.railwayage.com/wp-content/uploads/2026/10/CB-Framework-Rail-Electrification-Options.pdf) warns about |
| It can get cheap | A bid under $12 million a mile for the next ten miles, everything included | The [lowest price on paper](https://eweb.irwaonline.org/eweb/upload/may_web_SuperConductor.pdf). At that price it beats ordinary buried cable above about 2,200 MW in one trench. At the price built so far, only above 5,700 (costs.py) |

It does not prove high volts. A line that feeds big factories needs about 100,000 volts, so test a short high-voltage piece in a lab in the same two years.

## Why Jeffersonville

| Site | I-71 mile, miles off | Room between the lanes | Verdict |
| --- | --- | --- | --- |
| **L-H Battery (Honda), Jeffersonville** | 67, 0.7 | 59 ft | **Pick** |
| [Ford engine plant](https://en.wikipedia.org/wiki/Cleveland_Engine), Brook Park | 238, 0.2 | 15 ft | No room |
| [Anheuser-Busch brewery](https://spectrumnews1.com/oh/columbus/news/2026/05/13/anheuser-busch-investment-columbus-brewery), Columbus | 118, 0.6 | 28 to 40 ft | No room |
| [Cleveland-Cliffs](https://www.clevelandcliffs.com/operations/steelmaking/mansfield-works), Mansfield | 172, 4.9 | 60 ft | 5 miles off |
| Intel Ohio One, New Albany | 126, 12.5 | 60 ft | 12 miles off, [no chips before 2030](https://www.wvxu.org/2025-11-26/meta-wants-to-draw-power-for-unused-new-albany-electrical-substation-built-for-intel-project) |

- It is the only one that is within a mile of I-71, has room, makes goods now and has a known grid feed. The [AES Fayette station](https://www.aes-ohio.com/press-release/aes-ohio-powers-economic-development-major-infrastructure-upgrades), fed by two 345,000 volt lines, sits a quarter mile from the road.
- The test mile can stay in the ground as mile one of the real line.
- The plant has [made battery cells since July 2026](https://www.wgyates.com/news/l-h-battery-company-begins-mass-production-of-ess-battery-cells-in-fayette-county-ohio/). Flat out it would draw 91 to 297 MW (a sum, not a reading). At 1,500 volts the test line gives 18 MW, so it could only share the load, never carry the plant.

About 18 months to build (guess) and 24 months running: two Januaries and two Julys. It costs more than all of stage 1 in docs/plan.md, so it needs its own money.

Nobody at Honda or AES Ohio has been asked. That needs your say-so.

Sums: cable.py and costs.py here, and `python3 work/helpers/power-maglev-and-test/sums.py`, parts 4 and 5 (cost and site). The helper found the sites, prices and links. The pass marks are mine, from the January simulation. The helper's 5,400 amps came from the old sheet, and its 25 miles between coolers is too far: with one station dead the nitrogen would reach 90 K, and the tape quits at 92 K.
