# 0044. Saved results also go out of date when the add-ons of the variants they stand for change

**Date:** 2026-11-28 · **Status:** Accepted (the maintainer's, in a working session); adds to [0031](0031-freshness-by-section.md)

## Context
Each saved simulation result (an experiment's or arena's table, the physics cells, the player's
data) records what it was made from, so the freshness check can say when it's out of date
(Decision 0031: only what it reads). A result is about a variant through a key: the simulator key
(`"sim"`) or the move library's build (`"build"`) that stands for it. The simulator and the physics
read those keys, never the variant's add-on list. So when the RoboNova's IR receiver was added to
Stock's add-ons (2026-11-28), nothing went out of date, and the results went on describing Stock as
if nothing had changed. The maintainer: a variant's simulation should go stale when its add-ons do.

## Options
- **Only what's read (as before).** Exact about what changes the numbers, but a variant's add-ons
  can change without anyone checking that its key still stands for it.
- **The variant's add-ons count too.** Each result also records the add-on lists of the variants
  its key stands for; changing one makes those results out of date, though running them again may
  give the same numbers. The person then looks again at whether the key still fits the variant.
- **Make the simulator read the add-ons.** The right end point (proposals 0046, 0087), but a large
  piece of work; until then the key stands in for them.

## Decision
The variant's add-ons count too. `robots.Robot.addon_sections()` names them
(`Humanoid/RoboNova1/variants.json#variants.stock.addons`, a dotted section of the file,
`Software/fingerprint.py`), for the variants with a given simulator key or build, an empty list
included so a first add-on counts:

- **Experiments and arena tables:** each row's fingerprint includes the add-ons of the robot's
  variants with that row's simulator key (`batch.row_fingerprint`, `batch.stands_for`), and they're
  saved in what the table was made from, so the reason names them ("RoboNova1 stock's add-ons changed").
- **Physics cells:** each build's cells include the add-ons of the variants with that build
  (`cells.stands`); the rest of a cell's fingerprint leaves them out, so only that build's cells go out of date.
- **The player's data:** its sources list the add-ons of the variants its courses' keys stand for.

## Consequences
- Changing a variant's add-ons marks its results out of date, and the freshness check says whose
  add-ons changed. Running them again is scheduled, as always (Decision 0019).
- **The experiments' runs are cached by what the simulator reads,** so bringing a table back up to
  date after an add-on change computes nothing: the rows are rewritten from the cache in seconds.
  The physics has no such cache: a build's cells are run again.
- The change itself made every table, the physics and the player's data out of date once
  (2026-11-28), since none had recorded the add-ons before.
- To watch: a result that stands for variants some other way than `"sim"` or `"build"` must name
  their add-ons too.
- Reversing it means dropping the add-on sections from the fingerprints, which makes everything
  out of date once again.
