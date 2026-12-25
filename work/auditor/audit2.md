# Audit 2: waves 1 to 3, before the blind check

**Nothing found flips a pass or a fail. Six numbers people will read should change first.** The worst: the sheet says savings cover 58% of the public's cost. On the same basis as the "31% cheaper" headline it is 38%. Scripts: `audit2_money.py`, `audit2_power.py`, `audit2_sheet.py`, all here.

| # | Where | Wrong or shaky | Right | Why, and how much it moves |
| --- | --- | --- | --- | --- |
| 1 | Sheet, `public_usd_a_box` note; `fixes.py` line 67 | "Savings cover 58%", $248 saved a box, printed as "swap yards at city ends" | **38%, $162 a box** ($487M a year, not $743M) | $248 is for a port at both doors; the label is swapped. The 31% headline uses swap yards (small lots where a truck takes the last leg). The public pays $425 a box either way. **Fix it** |
| 2 | Sheet, `dig_gate_i71`, `dig_gate_first_piece`, `break_even_i71` | 6,000 and 3,450 boxes a day | **About 6,240 and 3,620** | Both gates were worked out before the fixes were priced in. 6,000 "with swap yards" now sits under its own break-even. The 4,615 beside it assumes ports at both doors: say so. **Fix it** |
| 3 | `mega2.py`, `work/log.md`, `web/mega.json` | Superconducting trunk $5.6 to $14.4B "beats" buried cable at $13.8B | **Beats it on paper only.** Paper price about $4.6B or more; no real top end | The [paper](https://eweb.irwaonline.org/eweb/upload/may_web_SuperConductor.pdf) is a 2010 article built on a cable maker's white paper, for 1,000 miles. Its $8M a mile is one cable and $13M is two; we doubled the $8M (both in 2010 dollars). Its converter stations cost the same on a short line, so 232 miles costs more a mile. The $14.4B uses the price of a 1 km, 50 MW cable for a 3,351 MW job, and even that loses to $13.8B. **Fix the claim** |
| 4 | Sheet, `ready_10000`; `fixes.py` line 97 | Whole line ready 2036 "if everyone is behind it" | **About 2039** | No cars in the sum. 4,333 cars at the build plan's 750 a year, starting a year before I-71 opens, are done in 2038.8. 2036 needs about 1,350 a year. The 2034 for I-71 also needs every agency at its fastest guess at once (4.0 years); the law engineer's own 1-in-10 fast case is 6.6, which gives 2036.6. **Fix it** |
| 5 | `web/build_facts.py` line 36; `web/index.html` lines 95 to 98 | Page will show $265 and $718 a box, even after a rebuild | **$275 and $739** | The builder reads the money engineer's old file, not the sheet. Typed by hand and also old: 33%, $21.4B, $59, 4,410, 505. Now 31%, $21.9B, $60, 4,615, 583. **Fix before upload** |
| 6 | Sheet, `bill_10000_musd` | High $46.9B; 45% over = $36.8B | **$48.0B; $35.1B** | $46.9B is double the bill from before the fixes. The $36.8B also raises cars and ports by 45%; break-money raised only line and power. Use one method. **Fix it** |
| 7 | Sheet, `freight_in_sight` | 3,000 a day | 3,000 only with 53 ft boxes; **about 3,300 in 40 ft boxes** | The 1,671 counts washers and Amazon in 53 ft boxes. The car on the sheet carries 40 ft, and the long car's lock doesn't work yet (`long53/report.md`). Still under every gate. **Note it** |
| 8 | `no_engine.py`, three strips dead | "Lowest 9%", shown as fine | **Fails its own 10% floor** in 2 of 9 cases (5 cars) | Target 10 doesn't rest on it, and leaving port at 75% charge, not 60%, answers it. Say "9%, under our 10% floor". **Note it** |
| 9 | Sheet, `new_line_mi`, `strip_generators` | 670 miles; 43 generators | The bill prices **695 miles** and about **132 generators** | 670 leaves out 25 miles of city ends; 43 is I-71 only. Add a word to each. **Note it** |

**Small, no answer moves.** The loop's rescue tracks are all priced as farmland; if half are in a highway, add $45M. The $8.7M of sensors is in both the car price and the public part. The 21 rescue bases and their trucks have no price.

## Checked and right

- **The patching works.** I set the fixes in the money model my own way and got the same $275, $739 and 4,615, and the old $265, $718 and 4,410 without them. The loop's rescue tracks, the 188 rescue jobs ($27,050 a mile a year) and the sensors are all in. Upkeep on the new tracks is in too, under "power".
- **31% cheaper** holds on its stated terms: swap yards, 10,000 a day, public pays the line. 74% of random draws reach 25%.
- **No engine (target 10) holds.** Dead strips really give 0 MW. The coldest day is the right one: on the windiest day the worst pair leaves 29%, not 21%, and the worst three 15%, not 9%. Demand is harsh enough: 886,000 car-miles a day on I-71 against the traffic engineer's 775,000, every full box at top weight, a 38,000 lb car.
- **Two batteries are modeled as one 120 kWh pool** that charges at 250 kW. Fair while both work. One dead pack plus two dead strips strands cars (`no_engine_60_row2.json`); that is two failures at once.
- **The sheet matches its files.** 24 of 24 numbers I traced to result files agree. Where it differs from an agent's own file, a later ruling or rerun explains it.
- **Water:** 37 of 179 million gallons a day, 74 miles and the pump sums hold. The high case, 120, is three times the 40 Columbus says it could recycle.
- **Sources opened, and they say it:** [ATRI](https://truckingresearch.org/2026/07/new-atri-report-details-accelerating-costs-and-low-profitability-despite-cuts/) $2.336 a mile, 2025; [bond yields](https://www.hennionandwalsh.com/other-investments/municipal-market-yields/) 4.70% and 5.10%, December 24, 2026; [World Bank](https://documents1.worldbank.org/curated/en/968761468141298118/pdf/wps3781.pdf) 58 rail projects, 44.7% over; [LG](https://www.koreaherald.com/article/10937510) 1.55M washers, 0.7M dryers, $500M; [Whirlpool](https://www.whirlpoolcorp.com/manufacturing.html) over 4 million washers. The superconducting paper opens, but see row 3.

## Not checked

The other 11 targets' proofs (I ran `check.py`, which reads most of them as given). The four break-* scripts, beyond redoing break-money's gates. Aurora's $0.85 fee, the reactor and chip plant costs, the second generator price ($110,000), and Orange County's $907M. The guesses themselves: freight, swap yard price, empty truck miles, port stand price.
