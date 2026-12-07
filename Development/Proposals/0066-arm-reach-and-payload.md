# 0066: An arm's reach and payload: where it can get to, and what it can lift there

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | The arms (Moveo, Thor, the example arm); any robot with an arm later |
| **Area** | Simulation; the arms (`Software/Arm/`); the Model tab |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

An arm builder's first questions are **can it reach that?** and **can it lift this, out there?** The
arms ([`Arm/`](../../Arm/README.md)) are getting a G-code driver
([0025](0025-arms-g-code-driver.md)), joint limits ([0024](0024-urdf-joint-limits.md)) and a
self-collision check ([0023](0023-self-collision-check.md)), but nothing draws the space the hand can
get to, or says how the lifting power falls off as the arm stretches out (the shoulder holds the whole
arm and the load on a long lever). A move that asks for a point out of reach, or a load too heavy at
full stretch, is found on the robot, by stalling or skipping steps.

## The idea

- **The reach:** every joint swept through its limits (from the URDF), skipping poses that hit
  themselves (0023), drawn as a cloud of the points the hand can reach, coloured by how many ways it
  can get there (how easily). Shown in the Model tab's 3D view, with the bench top and anything on it.
- **The payload:** at each point, the heaviest load the hand could hold, from each joint's torque
  against the arm's own weight and the load's lever. Shown as the same cloud, coloured by load.
- **Checking a program:** a G-code program's points checked against both before it's sent: any point
  out of reach, or over the load for the part it's carrying, is listed with its line.

## Why it's worth it

It answers the arm builder's questions at the start (where to put the arm on the bench, which motors),
and it stops a program asking for the impossible. Helps the arms' Its moves and Handles things stages.

## What it would change

- **Shared or a robot's?** Shared (`Software/Arm/` or `Software/Simulation/`), from the URDF and the
  joint torques in each arm's `robot.json`; the load to check against goes with the program.
- The Model tab's 3D view gains the cloud (a layer to switch on).
- Goes with 0023, 0024, 0025 and the arms' own proposals ([0039](../../Arm/Moveo/Proposals/0039-moveo-on-the-g-code-driver.md),
  [0040](../../Arm/Thor/Proposals/0040-thor-on-the-g-code-driver.md)).
- **Safety:** none new; it can mark the space the arm can sweep, which belongs in the hazard log
  for the arms (keep hands out of it).

## How we'd know it works

A test with a two-joint arm, whose reach is a ring and whose payload is worked out by hand. The example
arm's cloud as a picture in its README. PC-tested, then simulated; robot-tested when the Moveo lifts a
known weight at a known point.

## Other ways

- **MoveIt's workspace tools** (with ROS 2, stages 15 and 16): good later, too heavy before then.
- **Measure it on the arm:** slow, and risks the arm.

## Open questions

- How fine the sweep needs to be (a few degrees is quick; finer is slow for six joints).
- The steppers' torque at speed, not only holding: comes from 0067.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
