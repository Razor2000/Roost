# 0017. Heights in the simulator ("2.5D"), and what the robot can't see

**Date:** 2026-11-14 · **Status:** Accepted

## Context
A flat simulator lets the RoboNova's head pass through the bench seat in the 3D fly-through,
and gives a quadcopter's flying height no meaning. The options: a clash warning in the 3D view
only; heights in the simulator; real 3D maps (ROS 2, stage 13); exact clearances in the physics
simulation.

## Decision
Heights in the simulator, plus the warning in the 3D view.
- **Arenas:** every obstacle has a height band: walls (`wall_height` / `wall_heights`), blocks
  (`box_heights`; arenas without heights block at every height), a bridge from its `clear_m` to
  its `height`, cables a low strip (1.5 cm).
- **Robot profiles:** `height_m`, `step_m` (what it walks over), `sensor_height_m` (per sensor
  kit), `flight_m` (a flying robot's height); a `jump` move's `clears_m`.
- **Collisions** only where the height bands overlap; **a sensor sees only what's at its height**
  (a sonar's cone spreads up and down by its half-angle, so it sees low things further away).
  The map stays flat, at the sensor's height, as the real robot's is.
- **A bump is remembered:** the cell it bumped into can't be cleared by a sensor looking over it.

## Consequences
- **The RoboNova's sensors (17-32 cm up) don't see Course 1's low blocks** (10-20 cm) and walk
  into them: it needs a low sensor for courses like this (Decision 0018). The results are
  not yet re-run: the simulations by stage it came from were removed on 2026-11-27 (proposal 0079); they're redone by variant, so this needs a RoboNova variant with the low sensors.
- A flying quadcopter (20-28 cm up) passes over the low blocks and under the bench seat
  (40 cm gap, 45 cm to its top, measured), as does the RoboNova (31 cm).
- A forward jump (`jump_forward`, key J) is in the library and the profile, manual only: in the
  physics simulation every real jump falls
  (`Humanoid/RoboNova1/Software/Simulation/physics/search_jump.py`).
