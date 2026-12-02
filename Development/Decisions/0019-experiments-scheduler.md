# 0019. Simulation experiments, scheduled by anyone, started by the maintainer

**Date:** 2026-11-15 · **Status:** Accepted

## Context
Comparing stages, sensors and robots on a course means hundreds of simulator runs. Run one by
one from a chat they take a large part of a working session, mostly waiting, and each
comparison counts "reached the end" its own way, so the docs disagree.

## Options
- Run them by hand: simple, slow, inconsistent.
- A scheduler that runs on its own (a timer, or an AI assistant starting it): fastest, but the
  PC works when the maintainer isn't expecting it.
- **A queue that waits for the maintainer:** anyone schedules; one person presses Start.

## Decision
`Software/Mapping/batch.py`: an **experiment** is a JSON file (arenas × robots × stages × modes
× seeds); runs go in parallel on all but one core; each run's result is cached by a fingerprint
of its inputs and the simulator's code, so only what changed is computed again; results are a
Markdown table and JSON in `Software/Mapping/results/`, with one rule for "done" (Decision
0023). A **queue** (`out/batch/queue.json`) records who scheduled what and why; **nothing runs
until the maintainer presses Start** on the Control Room's Experiments tab (or runs
`batch.py start`). Stop after the current experiment, or at once; the stop request is its own
file so the runner's progress never overwrites it. Only experiments in `experiments/` can be
scheduled from the page.

## Consequences
- An AI assistant schedules and reads the tables; the maintainer decides when the PC is busy.
- Results are reproducible and quoted from one place; a changed simulator recomputes them.
- The cache and queue are local (`out/`, kept out of git); the tables in `results/` are kept.
- The Experiments tab needs `serve.py`: a hosted copy can show tables but not run them.
