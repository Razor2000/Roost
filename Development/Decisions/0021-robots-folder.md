# 0021. One repository for every home robot: shared engines, a folder per robot

**Date:** 2026-11-15 · **Status:** Accepted

## Context
The software is written for any robot (profiles, the mapper, the Control Room, the probe), and
the mission has three series: the RoboNova, two arms, a spider. The maintainer's robots sit
together in `D:\Robots`, beside other people's downloads and private folders.

## Options
- One repository per robot, copying the shared software into each: simple, but every fix
  made several times.
- **One repository at `D:\Robots`**, the shared software in `Software/` and a folder per robot,
  each robot's specifics found through a manifest.

## Decision
`D:\Robots` is the repository. Shared engines in `Software/` (mapping, the Control Room and its
pages, programming, arms, physics, URDF generator and viewer, simulation player) read a robot's
specifics through its **`robot.json`** (`Software/robots.py`): profile, model, URDF, moves,
builds, joint map, standing pose, servo and physics settings. Each robot's folder (where it
sits: Decision 0026) holds everything about it, its own software in folders named like the
engines'. **Profiles live with their robots**; `Software/Mapping/robots/index.json` lists them
all (`profiles.py`). The project's mission, overview video, timeline and course clips are at the
top. `.gitignore` is an **allow-list**, because `D:\Robots` also holds downloads, tools and
private folders.

## Consequences
- A new robot needs a folder and a `robot.json`, not a copy of the software.
- Engines never hard-code a robot's path: they go through `robot.json` (`CLAUDE.md`).
- Still the RoboNova's own: the roboBASIC move tools and the static balance check
  (`Humanoid/RoboNova1/Software/Simulation/moves/`), to be shared when an arm needs them.
- A new top-level folder stays private until added to `.gitignore`'s allow-list.
