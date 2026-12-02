# 0103: Importing a robot's maker's moves: the RoboZak's CD moves as its starting library, kept on the PC

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-01 |
| **Robots** | The RoboZak (its starting library); the RoboNova (a reference only); any robot whose maker's moves come as roboBASIC (`.bas`) or roboScript (`.rsf`) files |
| **Area** | Simulation (the move libraries); `Software/Simulation/moves/`; a robot's folder |
| **Issue** | (none yet) |

## The problem

The RoboZak's model is all guesses (sizes, weights, joint offsets), so moves designed on it now
would be guesses too, and its first moves on the real robot would be untried. Meanwhile its CDs
(`Humanoid/RoboZak/Third-Party/README.md`) hold moves that ran on the real robot:

- **`Blue5/data/赤外線20関節.bas`**, the 20-joint remote-control program, written for the robot
  with hip yaw: 472 full-body poses under the routine names the project's programs already call
  (`standard_pose`, `forward_walk`, `backward_walk`, `left_turn`, `right_turn`, `left_shift`,
  `right_shift`, `fast_walk`, `back_stand_up`, the tumbles, punches, kicks);
- **66 named motions** (`.rsf`): 61 in two versions (the Motion CDs', and Program CD 2's with
  English names, starting from the standing pose) and 5 for the pincers;
- **15 other programs** (16-servo and 18-servo versions, sensors, voice).

Decision 0027 keeps third-party moves out of the project, because none has a licence to share.
The maintainer wants to start the RoboZak from what exists.

## The idea

**An import tool that turns a maker's moves into a local move library**, under Decision 0049:

1. **`Software/Simulation/moves/import_moves.py --robot Humanoid/RoboZak`** reads the files the
   robot's `robot.json` lists under a new `"maker_moves"` (paths inside its `Third-Party/`), in a
   set order (the 20-joint program first, then the English-named motions, then the pincer motions).
2. **What counts as a move** is as the RoboNova's library builder already decides it, with the
   shared roboBASIC reader of proposal 0104 (today `bas_moves.py`: a routine a remote key or the main loop calls, its numbered sub-steps folded
   in, identical routines made one with aliases). `.rsf` files are read the same way (`MOVE G24`,
   `SPEED`, `WAIT`, `DELAY`), one move each, named by the motion's English name where it has one
   (`Fast_walk` becomes `fast_walk`), otherwise its file's. A blank value in a `MOVE` line keeps
   that servo where it was, as roboBASIC does.
3. **Each move is marked** `origin: "maker"`, with its source file and routine, and goes through
   the same checks as any move: the static balance check now, and the physics' move check,
   scheduled (Decision 0019), before anything is sent to the robot (Decision 0047).
4. **It writes the robot's local library**, `Humanoid/RoboZak/Private/maker-moves.json` (kept out
   of git by `.gitignore`), and a short report: each move, where it came from, its balance verdict,
   and which names the project's programs call.
5. **The robot's library is the two together:** its published designed library (`basic_moves.py`,
   0086) plus the local imported one, the imported move winning for a name both have, until the
   designed one has passed its checks and the maintainer chooses it. The Move library page shows
   each move's origin, and greys the local ones as "on this PC only".

The CDs' programs as a whole (with their remote handling, sensors, voice) are not run or
republished: only their moves are taken, into the project's own programs.

**The RoboNova: imported as a reference, not its library.** Its designed library is finished and
checked, and the arena results stand on it, so nothing replaces it. But the moves that ran on it
are the best test of its model: Hitec's template program (`Third-Party/Install/`; anyone else can get
it, with all of CD1's roboBASIC and roboScript templates, from
[cassinis.it](https://www.cassinis.it/Siti%20ex%20Uni/ARL/docs/documentation/index.php?dir=Robonova%2F):
linked, never copied) and the RoboZak
CDs' 16-servo programs and motions (the same 16 channels, the same stock standing pose) are imported
into its own local library (`Humanoid/RoboNova1/Private/maker-moves.json`), never used by its
programs, and put through the physics' move check beside the designed moves of the same name. Where
a known-good maker's walk falls over in the physics, or the designed one does something the
maker's doesn't, the model is wrong somewhere: the calibration Decision 0015 asks for (moves known
to work). The report lists each pair side by side. Its 2009 moves are the maintainer's own and
already in its library: not affected.

## Why it's worth it

The RoboZak can stand (stage 1), find its zero points (stage 4) and do its moves (stage 6) on
numbers that ran on it, instead of guesses, and its move check in the physics tests the model
against moves known to work (the way Decision 0015 calibrates on moves known to work). The tool
works for any robot that came with roboBASIC or roboScript moves (Hitec's and their partworks').

## What it would change

- **Shared or a robot's?** The import tool goes in `Software/Simulation/moves/`; the roboBASIC and
  roboScript readers come from the shared package of proposal 0104 (`Software/Programming/robobasic/`); the list of the maker's files goes in
  `robot.json` (`"maker_moves"`); the imported library stays in the robot's `Private/`.
- `robots.py`: a robot's library can be two files (`"library"` and the local `"maker_library"`).
- `check_all.py`: checks the import tool with test files of its own (made up, not the CDs'), and
  never needs a robot's `Private/` files to pass.
- The Move library page: an Origin column, and "on this PC only".
- `../../THIRD-PARTY.md`: the RoboZak's CDs row says their moves are imported locally, never
  published.
- Decisions: **0049** (written with this proposal) narrows **0027**; **0002** still holds (every
  move from one balance-checked library); **0047** (physics before the arena) applies to imported
  moves too.
- **Safety:** no new hardware, but moves that move the robot. Every imported move is checked in
  the physics before the robot, the first tries are held, on a mat on the floor (Hazard Log M3),
  and moves that leave the floor (tumbles, handstand, cartwheels) are marked floor moves, last.
  No status word changes until the maintainer runs them.

## How we'd know it works

- `test_import_moves.py`: made-up `.bas` and `.rsf` files give the moves expected (sub-steps
  folded, aliases, blank values kept, `SPEED`, `WAIT` and `DELAY` turned into times), and a
  library written to a temporary folder, never to `Private/`.
- On the PC: the RoboZak's import lists every routine and motion in the CDs' index, and the
  balance check's verdict on each. Simulated: its move check, scheduled. Robot-tested only when
  the maintainer runs them.

## Other ways

- **Design them from scratch (Decision 0027 as it is):** publishable, but guesses on a guessed
  model, with nothing tried on the robot.
- **Publish them with credit:** ruled out by 0027; no licence.
- **Run the CDs' own programs on the robot as they are:** quickest for a demo, but outside the
  library, with no balance check, and unknown to the Control Room.

## Open questions

- Which version of the 61 motions wins: Program CD 2's (English names, from the standing pose)
  or the Motion CDs' (which start from an odd pose)?
- Should the 16- and 18-servo programs' moves be imported too, or only the 20-joint program's
  and the motions?
- When a designed move passes its checks, does it replace the imported one at once, or only when
  the maintainer chooses?
- ~~Proposal 0102 first?~~ Yes (the maintainer, 2026-12-01). The order proposed: 0104 (the shared
  roboBASIC reader), 0102, then this.
- Should the RoboNova's import also take a template's folder downloaded from cassinis.it, so
  another owner without the CDs can build the same local reference library? (The RoboZak's CDs
  aren't online, so its import needs the discs.)

## The work

Added when it's Accepted.

## Discussion

- 2026-12-01, Claude (asked by the maintainer): opened after indexing the RoboZak's CDs; the
  maintainer wants the RoboZak started from its existing moves. With Decision 0049 (Proposed).
- 2026-12-01, the maintainer: "yes" to the open questions' last (taken as: 0102, a robot's own
  standing pose, first); asked whether this should apply to the RoboNova too, and whether roboBASIC
  should be a shared language both robots use.
- 2026-12-01, the maintainer: yes to both: the RoboNova added as a reference (above, and Decision
  0049); roboBASIC shared in proposal [0104](0104-robobasic-a-shared-language.md), whose reader this uses.
