*This helper was cut off by the usage limit. ChatGPT wrote this page from the helper's own notes (RESEARCH_SO_FAR.md), and the lead checked it by script against those notes: 0 numbers and 0 links are not in them. The helper's own rough page is report_rough.md.*

# Motors and brakes — engineering report

**The proposed motors are too small for the climb.** They also fall short when starting on a hill with a motor out. No replacement motor has been picked yet.

The brake script picked the [Hanning & Kahl HYS 658](https://railway-news.com/download/brakes-with-a-system-hanning-kahl/) spring brake. Springs press the pads against the disc. Oil pressure holds them off. The main concern is heat on a long downhill run. The notes do not show that the brake passed this test.

The weight of the loaded car also differs between the checks. This changes the power and pull needed.

## Key numbers

| What matters | Value | Unit | Link | How sure |
|---|---:|---|---|---|
| Loaded car, motor and brake scripts | 105,200 guess | lb | — | Unchecked |
| Loaded car, shared check | 111,200 guess | lb | — | Conflicts with scripts |
| Climb target | 3 guess at 30 guess | %, mph | — | Design goal |
| Wheel power needed, motor script | 212.5 guess | kW | — | Calculated |
| Wheel power needed, shared check | 224 guess | kW | — | Different weight |
| Current motors, steady power | 164 guess | kW | — | Both checks agree |
| Power needed at each motor shaft | 54.8 guess | kW | — | Calculated |
| Hill start grade | 4 guess | % | — | Design goal |
| Pull needed, motor script | 4,955 guess | lb | — | Calculated |
| Pull with a motor out | 4,183 guess | lb | — | Falls short |
| Pull needed, shared check | 5,237 guess | lb | — | Different weight |
| Pull available, shared check | 5,577 guess | lb | — | Motor count unclear |
| [EMRAX 348](https://emrax.com/e-motors/emrax-348/) steady power and torque | Up to 180 / 396 | kW / Nm | [EMRAX](https://emrax.com/e-motors/emrax-348/) | Depends on use and cooling |
| [Cascadia SS-320-144](https://www.cascadiamotion.com/ss-320-144) steady power and peak torque | 350 / 1,260 | kW / Nm | [Cascadia](https://www.cascadiamotion.com/ss-320-144) | Maker's figures |
| Brake clamp force | Up to 66 | kN | [Hanning & Kahl](https://railway-news.com/download/brakes-with-a-system-hanning-kahl/) | Cited by brake script |
| Proposed disc size | 520 × 75 | mm | [Hanning & Kahl](https://railway-news.com/download/brakes-with-a-system-hanning-kahl/) | Script cites brochure, size unconfirmed |
| Heat from a stop at 45 guess mph | 9.7 guess | MJ | — | Rough sum |
| Braking at 45 guess mph down a 3 guess % hill | 225 guess | kW | — | Rough sum |
| Downhill stopping distance | 987 guess | ft | — | Shared check only |

## What is still open

- **Car weight and hill start.** Settle the loaded weight. Check how many motors the shared pull figure assumes. Repeat both checks with the same weight and a motor out.
- **Motor choice.** Check steady torque, peak torque, how long peak torque lasts, cooling and weight. The [EMRAX data sheet](https://emrax.com/wp-content/uploads/2026/08/EMRAX_348_datasheet_v1.7.pdf) warns that the current model will be phased out.
- **Brake choice.** Confirm disc size, heat limits, wet rail grip and stopping distance. The brake script names a caliper, but the saved brochure notes do not confirm its figures. Its weight is missing.
- **Final checks.** Recover the full pass and fail results from both scripts. Give the final motor and brake picks and their total weight per car.
