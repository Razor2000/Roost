# 0085: The example arm on the physics check, as a desktop arm

| | |
|---|---|
| **Status** | Done (2026-12-01; accepted by the maintainer 2026-11-29; PC-tested, its move check scheduled) |
| **Opened** | 2026-11-28 |
| **Robots** | The example arm ([`Arm/Example-Arm/`](../../Arm/Example-Arm/README.md)); then the Moveo and the Thor |
| **Area** | Simulation (the physics check); the example arm's folder |
| **Issue** | (none yet) |

One of four, one for each demo robot other than the humanoid:
[0082](0082-the-example-spider-on-the-physics-check.md) (the spider),
[0083](0083-the-example-quadcopter-on-the-physics-check.md) (the quadcopter),
[0084](0084-the-example-car-on-the-physics-check.md) (the car) and this one (the arm). Each assumes a
**simple desktop setup**: a small, cheap build of its kind, run on a desk top.

## The problem

The example arm has moves (`moves.json`, G-code in degrees, 0025) but no model for the physics, and
the physics check only reads a humanoid's move library and asks whether a robot stays up. An arm
doesn't fall over, but it can: stall a servo holding a load out at full reach, swing into the desk,
or, if its base isn't clamped, tip the whole arm over. None of that is checked before a move is sent.

## The idea

**The desktop setup it assumes:** the arm the example already is: five joints and a gripper on hobby
servos (standard-size at the base, shoulder and elbow, about 1 N·m; micro at the wrist and gripper),
about 35 cm of reach, on a 5-6 V supply, its base **clamped to a desk**, picking up something light
(a 50 g block) on the desk top in front of it.

- **A model:** the block URDF from its `body.json` (0049), its base fixed to the desk top, which
  is a surface the arm can hit.
- **Its numbers in `robot.json`:** each servo's torque, speed and range (from its `body.json`
  ranges), the links' masses (marked guesses), the supply (`electrics`).
- **Its moves as they are:** `moves.json` read by the physics through `robot.json` `paths.arm_moves`
  (the G-code in degrees turned into joint targets), not a second copy in the humanoid's format.
- **What it checks:** each joint's torque stays under its servo's (with a margin); nothing but the
  gripper touches the desk; the block is held through a pick and place.
- **Its variants' weights:** each variant (stock, OK, Good) weighed from its add-ons (`weights.py`, 0091), and a payload
  (none, 50 g, 100 g).

Then the Experiments tab's *+ Move check* schedules it, a column per variant.

## Why it's worth it

**The point of filling the examples out** (the maintainer, 2026-11-28): a new robot is made from its
kind's example and inherits everything from it (`Software/addrobot.py`, 0049), so the more an example
has, the less a real robot builds from scratch. The stages from Get it working on then replace each
inherited guess with the robot's exact numbers, until its simulation and ROS 2 files are its own
([0054](0054-a-model-page-for-every-robot.md) lists which stage measures which fact).

It's the check an arm needs before its moves are sent (0025's G-code driver sends them), and the
first robot on the physics that is fixed in place, so the check learns to judge more than "stays up".
It's the base 0066 (reach and payload) builds its clouds on, for the Moveo and the Thor.

## What it would change

- **Shared or a robot's?** Shared: a fixed base, G-code moves read as joint targets, and the
  "under its torque, touches only what it should" verdict (`Software/Simulation/`). The arm's: its
  numbers, `mounts_at` and payloads, in its folder.
- `matrix.py` reads an arm's moves (`paths.arm_moves`) as well as a move library (`paths.library`).
- Builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the block URDF), and leads into
  [0066](0066-arm-reach-and-payload.md) (the reach and payload clouds) and
  [0023](0023-self-collision-check.md) (an arm hitting itself).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md), 0035.
- **Safety:** simulated only. When a real desktop arm is used, M4 (pinched fingers) and the base
  clamped before it moves (the docs say so; it is only ever simulated clamped) apply.

## How we'd know it works

PC-tested: an arm straight out, holding a known weight, shows the shoulder torque the lever sum gives.
Simulated: the move check scheduled for its three variants and payloads.

## Other ways

- **A static torque sum only** (each pose, no motion): cheaper and close enough for slow hobby-servo
  moves; it misses the swings at speed. It could come first.
- **Only 0066's clouds:** they say where it can reach, not whether a given program is safe.

## The work

Built in phase 4, after 0049, in this order: 0082, 0083, 0084, 0085, then 0089 (`NEXT-STEPS.md`). Each step is PC-tested; the move check's results are scheduled, never run (Decision 0019).

- [x] **1. A fixed base on a desk:** the arm's block URDF (`paths.urdf`, from its drawing seen from the side), its base
  fixed to a desk top the arm can hit; `robot.json` its servos (standard at the base, shoulder and elbow, about 1 N·m;
  micro at the wrist and gripper), the supply (`electrics`), `mounts_at`. Done when: the arm straight out, holding a known
  weight, shows the shoulder torque the lever sum gives (a test).
  **Done 2026-12-01, PC-tested:** `block_urdf.py`: on a drawing seen from the side (an arm) every part stands straight up
  from its parent, so the model is upright at zero, as `moves.json` and the arm's limits count from (the drawing is a
  bent pose: drawn, not the zero), + pitch leaning a part forward, a roll about its own length. `Software/Simulation/
  physics/arm_physics.py` (`Arm`): the base clamped (MuJoCo merges it into the world) with its underside on the desk;
  each joint a position servo, robot.json `"physics"` `joints` (1 N.m at the base, shoulder and elbow, 0.2 at the wrist
  and gripper: guesses), within the arm's limits. The example: 60 g standard and 15 g micro servos in its drawing,
  700 g in all (`variants.json`, was 1500), a 6 V supply, `mounts_at`, `model_includes: ["grip"]` (the gripper is in
  the drawing). Held out with 100 g the shoulder gives 0.71 N.m, the lever sum to the digit (`test_arm_physics.py`).
  The generic position add-on had no place on an arm: it sits at the base now (`Software/Addons/position.json`).
- [x] **2. Its moves as they are:** `matrix.py` reads `paths.arm_moves` (the G-code in degrees as joint targets), beside a
  move library.
  **Done 2026-12-01:** `arm_physics.py` plays the arm engine's moves as they are, each from where it starts
  (`arm_moves.start_pose`), a frame's joints together at its feed rate (30 degrees a second), a pause after each;
  `matrix.py`, `cells.py`, `batch.py` and `freshness.py` read `paths.arm_moves` for an arm with a model, as 0083's
  flights and 0084's drives (the Moveo and Thor have no model yet, so aren't offered).
- [x] **3. The verdict:** each joint's torque under its servo's with a margin; nothing but the gripper touches the desk; a
  50 g block held through a pick and place; payloads none, 50 g and 100 g.
  **Done 2026-12-01, PC-tested:** *holds* (every servo under 80 % of its torque, only the gripper near the desk), *carries*
  *g* *g* for a carrying move (the heaviest payload done that way, held), or OVER TORQUE, HITS THE DESK, DROPS IT at the
  lightest payload it fails at. A new move, `pick_place` (`"carries": true`; checked by `arm_moves.py`): the block is
  in the gripper from the frame that closes on it until it opens; held while the grip (twice 0.5 friction times the
  gripper's 0.2 N.m over 40 mm jaws: 5 N) beats its weight and swing. On Stock every move holds and pick_place carries
  100 g, the shoulder at most 63 %; OK and Good the same (the shoulder 66 %).
- [x] **4. On the Experiments tab:** scheduled for its three variants and payloads, never run; its README, Features, the
  changelog.
  **Done 2026-12-01:** scheduled for Stock, OK and Good (27 runs: nine moves, pick_place at each payload within its cell);
  the maintainer's Start. Not built: watching an arm move in the model viewer (a cell says so); the arm hitting itself
  (0023).

## Open questions

None left (the maintainer, 2026-11-29):

- ~~Stepper arms here, or in 0067?~~ **Left to [0067](0067-stepper-missed-steps.md):** this is the desktop arm on hobby servos.

## Discussion

- 2026-11-28, Claude: written at the maintainer's request, assuming a simple desktop setup.
- 2026-11-28, the maintainer: clamped only; no unclamped build.
- 2026-11-29, Claude: brought up to date with what's built since: the list of builds (`builds.json`) is gone ([0091](0091-the-simulation-built-from-the-add-ons.md) step 4, Decision 0046), so the check runs each variant, its weights from its add-ons (`Software/Simulation/physics/weights.py`); the block URDF loads for a drawing from above or from the side too, and every variant has a drawing, composed from its parent and its add-ons' parts where it has none of its own (0049). Still Discussing.
- 2026-11-29, the maintainer: steppers left to 0067. **Accepted**, with 0082 to 0084; steps under **The work**.
- 2026-12-01, Claude: built, all four steps; Done.
