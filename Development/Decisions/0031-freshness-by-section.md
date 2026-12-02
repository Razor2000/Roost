# 0031. Saved results fingerprint only the `robot.json` sections they read

**Date:** 2026-11-19 · **Status:** Accepted (with proposal 0001)

## Context
Each saved result (the simulation experiments, the physics runs, the player's data) records a
fingerprint of the code and data it was made from (`Software/fingerprint.py`,
`Software/Mapping/freshness.py`). A robot's `robot.json` is fingerprinted whole, so editing
anything in it, a warning, a note, a programming setting, marks every result out of date and
queues thousands of runs again (Decision 0019). To avoid that, facts that change often were kept
out of `robot.json` only for freshness's sake (the RoboNova's wiring, its stages). Proposal 0001
makes `robot.json` the front door to a robot, holding the path to every other file, so it will
change more often than before.

## Options
- **Whole-file fingerprints, and split out anything that changes often.** The simplest rule, and
  nothing can be missed; but files are split for freshness rather than for their job, and every
  new setting is a question of which file it's safe in.
- **Fingerprint only the sections a result reads.** Each kind of result names the `robot.json`
  sections it reads (`servo`, `physics`, `electrics`, `standard_pose`, ...) and hashes only those.
  Editing anything else marks nothing out of date. The risk: code that starts reading a new
  section without naming it would leave results looking current when they aren't.
- **Track every value read at run time.** Exact, but needs every reader wrapped, and is hard to
  explain to someone learning from the code.

## Decision
Fingerprint only the sections a result reads. Each result records the sections it fingerprinted
(so `freshness.py` can say which section made it stale), and the list of sections lives beside
the code that reads them.

## Consequences
- Editing a note, a warning or anything no result reads costs no reruns; files are split by job
  (proposal 0001), not by freshness.
- The change itself re-fingerprints every saved result once. It goes in before the queue is first
  started (proposal 0003), so everything is run again once, not twice.
- To watch: a reader that uses a section it doesn't list. A test should read each engine's robot data
  through a recorder and fail if it touches a section not in its list.
- Reversing it means going back to whole-file fingerprints, which again re-fingerprints every
  result once.
- **Added to by [0044](0044-results-go-stale-with-their-variants-add-ons.md)** (2026-11-28): results also record the
  add-ons of the variants they stand for, though nothing reads them, and a section can be a dotted path.
