*This helper was cut off by the usage limit. ChatGPT wrote this page from the helper's own notes (RESEARCH_SO_FAR.md), and the lead checked it by script against those notes: 0 numbers and 0 links are not in them. The helper's own rough page is report_rough.md.*

# Slide port audit — safety, cost and public use

**The port is not ready for safety sign-off or a firm cost estimate.** The planned space for each loading spot falls short of the worst-case stopping space in the notes. Stop times have yet to be checked. Some parts have firm list prices, but the full cost of a factory spot or public port is still unknown.

The design must keep people clear of [moving parts](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.212), [hold railcars still during loading](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.178), protect raised edges and [lock off power before service](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147). Work on, under or between cars also needs a check against the [rail safety rule](https://www.law.cornell.edu/cfr/text/49/218.27).

## Numbers that matter

| Item | Value | Unit | Link | How sure |
|---|---:|---|---|---|
| Full box weight | 67,200 guess | lb | — | Design input |
| Daily load | 6,000 guess | boxes | — | Design input |
| Time at port | 5 guess | min | — | Target |
| Time at berth | 12 guess | min | — | Target |
| Arm stop with light curtain | 0.38 guess | sec | — | Model only |
| Arm stop with floor scanner | 0.46 guess | sec | — | Model only |
| Light curtain to moving arm | 57 guess | in | — | Model only |
| Car stop with brake delay | 5.7 guess | ft | — | Model only |
| Planned spot spacing | 62 guess | ft | — | Design input |
| Worst-case fenced length | 75 guess | ft | — | Model only |
| Port floor height | 53 guess–71 guess | in | — | Model only |
| Fall protection threshold | 4 | ft | [OSHA](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28) | Rule checked |
| Minimum fence height | 1,400 | mm | [Axelent](https://axelent.com/safety-book/machine-safety/selecting-machine-guards) | Summary only |
| Light curtain kit | $1,643.72 | per kit | [Vention](https://vention.com/parts/datalogic-light-curtain-kit-750mm-safety-module-compatible-1750) | Listed price |
| Safety laser scanner | $4,050.71 | each | [Vention](https://vention.com/parts/keyence-laser-area-scanner-parent-stand-alone-1870) | Listed price |
| Fence door with interlock | $2,822.85 | per section | [Vention](https://vention.com/designs/291033) | Listed price |
| Powered roller conveyor | $5,519.95 for 5 | ft | [Ultimation](https://www.ultimationinc.com/?p=364580) | Sale price |
| Concrete in place | $516–$1,400 | per cubic yard | [Ohio bids](https://www.miamicountyohio.gov/wp-content/uploads/2026/05/Swailes-Bridge-02.48-Replacement-Project-Bid-Tab.pdf) | Bridge bids |
| Reinforcing steel | $1.50–$2.40 | per lb | [Ohio bids](https://www.miamicountyohio.gov/wp-content/uploads/2026/05/Swailes-Bridge-02.48-Replacement-Project-Bid-Tab.pdf) | Bridge bids |
| Lift truck driver pay | $24.08 | per hour | [BLS](https://www.bls.gov/regions/midwest/news-release/2026/occupationalemploymentandwages_toledo_20260721.htm) | Toledo mean |

## What is still open

- **Safety.** Check actual stop times, brake delay and sensor response. Resolve the gap between planned spacing and worst-case fenced length. The [OSHA formula](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217) covers presses. The [ISO summary](https://www.keyence.com/ss/products/safetyknowledge/caution/) uses a different formula for whole-body sensing. The notes do not show which applies here.
- **Guards and access.** Check fence gaps, gate locks, emergency stops, restart controls and the dock-edge exception. Full texts of several safety standards were unavailable.
- **Conflicting price.** The draft lists [$7,754.95 for 10 ft](https://www.ultimationinc.com/?p=364580), while the retrieved listing shows the shorter conveyor in the table. Confirm the right model and load rating.
- **Cost and public port.** Finish the cost totals and public port drawing. Prices for MOBILER, ContainerMover and Bison jacks remain unknown. The notes also leave public worker safety coverage and port capacity unconfirmed.
