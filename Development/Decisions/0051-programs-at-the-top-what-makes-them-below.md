# 0051. A robot's programs at the top of its folder, one folder per variant; what makes them below

**Date:** 2026-12-02 · **Status:** Accepted (by the maintainer 2026-12-02; with proposal [0060](../Proposals/0060-programs-one-folder-deep.md), which the maintainer accepted 2026-12-01, its layout approved 2026-12-02); touches [0026](0026-kind-folders-third-party-private.md), [0028](0028-control-room-name-and-folder.md)

## Context
The RoboNova's programs (what you download onto it) were three folders deep (`Software/roboBasic/`),
beside their templates, move lists, `.obj` files, the 2009 programs and the scripts that make them,
and its probe program was in another folder (`Software/Robot-Probe/`). Someone opening a program in
roboBASIC had to know both places and pick from about 40 files. Each variant can need different
programs (one without a link can't run the probe), and proposal 0096 will make each variant's from
its own channels.

## Options
- **Programs at the top of the robot's folder, no `Programs/`:** one click less, but about ten
  `.bas` and `.obj` files beside `robot.json` and the READMEs (the maintainer, 2026-11-26: no).
- **Leave the folders, rely on the Program tab:** hides the depth in the Control Room only, not in
  roboBASIC's Open dialog, on GitHub or in the guide.
- **One `Programs/` folder for the robot:** one place, but every variant's programs mixed.
- **`Programs/<variant>/` at the top; what makes them stays under `Software/`.**

## Decision
`Programs/<variant>/` at the top of each robot's folder (`robot.json` `"paths": "programs"`), by the
variant's id (`stock`, `current`), holding only what's downloaded for that variant under its present
name, with whatever its tool makes beside it (roboBASIC's `.obj`, out of git). Every variant's is in
git (proposal 0096). Nothing in it is edited by hand: the robot's regenerate script writes each
variant's folder (`robot.json` `"programming": {"for_variants"}` says which programs each gets; a
hand-written one is kept with the sources and copied in). Templates, move lists and scripts stay in
`Software/` (`"programming": {"sources"}`). A program whose tool needs a folder of its own name (an
Arduino sketch) gets one inside the variant's folder: the one exception. The rest of the RoboNova's
folder was flattened at the same time: `Simulation/` and its profile and wiring at the top, as the
RoboZak and the demo robots have them.

## Consequences
- Each stage's program is one folder deep, in roboBASIC's Open dialog, on GitHub and in the guide.
- The Program tab shows the chosen variant's folder (`Software/Programming/programs.py`, `variant`);
  its record of what was compiled and what's on the robot is kept by variant.
- The same program is in several folders (the same text until 0096); a change is made in its source
  and regenerated, never in a copy (`Development/generated.json`).
- Moving files changed the paths every saved simulation result is fingerprinted by: the RoboNova's
  move checks and arena tables were queued again (no file's content changed).
- Reversing it: point `"paths": "programs"` back at one folder, make the regenerate script write there,
  and drop `"for_variants"`.
