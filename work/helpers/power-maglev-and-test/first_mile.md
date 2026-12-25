# The first mile of superconducting power line

**Build it beside I-71 at Honda's L-H Battery plant, Jeffersonville, mile 67. Run it 24 months. It passes if it carries 10,800 amps at 1,500 volts on 60 W of cooling power or less per metre. Rough cost: $40 to $100 million (guess).**

A superconducting line is a cable kept so cold, in liquid nitrogen, that current flows with no loss. The longest I could open a page on is [1 km in Essen, Germany](https://www.tdworld.com/overhead-distribution/article/20964180/the-ampacity-project), at [2,300 amps](https://www.nexans.fr/en/business/power-distribution/superconductivity/ampacity-optimizing-the-German-city-grid.html). Two that feed trains carry [3,500 amps](https://www.nexans.fr/en/newsroom/news/details/2025/09/Transforming-energy-infrastructures-thanks-to-superconducting-systems.html) and [4,500 amps](https://www.rtri.or.jp/eng/press/nr20251009.html). Ours must carry 5,400 amps for 243 miles, and 10,800 beside a dead grid connection.

## What it must prove

| It must show | Pass number | Why that number |
| --- | --- | --- |
| It carries the current | 5,400 amps all day and 10,800 amps for 72 hours, at 1,500 volts DC (steady one-way current). Under 1 volt lost end to end | spec/check.py. 72 hours and 1 volt are guesses. Thick copper would lose 146 volts in a mile at 5,400 amps (sum) |
| It stays cold cheaply | Heat leak of 1.5 W per metre per pipe or less. 60 W at the plug per metre of line or less. In July and in January | My pick. The sheet guesses 1.0. The power engineer's draft found 1.3 to 1.9 in real cables. Leaks [grow in heat](https://iopscience.iop.org/article/10.1088/1742-6596/1590/1/012055) |
| It rides out a dead cooler | Full current for 3 hours on its own cold, and 7 days on 6,700 gallons of liquid nitrogen | Sum. Pipe size is a guess |
| Cooling stations can sit 25 miles apart | Under 1.2 bar of pressure lost per mile at 110 litres a minute | Sum. The pump limit is a guess |
| It survives a short and a cut | Full current 1 hour after a dead short. Back 14 days after we cut and splice it | Guesses |
| It feeds cars and keeps working | 250 kW into each of two cars at 45 mph from a quarter-mile power strip. Live 99% of the 24 months | The lead's planning number. 99% is a guess |

60 W a metre means 23 MW for all of I-71, $21 million a year at 10 cents a kWh. The sheet's 12 MW needs 30 W a metre.

## How long and how much

- **24 months running**, after about 18 months of building (guess): two Januaries and two Julys. Essen's test was set at ["at least two years"](https://www.tdworld.com/overhead-distribution/article/20964180/the-ampacity-project), ran two and a half ["reliably"](https://www.fiz-karlsruhe.de/sites/default/files/FIZ/Dokumente/Pressemitteilungen/BINE/2016/20161220-Superconductors-through-the-inner-city-of-Essen.pdf), and the cable served [seven](https://www.nexans.fr/en/business/power-distribution/superconductivity/ampacity-optimizing-the-German-city-grid.html).
- **$40 to $100 million, likely $60 million (guess).** Essen cost [$17.5 million for 1 km in 2014](https://www.tdworld.com/overhead-distribution/article/20964180/the-ampacity-project). That is $38 million a mile today if prices rose 35% (guess). The rest is guessed: a 16 MW power supply, the strip, the tests, two years of running. Columbus paid [$11.8 million for 200 m in 2006](https://www.energy.gov/oe/articles/columbus-hts-power-cable). Stage 1 in docs/plan.md is $15 to $40 million in all, so this test does not fit inside it.

## Where: five real candidates

| Site | I-71 mile, miles off | Room between lanes | Power it draws | Verdict |
| --- | --- | --- | --- | --- |
| **L-H Battery (Honda), Jeffersonville** | 67, 0.7 | 59 ft | Not published. Fed by [two 345,000 volt lines](https://www.aes-ohio.com/press-release/aes-ohio-powers-economic-development-major-infrastructure-upgrades). My sum: 91 to 297 MW flat out | **Pick** |
| [Ford Cleveland Engine No. 1](https://en.wikipedia.org/wiki/Cleveland_Engine), Brook Park | 238, 0.2 | 15 ft | Not found | Lost: no room |
| [Anheuser-Busch brewery](https://spectrumnews1.com/oh/columbus/news/2026/05/13/anheuser-busch-investment-columbus-brewery), Columbus | 118, 0.6 | 28 to 40 ft | Not found | Lost: no room |
| [Cleveland-Cliffs Mansfield Works](https://www.clevelandcliffs.com/operations/steelmaking/mansfield-works), two electric furnaces | 172, 4.9 | 60 ft | Not found | Lost: 5 miles off |
| Intel Ohio One, New Albany | 126, 12.5 | 60 ft | [Up to 500 MW](https://www.wosu.org/politics-government/2024-08-02/electric-build-up-for-intel-will-cost-95-million-all-of-aep-ohios-customers-could-be-on-the-hook), planned | Lost: 12 miles off, [no chips before 2030](https://www.wvxu.org/2025-11-26/meta-wants-to-draw-power-for-unused-new-albany-electrical-substation-built-for-intel-project) |

Only Jeffersonville passes all four screens: within a mile of I-71, 58 ft of room (the line engineer's draft "just fits"), making goods now, grid feed known. Room and distance matter because the test mile should become mile one of the real line. Honda owns [454 acres there, in sight of I-71](https://www.daytondailynews.com/community/lg-energy-to-sell-joint-venture-ev-battery-plant-to-honda/HOQNRDTX6VD3JI4P6XR5Y6SLOU). The plant has [made battery cells since July 2026](https://www.wgyates.com/news/l-h-battery-company-begins-mass-production-of-ess-battery-cells-in-fayette-county-ohio/), and cells are charged with DC, which is what the line carries (guess). An unnamed neighbour on the same substation has [asked for 35 MW in 2026, rising to 1.5 GW by 2031](https://www.pjm.com/-/media/DotCom/committees-groups/committees/teac/2026/20260707/20260707-item-11---dayton-supplemental-projects.pdf): the kind of load the line must feed to earn its place.

Miles off is a straight line from the plant on OpenStreetMap to I-71. Room is the line engineer's unfinished measure between the yellow lines. The 91 to 297 MW is [40 GWh of cells a year](https://global.honda/en/newsroom/news/2023/c230113beng.html) times [20](https://www.ffb.fraunhofer.de/en/press/news/nature_study_energy_consumption_of_battery_cell_factories.html) to [65](https://research.chalmers.se/en/publication/524468) kWh per kWh, part of it maybe gas heat.

## Could not find

- The megawatts any of these plants draws today, a cable price newer than 2014, or a measured heat leak from a page that would open.
- Nobody at Honda or AES Ohio has been asked. That needs your say-so.

Sums: `python3 work/helpers/power-maglev-and-test/sums.py`, parts 4 and 5. Volts and amps come from spec/numbers.json, so the pass rows follow any change there.
