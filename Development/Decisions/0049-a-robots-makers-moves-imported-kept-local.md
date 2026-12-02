# 0049. A robot's maker's moves may be imported, kept on the PC: the RoboZak's start, the RoboNova's reference; narrows 0027

**Date:** 2026-12-01 · **Status:** Proposed (with proposal 0103; the maintainer accepts)

## Context
Decision 0027 had the project design every move as its own, because the RoboNova's moves from
Hitec's template and a community demo have no licence: crediting them doesn't give the right to
share them. For the RoboNova that worked, since the robot was well known and its moves could be
redesigned on a calibrated model.

The RoboZak (`Humanoid/RoboZak/`) arrived with 15 CDs from the Japanese partwork (De Agostini
Japan, programs by Mugen-Kobo): a 20-joint remote-control program written for the robot as the
maintainer has it (472 full-body poses under the same routine names the project's programs call),
66 named motions and 16 programs. Its model is still all guesses, so moves designed on it now
would be guesses too, while the CDs' moves are known to have run on the real robot. The
maintainer wants to start from what exists. The CDs carry no licence either.

## Options
- **Keep 0027 as it is:** design the RoboZak's moves from scratch on its guessed model. Publishable,
  but slow, and the first moves sent to the robot would be untried guesses.
- **Copy the CD moves into the library, in git, with credit:** fastest, but publishes work the
  project has no right to share, which 0027 ruled out.
- **Import them on the PC, kept out of git:** a shared import tool (the project's own code,
  published) reads the CDs' files in the robot's `Third-Party/` and builds a local library that
  `.gitignore` keeps out, each imported move balance-checked and physics-checked like any other.
  The published library stays the project's own designed moves, which replace the imported ones
  one by one as each is designed and passes.

## Decision
The third: **a robot's maker's moves may be imported as a starting point, kept on the PC**,
never committed or published, and marked with their origin (`origin: "maker"`, the file they came
from). The import tool and everything it learns (channel numbers, standing pose, which routines
exist) are the project's and published. 0027 still holds for everything in git: no third-party
move number is published, and the designed moves are still the goal. Two robots, two roles:
**the RoboZak** starts from its imported moves; **the RoboNova** imports its maker's moves (Hitec's
template, and the RoboZak CDs' 16-servo moves, which share its channels and standing pose) only as
a **reference** for its model, never used by its programs, since its designed library is finished
and checked. Any other robot uses this only by the maintainer's choice.

## Consequences
- The RoboZak can stand, walk and turn on moves that ran on it, from the start, once each has
  passed the balance check and the physics check (Decision 0047), held on a mat first (Hazard
  Log M3).
- The RoboNova's physics gets moves known to work to calibrate against (Decision 0015), each
  checked beside its designed move of the same name.
- Two libraries for a while: the local imported one and the published designed one. Anyone else
  cloning the project gets only the designed moves; a program calling a move that exists only
  locally must say so, and the check must not need the local files.
- Results made from imported moves (simulated runs, films) can be shown, but their move data
  can't be published; the simulation results tables say which moves were imported.
- The imported moves start from the CDs' standing pose, so proposal 0102 (a robot's own standing
  pose) is needed for them to sit in the library unchanged.
