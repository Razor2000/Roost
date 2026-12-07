# 0065: Backlash, deadband and give: the slop of real joints in the physics

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any in the physics (the RoboNova first) |
| **Area** | Simulation (the physics); the Calibrate and Matches its simulation stages |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The physics' servos are perfect: they go exactly where they're told, with only a spring (`kp`), the
motor's inertia (`armature`) and friction (`damping`) from `robot.json` `physics`. Real hobby servos
aren't: the gears have **backlash** (a degree or two of play), the servo ignores small changes
(**deadband**), and the brackets and plastic **flex** under load. On a walking robot that slop adds up
from ankle to hip, so the real robot leans or sways where the simulated one doesn't. It's the main
reason a real run lands outside the simulated range on Matches its simulation, and nothing in the
model lets the person try "what if this joint has two degrees of play?".

## The idea

- **Three numbers per joint, all optional** (zero is today's perfect servo): backlash in degrees,
  deadband in degrees, and give (how far it bends per newton-metre). Defaults per servo type, so the
  RoboNova gets the HSR-8498HB's.
- **In the physics:** backlash as a free zone between the servo and the joint, deadband as a target
  that only moves once the change is bigger than it, give as a softer spring in series.
- **Calibrate fills them in:** the Calibrate stage measures the play (wiggle a joint by hand, or
  command small steps and watch), and the numbers are saved through an Accept, like 0059's.
- **A what-if:** the simulation player can run a move with the slop doubled, to show which moves are
  sensitive to it.

## Why it's worth it

It's the most direct way to close the gap between the simulation and the robot (stage 7, Matches its
simulation), and it makes the balance checks less hopeful. It shows which joints are worth a better
servo or a metal bracket.

## What it would change

- **Shared or a robot's?** The model is shared (`Software/Simulation/physics/`, and the URDF
  generator if it's carried there); each joint's numbers in the robot's `robot.json` or body drawing.
- The Calibrate stage gains a measure-the-play step (with 0059's dialog).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md),
  [0042](../Decisions/0042-a-stage-passes-when-its-sim-readiness-does.md) (a stage passes when its
  Sim readiness does).
- **Safety:** none new.
- Every physics result goes out of date when it lands: the queue is scheduled, not run.

## How we'd know it works

A test joint with backlash, driven back and forth: the link lags by the backlash. The library through
it as a scheduled experiment, before and after. Simulated; robot-tested only when Matches its
simulation is run with the measured numbers.

## Other ways

- **Tune `kp` and `damping` until it matches:** done now, and hides the cause.
- **Leave it:** the simulation stays more hopeful than the robot.

## Open questions

- Whether MuJoCo's joint models can do backlash directly or it needs a small step of our own.
- How to measure deadband without opening a servo.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
