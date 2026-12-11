# 0058. Every robot has a link from stage 2

**Date:** 2026-12-11 · **Status:** Accepted (the maintainer, accepting proposal
[0109](../Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) with its answers)

## Context
Since proposal 0107 a robot that talks back does stages 2 to 4 over its link, yet the link's own test was at stage 8,
after six stages had relied on it. And every stage that uses the link kept a second list for a robot that can't talk
back (stages 2, 3, 4, 15 and 16), with programs and pages behind it (a show-me probe, a native power ramp, reading
beeps and the LCD) built or planned for no robot on the bench. Every robot here has a link or isn't at stage 2, but
for the RoboNova's Stock variant.

## Options
- Keep two lists a stage and the link tested at stage 8.
- Move the link test to stage 2 and drop stage 8 (17 stages).
- **Assume a link from stage 2: one list a stage, the link proved at stage 2 before anything moves, a variant with
  no link held at stage 2 until it's given one; stage 8 kept as the driving test (chosen).**

## Decision
From stage 2 on, every stage assumes the link stage 2 proved. Stage 1 needs none. A variant with no link is held
at stage 2 (not greyed), saying what would give it one; the RoboNova's Stock is held there, and the series films
stage 1 on Stock and carries on from stage 2 on Current. The work for a robot without a link (the RoboNova's 0076
and 0077, 0080's signs-only builds) is parked, not deleted. A changed link redoes stages 2 and 8. Stage 8 becomes
*Driven from the Control Room*, and times the stop in mid-move.

## Consequences
- Less to build, test and explain: one list a stage.
- A robot that can't be given a link can't get past stage 2 until this is reversed for it; what would bring the
  parked work back is a real robot like that.
- Stock, as sold, isn't taken past stage 1 on film.
- The stop's reach is measured in mid-move at stage 8, which nothing measured before; its Hazard Log line is the
  maintainer's.
