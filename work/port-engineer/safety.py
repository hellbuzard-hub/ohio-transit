"""Slide port: how far back people must be, and the safety list. Run: python3 work/port-engineer/safety.py
Writes safety.csv."""
import csv
import os

from design import *

OSHA217 = "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.217"
STOP_A = 0.10 * 386.1          # in/s2, emergency stop. Gentle enough that a hanging box does not swing off its pins. Guess
REACT = 0.30                   # s for scanner, wiring and brakes to act. Guess: scanner makers quote 0.06 to 0.2 s
HAND_IN_S = 63.0               # in/s, how fast a hand moves in the OSHA press rule
BODY = 850 / 25.4              # in, ISO 13855 adds this for a floor scanner that a person could reach past


def back(v):
    """Time to stop from v and the two ways of working out how far away a person must be noticed."""
    t = REACT + v / STOP_A
    return t, HAND_IN_S * t, 1600 / 25.4 * t + BODY


LIST = [
    ("Someone walks into the aisle from the open track ends", "crushed", "6 ft fence all round. A floor scanner at each end lets a car through but not a person", "Everything stops. The box stays locked on its pins", "test every day by walking a dummy in"),
    ("Someone is on the landing when the arms come", "crushed", "Shutter down and landing scanned empty before the arms may reach that stand. A shutter cannot open unless the arms are home", "Everything stops if a shutter opens or the landing scan sees anyone", "every day"),
    ("Someone is inside the box when it is lifted", "crushed or trapped", "The last person out looks inside, shuts the doors and presses a button on the landing. The arms then weigh the box for 4 seconds at half an inch: a person who moves shows up", "Box goes back down. A still person will not show up, so the look matters most", "each box"),
    ("Forklift drives off the landing where no box is parked", "fall of 53 in", "The shutter is closed unless a box is locked on its posts. A steel stop on the hinged plate stays up until then", "Shutter will not open", "each box"),
    ("Box jams half way: pin stuck, lock stuck, dented corner", "crushed while clearing it", "Never climb on it. First try is by the computer. Second is by a trained person outside the fence with a slow hand control. Third is lock-out: power off, a personal padlock on the switch, screws hold the weight", "Power off to all motors. Screw jacks cannot drop when power is off", "drill twice a year"),
    ("A car lock stays shut and the arms lift the car", "box or car dropped", "Weigh while lifting. Stop if the pull is 2,000 lb over the box weight", "Lift stops within half an inch and sets back down", "each lift"),
    ("A corner hole tears or a pin slips", "box falls", "Pins reach 1.3 in past the wall of the hole. Pins must read full depth and weight on all four before any slide. Boxes with a bent corner go to a person", "Sets back down", "pins measured monthly, cracks checked yearly"),
    ("Box is too heavy or badly loaded", "arm or cart fails", "Weighed at half an inch. Refused over 67,200 lb or with a corner over 25,300 lb", "Sets back down on the car, car takes it back", "scales checked yearly"),
    ("Cart tips toward the car", "machine and box fall", "Claws under the head of the back rail, plus 8,000 lb of ballast. The arm cannot reach out unless both claws read engaged", "Arm will not go out", "claws and rail bolts checked monthly"),
    ("The car moves while the pins are in", "box torn off", "Car sets its spring brakes and hands its brake control to the port until the port says clear. Pins out before the car may move", "Everything stops. Car brakes stay on with no power", "each visit"),
    ("Live power strip beside the track", "electric shock", "No live strip inside the port fence. Cars use their own battery and engine there", "Nothing live to touch", "built in"),
    ("Fire in a box or the cart battery", "fire spreads to the plant", "Heat camera on each box as it comes off. The stand lies outside the plant wall. A burning box goes back on a car or stays outside", "Shutters and wall doors close, sprinklers on the landing", "every month"),
    ("High wind or lightning", "box swings", "Wind gauge. No lifting over 45 mph", "Holds the box down on its posts or on the car", "gauge checked yearly"),
    ("Ice on landing or steps", "falls", "Heated landing edge, roof over the landing, grit", "none needed", "every icy day"),
    ("Repair work on the carts", "crushed", "Lock-out: each worker's own padlock on the main switch. Arms lowered onto stands first", "Power off", "each repair"),
    ("Truck driver at a truck place (public port)", "crushed", "Driver pulls in, gets out, walks behind a yellow gate and presses a button. A scanner checks the place is empty", "Arms will not reach while the gate is open or the scanner sees anyone", "each truck"),
    ("Cargo falls out when the box doors open", "hit by cargo", "Open one door first, standing to the side, with a strap across the box", "none needed", "training"),
    ("Children or visitors at a public port", "crushed or hit", "Same fence and locks at night. Lights and a camera. Doors to the landings lock when no staff are there", "Everything stops if a gate opens", "every night"),
    ("Computer or radio fault", "wrong move", "Two separate safety computers must agree before any move. Lost signal means stop", "Everything stops", "fault test each quarter"),
]


def main():
    print("HOW FAR BACK PEOPLE MUST BE NOTICED")
    print("  speed                          stops in   OSHA press rule   ISO 13855 rule")
    worst = 0
    for name, v in (("cart carrying a box, 24 in/s", V_ROLL_BOX), ("empty cart, 36 in/s", V_ROLL_EMPTY), ("arm reaching, 18 in/s", V_REACH_EMPTY)):
        t, a, b = back(v)
        worst = max(worst, b)
        print(f"  {name:<30s} {t:4.2f} s      {a / 12:4.1f} ft            {b / 12:4.1f} ft")
    print(f"  So the machine keeps {worst / 12:.0f} ft between its nearest part and the open ends of the track, and stops if a scanner sees anyone closer")
    room = (240 + SLOT + LANDING) - (300 + SLIDE_IN)
    good = room >= worst
    print(f"  {'PASS' if good else 'MISS'}  at the last stand of a row the cart ends {room / 12:.1f} ft short of the fence line, against {worst / 12:.1f} ft needed")
    with open(os.path.join(HERE, "safety.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["number", "danger", "what could happen", "how we keep it from happening", "what stops", "how often it is checked"])
        for i, r in enumerate(LIST, 1):
            w.writerow([i, *r])
    print(f"wrote safety.csv: {len(LIST)} dangers. The one that needs the most care is number 5, clearing a jam")
    return good


if __name__ == "__main__":
    main()
