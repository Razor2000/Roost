# 0028. The Control Room: one name, its pages in its folder; three modes; a folder for every kind

**Date:** 2026-11-19 · **Status:** Accepted

## Context
Every tool and idea should have one name in the docs, on screen and on disk
(`Development/Glossary.md`). The browser app has its own pages (the probe and the camera page,
browser-only), and it uses engines that also run without a browser. "Course" already means the
real obstacle course and the three levels of `Mission/Courses.md`. The profiles name kinds of
robot (`hexapod`) that need a folder before their first robot arrives.

## Options
- **Folders:** every engine the Control Room uses inside its folder (one place, but the mapper,
  simulation, programming and arm engines also run from the command line, the tests and the
  experiments queue), or **only its browser-only pages inside**, the engines beside it.
- **Names inside the code:** keep the old ones where the code is part of a saved result's
  fingerprint (so nothing needs running again), or **one name inside and out**, and run the
  simulations again.
- **Kinds:** a kind folder when its first robot arrives, or **one now for every kind the
  profiles name**.

## Decision
- **The Robot Control Room**, called the Control Room everywhere, is `Software/Control-Room/`
  with its pages inside: `Robot-Probe/` and `Robot-Camera/`. The engines stay in `Software/`.
  Its tabs: Connection, Probe, Direct control, Program, Map, Film, Simulation, Move library,
  Experiments, Timeline. On the PC it starts with `Start-Control-Room.bat`.
- **Three modes:** map, route and find mode (Decision 0013): the Map tab's *Mode*, `--mode` on
  the command line, the explorer's `"route"` phase.
- **A folder for every kind:** `Humanoid/`, `Arm/`, `Car/`, `Hexapod/` (with `Hexapod/Spider/`
  waiting for series 3) and `Flying/`.

## Consequences
- The code uses the names shown: the Probe tab's key is `probe`, the modes are `--mode` and
  `mode`, `rnmap.explorer.goal_points`. Only the simulator's stage keys and the build keys stay
  the code's own (Decision 0025, `Development/Glossary.md`).
- The simulator's code changed, so every saved experiment and physics result was run again.
