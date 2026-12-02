# 0082: The example spider on the physics check, as a desktop hexapod

| | |
|---|---|
| **Status** | Done (2026-11-29; accepted by the maintainer the same day; PC-tested, its move check scheduled; the recordings' support-polygon figure passed to 0072) |
| **Opened** | 2026-11-28 |
| **Robots** | The example spider ([`Hexapod/Example-Spider/`](../../Hexapod/Example-Spider/README.md)); then series 3's spider |
| **Area** | Simulation (the physics check); the example spider's folder |
| **Issue** | (none yet) |

One of four, written together, one for each demo robot other than the humanoid: this one (the spider),
[0083](0083-the-example-quadcopter-on-the-physics-check.md) (the quadcopter),
[0084](0084-the-example-car-on-the-physics-check.md) (the car) and
[0085](0085-the-example-arm-on-the-physics-check.md) (the arm). Each assumes a **simple desktop
setup**: a small, cheap build of its kind, run on a desk top.

## The problem

The physics check (`Software/Simulation/physics/`: `matrix.py` runs every move on every variant in
MuJoCo) only runs on the RoboNova. The example spider has a body drawing, wiring, a profile and
variants, but none of what the check reads from a robot's `robot.json`: a URDF, a move library,
`mounts_at` (where its add-ons' weights sit), a joint map, a balance check, and the `standard_pose`, `servo`, `physics` and `electrics`
sections. So nobody can see whether a hexapod's gait stands up before building one, and series 3's
spider, which copies this folder, would start with nothing to check its gaits against.

## The idea

**The desktop setup it assumes:** a small hexapod about 25 cm across and 700 g, its 18 servos (a hip,
a knee and an ankle on each leg, as its body drawing has them, the usual kit hexapod) micro metal-gear hobby servos (about 0.2 N·m at
5 V), on a 2S pack or a 5 V bench supply, walking on a desk top (wood or laminate, friction about
0.5) in a desk-sized arena (about 120 × 60 cm, with its edges).

Then, as the RoboNova has them:

- **A model:** the block URDF made from its `body.json` (0049's block URDF maker), with masses
  spread from `variants.json` `mass_g`, and one sphere for each foot that touches the desk.
- **Its numbers in `robot.json`:** `standard_pose` (standing, belly about 4 cm up), `servo`
  (the micro servo's torque, speed and range), `physics` and `electrics` (marked guesses, as every
  demo robot's numbers are).
- **Its variants' weights:** each variant (stock, OK, Good) weighed from its add-ons, each at its mount
  (`robot.json` `"mounts_at"`, as the example humanoids have it: `weights.py`, 0091 step 4); no list of builds.
- **Moves:** a small library of stand, sit, tripod walk forward and back, ripple walk, turn left and
  right, written once by hand in the library's format.
- **A balance check for six legs:** the support polygon of the feet down, with the centre of mass's
  shadow inside it (the static margin 0072 draws, its simplest part, made first here).
- **What counts as passing:** the body stays above the desk and level (within a tilt), and ends
  where the move says, give or take; for a hexapod there's no "gets up", so those moves don't apply.

Then the Experiments tab's *+ Move check* schedules it like the RoboNova's, with a column per variant.

## Why it's worth it

**The point of filling the examples out** (the maintainer, 2026-11-28): a new robot is made from its
kind's example and inherits everything from it (`Software/addrobot.py`, 0049), so the more an example
has, the less a real robot builds from scratch. The stages from Get it working on then replace each
inherited guess with the robot's exact numbers, until its simulation and ROS 2 files are its own
([0054](0054-a-model-page-for-every-robot.md) lists which stage measures which fact).

It lets anyone see the hexapod's stages working before owning one (0046), gives series 3's spider a
checked starting point, and is the first legged robot other than the RoboNova on the shared check,
which tests that the engine really works for any robot.

## What it would change

- **Shared or a robot's?** Shared: the block URDF maker (0049), the support-polygon balance check
  (`Software/Simulation/`, for any legged robot), and the physics' choice of what passes by kind.
  The spider's: its URDF, `mounts_at`, moves, joint map and `robot.json` sections, in its folder.
- `physics.py` and `matrix.py` read a robot's kind for what counts as standing and which moves start
  lying down (the RoboNova's get-ups and LCD backpack stay as they are).
- Builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the block URDF: it already loads in MuJoCo for the spider's
  drawing from above, `test_block_urdf.py`; a foot's sphere is this proposal's) and leads into
  [0072](0072-hexapod-gait-stability.md) (the margin through a gait, a leg lost).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md) (physics),
  [0031](../Decisions/0031-freshness-by-section.md) (what a cell is fingerprinted by), [0035](../Decisions/0035-demo-robots-marked-robot-tested.md) (demo robots marked robot-tested).
- **Safety:** none new (simulated only). A desk top has an edge: when the spider is built, its first
  walks are on the floor or a mat, as M3 says (`../Hazard-Log.md`).

## How we'd know it works

PC-tested: the block URDF loads in MuJoCo and stands in the standard pose; a test that a square of
four feet with the centre in the middle has a margin of half the side. Simulated: the move check
scheduled for the spider's three variants, its table in the spider's folder (`robot.json`
`paths.physics_results`).

## Other ways

- **Leave the spider until series 3's is built:** its gaits would then be tried first on the robot.
- **A ready-made hexapod model** (from a kit maker or a ROS package): check its licence; it wouldn't
  match the body drawing, which is the one place the body is described ([Decision 0039](../Decisions/0039-one-body-drawing-one-growing-urdf.md)).

## The work

Built in phase 4, after 0049, in this order: 0082, 0083, 0084, 0085, then 0089 (`NEXT-STEPS.md`). Each step is PC-tested; the move check's results are scheduled, never run (Decision 0019).

- [x] **1. The spider's model and numbers:** `robot.json` `paths.urdf` (its block URDF, `block_urdf.py`, from its drawing seen
  from above), a sphere under each foot (a leaf part named `... foot` on a hexapod: block_urdf's foot contact for a kind
  that stands on points); `standard_pose` (standing, its belly about 4 cm up: the knee and ankle angles that put it there,
  worked out from its drawing's lengths), `servo` (a micro metal-gear servo: 0.2 N·m at 5 V, 0.12 s / 60°), `physics`
  (its feet, a desk top's friction 0.5), `electrics` (a 2S pack), `mounts_at` (its mounts' places); each marked a guess.
  Done when: the URDF loads in MuJoCo, and the spider stands in its standard pose for 2 s, its belly 3-5 cm up (a test).
  Done 2026-11-29 (PC-tested): two things found on the way, settled by the maintainer the same day: **on a drawing seen
  from above, pitch lifts the part** (about the level axis across its own direction: the spider's legs point out and at
  angles, so "about x" twisted them; `block_urdf._lift`, `body.py`'s docs), and **the hexapod outline is mirrored to match
  the car's and the quadcopter's** (its right was on the drawing's left: the outline and both spiders' drawings mirrored,
  their wiring unchanged). A leaf foot seen from above is a 16 mm ball (`FOOT_BALL_MM`). Its joint map is in its drawing
  (hips straight out, knees level, ankles hanging straight down at 100; `Simulation/joint_map.csv` written from it);
  `robot.json` has `paths.urdf`, `joint_map`, `physics_results`, `standard_pose` (knees 140, ankles 60: thighs up 40°, shins
  down, its belly 44 mm up), `servo` (0.2 N·m, 500°/s), `physics` (its six feet, `friction` 0.5, `stands_mm` 30),
  `electrics` (a 2S LiPo), `mounts_at`. `test_physics.py`: it stands 2 s, upright, 59 mm at its body's centre.
- [x] **2. The support-polygon balance check** (`Software/Simulation/moves/support.py`, for any legged robot): the feet
  that are down, their convex hull, the centre of mass's shadow and its margin to the nearest edge (negative outside).
  Done when: a square of four feet with the centre in the middle gives half its side; outside gives below 0 (a test).
  Done 2026-11-29 (PC-tested): `hull()` and `margin()`, `test_support.py` 7 (in `check_all.py`).
- [x] **3. The physics by kind:** `physics.py` and `matrix.py` take what counts as up from the robot's kind (a hexapod:
  its body above the desk and level within 20°, no get-ups, the support polygon as its balance check, `robot.json`
  `paths.balance_check`); the RoboNova's and the humanoids' unchanged. Done when: the RoboNova's and the example
  humanoids' results the same as before (their tests), the spider's standing pose "up".
  Mostly done 2026-11-29 (PC-tested): `physics.py` takes its root link from the URDF (`root_link`: the spider's `body`, the
  humanoids' `torso`), the floor's friction (`physics.friction`) and how high counts as up (`physics.stands_mm`) from the
  robot, and runs a robot with no move library yet (a pose given as frames); the RoboNova's results the same
  (`test_physics.py` 8). Left for step 4: the support polygon as the spider's balance check for the recordings (a
  `paths.balance_check` module needs the pose's centre of mass from the URDF), and `matrix.py` scheduling it (it needs
  moves). Then (step 4): the move check's own steps work for it (`cells.valid`, `cells.cell`, `run()` by variant: Ok and
  Good each walk, `test_physics.py`); **the support polygon drawn in the recordings' figure** (a `paths.balance_check`
  module for the viewer) **passed to [0072](0072-hexapod-gait-stability.md)**, which draws the margin through a gait: the
  moves are already made against it (step 4), so the check isn't missing, only its picture beside a run.
- [x] **4. The spider's moves:** a library (`paths.library`) of stand, sit, tripod walk forward and back, ripple walk,
  turn left and right, written once by hand in the library's format, each checked by step 2's margin. *Needs judgement*
  (the gaits' keyframes). Done 2026-11-29 (PC-tested), made rather than typed: `Software/Simulation/moves/hexapod_moves.py`,
  the shared gait maker (any hexapod drawn on the outline, so series 3's spider gets the same), puts each foot where a frame
  wants it by solving its leg against the block model (the spider's legs are drawn bent in plan, so a flat-leg formula
  wouldn't do); its library is generated (`Simulation/moves.json`, `test_hexapod_moves.py` checks it's up to date). The
  stance is designed, not the drawing's: each foot straight out from its hip, the front ones 30 mm ahead and the back ones
  behind, centred front to back on its own centre of mass (14.6 mm behind the drawn body's centre), which became
  `robot.json`'s `standard_pose`. The moves and each one's worst margin: `standard_pose` 63 mm, `sit` (the body 30 mm down)
  62, `forward_walk` and `backward_walk` (the tripod gait, two 30 mm steps) 19.5 and 19.2, `left_turn` and `right_turn`
  (12° a step) 31.8, `wave_walk` (one leg at a time, five feet always down: the gait the proposal called "ripple"; a true
  ripple overlaps the legs) 25.2. Once each in the physics (`--check`): all stay up; the walks go 53 mm each way of 60, the
  turns 22° of 24, the wave walk 25 mm of 30, the sit takes its body from 59 to 31 mm. `test_physics.py` 11 (the walk
  and turn, the Ok and Good variants walking).
- [x] **5. On the Experiments tab:** the move check for its three variants scheduled (never run), its table at
  `paths.physics_results`; the README, `Product/Features.md`, the changelog. Done 2026-11-29: scheduled (21 runs, 7 moves
  on 3 variants: `batch.schedule_moves`), never run; waiting for Start with the reruns.

## Open questions

None left (the maintainer, 2026-11-29):

- ~~Which servo to model?~~ **A micro metal-gear servo** (about 0.2 N·m at 5 V), the desktop kit hexapod's.
- ~~Does the support-polygon check replace the RoboNova's for it, or sit beside it?~~ **Replace, by kind:** each kind's
  balance check is its own (the RoboNova's stays its own); one verdict a move.

## Discussion

- 2026-11-28, Claude: written at the maintainer's request, assuming a simple desktop setup.
- 2026-11-28, the maintainer: 18 servos, three a leg. The example spider's drawing and wiring were made
  18 servos the same day (hip, knee, ankle; channels 0-17).
- 2026-11-29, Claude: brought up to date with what's built since: the list of builds (`builds.json`) is gone ([0091](0091-the-simulation-built-from-the-add-ons.md) step 4, Decision 0046), so the check runs each variant, its weights from its add-ons (`Software/Simulation/physics/weights.py`); the block URDF loads for a drawing from above or from the side too, and every variant has a drawing, composed from its parent and its add-ons' parts where it has none of its own (0049). Still Discussing.
- 2026-11-29, the maintainer: a micro metal-gear servo; the support polygon replaces the RoboNova's check for it (by kind). **Accepted**, with 0083 to 0085; steps under **The work**.
