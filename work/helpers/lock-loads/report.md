*This helper was cut off by the usage limit. ChatGPT wrote this page from the helper's own notes (RESEARCH_SO_FAR.md), and the lead checked it by script against those notes: 0 numbers and 0 links are not in them. The helper's own rough page is report_rough.md.*

# Lock loads — working report

## Answer

The proposed **50,000 lb (guess)** limit looks about right for planned use in the first run, with **2 in (guess)** of give and joins at **1 mph (guess)**.

Faults and faster joins can go past that limit. The highest push was **65,700 lb (guess)**, still below the proposed **100,000 lb (guess)** no-bend limit.

The later runs used **3 in (guess)** of give. Their peak loads are missing from the notes, so the final choice is still open.

## Numbers that matter

| Item | Value | Unit | Link | How sure |
|---|---:|---|---|---|
| Planned load limit | 50,000 (guess) | lb | — | Proposed |
| No-bend limit | 100,000 (guess) | lb | — | Proposed |
| First run stiffness | 25,000 (guess) | lb/in | — | Assumed |
| Revised stiffness | 16,667 (guess) | lb/in | — | Assumed |
| Free slack | 0.25 (guess) | in | — | Assumed |
| Damping | 0.15 (guess) | — | — | Assumed |
| Spring brake force per car | 10,267 (guess) | lb | — | Car model |
| Hard stop, peak push | 23,700 (guess) | lb | — | First run |
| Emergency stop, mixed loads, peak push | 55,500 (guess) | lb | — | First run |
| Failed brakes on a car, peak push | 42,400 (guess) | lb | — | First run |
| Brake grabs, peak push | 15,800 (guess) | lb | — | First run |
| Tow dead cars uphill, peak pull | 21,100 (guess) | lb | — | First run |
| Middle lock fails, peak push | 54,400 (guess) | lb | — | First run |
| Join at 1 mph (guess), peak push | 40,000 (guess) | lb | — | First run |
| Join at 2 mph (guess), peak push | 65,700 (guess) | lb | — | First run |
| Passenger car join speed | Below 2 | mph | [Scharfenberg](https://en.wikipedia.org/wiki/Scharfenberg_coupler) | Other design |
| Type F and Type E slack | ⅜ and 25/32 | in | [Patent](https://patents.google.com/patent/US6659016B2/en) | Other designs |
| Common draft gear travel under push | 2¾–3¼ | in | [Patent](https://patents.google.com/patent/US6659016B2/en) | Other design |
| Typical buffer travel | 105 or 150 | mm | [Railway News](https://railwaynews.net/en-15551-railway-applications-railway-rolling-stock-buffers-standard.html) | Other designs |

## What is still open

- **Lock give.** The first and later runs use different amounts of give. Get the full results from the later runs, including the solid spring case.
- **Brakes and timing.** The hard stop assumed that half the cars brake 15% (guess) harder and 0.2 s (guess) early. The full list of brake and timing guesses is missing.
- **Join speed.** The first run shows that faster joins raise peak loads. The final speed limit still needs a check against the revised lock.
- **Proof of strength.** The linked sources describe other designs. They do not prove this lock's strength, slack or travel. The hand checks passed, but the proposed limits remain unproved.
