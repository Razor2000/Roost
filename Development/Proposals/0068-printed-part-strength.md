# 0068: Printed-part strength: whether a 3D-printed part will bend or crack under its load

| | |
|---|---|
| **Status** | Parked (2026-12-02) |
| **Opened** | 2026-11-26 |
| **Robots** | Any with printed parts (the Moveo and Thor arms; the RoboNova's add-ons; the spider) |
| **Area** | Simulation; the 3D models (OpenSCAD) |
| **Issue** | (none yet) |

**Parked** (the maintainer, 2026-12-02: the real robot first). What would bring it back: a step on a
real robot meeting the problem this simulates.

One of a set of simulations to help with building robots (0062 to 0074), written 2026-11-26.

## The problem

The arms are mostly printed, and the RoboNova's add-ons (the LCD backpack, sensor mounts) are printed
in OpenSCAD. Whether a printed part is strong enough is found by printing it and seeing if it cracks,
which costs hours of printing per try. Printed plastic is also weaker across its layers than along
them, so a part that's strong one way up is weak the other. The physics already knows the forces at
each joint; nothing turns them into "this bracket bends 2 mm" or "this arm link cracks at the bolt
hole".

## The idea

- **Pick a part and a moment:** a printed part from its OpenSCAD file, and the worst load on it (from
  the physics: the move where its joint works hardest, or 0066's payload at full stretch).
- **A finite-element check (FEA):** the part's shape cut into small pieces and the stress and bend
  worked out, with the plastic's numbers (PLA, PETG) and a weaker figure across the layers for the
  print direction chosen.
- **The answer as a picture:** the part coloured by stress, the weak spot ringed, how far it bends, and
  the safety margin; a second picture printed the other way up for comparison.
- **For the build log:** the picture goes in the part's README, as the wiring drawings do.

## Why it's worth it

Fewer wasted prints, and fewer parts that fail in use (a cracked arm link drops its load). It helps
anyone building their own version of a printed robot choose the plastic, the infill and the way up.

## What it would change

- **Shared or a robot's?** The FEA engine and its scripts shared (`Software/Simulation/`); each part's
  print settings next to its OpenSCAD file in the robot's folder.
- **A download:** FreeCAD with its FEM workbench and the CalculiX solver (both free, about 500 MB
  together; LGPL and GPL), or a smaller Python library (scikit-fem or similar, a few MB). Ask the
  maintainer before getting either; record the licence in [`THIRD-PARTY.md`](../../THIRD-PARTY.md).
  It must run on macOS and Linux too ([Platforms](../Platforms.md)).
- **Safety:** none new; a part judged too weak is a hazard for the arms.

## How we'd know it works

A test beam whose bend is known from the textbook formula. One real part (a Moveo link) checked and
then loaded on the bench to see if it bends where the picture says (the maintainer's). Simulated only
until then.

## Other ways

- **Print and test:** what's done now; still the final check.
- **Rules of thumb** (wall thickness, more infill): free, and often enough for small parts; could be a
  checklist before reaching for FEA.

## Open questions

- FreeCAD (complete, big) or a small Python library (light, more of our own code).
- Whether OpenSCAD's output (STL) is enough, or the parts need a solid format (STEP) first.
- The plastics' numbers across the layers: from published tests (with their licence) or a guess.

## Discussion

- 2026-11-26, Claude: written at the maintainer's request.
- 2026-12-02: parked by the maintainer with the rest of the set (0062 to 0074): the real robot first.
