# Law and permits

*December 25, 2026. I am not a lawyer. Things marked **[L]** need one; the ten questions are in `questions_for_a_lawyer.md`.*

**Answer.** I found no law that flatly forbids the line. But it is a railroad, so Washington sets the pace. Leave to build on I-71 is likely about 8 years out, and so is leave to haul freight with nobody aboard. Most step times are guesses. Two steps could kill it: the Federal Highway Administration (FHWA) saying no to the middle of I-71, and the Federal Railroad Administration (FRA) never allowing cars with nobody aboard outside a test. The fastest legal start is a test on a short line's track, about 3 years out.

## The five answers

1. **Is a fenced, state-owned line a railroad?**
   - *For safety, yes.* Federal law covers any ground transport that ["runs on rails"](https://www.law.cornell.edu/uscode/text/49/20102). A fence or a state owner doesn't change that. We need FRA waivers.
   - *For business rules, it depends.* The Surface Transportation Board (STB) covers a line inside one state only if it is ["part of the interstate rail network"](https://www.law.cornell.edu/uscode/text/49/10501). It told a Texas line [no in 2016](https://static.texastribune.org/media/documents/Decision.pdf) and [yes in 2020](https://wtaw.com/wp-content/uploads/2020/07/TexasCentralSTB_071620.pdf), after a through ticket with Amtrak. Our boxes on through bills, or a link to a freight railroad, point to yes. **Plan for yes [L].**
   - *If yes:* we need a [certificate before building](https://www.law.cornell.edu/uscode/text/49/10901), and much state and local control falls away. *If no:* Ohio law governs alone.
   - *Ohio law* calls whoever runs a railroad ["as a common carrier"](https://codes.ohio.gov/ohio-revised-code/section-4907.02) (one that hauls for anybody) a railroad. That fits a hired operator [L].
2. **Does the 21 ft law reach bridges that were there first?** Probably not. It covers a bridge ["built over the track"](https://codes.ohio.gov/ohio-revised-code/section-4957.35), and these came before any track. I found no ruling [L]. But a *rebuilt* bridge would be built over our track, and the state can grant [no exception over a main track](https://codes.ohio.gov/ohio-revised-code/section-4957.36). If our track is what forces a taller bridge, [we may owe the cost](https://codes.ohio.gov/ohio-revised-code/section-4957.37). Cheapest fix: one sentence of new law letting bridges over this line, and their replacements, keep their height. 108 of 109 measured bridges are under 21 ft.
3. **Can we use the middle of I-71 with 8 ft of side room?** Not forbidden, not promised. Ohio law asks [8 ft from track center](https://codes.ohio.gov/ohio-revised-code/section-4963.42), and we have it. The state's manual says [normally 18](https://www.dot.state.oh.us/Divisions/Engineering/Roadway/DesignStandards/roadway/Location%20and%20Design%20Manual/Section_700.pdf?ID=181). FHWA must find the use [in the public interest and harmless to traffic](https://www.law.cornell.edu/cfr/text/23/710.405), and on an interstate it can't hand that call to the state. Brightline West, a passenger line, is the case to copy, but its papers wouldn't open for me, so I haven't checked its terms.
4. **Who is liable?** The state gave up its shield: it can be sued [like a private party](https://codes.ohio.gov/ohio-revised-code/section-2743.02) in the Court of Claims. The operator is liable as any company is. The Rail Commission [may buy insurance](https://codes.ohio.gov/ohio-revised-code/section-4981.14). The new law should say who pays first [L].
5. **Who may sell power along it?** Not us, to factories: each utility has the [only right to serve its area](https://codes.ohio.gov/ohio-revised-code/section-4933.83). We can buy power and use it in our own cars. We could rent the empty pipe to a utility [L]. Any feed line of [100 kV or more](https://codes.ohio.gov/ohio-revised-code/section-4906.01) needs a state siting certificate, even for a state agency.

## The last 10 to 15 miles into each city

**Pick: our own new track beside an existing railroad. Test first on the short line's own track.** At our settled $23.8 million a mile, 10 to 15 miles is $238 to $357 million, against $3.1 to $4.7 billion raised in I-71. Land, bridges and the host's price are not in the lower figure (`permits.py`, line "CITY END").

- **Sharing track with ordinary trains is the hard way.** Fitting the rails isn't enough. Georgia needed relief from rules on [crash frames, brakes, steps, couplers and crew licenses](https://www.govinfo.gov/content/pkg/FR-2025-02-05/html/2025-02252.htm), for tests only. We would need the same, plus the host's yes.
- **Track beside theirs avoids mixing with their trains.** It still needs FRA, STB and the host's land. Norfolk Southern asks [at least 15 ft between track centers](https://norfolksouthern.com/content/dam/nscorp/pdf/NS-Standards-for-Industry-Tracks-5.7.2024.pdf) for a customer's track beside its main line. That is not a promise to us.
- **Columbus is the best door.** The state [owns the Panhandle Line](https://dam.assets.ohio.gov/image/upload/q_auto/v1778264846/rail.ohio.gov/meetings/2026-05-19-Packet.pdf), which runs in from the east. Its operator belongs to Genesee & Wyoming, which also owns the two Georgia test railroads. **But in July 2026 the state [voted to extend that lease to 2062](https://dam.assets.ohio.gov/image/upload/q_auto/v1789735712/rail.ohio.gov/meetings/2026-09-24-Packet.pdf).** So we need the operator's consent, unless the lease kept rights for the state [L].
- **Cincinnati and Cleveland:** I found no state-owned way in, but didn't map the corridors.

## The permit chart

Full table with links: `permits.csv`. Picture: `permit_chart.svg`. All odds are guesses.

| Who | Decides | Years (low / likely / high) | Odds |
| --- | --- | --- | --- |
| Ohio lawmakers | the line law and money | 0.5 / 1 / 2 | 45% |
| STB | certificate and environmental study | 2.3 / 3.5 / 6 | 55% |
| **FHWA** | **use of I-71's middle** | 0.3 / 0.75 / 1.5 after the study | **45%** |
| Short line | test on its track | 0.5 / 1 / 3 | 40% |
| FRA | tests | 0.75 / 1.4 / 2.5 | 65% |
| **FRA** | **freight with nobody aboard** | 2 / 4 / 8 after tests start | **35%** |

- **Measured, not guessed:** Georgia waited 17 months for leave to test, and 3.3 years after asking it is still testing. A [1.3 mile freight line in Texas](https://www.govinfo.gov/content/pkg/FR-2026-04-24/html/2026-08098.htm) took 28 months at the STB.
- **Together** (`permits.py`, 10th / 50th / 90th percentile): first test 2.2 / 3.0 / 3.9 years; leave to build 6.6 / 7.8 / 9.2; nobody aboard 5.9 / 7.6 / 9.6. Leave to build and run: under 1% if every step is separate, 35% at best.

## What Ohio can do today, and what needs a new law

- **Rail Development Commission:** it can already [build and run a rail project, and borrow for it](https://codes.ohio.gov/ohio-revised-code/section-4981.14), and [take land with ODOT's approval](https://codes.ohio.gov/ohio-revised-code/section-4981.06). It should own the line.
- **ODOT:** it can [lease highway land](https://codes.ohio.gov/ohio-revised-code/section-5501.311). It should not use an ordinary road permit: that law [gives no power to let a railroad build a new line](https://codes.ohio.gov/ohio-revised-code/section-5515.01) [L].
- **Turnpike:** its law covers [highways](https://codes.ohio.gov/ohio-revised-code/section-5537.01). A rail line to Toledo on its land likely needs a change [L].
- **New law must fix:** bridge heights; who pays for harm; money, since gas tax [may go only to highways](https://codes.ohio.gov/ohio-constitution/section-12.5a); and a trap: Commission property that is leased out is [open to local zoning and property tax](https://codes.ohio.gov/ohio-revised-code/section-4981.20).

## The two draft comments

`comment_stb.md` and `comment_fra.md`, both due February 16, 2027. Nothing was sent. The STB one must also go to everyone on a long service list. The FRA one backs wider tests but says 25 clean passes is thin proof for removing flaggers: a crossing that fails 1 time in 9 would still pass about 1 time in 20.

A third docket covers [light rail sharing freight track](https://www.govinfo.gov/content/pkg/FR-2026-12-22/html/2026-26022.htm). Comments close January 21, 2027. It's about transit, not us, so I drafted nothing.

## Left out

Corridor widths into the three cities; the Panhandle lease's own text; old state rulings on the 21 ft law; insurance cost. House Bill 1034, by news accounts, covers driverless vehicles on public roads, not a line on rails.
