"""Slide port safety list, with the sum behind every "how fast". Writes safety.csv.

Run: python3 safety.py          Needs only Python 3. Reads spec/numbers.json and never writes to it.

The port it is written for is the port engineer's draft of December 25, 2026 (work/port-engineer/report.md):
two arms pin into the end holes of the box's bottom corners, lift it 3.5 in, carry it 10 ft sideways and set
it on four posts. The port does not grip the car. If that design changes, change the inputs below and rerun.

"guess" = my own first estimate, no source. Every link is a page that was opened on December 24 or 25, 2026.
"""
import csv
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "..", "..", "spec", "numbers.json"), encoding="utf-8") as f:
    SPEC = json.load(f)
n = lambda k: SPEC[k]["value"]

G_FT = 32.174     # ft/s2
MM_IN = 25.4      # mm in one inch
MPH_FTS = 5280 / 3600

# ---------------------------------------------------------------- inputs: value, unit, where from
CAR_FT = n("length_ft")            # 43.67 ft over the bumpers, spec/numbers.json
CAR_WIDE_IN = n("width_in")        # 124.8 in over the motors, spec/numbers.json
BOX_LB = n("box_full_lb")          # 67,200 lb, spec/numbers.json
BRAKE_G = n("brake_g")             # 0.1 g, spec/numbers.json (a guess there too)
RAIL_TO_GROUND_IN = 7              # in, slab track: the lead's planning number (work/port-engineer/READ_FIRST.md)
FLOORS_IN = (46, 64)               # in above the rail: the range the lead asked the port to cover
CHASSIS_DECK_IN = 48               # in, road trailer for boxes: https://tritoncontainer.com/products/40ft-gooseneck-chassis

CARRY_IN_S = 4.0                   # in/s sideways, guess: 10 ft in 30 s. The port engineer's timing run decides.
CARRY_BRAKE_G = 0.05               # g, guess: what the arm drive's brake gives with a full box on
LIFT_IN_S = 0.7                    # in/s up or down, guess: 3.5 in in 5 s
CURTAIN_S = 0.02                   # s, light curtain answers in 0.007 to 0.019 s: https://www.keyence.com/ss/products/safetyknowledge/caution/
SCANNER_S = 0.10                   # s, guess (maker's sheet not opened)
LOGIC_S = 0.05                     # s, guess: safety computer plus the power switch or oil valve
BRAKE_ON_S = 0.10                  # s, guess: time for a spring brake to close
VALVE_S = 0.10                     # s, guess: time for an oil valve to shut

CAR_MPH = 2.0                      # mph inside the fence, guess. The port engineer decides.
REACT_S = 0.3                      # s before the car's brakes bite: the figure inside spec/check.py (work/auditor/start.md, finding 3)
REACT_WORST_S = 1.5                # s, the auditor's stricter case (same finding)

K_ISO_MM_S, C_ISO_MM = 1600, 850   # ISO 13855, sensor that sees a whole body: https://www.keyence.com/ss/products/safetyknowledge/caution/
K_OSHA_IN_S = 63                   # OSHA 1910.217(c)(3)(iii)(e): https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217
EDGE_RULE_IN = 48                  # OSHA 1910.28(b)(1)(i): edges 4 ft or more up: https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.28
FENCE_MIN_MM = 1400                # lowest fence allowed: https://axelent.com/safety-book/machine-safety/selecting-machine-guards
FENCE_MM = 2217                    # the priced fence: https://vention.com/designs/fenced-safety-perimeter-with-front-infeed-260230
TIGHT_M = 0.5                      # under this much side room people are kept out (ANSI/ITSDF B56.5 summary):
#                                    https://www.mhi.org/blog/125901/updated-safety-standards-for-autonomous-vehicles-detailed-in-mags-modex-2020-education-session
HEARTBEAT_S, MISSED = 0.1, 3       # guess: radio message every 0.1 s, three missed = link lost

# ---------------------------------------------------------------- sums
def stop(speed_in_s, brake_g, sense_s, on_s):
    """Time and distance to stand still after a sensor sees someone: delays first, then a steady brake."""
    delay = sense_s + LOGIC_S + on_s
    coast = (speed_in_s / 12) / (brake_g * G_FT)
    return delay + coast, speed_in_s * delay + speed_in_s * coast / 2

def iso_in(t):   # how far back the sensor must sit, ISO rule, inches
    return (K_ISO_MM_S * t + C_ISO_MM) / MM_IN

def osha_in(t):  # the same by OSHA's press rule, inches
    return K_OSHA_IN_S * t

T_CARRY, D_CARRY = stop(CARRY_IN_S, CARRY_BRAKE_G, CURTAIN_S, BRAKE_ON_S)        # arms carrying a box sideways, light curtain
T_CARRY_SCAN, D_CARRY_SCAN = stop(CARRY_IN_S, CARRY_BRAKE_G, SCANNER_S, BRAKE_ON_S)  # same, floor scanner
T_LIFT = CURTAIN_S + LOGIC_S + VALVE_S                                           # lift stops when the valve shuts
D_LIFT = LIFT_IN_S * T_LIFT

def car_stop(mph, react_s):
    v = mph * MPH_FTS
    brake = v / (BRAKE_G * G_FT)
    return react_s + brake, v * react_s + v * brake / 2

T_CAR, D_CAR = car_stop(CAR_MPH, REACT_S)
T_CAR_WORST, D_CAR_WORST = car_stop(CAR_MPH, REACT_WORST_S)
T_LINK = HEARTBEAT_S * MISSED + CAR_MPH * MPH_FTS / (BRAKE_G * G_FT)

BEAM_BACK_ARMS_IN = max(iso_in(T_CARRY), osha_in(T_CARRY))     # light beams to the nearest moving arm or box
BEAM_BACK_CAR_FT = iso_in(T_CAR) / 12                          # light beams to where the car's bumper stops
BEAM_BACK_CAR_WORST_FT = iso_in(T_CAR_WORST) / 12
ZONE_FT = CAR_FT + 2 * BEAM_BACK_CAR_FT                        # fenced length along the track for one spot
ZONE_WORST_FT = CAR_FT + 2 * BEAM_BACK_CAR_WORST_FT
PITCH_FT = math.ceil(ZONE_FT)                                  # middle of one spot to the middle of the next
DOCK_UP_IN = [f + RAIL_TO_GROUND_IN for f in FLOORS_IN]        # port floor above the ground
SLOT_UP_IN = [d - CHASSIS_DECK_IN for d in DOCK_UP_IN]         # how far a road trailer's deck sits below the box floor

# ---------------------------------------------------------------- the list
O = "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910."
KEY = "https://www.keyence.com/ss/products/safetyknowledge/caution/"
AXE = "https://axelent.com/safety-book/machine-safety/selecting-machine-guards"
MHI = "https://www.mhi.org/blog/125901/updated-safety-standards-for-autonomous-vehicles-detailed-in-mags-modex-2020-education-session"
BLUE = "https://www.law.cornell.edu/cfr/text/49/218.27"
SOLD = "summary page opened; the standard itself is sold and was not opened"

ROWS = [
 ("A person opens a gate while the arms or a car are moving",
  "A switch on each gate that proves it is shut, with a lock that holds it shut until everything inside stands still (an 'interlock with guard locking')",
  "Arms (power off, brakes on). Any car inside is held on its brakes. No car is let in",
  f"The gate cannot open before standstill. If it is forced: arms stop in {T_CARRY:.2f} s and {D_CARRY:.1f} in",
  "OSHA 1910.212(a)(1) and (a)(3)(ii): guard the danger zone so no part of the body is in it while the machine runs. A guard that opens must stop the motion, and motion must not start while it is open",
  O + "212 and " + AXE, "pages opened", f"stop time = sensor {CURTAIN_S} s + logic {LOGIC_S} s + brake closing {BRAKE_ON_S} s + braking from {CARRY_IN_S} in/s at {CARRY_BRAKE_G} g"),
 ("A person walks in along the track, through the opening a car uses",
  "A light curtain (a row of light beams) across the track at each end of the fence, set for a whole body. It is switched off only for the seconds a car is passing through it",
  "Arms, and any car moving inside the fence",
  f"Arms: {T_CARRY:.2f} s. Car at {CAR_MPH:.0f} mph: {T_CAR:.1f} s and {D_CAR:.1f} ft. So the beams stand {BEAM_BACK_CAR_FT:.1f} ft or more beyond where the bumper stops ({BEAM_BACK_CAR_WORST_FT:.1f} ft if the brakes take {REACT_WORST_S} s to bite)",
  "ISO 13855: distance = 1,600 mm a second x stop time + 850 mm. OSHA 1910.217(c)(3)(iii)(e): 63 in a second x stop time (written for presses, used here as a yardstick). The larger one is used",
  KEY + " and " + O + "217", "pages opened", f"1600 x {T_CAR:.2f} + 850 = {iso_in(T_CAR) * MM_IN:.0f} mm; OSHA gives {osha_in(T_CAR) / 12:.1f} ft"),
 ("Someone is still inside the fence when the port starts again",
  "A laser scanner (a safety sensor that sweeps the floor) over all the fenced floor, and a reset button outside the fence where the whole spot can be seen",
  "The start is blocked: arms will not run and no car is let in",
  f"Scanner answers in about {SCANNER_S} s (guess). Nothing moves until it sees an empty floor and a person presses reset. If someone appears while the arms move: {T_CARRY_SCAN:.2f} s",
  "Shutting a gate may only reset the lock. A start button is still needed, and a reset button outside too when the space is big enough to stand in (maker's guide to the ISO machine rules; ANSI B11.19 has the same tables)",
  AXE, SOLD, "scanner price and reach are in cost.py"),
 ("A car drives in while the arms are across the track",
  "An 'arms home' switch on each arm. The swarm's control room may send a car in only while both read home, and the port's own stop signal is cleared",
  "The car, held outside the fence. If an arm leaves home with a car on the way in: the car brakes",
  f"Car at {CAR_MPH:.0f} mph: {T_CAR:.1f} s and {D_CAR:.1f} ft ({T_CAR_WORST:.1f} s and {D_CAR_WORST:.1f} ft if the brakes take {REACT_WORST_S} s to bite)",
  "No machine rule opened names this case. It is the railroad idea of locking the route: 49 CFR 218.27 keeps cars off a track where people work by locking the switches away from it",
  BLUE, "page opened (used as a model, not a rule for this case)", f"stop = {REACT_S} s x speed + speed squared / (2 x {BRAKE_G} g), speed {CAR_MPH} mph"),
 ("The car rolls or is sent off while the pins are in the box",
  "The car's wheel sensors reading zero, its 'brakes on' signal, and side-load sensors in the arms",
  "The arms will not pin or lift. The swarm cannot release the car until the port says 'arms home, box locked'",
  f"Before the lift starts. During a lift: {T_LIFT:.2f} s, {D_LIFT:.2f} in of travel",
  "OSHA 1910.178(k)(2), (k)(4) and (m)(7): railcars are held so they cannot move while being loaded or while bridge plates are in place, with brakes set",
  O + "178", "page opened", f"lift stops when the oil valve shuts: {CURTAIN_S} + {LOGIC_S} + {VALVE_S} s at {LIFT_IN_S} in/s"),
 ("The arms lift while the box is still locked to the car",
  "The car's 'locks open' message, and weight sensors in the arms: the load must not pass 67,200 lb plus a margin",
  "The lift",
  f"{T_LIFT:.2f} s, {D_LIFT:.2f} in of travel",
  "Project rule from the port engineer's draft: locks open on the port's call and report it. No outside rule opened for this case",
  "work/port-engineer/report.md", "guess: no outside rule found", "same lift sum as the row above"),
 ("A box is too heavy, or loaded to one side",
  "The arms weigh every box, corner by corner, before it goes on a car",
  "The move is refused. The box stays on its posts",
  "Before any move (about 5 s to weigh, guess)",
  "Project limit: 67,200 lb, and ports refuse heavier boxes (auditor's finding 7)",
  "work/auditor/start.md", "project rule", "limit from spec/numbers.json box_full_lb"),
 ("A pin is not fully home, or a box slips off the arms",
  "A 'pin home' switch at each of the four corner holes, and the weight sensors",
  "The lift will not start unless all four pins are home. A check valve on each lift cylinder holds the load if a hose bursts",
  "At once: the valve sits on the cylinder and needs no signal",
  "No rule opened. The maker's manual and the ASME standards for jacks and lifting gear would apply",
  "guess", "guess: no rule opened", "none"),
 ("A person is caught in a tight spot between a moving box or car and something fixed",
  "The same gate locks, light curtains and floor scanner: nobody is inside while anything moves",
  "Arms and car",
  f"{T_CARRY:.2f} s for the arms, {T_CAR:.1f} s for the car",
  f"ANSI/ITSDF B56.5 (driverless vehicles): where there is less than {TIGHT_M} m (20 in) of room, people are kept out and the place is marked. ISO 13854 gives the gaps that cannot crush (sold, not opened)",
  MHI, SOLD, f"the car is {CAR_WIDE_IN} in wide; the box on its posts sits about 10 in from it"),
 ("A fall from the port floor or the open wall",
  "Railing 42 in high on every open edge (no sensor). At the gap the box fills: a powered gate with a 'gate shut' switch and a 'box in place' switch",
  "The gate opens only with a box standing in the gap. The arms run only with that gate line clear",
  "Gate shuts in about 10 s (guess). The arms wait for it",
  f"OSHA 1910.28(b)(1)(i): an edge 4 ft or more above the level below needs a guard. The port floor is {DOCK_UP_IN[0]} to {DOCK_UP_IN[1]} in above the ground for a box floor of {FLOORS_IN[0]} to {FLOORS_IN[1]} in, so the rule applies at every height. (b)(1)(iii) lets a dock's working side stay open only for trained, named staff. Railing: 1910.29(b)(1), 42 in",
  O + "28 and " + O + "29", "pages opened", f"box floor + {RAIL_TO_GROUND_IN} in of slab track, against {EDGE_RULE_IN} in"),
 ("Repair or cleaning inside the machine",
  "Padlocked main switches for electric and oil power. Turning the key also marks the spot 'closed' in the swarm's control room",
  "All port power. No car is routed to the spot",
  "Before anyone goes in. Stored oil pressure is let out first (about 30 s, guess), then the worker tries the start button to prove it is dead",
  "OSHA 1910.147(c)(1), (d)(5) and (d)(6): lock the power off, let out stored energy, check it is off. 49 CFR 218.27: railroad workers on, under or between cars get a blue signal and locked switches",
  O + "147 and " + BLUE, "pages opened", "none"),
 ("Anyone sees trouble",
  "Red stop buttons outside each gate, at the dock and at the driver's stand, and a stop the control room can send",
  "Arms and car. The pins and lift keep holding: cutting the power must never let a box go",
  f"{T_CARRY:.2f} s after the press",
  "OSHA 1926.555(a) asks for a stop at the operator's place on a conveyor (a building-site rule, used as a yardstick). ISO 13850 covers stop buttons (sold, not opened)",
  "https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.555", "page opened; ISO 13850 not opened", "same stop sum as row 1"),
 ("A sensor is iced over, snowed in, or broken (the late sensor)",
  "Each safety sensor checks itself and reports on two wires. A blocked or dead sensor reads as 'person there'",
  "The port stops or will not start. A car on its way waits outside the fence",
  f"{T_CARRY_SCAN:.2f} s",
  "ISO 13849-1 sets how sure a safety circuit must be where a mistake can kill (sold, not opened). The level has to be set in the full risk review",
  "guess", "standard not opened", "outdoor scanners cost more: see cost.py"),
 ("The radio link between port, car and control room drops",
  f"A message every {HEARTBEAT_S} s each way. {MISSED} missed in a row counts as lost (guess)",
  "The car brakes. The arms stop",
  f"{HEARTBEAT_S * MISSED:.1f} s to notice, {T_LINK:.1f} s to standstill from {CAR_MPH:.0f} mph",
  "No rule opened. Common practice for driverless vehicles",
  "guess", "guess: no rule opened", f"{HEARTBEAT_S} x {MISSED} + speed / ({BRAKE_G} g)"),
 ("Electric shock from the power strip beside the track",
  "None needed if the strip ends outside the fence and the car crosses the port on its battery. If the power engineer needs a strip inside: a relay that proves it is dead before any gate unlocks",
  "That stretch's breaker",
  "About 0.1 s (guess)",
  "OSHA 1910.333(a)(1): live parts are switched off before anyone works on or near them",
  O + "333", "page opened", "none"),
 ("Public port: a road trailer backs under a box held on the arms",
  "A wheel-stop switch proves the trailer is parked. Only the port's own yard driver enters the slot, and the arms lower only while he holds a button (let go = stop). A light curtain crosses the slot's mouth",
  "The arms' lift, and that spot's sideways drive",
  f"{T_LIFT:.2f} s, {D_LIFT:.2f} in of travel",
  "OSHA 1910.178(k)(1) and (m)(7): truck brakes set and wheels blocked while it is loaded. OSHA 1910.212(a)(1)",
  O + "178 and " + O + "212", "pages opened", "same lift sum as row 5"),
 ("Public port: people on foot in the truck yard",
  "A fence between the yard and the public lot, with a gate the kiosk opens for one truck at a time. Road drivers hook up to a loaded trailer in the lot and never come near the arms",
  "Nothing in the port needs to stop: the public is never inside it",
  "Not a stop. If someone climbs in anyway, rows 1 to 3 act: "f"{T_CARRY:.2f} s",
  "OSHA 1910.212(a)(1): keep people out of the machine area. ANSI/ITSDF B56.5: mark and close places where driverless vehicles leave no room",
  O + "212 and " + MHI, "pages opened", "layout in public_port.svg"),
]
HEAD = ["no", "danger", "what_senses_it", "what_stops", "how_fast", "rule", "rule_link", "link_status", "sum_behind_it"]

def main():
    out = os.path.join(HERE, "safety.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(HEAD)
        for i, r in enumerate(ROWS, 1):
            w.writerow([i, *r])
    print("SUMS BEHIND THE SAFETY LIST")
    print(f"  arms carrying a box sideways at {CARRY_IN_S} in/s: stop in {T_CARRY:.2f} s and {D_CARRY:.1f} in (light curtain); {T_CARRY_SCAN:.2f} s and {D_CARRY_SCAN:.1f} in (floor scanner)")
    print(f"  arms lifting at {LIFT_IN_S} in/s: stop in {T_LIFT:.2f} s and {D_LIFT:.2f} in")
    print(f"  car at {CAR_MPH:.0f} mph, brakes at {BRAKE_G} g: stop in {T_CAR:.2f} s and {D_CAR:.1f} ft; with {REACT_WORST_S} s before the brakes bite, {T_CAR_WORST:.2f} s and {D_CAR_WORST:.1f} ft")
    print(f"  light beams to the nearest moving arm: ISO {iso_in(T_CARRY):.0f} in, OSHA {osha_in(T_CARRY):.0f} in, use {BEAM_BACK_ARMS_IN:.0f} in")
    print(f"  light beams to where the bumper stops: ISO {BEAM_BACK_CAR_FT:.1f} ft ({BEAM_BACK_CAR_WORST_FT:.1f} ft worst case), OSHA {osha_in(T_CAR) / 12:.1f} ft")
    print(f"  fenced length for one spot: {CAR_FT} + 2 x {BEAM_BACK_CAR_FT:.1f} = {ZONE_FT:.0f} ft ({ZONE_WORST_FT:.0f} ft worst case); spots stand {PITCH_FT} ft apart")
    print(f"  port floor above the ground: {DOCK_UP_IN[0]} in (box floor {FLOORS_IN[0]}) to {DOCK_UP_IN[1]} in (box floor {FLOORS_IN[1]}); the 4 ft edge rule applies from {EDGE_RULE_IN} in: {'yes at both' if min(DOCK_UP_IN) >= EDGE_RULE_IN else 'NOT at the low end'}")
    print(f"  road trailer deck ({CHASSIS_DECK_IN} in) sits {SLOT_UP_IN[0]} in below the box floor at {FLOORS_IN[0]} in, {SLOT_UP_IN[1]} in below at {FLOORS_IN[1]} in")
    print(f"  fence: {FENCE_MM / MM_IN / 12:.1f} ft high, lowest allowed {FENCE_MIN_MM / MM_IN / 12:.1f} ft")
    full = all(all(str(c).strip() for c in r[:4]) for r in ROWS)
    timed = sum(any(ch.isdigit() for ch in r[3]) for r in ROWS)
    print(f"\nwrote {out}")
    print(f"{'PASS' if full else 'FAIL'}: all {len(ROWS)} safety items name what senses the danger, what stops and how fast ({timed} with a number, the rest say 'at once' or 'before any move')")
    guesses = sum("guess" in r[6] or "not opened" in r[6] for r in ROWS)
    print(f"Honest count: {len(ROWS) - guesses} items rest on a rule page that was opened; {guesses} rest on a guess or on a standard that is sold and was not opened")

if __name__ == "__main__":
    main()
