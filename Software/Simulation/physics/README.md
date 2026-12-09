# Physics simulation (MuJoCo)

**Status: simulated** (built and calibrated against moves known to work on the robot, 2026-11-14).
The balance check (`robot.json` paths.balance_check: every humanoid's, the RoboNova's included since 2026-11-28, is the shared `Software/Simulation/moves/balance.py`) is static: centre of mass over the feet, no
momentum, and it can't follow anything on the floor. This adds gravity, momentum, the floor,
friction, and the servos' strength and speed, on the same model (the robot's URDF, `robot.json` paths.urdf).

| File | What |
|---|---|
| `physics.py` | Run one library move: `physics.py forward_walk`, `physics.py bow_pose --variant gyros-head` |
| `physics.py --record <file> --start auto` | The run to watch: the torso's place and turn and every joint, 30 times a second, with the HUD's readings (centre of mass, tilt, the floor's push on each part and where, each servo's effort, and power estimated from the robot's `electrics` and the variant's battery), and the static balance check of the pose the servos are told to be in at each sample, on the variant's weight (`static`: the robot's own check's figure of that pose, `Robot.figure`, through `robot.json` paths.balance_check), run as the test ladder runs it (`MATRIX_AFTER`, `verdict`), for the model viewer (`../urdf/urdf-viewer.html?physics=<move>&variant=<variant>`; the Move library's *Simulate this move* and the Experiments tab's cells open it) |
| `matrix.py` | **The move check:** every move on each of the robot's variants (a flying robot's: every flight, `flight.py`, with each variant's hover sheet, proposal 0083; a wheeled robot's: every drive, `drive.py`, with each cell's measures, proposal 0084; an arm's: every arm move, `arm_physics.py`, a carrying one at each payload, proposal 0085; and every robot's mapper moves, measured: `measure.py`, proposal 0089) (each on the weights its add-ons give, `weights.py`), the Experiments tab's *+ Move check* asking for them. Some moves (`matrix.py forward_walk wave`, or `--moves bow_pose`) or variants (`--variant stock,current`) only: those cells are redone, the rest kept, except a variant the robot no longer has, whose cells leave the results. A cell's fingerprint (`cells.py`) has the variant's add-on list, its weights and whether it can do the move. **The Control Room's Experiments tab schedules it** (run by `../../Mapping/batch.py` with the experiments) and shows the table, a column per variant. `--table` writes `results.md` again from `results.json`, simulating nothing. Writes `results.md` (a column per variant) and `results.json` (the Control Room's Move library shows them per variant), with each cell's fingerprint and the files it was made from, so the Control Room can tell which cells are out of date. The robot's `robot.json` counts only by the sections the physics reads (`cells.py`, `ROBOT_SECTIONS`: its standing pose, servo, physics and electrics; Decision 0031), so editing a warning or a note marks nothing out of date |
| `weights.py` | **A variant's weights**, worked out from its add-ons (proposal 0091 step 4a): `weights(robot, variant)` is `[(link, kg, point or None)]` against the robot's model (negative: taken off what `robot.json` `"model_includes"` says the model already weighs), `absent(robot, variant)` the links an `own_link` add-on takes away (the dart launcher's). A weight sits at its add-on's `at`, else at its mount in `robot.json` `"mounts_at"`. `validity(robot, variant, move)` (step 4b) says whether a variant can do a library move: `{"valid", "why", "warn"}`, from the move's `needs` (what an add-on gives) and `contacts`. `physics.py` (`build_extra`), `cells.py` and the move library's `"variants"` (`build_library.py`, `basic_moves.py`) read it (step 4c) |
| `test_weights.py` | Its weights equal the old builds' (kept as fixed numbers: the RoboNova's Stock and Current, the example humanoids' stock, ok and good), but the parts the builds never had (the IR receiver, the Bluetooth module), and each move's validity equals its old builds entry; the low ToF without the ESP32 head is refused; part of `Development/check_all.py` |
| `flight.py` | **A flying robot** (proposal 0083): the frame free to move, each drawn motor a thrust site with its twist (robot.json `"thrust"`: each motor's curve of thrust and amps against throttle, which way its propeller turns, its lag), on the desk (`physics.friction`), weighed by variant (`weights.py`); its **hover sheet** (`hover()`: weight, thrust flat out, the throttle it hovers at or "can't lift off", amps, minutes on its battery, robot.json `"electrics"`); and a **simple flight controller** (`fly()`: a PID on height, on place by tilting, a PD on each tilt and the heading, a mixer sharing them among the motors). **Flights** (robot.json `paths.flights`, a `flights.json`): each a list of targets (x, y in the desk's axes, height, heading, the seconds to get there and to hold), a height of 0 landing it; **the verdict** (`verdict()`): *flies*, *can't lift off*, or LEAVES THE BOX, TIPS, LANDS OFF, NO HEADROOM. `flight.py --variant ok --hold 0.3` prints the sheet and a 10 s hold, `--flight desk_hop` a flight's verdict. The example quadcopter's first |
| `test_flight.py` | Its thrust (the sum of the motors at the hover throttle is its weight; balanced, it hovers on its own; one motor cut, it falls; the propellers' twist turns it the right way; Good can't lift off) and its controller (holds 30 cm for 10 s within 2 cm, level within 5 degrees; level again within 1 s of a 15-degree knock; turns to a heading), its flights (the plan, the example's desk hop on Stock, the verdict's words) and the move check's pieces for a flying robot (fingerprints, the + Move check's list, freshness; nothing simulated or written); part of `Development/check_all.py` |
| `drive.py` | **A wheeled robot** (proposal 0084): the chassis free on its wheels (each a cylinder on its own joint, from the drawing), a wheel hung from the drive motor driven through an open differential (a speed actuator: robot.json `"drive"` top speed and torque), one hung from a steering servo steered by it (its drawn range the lock), the rest rolling freely, on the floor (`physics.friction`), weighed by variant (`weights.py`). `numbers()`: wheelbase, track, lock and the bicycle-model sum's turning circle; `run(plan, seconds)`: drive it, `plan(t)` the speed and steering. **Drives** (robot.json `paths.drives`, a `drives.json`): each a list of steps, a speed and a steering angle held for `s` seconds or `cm` along its path, a speed of 0 braking; **the verdict** (`verdict()`): *drives*, or TIPS, PROFILE OFF (its full-lock circle or its stop against its mapper's profile), with each step's measures (how far, how much it turned, its circle, its stopping distance). `drive.py --variant ok` prints its numbers and a full-lock circle, `--drive stop_from_top` a drive's verdict. The example car's first |
| `test_drive.py` | Its model (two driven wheels, two steered, its wheelbase, track, lock and weight), straight at the speed asked, backwards, the full-lock circle each way against the sum (within 5 %: its treads scrub a few %), the differential, a variant's weight; its drives (each step's measures, the profile's numbers, every drive's verdict on Stock, the other words) and the move check's pieces for a wheeled robot (nothing simulated or written); part of `Development/check_all.py` |
| `arm_physics.py` | **An arm** (proposal 0085): its base clamped with its underside on a desk top the rest can hit, each joint a position servo (robot.json `"physics"` `joints`: its torque; the arm's limits and feed rate from `"arm"`), its moves as they are (`paths.arm_moves`, the arm engine's, each from where it starts: `../../Arm/arm_moves.py`), weighed by variant; a carrying move (`"carries"`) with each payload (`payloads_g`) at the gripper's tip while it's closed on it, held while the grip's friction beats its weight and swing. **The verdict:** *holds*, *carries* *g* *g*, or OVER TORQUE, HITS THE DESK, DROPS IT. `arm_physics.py pick_place --variant ok` prints each move's verdict and each servo's most torque. The example arm's first |
| `test_arm_physics.py` | Its model (upright at zero, + leaning forward, the desk under the base), the shoulder's torque held out with 0 and 100 g against the lever sum (within 2 %), every move's verdict on Stock, the payloads, a move into the desk, the verdict's words, and the move check's pieces for an arm (nothing simulated or written); part of `Development/check_all.py` |
| `measure.py` | **What each mapper move really does** (proposal 0089, Decision 0047): each move of the robot's profile with a `"physics"` field (a walker's library move, a car's drive step, a quadcopter's flight targets) run 10 times on a variant, the estimates drawn and seeded (masses ±10 %, friction ±20 %, loaded speed, motor torque or thrust ±10 %); it **passes** in 9 of 10; its numbers (`dx`, `dy`, `dth`, `time_s`, the means; `sx`, `sth`, the spreads) in the robot's own axes. A walker's from standing (a get-up's from lying down, both its library moves to pass), a car's from standing still, measured when its time is up, a quadcopter's from hovering. The move check (`matrix.py`) saves them in `results.json` `"measured"`, and a what if's (`matrix.py --whatif '{"name", "addons"}'`: its mapper moves on its add-ons' weights) in `"measured_whatifs"`; `measure.py --robot Car/Example-Car` prints them |
| `test_measure.py` | The draws (seeded, in range), each kind's move in the robot's own axes, a get-up's two moves, a move with no field, the fingerprints (measure.py and the profile); part of `Development/check_all.py` |
| `cells.py` | What decides one cell (one move on one variant): `physics.py`, the robot's `robot.json` (the sections the physics reads), URDF, meshes, joint map and balance check, and the move's frames, floor, start and end; the variant's add-on list and weights, and whether it can do the move (not the move's notes or status). `matrix.py` saves it; `../../Mapping/freshness.py` checks it (no MuJoCo needed) |
| `results.md` | The latest table, in the robot's folder (`robot.json` paths.physics_results; the RoboNova's: `Humanoid/RoboNova1/Simulation/physics/results.md`) |
| `test_physics.py` | Checks of the physics code: which parts each variant has, and that it reads only the `robot.json` sections its results are fingerprinted by (part of `Development/check_all.py`; skipped without MuJoCo). What the moves do (stands, stays up, gets up) isn't checked here: it's a result, worked out by the Experiments tab's + Move check for each variant (Decision 0015's note, proposal 0079) |
| `search_roll.py` | The search for a sideways roll-over get-up (none found: see below); the RoboNova's own, in its `Software/Simulation/physics/` |

**Any humanoid** (proposal 0086, 2026-11-28): a robot with a block URDF (`../urdf/block_urdf.py`, no
meshes) runs here too, its feet the links named in `robot.json` `physics.feet` (the RoboNova's
`L_foot` and `R_foot` without it) and its balance check the shared one (`../moves/balance.py`). The
example humanoids' results go in their folders (`Humanoid/Example-Humanoid*/Simulation/results.md`),
once their move check has run.

Install: `uv sync --group sim` (or `--all-groups`; `pyproject.toml`) (MuJoCo 4.0.1, Apache-2.0,
about 25 MB with its viewer).

## The model

- **Servos:** each joint a position servo, at most 0.98 N·m (HSR-8498HB, 10 kg·cm at 6 V),
  with the gearbox's inertia (armature 0.005 kg·m²) and friction. **Their range is the
  servo's real one** (values 10-190 through `joint_map.csv`). The URDF's own ±90° limits are
  round the model's zero, which for the knee and ankle is far from the servo's centre (a fault
  in `generate_urdf.py` to fix; the balance check doesn't use the limits).
- **Speed:** a servo carrying the robot moves 1.5 times slower than the no-load speed rule
  (`LOADED`). **Calibrated:** the slowest at which Hitec's own walk, turns and shifts stay up
  (they work on real RoboNovas); at 1.35 the shifts fall, which agrees with the balance check
  ("dips outside the feet between poses"). Measure it from the calibration film.
- **Contacts:** only the robot and the floor (friction 0.8). **Weights:** each variant's
  add-ons' estimates at their places (`weights.py`); the LCD backpack is also a box that can touch the floor.

## What it found (2026-11-14)

- **Getting up with the LCD backpack:** `backward_standup` gets up on every build with the
  backpack, pressing it against the floor with 8-11 N (about 1 kg). So back-lying moves stay
  valid with the backpack (with a warning); only the tumbles are out.
- **A sideways roll onto the front** (so the backpack is never pressed): 256 settings tried
  (`search_roll.py`: one leg planted and driven over; both knees tucked and swung over; the
  arm pressing down and out). The best tips it 38°; none rolls it. The flat backpack and the
  shoulder servos make too wide a base for 1 N·m servos. Dropped.
- **The ladder** (`results.md`): stock, 2 falls (`jump`, `wing_move`); the left grip adds
  `dance_sway` and `cal_wiggle_legs`; the weight of the power-hips and head builds (LiFePO4, SwivelHips, head servo,
  higher up) tips the side-steps and `leg_touch`; the ESP32 head and the dart launcher add
  some walk styles and `right_turn`.
- **Against the balance check:** of the stock robot's moves, 13 the balance check calls
  "check" and 3 it calls "TIPS" stay up here. The static check, which blends poses in
  straight lines, is the more cautious of the two.

A simulation is evidence, not proof: masses, friction and the servos' speed under load are
estimates. Try anything new on the robot held, on a mat.
