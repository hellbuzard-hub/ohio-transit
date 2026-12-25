# Floating the cars, and the first test mile

Helper to the power engineer, December 25, 2026. The pages are maglev.md and first_mile.md. Every link in them was opened.

**1. Floating the cars on magnets: no.** The cheapest real line (Changsha, China) cost about $48 million a mile, against our track guess of $10 to $25 million. The superconducting ones run $413 million a mile (Tokyo to Nagoya) and $752 million (Baltimore to Washington, cancelled). At 45 mph floating takes 0.090 to 0.098 kWh per ton-mile of goods. Steel wheels take 0.048. Even free floating would save at most $13 to $28 million of power a year, against $0.8 to $1.3 billion a year of extra debt.

**2. First mile: Honda's L-H Battery plant, Jeffersonville, I-71 mile 67.** Pass: 5,400 amps all day and 10,800 amps for 72 hours at 1,500 volts, on 60 W of cooling power or less per metre (23 MW for all of I-71), live 99% of 24 months. Rough cost $40 to $100 million, likely $60 million. That is a guess scaled from Essen's $17.5 million for 1 km in 2014, and more than all of stage 1 in docs/plan.md.

**Why the others lost.** Ford's engine plant (Brook Park) and the Anheuser-Busch brewery (Columbus) have 15 ft and 28 to 40 ft between the lanes. Cleveland-Cliffs Mansfield is 4.9 miles off I-71. Intel is 12.5 miles off and makes no chips before 2030. Jeffersonville has 59 ft, two 345,000 volt lines and 454 acres owned by Honda.

**Proof.** `python3 work/helpers/power-maglev-and-test/sums.py` prints every number here and ends `PICK: L-H Battery (Honda), Jeffersonville`. numbers.json changes nothing in the sheet and offers five new entries.

**Could not find.** The megawatts any plant draws today: only Intel's planned 500 is public, and L-H's 91 to 297 MW is my sum. A measured energy figure for a maglev at 45 mph. A cable price newer than 2014.

**For the auditor.** Guesses that matter: rubber wheel drag (0.7%), the exchange rates, and the split of the test cost. The Columbus fact sheet prints $11.8 million, but its two halves add to $11.18 million.
