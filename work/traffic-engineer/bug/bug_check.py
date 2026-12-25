"""Does sim/swarm.c measure the catch-up from the wrong car?  Run: python3 bug/bug_check.py

Three ways to work out where each car locks on:
  A. Drive the cars second by second. No formula from swarm.c is used. This is the "by hand" answer.
  B. The rule in sim/swarm.c: the gap is the time since the LAST CAR JOINED (tail_t).
  C. The fixed rule: the gap is the time since the STRING LEFT (lead_t), because the string rides at 45 mph
     from the moment its first car leaves, and a car doing 50 mph behind another car doing 50 mph gains nothing.
"""
import random

CRUISE, CATCH = 45.0, 50.0  # mph, spec/numbers.json cruise_mph and the 50 mph in sim/swarm.c


def drive(leave_min, dt_s=0.05):
    """A: step the cars along. Car 0 holds 45 mph. Each later car does 50 mph until it touches the car ahead,
    then takes that car's speed. Returns the mile where each car locks on (None for the first car)."""
    n = len(leave_min)
    pos, locked_at = [0.0] * n, [None] * n
    locked = [True] + [False] * (n - 1)
    t, dt = 0.0, dt_s / 3600.0  # hours
    while not all(locked) and t < 20:
        for i in range(n):
            if t * 60 < leave_min[i]:
                continue
            pos[i] += (CRUISE if locked[i] else CATCH) * dt
        for i in range(1, n):  # touch the car ahead only once that car is itself part of the string
            if not locked[i] and t * 60 >= leave_min[i] and locked[i - 1] and pos[i] >= pos[i - 1]:
                pos[i], locked[i], locked_at[i] = pos[i - 1], True, pos[i - 1]
            elif not locked[i] and pos[i] > pos[i - 1] and t * 60 >= leave_min[i]:
                pos[i] = pos[i - 1]  # cannot pass a car that is still catching up
        t += dt
    return locked_at


K = CRUISE * CATCH / (CATCH - CRUISE)  # 450 miles of chase for each hour of gap


def rule_swarm_c(leave_min):
    """B: sim/swarm.c line 127-128, gap measured from the last car that joined."""
    return [None] + [(leave_min[i] - leave_min[i - 1]) / 60 * K for i in range(1, len(leave_min))]


def rule_fixed(leave_min):
    """C: gap measured from when the string's first car left."""
    return [None] + [(leave_min[i] - leave_min[0]) / 60 * K for i in range(1, len(leave_min))]


if __name__ == "__main__":
    case = [0, 3, 6]
    a, b, c = drive(case), rule_swarm_c(case), rule_fixed(case)
    print("Cars leave 0, 3 and 6 minutes apart. Mile where each locks on:")
    print(f"  driven second by second : car 2 at {a[1]:5.1f} mi, car 3 at {a[2]:5.1f} mi")
    print(f"  sim/swarm.c's rule      : car 2 at {b[1]:5.1f} mi, car 3 at {b[2]:5.1f} mi")
    print(f"  fixed rule              : car 2 at {c[1]:5.1f} mi, car 3 at {c[2]:5.1f} mi")

    random.seed(7)
    worst_b = worst_c = 0.0
    trials = 300
    for _ in range(trials):
        n = random.randint(2, 6)
        gaps = [0.0] + [random.uniform(0.2, 4.0) for _ in range(n - 1)]
        leave = [sum(gaps[: i + 1]) for i in range(n)]
        a, b, c = drive(leave, 0.25), rule_swarm_c(leave), rule_fixed(leave)
        for i in range(1, n):
            worst_b = max(worst_b, abs(a[i] - b[i]))
            worst_c = max(worst_c, abs(a[i] - c[i]))
    print(f"\n{trials} random strings of 2 to 6 cars, biggest miss against the second-by-second drive:")
    print(f"  sim/swarm.c's rule : {worst_b:6.1f} mi")
    print(f"  fixed rule         : {worst_c:6.2f} mi")
    print("\nVERDICT: " + ("the auditor is right. sim/swarm.c locks later cars too early."
                           if worst_b > 1 and worst_c < 0.1 else "not settled, look again"))
