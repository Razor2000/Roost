# 0084: The example car on the physics check, as a desktop car

| | |
|---|---|
| **Status** | Done (2026-12-01; accepted by the maintainer 2026-11-29; PC-tested, its move check scheduled) |
| **Opened** | 2026-11-28 |
| **Robots** | The example car ([`Car/Example-Car/`](../../Car/Example-Car/README.md)); then the Baja King |
| **Area** | Simulation (the physics check); the example car's folder |
| **Issue** | (none yet) |

One of four, one for each demo robot other than the humanoid:
[0082](0082-the-example-spider-on-the-physics-check.md) (the spider),
[0083](0083-the-example-quadcopter-on-the-physics-check.md) (the quadcopter), this one (the car) and
[0085](0085-the-example-arm-on-the-physics-check.md) (the arm). Each assumes a **simple desktop
setup**: a small, cheap build of its kind, run on a desk top.

## The problem

The mapping simulator moves the example car by its profile's numbers (how far a drive goes, its
turning circle), worked out by hand. The physics check can't run it: it has no model, and the check
only knows servos holding poses, not wheels that roll and a steering servo. So nothing checks the
car's numbers, or whether a move stops before the edge of the desk it's on.

## The idea

**The desktop setup it assumes:** the small car the example already is, about 22 cm long and 400 g,
front-wheel steering on a hobby servo, one geared DC motor driving the back wheels, a 2S pack, on a
desk top (friction about 0.5) in a desk-sized arena (about 120 × 60 cm) **with its edges as drops**.

- **A model:** the block URDF from its `body.json` (0049): the chassis as a box, four wheels on
  hinges (rolling), the front two on steering joints driven together by the steering servo, the
  drive motor a speed actuator with a top speed and a torque.
- **Its numbers in `robot.json`:** weight, wheelbase, track, the height of its centre of gravity,
  the motor's top speed and torque, the steering's lock (marked guesses).
- **Moves** for a car: drive 30 cm forward and back, full-lock turns each way, a stop from top speed.
- **What it checks:** that it stays on its wheels; the real distance and turning circle against the
  profile's (`car-example.json`), so a wrong number shows; and the **stopping distance**, so the
  mapper keeps it that far from a desk edge.
- **Its variants' weights:** each variant (stock, OK, Good) weighed from its add-ons at their places (`weights.py`, 0091) (a scanner up
  high raises its centre of gravity).

Then the Experiments tab's *+ Move check* schedules it, a column per variant.

## Why it's worth it

**The point of filling the examples out** (the maintainer, 2026-11-28): a new robot is made from its
kind's example and inherits everything from it (`Software/addrobot.py`, 0049), so the more an example
has, the less a real robot builds from scratch. The stages from Get it working on then replace each
inherited guess with the robot's exact numbers, until its simulation and ROS 2 files are its own
([0054](0054-a-model-page-for-every-robot.md) lists which stage measures which fact).

It checks the car's profile numbers by physics, not by hand; it makes "don't drive off the desk" a
number the mapper can use; and it's the base 0070 builds the full car handling on, for the Baja King.

## What it would change

- **Shared or a robot's?** Shared: wheels, steering and a speed-driven motor as parts the physics
  knows, a "stays on its wheels, ends where it should" verdict, and a drop at an arena's edge
  (`Software/Simulation/`), for **every car** (agreed): an arena says which of its edges are drops, and
  the mapper keeps any car its stopping distance from them. The car's: its numbers, `mounts_at` and moves, in its folder.
- It's the simplest part of [0070](0070-car-handling.md) (car handling): a plain friction contact,
  no tyre slip curve, no suspension, no slopes or grass.
- Builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the block URDF).
- Decisions to read first: [0015](../Decisions/0015-physics-simulation.md), 0035.
- **Safety:** simulated only. A car on a desk can drive off it: when a real desktop car is used, a
  hazard line for it (a fall from the desk; a lip or a stop at the edges, a low top speed, the stop
  key) goes in `../Hazard-Log.md` beside R1 and R2.

## How we'd know it works

PC-tested: a car with known wheelbase and lock turns in the circle the bicycle-model sum gives, on
level ground. Simulated: the move check scheduled for its three variants, with each move's distance
and turning circle beside the profile's.

## Other ways

- **Keep the hand-worked numbers:** fine for the mapper, but nothing tells when they're wrong.
- **A ready-made vehicle model** (MuJoCo's examples, Gazebo's): check the licence; it wouldn't match
  the body drawing (Decision 0039).

## The work

Built in phase 4, after 0049, in this order: 0082, 0083, 0084, 0085, then 0089 (`NEXT-STEPS.md`). Each step is PC-tested; the move check's results are scheduled, never run (Decision 0019).

- [x] **1. Wheels and steering in the model:** block_urdf gives a wheel part a cylinder on a joint that turns round and
  round, and the steering servo the front wheels' steering joints, driven together; the drive motor a speed actuator (a
  top speed, a torque); `robot.json` its numbers (weight, wheelbase, track, centre of gravity's height, top speed, torque,
  steering lock: guesses). Done when: on level ground it turns in the circle the bicycle-model sum gives (a test).
  **Done 2026-12-01, PC-tested:** `block_urdf.py` makes a "wheel" part its own link, a cylinder (`robot.json` `"drive"`:
  32 mm radius, 22 mm wide) on a continuous joint about its axle (+ rolls it forward). `Software/Simulation/physics/drive.py`
  (`Car`): the chassis free on its wheels; a wheel hung from the motor driven through an open differential (a tendon,
  a speed actuator: 0.8 m/s at most, 0.1 N.m at the axle), one hung from the steering servo steered by it (a position
  actuator, its drawn range the lock); `numbers()` (wheelbase and track from the drawing, the sum's circle). The example
  is now the desktop car: 400 g (`variants.json`), a 2S pack, wheels 130 mm apart (the drawing had 200 mm), a desk's
  friction, `mounts_at`, its block URDF. One steering joint turns the front axle, as the drawing has it (not a
  steering joint on each wheel): the same bicycle-model circle. At full lock it turns on 253 mm against the sum's
  242.5 mm, each way: its wheels touch at both edges of the tread and scrub, about 3 % (at 0.05 m/s too, so not
  speed); within the test's 5 %. `test_drive.py` (7 checks).
- [x] **2. The car's moves:** drive 30 cm forward and back, full lock each way, a stop from top speed (`paths.drives`: a
  speed and a steering angle over time). *Needs judgement* (their format, as 0083's flights).

  **The format** (written out 2026-12-01, agreed by the maintainer the same day, braking not coasting; built, PC-tested: `drive.py` `run_drive()`, the example's `Simulation/drives.json`, its full-lock drives 12 s to go once round): `robot.json` `paths.drives`
  names `Simulation/drives.json`:

  ```jsonc
  {"about": "...", "drives": [
    {"name": "forward_back", "about": "30 cm forward, stop, 30 cm back",
     "steps": [{"speed_cm_s": 30, "cm": 30}, {"speed_cm_s": 0, "s": 0.5},
               {"speed_cm_s": -30, "cm": 30}, {"speed_cm_s": 0, "s": 0.5}]},
    {"name": "full_lock_left",  "steps": [{"speed_cm_s": 15, "steer_deg": 30, "s": 12}]},
    {"name": "full_lock_right", "steps": [{"speed_cm_s": 15, "steer_deg": -30, "s": 12}]},
    {"name": "stop_from_top",   "steps": [{"speed_cm_s": "top", "s": 1.5}, {"speed_cm_s": 0, "s": 1}]}
  ]}
  ```

  - **A step** asks for a speed (`speed_cm_s`, + forward; `"top"`: its `drive.top_speed_m_s`) and a steering angle
    (`steer_deg`, + to its left, kept from the step before if not named), held until `s` seconds have passed or it has
    gone `cm` along its path (one or the other). The motor and the servo get there as fast as they can (not ramped):
    what a real car's commands do.
  - **Stopping** is a speed of 0: the motor holds its wheels still (an H-bridge's brake), so `stop_from_top` measures
    the braking distance. (The other choice, coasting with the motor off, stops further: say if you'd rather.)
  - Centimetres, as the flights. A drive starts where it is, facing forward, standing still.
  - The verdict (step 3) reads `forward_back`'s distances and `full_lock_*`'s circles against the profile's
    (`car-example.json`), and `stop_from_top`'s stopping distance.
- **Step 3 done 2026-12-01, PC-tested:** `drive.py` `verdict()` and `check()`: *drives*, or TIPS (off its wheels), PROFILE OFF
  (a full-lock circle more than 25 % from the circle the profile's turning moves imply, or a stop longer than its
  `stop_m`), with each step's measures. On Stock: forward_back 30 cm each way, braking in about 2 cm; full lock a
  26 cm circle (the profile's turns imply 24); from its top speed (0.8 m/s) it stops in 16.4 cm, so the profile's
  `stop_m` is 0.17 m; every drive's verdict *drives*.
- [x] **3. The verdict:** on its wheels; the distance and turning circle beside its profile's (`car-example.json`), so a
  wrong number shows; its stopping distance.
- [x] **4. Drops at an arena's edges** (every car, the maintainer 2026-11-28): an arena says which of its edges are
  drops, and the mapper keeps a car its stopping distance from them. *Needs judgement* (the arena format's word).

  **The format** (written out 2026-12-01, agreed by the maintainer the same day, sensors not seeing a drop; built, PC-tested):

  - **An arena's `"drops"`:** a list of edges, each `[x1, y1, x2, y2]` in metres like a wall, kept apart from
    `"walls"`, so every arena today stays as it is. The table top's four edges move from `walls` to `drops`.
  - **What the simulator does at a drop:** a robot can't cross it (as now: it stops there, as if it fell, and the run
    counts it as a fall); **its distance sensors don't see it** (there's nothing to bounce off), as a real one's
    don't, so a car that only feels its way finds the edge too late. A downward-looking add-on (a cliff sensor) would
    see it: not in this step.
  - **The mapper keeps every car its stopping distance from a drop:** the car's profile gets `"stop_m"` (the example's
    from its move check's `stop_from_top`, rounded up), and the explorer never plans a move that ends nearer a drop
    than that. The arena tells it where the drops are (as a desk's edges are known before it starts).
  - **Built:** `rnmap/sim.py` (`Arena.drops`, `falls()`; a robot over one reports `F` and its run ends, the score's
    `fell`), `rnmap/profile.py` (`stop_m`), `rnmap/explorer.py` (`drops=`: the squares within its radius and stop_m
    of a drop blocked for good, and whatever chose a move, one that would take it nearer is swapped for one that
    doesn't, else it stops), `run_sim.py`, `run_robot.py` and the Control Room's `app.py` pass the arena's drops; the
    arena editor draws them dashed red; the table top's edges are its drops. Found: the stock car feels its way, so on
    a bare desk nothing corrects its drift (up to 22 cm in 60 moves), and one run in three went over an edge it
    believed it was clear of (`test_drops.py`): the case for a cliff sensor or a fix from outside.
- [x] **5. On the Experiments tab:** scheduled for its three variants, never run; its README, Features, the changelog.
  **Done 2026-12-01:** a wheeled robot's drives are its moves in the move check, as 0083's flights: `matrix.py` (each
  drive on each variant, each cell's measures in `results.json`, its own `results.md`), `cells.py` (fingerprinted by
  `drive.py`, the model, the drawing, the profile, robot.json's drive and physics), `batch.py`, `freshness.py`, the
  Experiments table's colours; `test_drive.py` (18 checks). Scheduled for Stock, OK and Good: the maintainer's Start.
  Not built: watching a drive in the model viewer; the Hazard Log line for a real desktop car (when there is one).

## Open questions

None left (the maintainer, 2026-11-29):

- ~~One rear drive motor, or two steering by speed?~~ **One rear motor and a steering servo**, as its drawing has it.

## Discussion

- 2026-11-28, Claude: written at the maintainer's request, assuming a simple desktop setup.
- 2026-11-28, the maintainer: edge drops, yes, for every car, not only the desktop one.
- 2026-11-29, Claude: brought up to date with what's built since: the list of builds (`builds.json`) is gone ([0091](0091-the-simulation-built-from-the-add-ons.md) step 4, Decision 0046), so the check runs each variant, its weights from its add-ons (`Software/Simulation/physics/weights.py`); the block URDF loads for a drawing from above or from the side too, and every variant has a drawing, composed from its parent and its add-ons' parts where it has none of its own (0049). Still Discussing.
- 2026-11-29, the maintainer: one rear motor and a steering servo. **Accepted**, with 0082, 0083 and 0085; steps under **The work**.
- 2026-12-01, Claude: step 1 built; the drive format (step 2) and the arena's drops (step 4) written out under them for the maintainer.
- 2026-12-01, the maintainer: both formats agreed (braking; sensors don't see a drop). Claude: steps 2 to 5 built; Done.
