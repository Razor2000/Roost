# 0069: Falls and impacts: what hits first when the robot falls, and how hard

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Walking robots (the RoboNova first, the spider later); a quadcopter's crash later |
| **Area** | Simulation (the physics); the hazard log |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The physics already says whether a move **falls** (the test ladder's verdict), but not **what happens
when it does**: which part hits the floor first, how hard, and which servo is jolted. A humanoid falls
often, and a fall onto a servo horn or the dart launcher breaks it; a fall off the table edge is worse.
The person can't tell where padding would help, which moves are dangerous to try, or whether the robot
should go limp or brace when it starts to fall.

## The idea

- **When a run falls,** record the impact: the first part to touch, the peak force on it and the jolt
  through each joint, shown in the simulation player as a flash on the part and a number.
- **Fall drills:** the robot pushed over from standing in each direction (and from mid-walk), to map
  which way it's most fragile and what hits.
- **What-ifs:** padding on a part (a soft layer in the model), going limp (servos off) against bracing
  (a set fall pose), and the table edge (an arena with a drop), compared.
- A line in the hazard log's RoboNova entry linking the results.

## Why it's worth it

It protects the robot while trying new moves (Advanced moves, Finds its limits), shows where an add-on
like a padded backpack would help, and gives the hazard log facts instead of guesses.

## What it would change

- **Shared or a robot's?** Shared (`Software/Simulation/physics/`, the player); a robot's fragile parts
  and padding in its `robot.json` or body drawing.
- Arenas can have a drop (a table edge).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md); the hazard log
  ([`Hazard-Log.md`](../Hazard-Log.md)).
- **Safety:** none new on the PC; it informs the existing fall and table-edge hazards.

## How we'd know it works

A test block dropped from a known height: the force matches the expected value within the physics'
contact settings. The fall drills as a scheduled experiment. Simulated only: real impacts are not
measured on purpose. MuJoCo's contacts are rough for hard knocks, so the numbers are for comparing
(this way against that), not for trusting on their own.

## Other ways

- **Learn by falling:** what happens now.
- **A fall-detection program on the robot** (going limp when the tilt is too far): worth doing too,
  and this is how to choose what it does.

## Open questions

- How far MuJoCo's contact forces can be trusted for a hard fall (suggested: comparisons only).
- Whether "going limp or bracing" is a choice for the robot's program (0028) or only a what-if.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
