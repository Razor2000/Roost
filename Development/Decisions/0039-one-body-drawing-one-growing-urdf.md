# 0039. A robot's body is one drawing, and its URDF grows from it

**Date:** 2026-11-24 · **Status:** Accepted (with proposals [0049](../Proposals/0049-a-new-robot-drawn-from-its-kind.md) and [0002](../Proposals/0002-add-a-robot-step-by-step.md))

## Context

Adding a robot (proposal 0002) needs a way to describe its body without writing JSON. Today a
robot's body is said in four places that can disagree: the probe's `wiring.json`, the
`joint_map.csv`, the URDF (the RoboNova's from its OpenSCAD model, `generate_urdf.py`) and, for
ROS, its frames. Most home robots come with no URDF and no CAD.

## Options

- **A form of questions, no drawing:** easy to build, poor for a body.
- **A 3D view to place the joints in:** truest, but much harder to build and to use.
- **A 2D drawing, `body.json` (chosen):** the kind's outline or the robot's photo, each part on it
  with its channel, parent, axis, range and link length. A front view, with a side view where
  pitch matters.
- **For the model:** a block URDF beside the real one (two models to keep in step), the real one
  replacing it (the drawing stops mattering once CAD exists), or **one URDF that grows (chosen)**.
- **For a variant:** add-ons drawn on the stock drawing (one drawing, crowded), its changes from
  the variant it was made from (nothing to drift, harder to read alone), or **its own drawing, a
  full copy (chosen)**.

## Decision

The maintainer: a robot's body is described once, in its `body.json`, and the wiring, the joint
map, the URDF and ROS's frames are made from it. The URDF's tree, axes and ranges always come from
the drawing. Each link starts as a block (the link lengths and masses) and has its block swapped for
a mesh when CAD gives one, part by part. The RoboNova's OpenSCAD model supplies its meshes this way
rather than making a URDF of its own. Every variant gets its own copy of the drawing, changed
where it differs. (Corrected 2026-11-24: this said a small add-on is drawn on the stock one, which wasn't
the maintainer's answer; every variant has its own drawing, a full copy.) Importing a URDF comes later.

## Consequences

- One place says what a robot's body is; the files made from it can't disagree.
- A new robot is simulated, balance-checked and in ROS on its first day, with guesses marked so.
- The RoboNova's URDF changes route: its drawing must give the URDF, wiring and joint map it has
  now, or the format isn't right yet.
- A 2D drawing can't say everything a 3D model can (an odd joint at an angle): watch for robots
  that don't fit, and the URDF import as their way in.
- A variant's own drawing is a copy: a fix to the stock robot's shared parts has to reach the
  variants' drawings too. `check_all.py` should catch a copy that has drifted.
