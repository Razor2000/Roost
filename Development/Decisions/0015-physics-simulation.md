# 0015. A physics simulation, calibrated on moves known to work

**Date:** 2026-11-14 · **Status:** Accepted

## Context
The balance check is static and can't follow moves on the floor, so a new get-up couldn't be
checked before trying it on the robot, and the add-ons' effect on dynamic moves was unknown.

## Decision
MuJoCo (Apache-2.0), on the same URDF (`Software/Simulation/physics/`). Servos: 0.98 N·m,
gearbox inertia, the servo's real range, and a loaded speed of 2/3 of the no-load rule,
calibrated so that moves known to work on real RoboNovas stay up. `test_physics.py` keeps it
agreeing with those; `matrix.py` runs every move on every build (Decision 0014), scheduled from
the Experiments tab. (2026-11-27, the maintainer: what the moves do is a result, not a test of the
software, so it left `test_physics.py` and `check_all.py`; the Experiments tab's + Move check works
it out for each variant, and the physics results show it. A change to the physics marks those
results out of date, so a broken calibration shows there after the rerun, not in the check.
Proposal 0079.)

## Consequences
- A sideways roll-over get-up was searched for and dropped; `backward_standup` works with the
  LCD backpack on, so the backpack rules out the tumbles, not every back move.
- The URDF's joint limits are round the model's zero: the generator should use the servo's range.
- Results are estimates (masses, friction, loaded speed): first tries on the robot stay held,
  on a mat. Re-calibrate `LOADED` from the calibration film.
