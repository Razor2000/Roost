# 0062: Servo load and heat: how hard each servo works in a move, and whether it overheats

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with servos or motors in the physics (the RoboNova first; the arms and the spider later) |
| **Area** | Simulation (the physics, `Software/Simulation/physics/`); the Model tab |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.
Goes with [0046](0046-a-simulation-for-every-stage.md) (a simulation for every stage).

## The problem

The physics ([`physics/`](../../Software/Simulation/physics/README.md)) already works out each
joint's torque as a share of what the servo can give (the `loads` its power estimate uses), but
nothing says **which servo is working too hard, or for too long**. A move can stay up in the
simulation and still hold a knee servo near stall for seconds at a time, and a routine of such moves
cooks it: the servo goes soft, then fails. On the real robot you only find out by touching a hot
servo, or when one stops. Someone sizing servos for a new build (the spider, a bigger arm) has the
same question the other way round: how strong does each joint need to be?

## The idea

- **Per move, per servo:** the peak and average share of its stall torque, and how long it spent
  above a "working hard" line (the physics' `WORKING` today). Shown as a strip per servo under the
  move in the simulation player, red where it's over.
- **Heat over a routine:** a simple heat model per servo (heat in from the current it draws, heat out
  to the air at a fixed rate: one number for how fast it warms, one for how fast it cools), run over
  a whole program or a dance. It says which servo gets hottest and whether it passes a limit.
- **For a new build:** the same run with the servos' strength left open gives the torque each joint
  needed, with a margin, so the person can pick servos (into the add-on's impact, 0048).
- A line in the Model tab's Sim readiness: *Servo load: every move under the limit* or the moves
  that aren't.

## Why it's worth it

It protects the real servos before a move is ever sent (stages Its moves, Dance, Advanced moves), and
it's cheap: the torques are already there. It gives Finds its limits a number to find.

## What it would change

- **Shared or a robot's?** The load and heat model is shared (`Software/Simulation/physics/`); each
  servo's numbers (stall torque, how fast it warms and cools, its limit) go in the robot's
  `robot.json`, next to `electrics.servo`.
- The simulation player and the Model tab show it (no new page).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md) (physics simulation).
- **Safety:** none new; it's on the PC. It may flag moves that are unsafe for the servos.

## How we'd know it works

A test with a made-up servo held at stall: its heat rises to the expected value. The RoboNova's
library through it, as a scheduled experiment ([Decision 0019](../Decisions/0019-experiments-scheduler.md)).
Simulated only; the heat model's two numbers are a guess until a servo is timed warming on the bench
(a thermometer on the case), which would be the maintainer's.

## Other ways

- **Load only, no heat:** simpler, and catches the worst moves; misses a routine that's fine move by
  move but too long. A first step either way.
- **A full thermal model of the motor and gearbox:** far more numbers than anyone can measure.

## Open questions

- Where the warm and cool numbers come from for the HSR-8498HB (a bench test, or a typical value).
- Whether a move over the limit should be stopped from being sent (0028), or only warned.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request, one of the simulations suggested for
  building robots.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
