# 0002: Adding a new robot, step by step

| | |
|---|---|
| **Status** | Accepted (with 0049, which is its page and holds the work; then the plane) |
| **Opened** | 2026-11-19 (moved here from `NEXT-STEPS.md`, "To decide") |
| **Robots** | Any; first the car, the arms and the quadcopter example, then a plane from scratch |
| **Area** | Control Room (the robot ✎, Probe), a script, or both |
| **Issue** | (none yet) |

## The problem

Getting a new robot into the software today means knowing which files to write and what goes in
each. Only someone who knows the project can do it.

## The idea

A guided path from nothing to a robot the engines can use: questions in a logical order (kind,
controller and how it's talked to, servos or motors and their channels, sensors, size and
weight), until an automated process can do the rest: its folder and `robot.json`, the profile
and its basic moves, a URDF, the joint map, the standing pose and first moves, then the balance
check and physics.

**In phases:** first on robots that have some of it (the car, the arms, the quadcopter
example), then **from scratch: a plane**, as the test that it really works alone.

## Why it's worth it

It is the mission's promise made real: any robot, described once, in the same software
(`../../Mission/README.md`).

## What it would change

- Writes the configuration agreed in [0001](0001-one-robot-configuration.md).
- New pages or steps in the Control Room (and so `../../Product/Site-Map.md`).

**Agreed (2026-11-19):**
- **It lives in the Control Room, with a script beneath:** a step-by-step **Add a robot** page,
  opened from the Roost's ＋ box, that calls one script to write the folder; the robot ✎ gets
  the same drawing to change a robot later ([0049](0049-a-new-robot-drawn-from-its-kind.md)
  overrules the first idea, a page in the robot ✎ beside Probe). The script also runs on its
  own, for the tests and the command line.
- **A new robot starts from its kind's example** (proposal 0001: the examples become robot
  folders): the example is copied, stages file included, and the guide changes what differs. A
  new kind starts from the nearest one.
- **The stages come first** (proposal 0037): a robot folder without a stages file isn't a
  robot, so the guide writes its notes on the shared stages before the rest.
- **Measured facts** (the probe's findings, calibration) arrive through the **Accept** step
  ([0042](0042-probe-findings-and-accept.md), moved there from 0001), never typed.

## Open questions

None left.

- ~~Which facts are typed and which are worked out?~~ Answered by 0049's table, *What must be
  defined, and what's inherited*: name, kind, size, the controller and the channels (or the
  probe finds them) are given; the rest is the demo robot's guess until a stage measures it
  (the maintainer, 2026-11-24).

## Discussion

- 2026-11-19: opened from `NEXT-STEPS.md`.
- 2026-11-19, the maintainer: in the Control Room with a script beneath; a new robot starts
  from its kind's example.
- 2026-11-19: 0001 (accepted) answers the open question for measured facts; 0037 (accepted)
  means a new robot's stage notes are written first, on the shared stages. Still Discussing.
- 2026-11-24: the page itself, and what's typed, inherited or measured, proposed in
  [0049](0049-a-new-robot-drawn-from-its-kind.md) (a body diagram drawn from the kind's demo robot).
- 2026-11-24: 0049 is newer, so it overrules this one where they differ: the page opens from the
  Roost's ＋ box, not the robot ✎. The Accept step is 0042's, not 0001's.
- 2026-11-24, the maintainer: **Accepted**, with 0049. Its steps are 0049's **The work**; the last
  phase, a plane from scratch, follows them.
