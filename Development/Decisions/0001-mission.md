# 0001. The project is a filmed mission: one set of software for every home robot, RoboNova first

**Date:** 2026-11-11 · **Status:** Accepted

## Context
The maintainer has several home robots (a 2009 RoboNova-1 with their own add-ons, two robot
arms, a car, more to come) and wants one way to control them all, with something to show at
each step.

## Options
- Restore and document each robot on its own.
- A challenge for one robot: get a stock RoboNova to run an obstacle course, then map an
  unknown space.
- **One set of software for every robot, shown on film robot by robot**, starting with the
  RoboNova taken back to stock and built up until standard robot software (ROS 2) can take over.

## Decision
The last: Roost. The RoboNova is series 1, rebuilt stage by stage (stages 1-14, Decision 0025),
filmed from "falls over" to "maps the room", handing over to ROS 2 at stage 13. Series 2 is
the two robot arms; series 3 is any robot, ending in a spider build.

## Consequences
- Every feature is judged by whether it moves a robot to its next stage, and works for a stock
  robot first (`Humanoid/RoboNova1/Mission/README.md`).
- The tools must work for robots other than the RoboNova (Decision 0003).
- Filming is part of the work: `Mission/Filming.md`, `Software/Control-Room/Robot-Camera/`,
  `Mission/Overview-Video/`.
