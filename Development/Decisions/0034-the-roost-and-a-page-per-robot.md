# 0034. The Control Room opens on the Roost, then a page per robot; no robot, stage or arena picker in the top bar

**Date:** 2026-11-21 · **Status:** Accepted (with proposal 0047)

## Context
The Control Room was laid out around the top bar's pickers (robot, link, arena, stage), with one
set of tabs for every robot and stage (Decision 0007; proposal 0037's Home). Nothing showed one
robot's project in one place, the project's own pages sat among the robot's, the arena picker was
on every page though only the Map used it, and filming was a tab apart from the step it filmed.
Proposal 0045 would have kept the pickers, reordered.

## Options
1. **Keep the pickers and tabs** (0045: robot, stage, then Real or Simulated).
2. **Three levels:** the Roost (every robot), a project page per robot (one variant, its track,
   each step's actions), and the function pages under it.

## Decision
Option 2 (the maintainer's, proposal 0047).

- **The top bar:** the logo (to the project on GitHub), ⌂ (the Roost), the project's links
  (Experiments, Timeline, Machine, API, Site map, Glossary), and a **Sim | Real** switch for the
  robot whose page is open. No robot, stage, link or arena picker. A demo robot is never Real; on
  the hosted copy Real is shown off with the reason.
- **The Roost** (Home): each robot a box that wraps to the width, an empty box to add one, the demo
  robots in a row at the bottom.
- **A robot's project page:** its variants, its track with now and the next steps; each step a
  list of **actions** (data in `Software/stages.json`, filled from the variant's notes), each
  opening a page, with Sim and Real buttons and **Film this step**; its status changed behind a ✎.
- **Function pages** (Connect, Probe, Direct control, Program, Map with its arena picker, Move
  library, Simulation) only under a robot, their address carrying it.
- **The Film tab goes**: filming starts from a step.

## Consequences
- The mission comes first: pick a robot, see where it is and what's next, do it, real or simulated.
- Switching robot means going back to the Roost.
- Every tab's address changes (`#map` becomes `#robot/<Kind>/<Name>/map`); old ones still open a page.
- `Product/Site-Map.md`, `Product/Features.md` and the Control Room README are rewritten when it's built.
- Proposal 0045 is replaced; its Sim/Real switch and "a demo robot is never Real" carry over.
