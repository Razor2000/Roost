# 0024. Every experiment uses 800 moves, so the Everything run covers them all

**Date:** 2026-11-17 · **Status:** Accepted

## Context
Every experiment's runs share one cache, keyed by a fingerprint that includes the move limit.
Everything (the **+ Everything** button: every robot's every variant, proposal 0079; before
2026-11-27 the every-arena-every-robot-every-stage experiment) uses 800 moves. The move limit isn't just a cutoff: the battery's sag scales with moves / limit
(`rnmap/sim.py`), so a 400-move run is a different run from the first 400 moves of an 800-move
one. An experiment with another limit is never covered by Everything and always needs its own
run.

## Options
1. **Let each experiment choose its limit.** Flexible, but each needs separate runs.
2. **One limit, 800, for every experiment.** Everything covers every other experiment; with
   `batch.refresh_covered` their tables are rewritten from the cache, in seconds.
3. **Let Everything run each limit in use.** Covers them all but runs the biggest experiment
   two or three times over.

## Decision
Option 2: all experiments use `"max_moves": 800` (the tests' `smoke` excepted). After any full
run, `batch.py` rewrites every other experiment whose runs are all in the cache and whose table
isn't up to date.

## Consequences
- One Everything run brings every experiment's table up to date.
- A new experiment with another limit works but isn't covered by Everything.
