# 0003. A standard-library Python core, with robots described by profiles

**Date:** 2026-11-12 · **Status:** Accepted

## Context
The mapper and explorer have to run on the PC and in a browser, for robots other than the
RoboNova (a spider, a car, arms).

## Options
- Existing robot frameworks and libraries (ROS 2, numpy-based SLAM).
- **A small core in standard-library Python, with everything robot-specific in data.**

## Decision
`Software/Mapping/rnmap/`: standard library only, no file, screen or network access. Robots
are JSON **profiles** (moves with roles, command letters, sizes, noise): each robot's own in its
folder, the examples (car, hexapod, quadcopter) in `Software/Mapping/robots/`, all listed in
`robots/index.json`.

## Consequences
- Runs anywhere Python runs, including the Control Room in a browser via Pyodide (Decision 0007).
- Simpler than ROS 2, and less capable: real SLAM waits for ROS 2 (Decision 0008).
- Robot facts are never hard-coded in `rnmap`.
