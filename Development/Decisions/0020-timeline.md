# 0020. A timeline built from the project, with the maintainer's word final

**Date:** 2026-11-15 · **Status:** Accepted

## Context
The series is a story told on film: the robot built up stage by stage, and software that grows
because things get harder (more simulation, simulations too slow, then a queue). The maintainer
wants a timeline of both that can be overridden by hand.

## Options
- Write it by hand only: always right, soon out of date.
- Generate it only (decisions, builds, git): current, but wrong where the files are, and no
  way to say *why*.
- **Generate it, and let a hand-edited file win over everything.**

## Decision
`Development/Timeline/make_timeline.py` gathers the decisions, the builds ladder and the code's
size (measured each run, kept by day), then applies `timeline.json`: entries by hand, each
build's status, overrides of any field by id (or hide), and any day's numbers. It writes
`Timeline.md` and `timeline-built.json` for the Control Room's Timeline tab, which shows every
entry's id and what was overridden.

## Consequences
- Adding a decision adds it to the timeline at the next run; the *why* is added by hand.
- Code size before the first commit is an estimate, marked as one.
- Robot build statuses are only ever set by hand: nothing marks a build robot-tested for you.
