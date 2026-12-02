# 0040. A new robot starts with its stock variant only

**Date:** 2026-11-24 · **Status:** Accepted (with proposal [0049](../Proposals/0049-a-new-robot-drawn-from-its-kind.md)); partly replaces [0036](0036-few-variants-per-robot.md); its demo robots' four are three since [0043](0043-three-variants-for-a-demo-robot-stock-for-a-real-one.md)

## Context

Decision 0036 gave every robot but the RoboNova four variants: stock, then simple, middle and
good, made from the generic add-ons. Adding a robot from its kind's demo robot (proposals 0002 and
0049, `Software/addrobot.py`) had to choose what a new robot starts with. The demo robots have all
four; a new robot's real add-ons aren't known when it's added.

## Options

- **All four, copied from the demo robot:** follows 0036; each variant's generic add-ons show as
  "part not chosen yet" until real parts are picked. But it starts a robot with three plans nobody
  has made, each with its notes on every stage.
- **Stock only (chosen):** the robot as it is. A variant is added when a real add-on is, on its
  project page (＋ in the Variants page, proposal 0052).

## Decision

The maintainer: a new robot starts with its **stock variant only**, its notes on every stage
keeping how the demo robot does each one, with no status. 0036 still holds for the robots it
named (the RoboNova's four; the arms', the Baja King's and the demo robots' four); it no longer
says what a robot added later starts with.

## Consequences

- A new robot's project page shows only what it is; its variants grow with its real add-ons.
- The demo robots keep their four, so a new robot's owner can still see what simple, middle and
  good would be, on the demo robot of its kind.
- Nothing checks that a robot has four variants, so nothing else changes.
- 2026-11-28, the maintainer: a real robot is built from **a specific variant of a specific example**
  (usually its stock). `Software/addrobot.py` takes `"from"` (which demo robot) and `"variant"` (which
  of its variants, stock if left out): that variant becomes the new robot's stock, with its add-ons
  and drawing; the demo's other variants still aren't copied.
