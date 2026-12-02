# 0006. The explorer stays simple without a scanning sensor (stages 7-9); look-around optional

**Date:** 2026-11-12 · **Status:** Accepted

## Context
Without a scanning sensor (stages 7-9: touch, a front distance sensor, then power and turning)
the simulated robot often runs out of moves before finishing. Three changes were tried:
choosing targets with turning counted in; allowing steps along the planned path; a
look-around sweep.

## Options
Adopt any of them, all of them, or none.

## Decision
None by default: each traded one score for another (coverage against bumps against return
error), because the real limit is heading drift from slipping turns. The look-around sweep is
an option (`--look 30`, the Map tab's *Look-around*): it halves bumps, which matters for a
robot that can fall.

## Consequences
- The fix for stages 7-9 is hardware: a scanning sensor and a heading sensor (stage 10).
- Revisit with real turn measurements from the calibration film.
