# 0041. The Model tab shows what the link says, told and read

**Date:** 2026-11-24 · **Status:** Accepted (with proposal [0054](../Proposals/0054-a-model-page-for-every-robot.md))

## Context

Proposal 0054 brings back a page under every robot that draws it (its body drawing, then its URDF)
and moves it as the robot is told to. Three choices in it could be wanted the other way later:
what the tab is called, what it shows of a program running on the controller, and whether a
robot's reported servo positions are drawn.

## Options

- **The tab's name:** Simulation (as it was), or **Model (chosen)**: on Real it shows the robot's
  commands, not a simulation.
- **A program's moves:** guessed from its source and drawn as a guess, or **only what the link
  reports (chosen)**: a guess could look like the robot's real state.
- **Reported positions:** later, as a step of their own, or **drawn from the start (chosen)**, the
  read pose solid beside the faint told pose.
- **When a simulation is good:** each robot's own tolerance in its notes, or **numbers in stage
  7's test (chosen)**, shared by every robot (per kind where kinds differ).
- **Which numbers** (2026-11-25): fixed per kind; measured first, none until the RoboNova has done
  it; or **inside the range of 30 simulated runs of the same script, with per-kind numbers capping
  how wide that range may be (chosen)**.

## Decision

The maintainer: the tab is **Model**, in the Simulation tab's place; it draws only what the link
reports (what was sent, and what the robot reads back where it can), never a guess; its list of
steps, **Sim readiness**, ends at stage 7, whose test says in numbers how close counts as matching.

## Consequences

- A program that runs on the controller shows as running, with only the moves it reports.
- The read pose is the only measurement on the page; the told pose is labelled "told, not measured".
- Stage 7's test in `Software/stages.json` gains numbers (its `"match"`), so every robot's stage 7 is
  judged the same way: a real run inside the range of 30 simulated runs (where it ended, heading, time),
  each joint within a few degrees of told, the range itself capped per kind (a humanoid's: 15% of the
  distance and 0.15 m, 15°, 10%, 5°). To be checked against the RoboNova's first real stage 7.
