# 0046. The simulation runs a variant's fit, worked out from its add-ons; the simulator's keys go

**Date:** 2026-11-29 · **Status:** Accepted (the maintainer's, with proposal [0091](../Proposals/0091-the-simulation-built-from-the-add-ons.md)); replaces [0025](0025-stages-and-simulator-keys.md)'s "the simulator keeps its own keys", changes [0014](0014-robot-builds.md) and [0033](0033-variants-from-add-ons.md); keeps [0044](0044-results-go-stale-with-their-variants-add-ons.md)

## Context
The simulator had its own list of sensor fits, one per key ("4": a front sonar; "6": an IR head on a pan
servo and a compass), and each variant named the key that stood for it in its `variants.json` ("sim").
Two lists of what a robot carries, kept in step by hand: a variant's add-ons could change while its key
didn't (Decision 0044 made such results go stale, but they couldn't change with it), settings (a sonar
turned 30°) couldn't be simulated at all, and every new sensor needed a key and code.

## Options
- **Keep the keys** (0025): the saved runs' fingerprints keep working, but the two lists drift.
- **Keep the keys, check them against the add-ons:** catches the worst drift, still can't simulate a
  setting or a new sensor without code.
- **Work the simulation out from the add-ons:** each add-on says how it's simulated, the sensor models
  are one shared file, and a run is a variant's fit.

## Decision
The simulation is worked out from each variant's add-ons (proposal 0091):

- **The sensor models are one shared file** (`Software/sensors.json`), keyed by the part (a MaxSonar-EZ1,
  an LD06), with its beam, range, noise and reading time; an add-on's `"simulate"` names its part.
- **A variant's fit** (`Software/Mapping/rnmap/fit.py`) is every sensor with its model, direction and
  height (its mount's share of the robot's height, a set height winning), its heading sensor, its
  position fix and the robot's own move set (0078: never a variant's).
- **A run is a variant's fit,** or a "what if" an experiment names by its add-ons; runs are cached by
  fit, and a results table has one row per variant. The page reads the fits from a generated file
  (`Software/Mapping/fits.json`), so the hosted copy's demo robot runs them too.
- **The keys go:** the simulator's `STAGES`, `sim-stages.json` and each variant's `"sim"`; the old extras
  are the generic add-ons' settings (UWB, beacons and a camera: `position`; a laser on a pan servo:
  `scanner`; two angled sonars: `distance`).

- **The physics takes a variant's weights from its add-ons, and the builds go** (proposal 0091 step 4, 2026-11-29;
  this replaces [0014](0014-robot-builds.md)): `builds.json` and each variant's `"build"` are gone. A variant's
  weights are its fitted add-ons' (`Software/Simulation/physics/weights.py`: an add-on's `mass_g` at its `at`, else at
  its mount's place in the robot's `mounts_at`, less what the model already weighs, `model_includes`). A move says what
  it needs (what an add-on gives, never an add-on's id) and which floor contacts it uses, with the move; the move
  library's `"variants"` (in place of `"builds"`) say, for each variant of the robot, whether it can do the move, why
  not, what to watch for, and the balance check with its weight. `physics.py`, `matrix.py` and the results are by
  variant, and a physics cell's fingerprint is the variant's add-on list, its weights and whether it can do the move.
  Only the variants are checked: the old ladder of builds no variant has went with the list.

## Consequences
- One list of what a robot carries: change a variant's add-ons, or a setting, and its runs follow.
- Every saved result was worked out again once (scheduled, Decision 0019); before that, each old key's
  add-ons were run as a fit and mapped exactly as the key had, seed for seed (`test_fit.py`, 2026-11-28).
- A sensing add-on without a model is named by `check_all.py`, not silently dropped.
- The Control Room's "Your own stage" went with the keys, until a what-if form (phase 5) brings it back.
- Reversing it means a key per sensor set again, and variants naming one.
