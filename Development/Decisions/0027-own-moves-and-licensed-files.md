# 0027. Publish licensed third-party work with credit; design the moves as the project's own

**Date:** 2026-11-19 · **Status:** Accepted

## Context
Some of other people's work is licensed to share with credit (the arms' build packs: MIT,
CC BY-SA, GPL), and the maintainer wants whatever can be published to be. The RoboNova's moves
can't come from Hitec's RoboNova template program or Matt Bauer's exercise demo: they have no
licence, and crediting them doesn't give the right to share them.

## Options
- **Licensed files:** copy every licensed download into git (3.2 GB for the arms, all on
  GitHub already), **link the upstream repositories and publish only what's ours or changed
  here (the Thor's edited GRBL, GPL-3.0)**, or publish the parts the project uses.
  **Chosen: link, and publish the edited GRBL.**
- **The moves:** copy them with credit, or **design them as the project's own**, under the
  names programs call. **Chosen: design them.**
- **The programs that contain other people's moves verbatim** (`Owner-Safe-Start.bas`, the 2009
  programs, Hitec's Overall Template): keep them out of git, or **publish them with credit**
  (the maintainer's own programs, built on a template supplied for owners to adapt).
  **Chosen: publish them, credited.**

## Decision
`design_moves.py` designs the moves on the robot model: each pose is described by what the
body does (feet flat, an ankle under the hip, the weight over one foot, an arm straight up),
and the angles are solved on the URDF (a numerical leg solver, the balance check's centre of
mass) and turned into servo numbers with `joint_map.csv`. No number is taken from anyone
else's moves. The standing pose (`robot.json`) is designed the same way (knees 45°, feet flat).
`Owner-Safe-Start.bas` keeps its original routines written out, calling the library only where
it's identical (Decision 0005). `Third-Party/` holds other people's work that can't be
published, or that's linked rather than copied; licensed work the project publishes sits in the
robot's own folders with its licence file and a line in `THIRD-PARTY.md`.

## Consequences
- **The designed moves are untested on the robot.** The static balance check passes every
  standing move, and in the physics simulation every standing move stays up on every robot
  build. The get-ups and rolls were tuned in the physics simulation; they need the robot, held,
  on a mat.
- The standing pose's servo numbers are close to any upright pose's with the knees bent about
  as far: that's the robot's geometry, from a joint map calibrated on photos of it standing.
- The walk is a step-through walk at a lower crouch; its distance per call is a design figure
  until filmed, as are the profile's estimates (`robonova1.json`).
