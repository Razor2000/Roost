# 0045. A body change makes a new robot; a variant only adds parts; every command only for the channels a variant has

**Date:** 2026-11-28 · **Status:** Accepted (the maintainer's, with proposal [0078](../Proposals/0078-a-robot-is-its-moves.md)); partly reverses [0033](0033-variants-from-add-ons.md)

## Context
Decision 0033 made every change to a robot a variant, a `body` add-on included: SwivelHips on the
RoboNova was a variant, though it changes the joints every move drives, so its moves, model, builds
and simulator key are all different and it redoes every stage. A variant like that says little in
its notes. And the RoboNova's commands reach channels it hasn't got: library moves inherited from
Hitec's set ch 10 (the head), so the programs switch it on with no servo there.

## Options
- **Keep body changes as variants** (0033): one folder per physical robot, but a variant can be a
  whole new move set.
- **A body change is a new robot, made from the old one:** its own folder, moves, model and history,
  sharing the old robot's add-ons, documents and photos; a variant only adds parts.
- **Variants with their own move libraries:** a variant becomes a robot in all but name.

## Decision
A body change is a new robot, made from the old one (proposal 0078):

- **A robot is its body and its moves.** A joint the moves drive, added or removed, makes a new robot
  whose `robot.json` names the one it was made from; it shares that robot's `Addons/`, documents and
  photos, and carries over stages 1 and 2 (Switch on, Native program control), marked as from the old
  robot.
- **A variant only adds parts.** It may add channels for its own add-ons' moves (a grip, a head),
  never ones the shared moves need. The `body` add-on type splits into `joints` (refused in a variant)
  and `stronger` (the same joints, better parts).
- **A robot's channels are in its body drawing** (`body.json`, Decision 0039), never a second list;
  a variant's add-ons add theirs.
- **Every command only for the channels the variant has,** built in one Python module for every
  controller, behind the server and under Pyodide; the page only carries the bytes.

## Consequences
- Variants stay small, and a new body gets its own page, moves, model and history.
- No channel the variant hasn't got is switched on, so an unplanned servo stays limp: less risk
  (the Hazard Log's G1 gets the line about the dart trigger, ch 16).
- The RoboNova's programs are regenerated and its results go stale, scheduled not run (Decision 0019).
- To watch: jogging the probe through the server must still feel live on a phone under Pyodide; if
  it lags, the page keeps the variant's channel list and checks it there.
- Reversing it means folding robots made from another back into variants of it.
