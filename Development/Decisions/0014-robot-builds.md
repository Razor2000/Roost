# 0014. Robot builds: which moves suit which add-ons

**Date:** 2026-11-14 · **Status:** Accepted; partly replaced by [0033](0033-variants-from-add-ons.md); replaced by [0046](0046-the-simulation-runs-a-variants-fit.md) (the builds went with `builds.json`, 2026-11-29)

## Context
Add-ons change what the robot can safely do. The LCD backpack can't be lain on, the dart
launcher can't be landed on, SwivelHips adds turns, a head pan servo on a spare channel gets
re-centred by some moves, and every add-on moves the centre of mass.

## Decision
`Humanoid/RoboNova1/Software/Simulation/moves/builds.json` names the add-ons (channels, weight
and where it sits, the floor contacts each one blocks) and the **builds**: which add-ons are
fitted at once, named for the stage that adds them (stock, 8a, 8b, 8, 9, 10, 10low, 12,
12 + dart launcher; Decision 0025), plus the robot as found. `build_library.py` gives every
move `requires`, `contacts`, and for every build: valid or not, why, warnings, and the balance
check redone with that build's weight. The Control Room's Move library filters by build.
Contacts and requirements are listed by hand; the weight effects are computed.

## Consequences
- `check_all.py` reports how many moves are valid on each build.
- The dart trigger (ch 16) is set only by `dart_load` and `dart_fire`, and checked (Decision 0012).
- Masses are estimates until each add-on is weighed; adding an add-on or a build is an edit to
  `builds.json` and a rebuild.
