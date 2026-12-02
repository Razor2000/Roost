# 0013. Route and find mode: reach the arena's points, then explore

**Date:** 2026-11-14 · **Status:** Accepted

## Context
On Course 1 (`Software/Mapping/arenas/arena_a.json`) the simulated robot mapped most of the
course but rarely went under the bench seat (the bridge) into the final section. The
explorer's job is to *map*: once it can see a section through a gap, it has no reason to walk
into it, and while exploring it never squeezes past obstacles.

## Options
1. **Doorway squeeze:** while exploring, squeeze through a narrow gap when a big stretch of
   unseen space lies behind it. Tried on arenas E, E+ and Course 1: a little more coverage and
   more runs through the bridge, but still rarely into the final section, and up to twice the
   bumps.
2. **A mode that follows the arena:** an arena may have a `route` (its sections in order) and a
   `finish`. The robot reaches those first (squeezing carefully where it must, as it does going
   home through the door), then explores what's left, then goes home.

## Decision
Option 2, as two modes beside **map mode**, used only when chosen (the Map tab's *Mode*;
`--mode route` or `--mode find` on the command line):
- **Route mode:** every point of the arena's `route`, in order.
- **Find mode:** only the arena's `finish`; the path there crosses unknown squares and is
  planned again after each move.

A point is skipped after 60 moves without getting closer (`ROUTE_PATIENCE`), so one far-off goal
works. Map mode is unchanged. The doorway squeeze stays as an option (`doorways=True`), off, as
with the trade-offs in Decision 0006.

## Consequences
- How each mode does is in the experiments' tables (`Software/Mapping/results/`), judged by
  Decision 0023.
- A route is drawn by a person: it says *where the course goes*, not where things are, so the
  robot still maps everything itself.
