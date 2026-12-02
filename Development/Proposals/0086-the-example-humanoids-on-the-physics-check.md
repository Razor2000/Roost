# 0086: The example humanoids on the physics check (16 and 18 servos)

| | |
|---|---|
| **Status** | Done 2026-12-01 (Accepted by the maintainer 2026-11-28) |
| **Opened** | 2026-11-28 |
| **Robots** | The example humanoids ([`Humanoid/Example-Humanoid/`](../../Humanoid/Example-Humanoid/README.md), 16 servos; [`Humanoid/Example-Humanoid-18/`](../../Humanoid/Example-Humanoid-18/README.md), 18 with hip yaw); every humanoid made from them |
| **Area** | Simulation (the physics check); the example humanoids' folders |
| **Issue** | (none yet) |

With [0082](0082-the-example-spider-on-the-physics-check.md) (the spider),
[0083](0083-the-example-quadcopter-on-the-physics-check.md) (the quadcopter),
[0084](0084-the-example-car-on-the-physics-check.md) (the car) and
[0085](0085-the-example-arm-on-the-physics-check.md) (the arm), one for every demo robot. The
humanoids come first: the physics already models a servo humanoid (the RoboNova's), so they need
the least new engine work.

## The problem

The physics check (`Software/Simulation/physics/`: `matrix.py` runs every move on every build in
MuJoCo) runs only on the RoboNova. The two example humanoids have the RoboNova's layout (the 16 its
stock servos on its channels; the 18 those and hip yaw on ch 5 and 23, as its SwivelHips add-on), and
a body drawing, wiring, profile and variants, but none of what the check reads from `robot.json`: a
URDF, a move library, builds, a joint map, a balance check, and the `standard_pose`, `servo`,
`physics` and `electrics` sections. So a new humanoid, made from one of them, starts with no model and
no checked moves, and has to build them from scratch.

## The idea

**The setup it assumes:** the RoboNova's: a biped about 31 cm tall and 1.5 kg (1.63 kg with hip yaw),
on standard hobby servos of about 1 N·m, walking **on a mat on the floor** (never on a table: M3 in
`../Hazard-Log.md`).

**What each example gets**, in its own folder (a robot's files in its folder, reached through its
`robot.json`, never a path to the RoboNova's):

- **A model:** the block URDF made from its `body.json` (0049's block URDF maker), masses spread
  from `variants.json` `mass_g`, feet as flat boxes. The 18's has the two hip yaw links, weighed as **generic** hip yaw servos
  (the generic `joints` add-on's typical figure, `Software/Addons/joints.json`, agreed for now), not the
  RoboNova's SwivelHips kit; a real robot's own parts replace it when it's weighed.
- **Its numbers in `robot.json`:** `standard_pose`, `servo`, `physics` and `electrics`, taken from the
  RoboNova's (the HSR-8498HB's torque and speed, its calibrated `loaded`), each marked a guess for a
  new robot.
- **A joint map** (`joint_map.csv`): from the drawing and wiring (`body.joint_map`), each joint's
  zero and direction as the RoboNova's, confidence *guess*.
- **Builds** (`builds.json`): one per variant (stock, OK, Good), each its generic add-ons' weights at
  their places, and each variant's `"build"` in `variants.json` (0079).
- **Moves: a very basic library, all new** (the maintainer, 2026-11-28): written for the examples,
  nothing copied from the RoboNova's. Only what the mapper's profile calls on, so a humanoid can stand,
  walk and turn:

  | Move | 16 servos | 18 servos |
  |---|---|---|
  | `standard_pose` (stand, knees a little bent) | ✓ | ✓ |
  | `forward_walk`, `backward_walk` (one step each foot, the smallest that still walks) | ✓ | ✓ |
  | `left_shift`, `right_shift` (a side step) | ✓ | ✓ |
  | `left_turn`, `right_turn` (a scuff turn) | ✓ | ✓ |
  | `yaw_left`, `yaw_right` (a turn on the spot by hip yaw) | | ✓ |
  | `backward_standup` (from lying on its back), `forward_standup` (from its front) | ✓ | ✓ |

  Each designed on the example's own block model (slow, wide-footed, a big balance margin before
  anything else), in the library's format (frames of servo values with a speed), by a small shared
  designer in `Software/Simulation/` so the same moves can be made again for a humanoid of another size.
  The profiles' distances and turn angles (`humanoid-example.json`, `humanoid-example-18.json`), now
  the RoboNova's design figures, are then set from what the physics gives these moves. **The step is
  the smallest that still walks** (agreed): the designer shortens it until the walk stops getting
  anywhere in the physics, then takes the last that did; a bigger step is a later move, checked the
  same way. **Two get-ups** (agreed), one from the back and one from the front, as the RoboNova has;
  the profile's `get_up` names both, and the robot's program picks by which way it lies. More moves
  (dances, kicks) come later, each through the same check.
- **A balance check:** the RoboNova's static check (`check_moves.py`: the centre of mass over the
  feet) made shared, in `Software/Simulation/`, reading any humanoid's model and joint map, so each
  example's `paths.balance_check` names it rather than a copy.

Then the Experiments tab's *+ Move check* schedules both, a column per variant, like the RoboNova's.

**A check of the model itself:** the 16-servo example has the RoboNova's numbers, so its stock column
should agree with the RoboNova's `s1_stock` on most moves. Where they disagree, the block model is
the suspect (or the RoboNova's mesh model is): a useful test of 0049's block URDF before any other
robot relies on it.

## Why it's worth it

**A new robot is made from a specific variant of a specific example and inherits everything it has**
(the maintainer, 2026-11-28; `Software/addrobot.py` `"from"` and `"variant"`, 0049). So a humanoid made
from either example starts with a model, moves that stand up, builds and a working physics check, and
the stages from Get it working on replace each guess with its own number (its size and weight at
Bring-up, its zeros and directions at Calibrate, its servos' real limits at Finds its limits;
[0054](0054-a-model-page-for-every-robot.md) lists which stage measures which) until its simulation
and ROS 2 files are its own. It's also the example humanoid's step in
[0046](0046-a-simulation-for-every-stage.md) (the RoboNova first, then the example humanoid).

## What it would change

- **Shared or a robot's?** Shared: the block URDF maker (0049), the basic move designer, the balance check moved from the
  RoboNova's folder to `Software/Simulation/` (the RoboNova's `paths.balance_check` then names the
  shared one: its results go stale, the maintainer's Start). Each example's: its URDF, joint map,
  builds, its basic moves and `robot.json` sections.
- `addrobot.py` copies the new files too (a new humanoid inherits the model, joint map, builds and
  moves of the variant it's built as), scaled where they have sizes; `test_addrobot.py` checks it.
- Builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the block URDF, Add a robot) and
  [0079](0079-experiments-without-names.md) (the move check by variant). Leads into 0062 (servo load
  and heat) and 0069 (falls) for any humanoid.
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md) (physics),
  [0031](../Decisions/0031-freshness-by-section.md) (what a cell is fingerprinted by),
  [0035](../Decisions/0035-demo-robots-marked-robot-tested.md) (demo robots marked robot-tested),
  [0039](../Decisions/0039-one-body-drawing-one-growing-urdf.md) (one drawing, one URDF),
  [0040](../Decisions/0040-a-new-robot-starts-with-stock.md) (a new robot's one variant).
- **Safety:** simulated only. A move that stands up in the check is evidence, not proof: a robot made
  from an example tries its moves held, on a mat (M2, M3).
- **Licence:** none: the moves are new, the project's own.

## How we'd know it works

PC-tested: each example's block URDF loads in MuJoCo and holds its standard pose; the shared balance
check gives the RoboNova the same verdicts as its own did; a humanoid made by `addrobot.py` from each
example (stock, and Good) has a model and moves that load; every move in the basic library passes the
balance check on its own example's stock build. Simulated: the move check scheduled for both
examples' variants, and the 16's stock column set beside the RoboNova's `s1_stock`.

## Other ways

- **Point the examples at the RoboNova's files:** nothing to copy, but an example would then change
  whenever the RoboNova does, and a new robot would inherit paths into another robot's folder.
- **The RoboNova's mesh URDF copied as the examples' model:** closer to a real RoboNova, but the
  examples stand for any humanoid; the block model is what a new robot can grow (Decision 0039).
- **Copy the RoboNova's moves** (82, many already checked): a fuller start, but tied to the RoboNova's
  history and licences, and more than a new robot needs to get going; the maintainer chose a basic,
  new library.
- **Leave them until the spider and the others:** the humanoids need the least engine work, so they
  test the block URDF and the inheritance first.

## Open questions

- (none open now)

## The work

- [x] **The block URDF maker** (0049's "URDF from the drawing", blocks only): `Software/Simulation/urdf/block_urdf.py`
  makes a URDF from a robot's `body.json`: a box for each link, a revolute joint for each servo (axis
  from its `axis`, offset its `length_mm`, a front view's limbs hanging straight down from where they
  join the body), a leaf part with no joint (a foot, a hand) folded into the link it hangs from and
  naming it, each part's `mass_g` and the rest of the robot's weight in the body. `physics.py` and the
  balance check take a model with no meshes (box feet). `check_all.py` checks each block URDF is up to
  date. *Needs judgement* (the layout rules). Done 2026-11-28, PC-tested (`test_basic_moves.py`); both
  examples' models stand in the physics.
- [x] **The examples' inputs:** each example's drawing gets its feet and hands, every part's mass and
  its joint map rows; then its `joint_map.csv`, block URDF, `builds.json` (a build per variant) and the
  `robot.json` sections and paths. *Needs judgement* (the numbers). Done 2026-11-28: servos 55 g, feet 40 g,
  hands 25 g, the rest in the torso; the leg servos mounted off-centre like the RoboNova's (hip +25°,
  knee −85°, ankle +45° at the servo's centre), so a leg folds far enough to get up (centred, a knee
  bent only 90° and no get-up was found); the physics' numbers the RoboNova's.
- [x] **The shared balance check:** `Software/Simulation/moves/balance.py`, the RoboNova's check made
  general (soles from a mesh or a box, its feet named in `robot.json`), the examples' `paths.balance_check`.
  The RoboNova moves to it later, in its own step (its results go stale: the maintainer's Start).
  *Needs judgement.* Done 2026-11-28, PC-tested.
- [x] **The basic move designer and library:** `Software/Simulation/moves/basic_moves.py` writes the
  table's moves for a humanoid from its model (the step the smallest that walks, found by trying it in
  the physics), into each example's library. *Needs judgement.* Built 2026-11-28; while designing, on
  each example's stock build: the walk's smallest step that walks is 10 mm on the 16 (it goes 17 mm
  forward, 5 mm back) and 15 mm on the 18 (20 and 9); the side steps about 15 mm, the scuff turns
  about 20°, the hip-yaw turns 16°; every move drifts about 6 mm forward. **The get-ups** (found by a
  search in the physics, then refined on both examples, every build, three floors): the front one a
  push-up with the arms out, the knees tucked right under, a fast swing of the arms back that rocks the
  weight over the feet, the squat, then up; the back one rolls backwards over its shoulders onto its
  front, then the front one. Both stand on stock and OK, on every floor tried; **not on Good**, whose
  LiDAR sits high on the head (the move check will show it): a search on Good alone, 8 x 1500 tries,
  found none. The variants' table is the move check's.
- [x] **Add a robot inherits them:** `addrobot.py` copies the model, joint map, builds and moves,
  scaled; `test_addrobot.py`. *Needs judgement.* Done 2026-11-28, PC-tested: a humanoid made from either
  example gets its block URDF, joint map, builds and basic moves made again from its own (scaled)
  drawing, the demo's step scaled, and the physics' sections.
- [x] **The move check scheduled** for both examples' variants; the maintainer's Start. *The maintainer's.*
  Scheduled 2026-11-28 (with the RoboNova's, stale after `physics.py` changed); run on the maintainer's
  Start 2026-12-01: the tables are each example's `Simulation/results.md`.
- [x] **The RoboNova on the shared balance check** (its `paths.balance_check`), then its results again.
  *Needs judgement*, then *the maintainer's* Start. Done 2026-11-28, PC-tested: on all 4,575 poses of
  the RoboNova's library moves (each keyframe and the poses between) the shared check gives the same
  margin, centre of mass and tilt as its own `check_moves.py`, and every move the same verdict; only
  the stance's name differs (`L_foot` for `L`), so the simulation player and the model viewer now read
  either (and the example humanoids' `left_foot`, which they showed as the right foot before). Its
  own move tools (`build_library.py`, `design_moves.py`, `export_sim.py`) still import
  `check_moves.py`. Its physics results are already queued (Start).

## Discussion

- 2026-11-28, Claude: written at the maintainer's request.
- 2026-11-28, the maintainer: start with only a very basic move library, all new (not the RoboNova's).
  The idea changed to match; the questions about copying the RoboNova's moves are gone.
- 2026-11-28, the maintainer: two get-up moves (back and front), and the smallest step that walks.
- 2026-11-28, the maintainer: the 18's hip yaw weighed as generic servos for now, not the SwivelHips kit.
- 2026-11-28, the maintainer: Accepted; start building. Claude added **The work**.
- 2026-12-01, Claude: proposal [0102](0102-a-robots-own-standing-pose.md) (Discussing) would let a robot give its own standing pose, the basic library built on it, in place of the designed one; this one stands until the maintainer accepts that.
