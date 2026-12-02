# 0088: New moves designed in the Control Room, the way the basic moves are

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-11-28 |
| **Robots** | Any humanoid with a basic move library (the example humanoids, and every humanoid made from them); other kinds once they have a designer (0082 to 0085) |
| **Where** | On the PC |
| **Area** | Control Room (the Move library's ＋ New move, a Move designer page); simulation (`Software/Simulation/moves/`); a robot's move designs file |
| **Issue** | (none yet) |

Builds on [0086](0086-the-example-humanoids-on-the-physics-check.md) (the block model, the shared
balance check, the basic move designer and its searches in the physics). It is the **pose maker and
gait wizard** of [0051](0051-the-hard-parts-made-simple.md), built on those engines.

## The problem

A new move today means writing code: the RoboNova's come from its own designer
(`design_moves.py`), the example humanoids' from `basic_moves.py`, and both libraries are generated,
so nobody edits them by hand. Someone with a humanoid of their own, made from an example, gets its
basic moves, and then has no way to make a wave, a bow, a longer step or a kick without Python.
Yet the hard parts are already built (0086): placing a foot and working out the joints, checking
the balance of every pose, trying a move in the physics, and searching for one that works (the
get-ups were found that way). None of it is reachable from the Control Room.

## The idea

**＋ New move** on a robot's Move library opens a **Move designer** page:

1. **Start from** a template of its kind, the ones the designer already has: a walk, a side step, a
   scuff turn, a hip-yaw turn (with hip yaw), a get-up from its front or back, a pose, or a sequence
   of poses. Or **copy** a move it has (its own or a basic one) and change it.
2. **Its settings:** a template's own numbers (a walk's step, lift, how far the hips move over the
   foot, speed, the pauses); a pose set **by where each foot is** (ahead, out to the side, lifted,
   turned), as the designer places them, so the feet stay flat and the joints follow, with sliders for
   the arms and, for anyone who wants it, for each joint. A sequence is a list of such poses with a
   speed and a pause each.
3. **As it changes:** the 3D model plays it (the model viewer, its frames as they are now); the
   **balance check** runs on every frame and the poses between (`balance.py`): its worst margin,
   each frame green, amber (marginal) or red (outside the feet), on the build of the variant picked.
4. **▶ Try in the physics:** one run, on the variant's build, watched in the viewer with its HUD (the
   Move library's ▶ Simulate already does this: `/api/physics/run`). A few seconds; one run, like a test.
5. **Find it for me:** a search in the physics, as the get-ups were found: *the smallest step that
   walks*, *the longest*, *make it stand on these variants and floors*. Many runs, so it is **scheduled**
   in the Experiments queue for the maintainer's Start (Decision 0019), and its result comes back as a
   draft to look at, try and **Accept**.
6. **Save:** the move's **design** (its template and settings, or its poses) goes in the robot's
   move designs file, and the designer makes the library again from the basic table and the designs:
   the library stays generated, never edited (as the programs are, Decision 0002). The new move is
   **PC-tested** (balance-checked) until the move check runs it (**simulated**), and robot-tested only
   once someone has run it on the robot.
7. **Inherited:** a robot made from an example (`addrobot.py`, built as one of its variants) gets the
   example's designs too, made again for its size, as it gets the basic moves now.
8. **Send** it to the robot as any library move is sent (Connect), held and on a mat the first time.

## Why it's worth it

It finishes the promise of 0086: a humanoid made from an example starts with moves that work, and
its owner can add their own without writing code, checked the same way as every move in the project.
It's how stage 6 (*Its moves*) and stage 9 (*Dance*) get done for a robot that isn't the RoboNova, and
the designs are what a new robot inherits, so each example gets better as people add to it. It films
well: a move drawn, checked, tried and searched for, on screen, before the robot does it.

## What it would change

- **Shared or a robot's?** Shared: the templates and the designs format (`Software/Simulation/moves/`,
  `basic_moves.py` making a library from the basic table and a robot's designs), the search as a kind
  of scheduled experiment (`Software/Mapping/batch.py`), the page (`Software/Control-Room/`), and
  `serve.py`'s endpoints (a move's frames and balance from a design; save; schedule a search). A
  robot's: its move designs file (`robot.json` `"paths": "move_designs"`), in its folder.
- New page: the Move designer (`../../Product/Site-Map.md`), opened from the Move library's ＋ New move
  and a move's *Change*; `../../Product/Features.md` when built.
- `check_all.py`: every robot's library is what its designs make.
- Decisions to read first: [0002](../Decisions/0002-move-library.md) (generated files), 0019 (experiments scheduled),
  0027 (the moves rebuilt as the project's own), 0035 (demo robots marked robot-tested).
- **Safety:** a new move can tip a robot (M2 in `../Hazard-Log.md`): a move that fails the balance
  check is saved as *needs review* and can't be sent until it passes or someone says why; every new
  move's first run on the robot is held, on a mat. Nothing here moves a robot by itself.

## How we'd know it works

PC-tested: each basic move made again from its template in the page gives the library's same frames;
a pose moved past the toes turns red; a move saved, the library made again, and `check_all.py`
passing; a search scheduled, run (the maintainer's Start) and its draft accepted; a robot made from
an example with a design inherits it, scaled. Simulated: the move check on the new move.

## Other ways

- **Edit `basic_moves.py`:** works now, for people who write Python; the page writes the same designs.
- **Joint sliders only** (0051's first sketch): simple, but keeping the feet flat and the weight over
  them by hand is the hard part; placing the feet does it for you.
- **An outside motion editor** (the RoboNova's SimROBOT, or a commercial one): made for one robot, not
  any robot drawn in the project, and its moves wouldn't be balance-checked here.

## Open questions

- A page under the robot (beside the Move library), or a dialog from it?
- Which first: templates with settings (quick), or a sequence of poses (the most freedom)?
- How long may a search be (a limit on runs), and does it offer one result or the best few?
- Does the RoboNova's library join (its moves from its own designer, plus designs), or stay as it is?
- May a move that fails the balance check be tried in the physics (yes, it's only a simulation) and
  sent (no, until reviewed)?

## Discussion

- 2026-11-28, Claude: written at the maintainer's request, after 0086's designer and get-up searches.
