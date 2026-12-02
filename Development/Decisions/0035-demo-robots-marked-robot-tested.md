# 0035. The demo robots are marked robot-tested

**Date:** 2026-11-21 · **Status:** Accepted

## Context
The demo robots (`"example": true`: `Humanoid/Example-Humanoid/`, `Car/Example-Car/`,
`Hexapod/Example-Spider/`, `Flying/Example-Quadcopter/`, `Arm/Example-Arm/`) aren't real robots.
On the Roost they showed "Stage 1 of 15: Bring-up" and a grey dot, as if nothing about them could
be used yet. The maintainer wants them to read as ready to use straight away.

## Options
- **Mark every stage of every demo variant robot-tested**, with a date and a note saying it's a demo.
- Keep the status words for real robots only, and give demo robots a "Ready to use" badge instead.

## Decision
The first (the maintainer, 2026-11-21). Every stage note in a demo robot's `variants.json` is
`robot-tested`, dated 2026-11-21, with the note "Demo robot: ... it has never run on a real robot".

## Consequences
- **An exception to the status words** (`../Glossary.md`, `../Testing.md`, `CLAUDE.md`): for a demo
  robot, robot-tested means "ready to use as a demo", not "run on a robot". For every real robot it
  still means the maintainer ran it there.
- The demo variants' earlier statuses (some Map stages simulated) are replaced; the simulated
  numbers are still in the generated tables (`Software/Mapping/results/`).
- A new demo variant, or a new stage, needs the same note added by hand.
- To reverse: put back each demo stage's earlier status from git, and write a record that
  supersedes this one.
