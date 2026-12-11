# Mapping: simulator, mapper and explorer

**Status:** simulated (since 2026-11-12), and PC-tested with the demo robot in the Control Room; not yet run on a
real robot. A 2D arena and a simulated robot (any robot with a profile, the RoboNova first) to develop
and score the mapping **before the robot walks a step**, and the mapper and explorer that will
run against the real robot unchanged. Pure Python, standard library only. Background:
`../../Humanoid/RoboNova1/Mission/Mapping.md`.

| File | What it is |
|---|---|
| [`rnmap/`](rnmap/) | **The shared core** (no files, no screen): simulator, mapper, explorer, scoring, PNG drawing. The same code is meant for the Control Room (see "Sharing with the Control Room") |
| `run_sim.py` | Run one of a robot's variants (`--robot`, `--variant`; its main one if not named), worked out from its add-ons, in an arena (map picture, log, score), or compare every variant of the robot |
| `run_robot.py` | **Drive the real robot** over Bluetooth and map live (or `--sim VARIANT` of `--robot`: a simulated one speaking its protocol); its links are `../Links/transports/serial.py` and `sim.py` |
| `map_log.py` | Build a map from a saved log: the simulator's, or the real robot's |
| `test_robot_program.py` | Runs the robot's own programs (`Mapping-Robot.bas`, `Calibration.bas`) on the PC with pretend sensors and checks every line they send (17 checks) |
| `rnmap/protocol.py` | The distance sensors' calibration curves (a raw reading to cm), read from each sensor's `"raw_cm"` in [`../sensors.json`](../sensors.json) (proposal 0119); the letters and report lines themselves are the letters dialect, [`../Links/dialects/letters.md`](../Links/dialects/letters.md) |
| [`robots/`](robots/) | **Robot profiles**: one JSON per robot, its size, moves (role, command letter, how far each goes) and variants. `robonova1.json` (walk distances from the model; **turn angles are guesses** until the calibration), plus example `hexapod-example.json`, `car-example.json` and `quadcopter-example.json` |
| `rnmap/profile.py` | Loads and checks a profile (`stop_m`: how far it goes once told to stop from its top speed, kept from an arena's drops) |
| `test_drops.py` | An arena's drops: the table top's, no sensor seeing one, a robot falling over one, the explorer keeping the car its stopping distance away (part of `Development/check_all.py`) |
| `physics_ready.py` | **Physics before the arena** (proposal 0089, Decision 0047): `check(rb, variant, moves)` says which mapper moves an arena run may use: refused with no physics model, a failing (or unchecked) get-up, or too little left to drive it (a walker: forward and a turn each way; a car: forward, backward and a turn each way; a quadcopter: takeoff, land, forward and a turn each way); a move that fails, or has no `"physics"` field, left out with why; its move check needed first when its results are missing or out of date; the passing moves' measured numbers. No MuJoCo. **Every arena run asks it** (0089 step 4): `simrun.profile_for()` runs a variant on the moves it passed, moved by the measured numbers (a spread never below the profile's), a refused run skipped with why; a run's fingerprint includes them, so a table goes out of date with the physics it used; `batch.py` refuses scheduling a variant that can't run, queues a missing move check first (a what if's too: its mapper moves on its add-ons' weights), draws each run's own variation from the physics too (`run_spreads`: walk and turn spread, the veer; the battery's sag stays the profile's), leaves robots with no physics model out of Everything and their rows out of the tables, and each arena table's header says which physics results it used and the moves left out. **On the Experiments tab** (step 5): + New greys a variant the check refuses, with why, notes one whose move check runs first and the moves the physics left out, and offers + Move check for a robot that needs one; the Move library shows each move's measured numbers beside its verdict |
| `test_physics_ready.py`, `test_robot/` | Its tests, on a small test robot with a model and saved physics results (the real check, no way round it), and on the real robots as they are (part of `Development/check_all.py`) |
| `testbots.py`, `test_nova/` | **The arena tests' robot:** the test RoboNova (the RoboNova's profile, variants, add-ons and model, with physics results of its own in which every mapper move passes), registered for a test only (`robots.TEST_ROBOTS`; its runs know it as `testnova`), since the RoboNova itself is refused in the arena (its get-ups fail in the physics); `test_batch.py`, `test_freshness.py`, `test_replay.py` and the `smoke` experiment run on it |
| `rnmap/fit.py`, `make_fits.py`, `fits.json` | A variant's **fit** (what the simulator needs, worked out from its add-ons); `fits.json` is every mapping robot's variants' fits for the Control Room's page, **generated** by `make_fits.py` |
| `rnmap/fit.py` | **A variant's fit** (proposal 0091): its sensors (each model, direction, height from its mount and scan time), heading sensor, position fix and the robot's move set, worked out from its add-ons; PC only. The simulator takes one (`SimRobot(arena, profile, fit)`) as well as an old key until 0091's step 3c. `test_fit.py` checks the old keys give the same fits, and map the same |
| `arenas/` | Arena E (1.5 × 1.5 m, three boxes) and E+ (2 × 2 m, a dead end, five boxes), from `Humanoid/RoboNova1/Mission/Obstacle-Course.md`; **Arena A** (`arena_a.json`): Course 1 (draft), the real course from `Media/Private/005.mp4` (4 × 2 m, blocks estimated from the video; extra keys `zones` and `route` are notes the simulator ignores); the **Table top** (`table_top.json`): a 1.2 × 0.6 m table top for the early checks (stages 1-5, standing or held: walks are on the floor, Hazard M3) and the arms, which never map: it says `"maps": false`, so no experiment uses it (like a robot profile's), and its edges are **drops** (`"drops"`, proposal 0084): edges listed like walls, which a simulated robot falls off (a report line `F`: the run ends there, its score's `fell`) and no distance sensor sees, and which the explorer keeps a robot its radius and its profile's `stop_m` (its stopping distance) from, whatever chose the move; a robot that feels its way can still drift over one (`test_drops.py`) |
| [`results/`](results/) | **The generated tables** (`batch.py`): every experiment's results, `.md` for the docs and `.json` for the Control Room, each saved with what it was made from |
| `freshness.py` | Are the saved results (these tables, the physics results, the simulation player's data) still up to date, and if not, what changed (the Control Room's ↻ Rerun buttons) |
| `simrun.py` | One run as an experiment runs it: with `run_sim.py` and `rnmap/`, the code a run's fingerprint covers |
| `out/` | Generated maps, logs and scores |

## Running it

The project's Python environment (Python 3.13 with pyserial, set up 2026-11-13; any Python 3.8+ works):

```bash
.venv/Scripts/python.exe Software/Mapping/run_sim.py --variant gyros-head
```

| Command | Does |
|---|---|
| `run_sim.py --list` | The robot's variants |
| `run_sim.py --variant current --seed 3` | One run: `out/E_current_s3.png` (map), `.log` (the robot's lines), `.json` (score) |
| `run_sim.py --arena arenas/arena_e_plus.json --variant gyros-head` | Another arena |
| `run_sim.py --arena arenas/arena_a.json --variant gyros-head --mode route` | **Route mode** (`--mode find` is find mode): follow the arena's `route` in order (through every section), then explore what's left, then home. Mapping alone stops once it can *see* everything, so it may never walk into the last section (Decision 0013). `run_robot.py` takes `--course` too |
| `run_sim.py --compare --seeds 10` | Every variant of the robot, 10 runs each → `out/results_E.md`, a quick look (the tables for the docs come from `batch.py`) |
| `run_sim.py --robot car-example --variant ok` | Another robot (any profile: a name in `robots/index.json`, or a path to a `.json`) |
| `run_sim.py --robot robonova1 --variant gyros-head` | One of the robot's variants, run from its add-ons (its fit, `rnmap/fit.py`): `out/E_gyros-head_s1.png` |
| `map_log.py out/E_gyros-head_s1.log --arena arenas/arena_e.json` | Rebuild a map from a log, and score it |
| `batch.py schedule --arenas arena_a --variants robonova1/stock` | **An experiment:** many runs at once, scheduled (see below) |

In the map picture:
- grey = unknown, white = free, black = obstacle
- blue = the true walls and boxes
- green = where the robot really walked, red = where it thought it walked.

The gap between green and red is the position error.

### Experiments: many runs, scheduled, kept (`batch.py`)

An **experiment** (`experiments/<name>.json`) lists arenas, **variants** (`"robonova1/current"`: a
robot with one of its variants), optionally **what ifs** (`"whatifs": [{"robot",
"name", "addons": [{"addon", "settings"?}]}]`: a robot with add-ons its variants don't have
together; the name is lower-case letters, digits and dashes, not one of its variants'; proposal
0091), modes (`map`, `route`, `find`), seeds and a move limit; `batch.py` runs every combination on
all but one of the PC's cores and writes `results/<name>.md` (a table) and `.json`. A run is a
robot's variant: the simulator reads its **fit** (`rnmap/fit.py`, worked out from its add-ons by
`simrun.fit_of`, once for every seed). Each run's result is kept in `out/batch/cache/`, keyed by
the arena, the robot's profile, the **fit** (its sensors, heading, fix and moves: not the variant's
name, so two variants with one fit share their runs, each still its own row), the mode, seed and
move limit, and the simulator's code (`simrun.py`, `run_sim.py` and `rnmap/`, not `batch.py`
itself): run it again and only what changed is computed. (The old simulator keys and the
`"robots"` and `"stages"` options went in step 3c of proposal 0091: the queue's items were rewritten as the
variants they stood for.) The table is saved with what it was made from (each row's fingerprint,
every input file's, the experiment's settings), so **`freshness.py` can tell when it's out of
date** and why; the Control Room's Experiments tab lists every saved result that way (these tables,
the physics results, the simulation player's data) with **↻ Rerun now**. After any full run,
every other experiment whose runs are now all in the cache has its table rewritten too
(`refresh_covered`, seconds): every experiment uses an 800-move limit (Decision 0024), so one
**Everything** run brings them all up to date. Course 1's 360 runs (30 seeds) take about 90 s;
again, a second. Each count in a table carries the range it really supports (Wilson, 95 %): two
rows differ only if their ranges don't overlap.

**Options with no name, and a table per arena** (proposal 0079, being built): the queue also takes
just the options, **variants** (each a robot with one of its own variants, `robonova1/stock`: what
+ New sends, `options()["variants"]`, `robot_variants()`) and/or what ifs (`batch.py schedule
--arenas ... --variants ...`, `schedule_spec`), shown by a summary of them (*robonova1 stock,
current · arena_e · map · 30 runs each, up to 800 moves*), and
nothing is written to `experiments/`. Every full run (30 seeds or more, `FULL_SEEDS`; not the
tests' `smoke`), named or not, puts its rows into **its arena's table**:
`results/arenas/<arena>.md` and `.json`, a row per robot, variant (a what if marked "(what if)", and
its row carrying its add-ons to run or watch it again), mode and move limit (the latest full run of
it), listed in `results/arenas/index.json`. A row saved before runs were by variant (it has only its
old `"stage"`) is out of date, shown by its old stage's name, until a run by variant replaces it. After each run, every other row whose
runs have changed and are all in the cache is made again from it. Fewer seeds is a quick look
(`out/batch/quick/quick-<fingerprint>.md`). Everything is every robot's every variant in every arena and mode (`everything_spec`). The experiments and their tables stay until the
proposal's later steps move everything that reads them to the arenas' tables. `freshness.py`
checks each arena's table row by row (a row is out of date when the runs it was made from would
now have other fingerprints), names the files that changed since its rows were written (the
table's `made_from`), and its rerun queues exactly the out-of-date rows, in as few sets of
options as that takes (`rerun_specs`: one, when the whole table is out of date).

| Command | Does |
|---|---|
| `batch.py list` | The experiments and how many runs each is |
| `batch.py run <name>` | Run one now |
| `batch.py run <name> --seeds 5` | **A quick look:** seeds 1-5 only (about a sixth of the time for a 30-seed experiment), to `out/batch/quick/<name>.md`, never `results/`. Its runs are cached for the full experiment. `schedule` takes `--seeds` too |
| `batch.py schedule <name> --note "why"` | Add it to the queue. **Nothing runs** |
| `batch.py schedule --arenas arena_e --variants robonova1/stock,robonova1/current --modes map,route --note "why"` | Add just the options (each comma-separated, or `all`; `--modes` defaults to `map`, `--seeds` to 30, `--moves` to 800), checked as the form's are. **Nothing runs** |
| `batch.py queue` / `unschedule <n>` | What's scheduled / take one off |
| `batch.py start` | Run the queue, in order (experiments and move checks) |
| `replay.py <arena> <robot> <variant> <mode> <seed>` | **Watch a run:** one run again (a what if: its add-ons are looked up from its saved row or its experiment), recorded move by move for the player (the Control Room's ▶ and ▶ All on a results row) |
| *(Control Room)* **+ Move check** | Queue the physics test ladder for some moves and variants (`schedule_moves`: `../Simulation/physics/matrix.py`, for any robot with a move library and a model) |
| *(Control Room)* **+ New** | Tick the arenas, each robot's own variants and the modes (and how many times to run each combination); `batch.check_spec` checks it and it's queued with no name (`schedule_spec`); nothing is written |
| `batch.py schedule --arenas all --variants all --note "why"` | The same, every robot's every variant |
| `batch.py status` | Progress |
| `freshness.py` | Every saved result: up to date, or what changed since (the same list as the Experiments tab's *Up to date?*) |
| *(Control Room)* **+ Everything** | Queue every combination (`everything_spec`): every arena and mode, every robot's every variant, 30 runs each, as one set of options. Nothing runs until Start |

**No experiments by name any more** (proposal 0079): the eight named experiments and their
tables were removed on 2026-11-27, to be run again by variant; `experiments/` keeps only `smoke`,
which the tests run (into a temporary folder).

**Scheduling is not running** (Decision 0019): Claude (or anyone) can schedule; the maintainer
presses Start, on the Control Room's **Experiments** tab (or `batch.py start`). That tab shows the
queue (who scheduled what, and why), progress, Stop (after this experiment, or now) and the
results tables. `batch.py` also writes `results/arenas/index.json` (each arena's table, with its
robots, stages and modes), so each arena's ✎ dialog in the Control Room shows its results, even on a
hosted copy with no server. *End* in the tables = came within 30 cm of the arena's finish (or its route's
last point); `–` if it has neither. `test_batch.py` tests it (part of `check_all.py`).

**Watching a run** (`replay.py`): the tables keep only numbers, so a run to watch is simulated
again with the same code (`run_sim.run`, whose `on_step` records each move without changing
the run) and kept in `out/batch/replays/` under the run's fingerprint. `test_replay.py` checks
that a watched run's numbers equal its row's run. The results now also keep each seed's result
(`each`) and the move limit, so the page can say which seeds did what.

## How it works

```
explorer ──move──► robot (simulated, or real later) ──report lines──► mapper ──map──► explorer
```

- **The robot** (`rnmap/sim.py`, `SimRobot`) runs library moves with the noise of a real
  floor:
  - each run draws how far its steps and turns really go (±10 % walks; stock turns ±25 %,
    because they slip)
  - walks veer slightly, and the NiMH pack sags over the run.
  - It bumps into walls, and reports in the same lines the real robot will send
    (`M` move, `B` bump, `H` heading, `R` angle and distance, `D` done).
- **The mapper** (`rnmap/mapper.py`) never sees the truth:
  - position: it adds up each move's nominal odometry, and takes the heading sensor's
    reading when there is one
  - map: it keeps a grid of 5 cm squares, marking free squares along each beam and an
    obstacle at its end (sonar: a weak vote along an arc, because the echo could be anywhere
    in the cone).
- **The explorer** (`rnmap/explorer.py`) knows nothing about legs or wheels; it only knows the
  profile's moves and how far each goes:
  - heads for the nearest **frontier** (the edge between seen floor and unknown) inside the
    arena, along a planned path
  - each step, it predicts where every move would end up and picks the one that gets closest
    to a point a little way along the path
  - keeps out of a safety zone around obstacles (squeezing through only on the way in or
    home, when nothing else gets there)
  - after a bump, remembers which moves failed there and tries the others
  - walks home to the door when nothing is left.
- **Scoring** (`rnmap/score.py`): coverage, wall error, phantom walls, boxes found, return
  error, as defined in `Humanoid/RoboNova1/Mission/Obstacle-Course.md`.

## Results: every sensor fit

**Variants** (Decisions 0033, and 0091's proposal): what the robot is fitted with is a **variant** (the stages
themselves are the 18 in `../stages.json`; mapping is stage 11, Map, with Route and Find beside it).
The simulator's own keys (`"6"`, `"7L"`, ...) went in step 3c of proposal 0091: the experiments, the tables, the saved
results, `run_sim.py` and the Control Room's demo robot are all by variant (a robot's own variant, its name from its
`variant.json`), each run from its **fit**, worked out from its add-ons. The Control Room's page can't read the robots'
folders, so it gets every variant's fit from [`fits.json`](fits.json), **generated** by `make_fits.py` (a test fails when
it's out of date; run `make_fits.py` after changing a variant's add-ons). A row saved before runs were by variant (only
its old stage) is out of date, and a rerun runs its robot's every variant. `batch.py tables` rewrites every table from its
saved results without running anything (after a change to how they look).

The numbers are in the generated tables, 30 runs per variant with the range each count really
supports: each arena's table, a row per robot, variant and mode: [`results/arenas/arena_e.md`](results/arenas/arena_e.md),
[`results/arenas/arena_e_plus.md`](results/arenas/arena_e_plus.md) and [`results/arenas/arena_a.md`](results/arenas/arena_a.md)
(every robot's every variant, + Everything; the tables by stage before them were removed on 2026-11-27, proposal 0079). The Control Room's
simulated-sensors dialog (on the Map page) reads arenas E and E+'s, and its Experiments tab says when one is out of
date and reruns it. The sonar-hips, head-no-compass, head, sonar-head and
esp32 fits use the SwivelHips body (with the LiFePO4: the RoboNova's power-hips variant), whose turns are the real SwivelHips moves (20° each, 3.4 s).

**Done** means the run did what its mode is for, judged on where the robot really went
(Decision 0023, `simrun.py`): **map**: mapped 95 % and stopped within 30 cm of the start;
**route**: came within 30 cm of every route point in order, then home; **find**: came within 30 cm
of the finish, then home. Each run also says why it wasn't done. **Thought done** is what the robot
believed (explored, turned for home, stopped before running out of moves), wherever it really was;
**End** is whether it came within 30 cm of the finish, whatever the mode.

**What it says** (the same pattern in arena E+):
1. **A scanning, narrow-beam sensor is the biggest step:** far more of the room mapped, and
   walls a few centimetres out instead of tens (touch and the fixed sonars against head). A fixed sensor sees
   only straight ahead.
2. **A heading sensor is the second:**
   - with one, the map lines up with the room and the robot gets back to the door
   - without one (head-no-compass, head-no-compass-stock-body), it ends well away from the door, and the map comes out rotated.
3. **Steady power + hip yaw (the power-hips variant) help most when there's no heading sensor:**
   - from head-no-compass-stock-body to head-no-compass, it ends nearer the door
   - with a compass, it adds little *to the map* (head-stock-body vs head).
   - It still matters for the route by its moves alone (stage 10), which has no sensors to correct
     its turns.
4. **Sonar makes blurry maps:** its wide beam smears walls and can close doorways (sonar-head vs head).
   It's better for not hitting things than for mapping; for maps, use IR or ToF.
5. **The ESP32 head** (esp32) gives the best maps fastest; with LiDAR (esp32-lidar), fastest of all,
   with the most consistent return.

**Caveats:**
- These are a simulation's numbers. The turn and sensor models are estimates, and the
  ranking matters more than the exact figures.
- Without a scanning sensor (touch, the fixed sonars) the robot often runs out of moves before it's
  done: it can't see enough to plan. With one, nearly every run finishes. Three explorer
  changes were tried for these fits (2026-11-12): targets chosen with the turning counted
  in, steps allowed along the planned path, and the look-around sweep below. Each traded one
  score for another; none was better overall. Most of these runs' moves are turns, and each
  slipping turn adds heading error that nothing corrects. The fix is hardware: a heading
  sensor and a scanning sensor (the head variant).
- For a robot profile without SwivelHips (the car and spider examples), head and head-stock-body,
  and head-no-compass and head-no-compass-stock-body, are the same robot.
- Calibrate's (stage 5) real measurements go into the RoboNova's profile (`Humanoid/RoboNova1/robonova1.json`) and `rnmap/sim.py`; the
  tables then show as out of date in the Control Room, with a button to rerun them.

### Look-around: fewer bumps for a sensor that only looks ahead

`--look 30` (in `run_sim.py` and `run_robot.py`): at each new spot, 40 cm apart, the robot
turns 30° left, 60° right and 30° back, reading as it goes, so its body does a pan servo's
job. Left and right turns cancel out, and so does most of their error. Arena E, 10 runs:

| Variant | Look | Coverage | Wall error | Back at the door (median / worst) | Thought done | Bumps |
|---|---|---|---|---|---|---|
| sonar | off | 70 % | 25 cm | 44 / 179 cm | 5 / 10 | 22 |
| sonar | 30° | 58 % | 33 cm | 53 / 157 cm | 9 / 10 | **10** |
| two-sonars | off | 71 % | 23 cm | 57 / 130 cm | 10 / 10 | 15 |
| two-sonars | 30° | 51 % | 30 cm | 63 / 96 cm | 9 / 10 | **11** |

It halves the bumps and finishes more often, but maps less. For a humanoid, every bump risks
a fall, so it's worth trying on the real robot with the sensors variant. It's off by default.

## Extras: more sensors and position fixes

The extras from `Humanoid/RoboNova1/Mission/Addons.md` and `Humanoid/RoboNova1/Mission/Positioning.md` that the simulator can model,
in the same tables: **two-sonars** (angled ±30°, no pan servo), **laser-head** (laser rangefinder
on a pan servo + compass), **sonar-uwb** and **head-uwb** (UWB position fixes), **head-beacons** (IR beacons:
position and heading) and **head-camera** (an overhead camera: position and heading).

**What it says:**
- **Fixes that give heading as well as position (head-beacons, head-camera) are the best results of any
  variant:** the most accurate walls and the nearest return to the door.
- **UWB alone (position only) helps,** but its maps are a little worse than beacons' or the
  camera's, because heading is still the problem.
- The mapper blends each fix with its own estimate according to how accurate each is (a
  simple Kalman update), so a rough fix nudges and a precise one takes over.

## Other robots: profiles

Nothing in `rnmap/` is RoboNova-specific. A robot is a JSON profile in `robots/`:
- its **size** (`radius`, for keeping clear of walls)
- its **moves**, each with a **role** (`forward`, `backward`, `turn`, `strafe`, `rest`,
  `recover`, and for a flying robot `takeoff` and `land`), the **command letter** its
  controller understands, and how far it goes
  (`dx`, `dy` in metres, `dth` in degrees) with its spread (`sx`, `sth`) and time
- its **commands** for scanning, stopping and the start-up header
- **variants**: the same robot with different hardware (for the RoboNova, `stock` and
  `power_yaw`), each with its own noise (walk and turn spread, battery sag, veer).

The explorer chooses among whatever moves the profile has, so a car with arcs, a spider
that walks sideways and a humanoid with shuffles all use the same code. `profile.py` checks
a profile when it's loaded (missing roles, duplicate letters).

Example results in arena E (5 runs each):

| Variant | Robot | Coverage | Wall error | Boxes | Back at the door (median / worst) | Bumps |
|---|---|---|---|---|---|---|
| head | Car (arcs, no strafe) | 92 % | 8 cm | 2.6 / 3 | 16 / 18 cm | 4 |
| esp32-lidar | Car | 88 % | 7 cm | 3.0 / 3 | 9 / 15 cm | 1 |
| head-camera | Car | 98 % | 4 cm | 3.0 / 3 | 4 / 11 cm | 27 |
| head | Spider (crab walk) | 94 % | 7 cm | 2.8 / 3 | 12 / 16 cm | 4 |
| esp32-lidar | Spider | 92 % | 6 cm | 3.0 / 3 | 9 / 17 cm | 3 |
| head-camera | Spider | 96 % | 4 cm | 3.0 / 3 | 10 / 13 cm | 9 |

The car bumps more because it can't turn on the spot. Both are made-up profiles; a real one
comes from measuring the robot.

**Heights** (Decision 0017): an arena may give `wall_height` or `wall_heights`, `box_heights`
(default 40 cm: tall, as before), a `bridge` zone's `clear_m` (the gap under it) and `height`,
and a `cables` zone's `height` (default 1.5 cm). A robot profile may give `height_m`, `step_m`
(what it walks over), `sensor_height_m` (one number, or per sensor kit) and `flight_m` (flying);
a `jump` move its `clears_m`. Then the simulator only counts a collision where the heights
overlap, and a sensor only sees what's at its height (a sonar's cone spreads up and down). The
map stays flat. A bump is remembered: the sensor looking over it can't clear it.

**Low sensors** (Decision 0018, `../../Humanoid/RoboNova1/Addons/Low-Sensors/`): the **head-low** variant adds two low
Sharp IRs (±25°, 6 cm up) as a second sensor (`S2`, `K` / `Q` lines), and **esp32-low** a low 8-zone
ToF. What they change on Course 1 (far more runs get home; esp32-low a quarter of the bumps; no
clear difference in reaching the end) is in `../../Humanoid/RoboNova1/Addons/Low-Sensors/README.md`, from a table by
stage removed on 2026-11-27 (**not yet re-run**: it needs a RoboNova variant with the low sensors). What the low sensor
sees, the head-height sensor can't erase.

**What heights showed on Course 1** (from tables by stage removed on 2026-11-27, proposal 0079: **not yet re-run**,
redone by variant in arena A's table):
- **The RoboNova** (31 cm, sensors at 17-32 cm) can't see the low blocks (the case 12 cm, the
  dumbbells 20, the small box 10; it does see the 30 cm speaker) and walks into them: many
  bumps, and only about a third to a half of its runs get home. Mapping or finding its own
  way, it almost never reaches the finish. **It needs a low sensor** for this course.
- **The quadcopter** (flying at 20 cm) flies over them and under the bench seat, and reaches
  the finish in nearly every run, by waypoints or finding its own way.

Numbers like these are quoted from the results tables only, never copied into the docs: a
count from a handful of runs is mostly chance (`batch.py` prints the range each one supports).

**A quadcopter** (`quadcopter-example.json`, kind `quadcopter`, 2026-11-14): an indoor quad
about 20 cm across with prop guards, flying in short steps and hovering between them. The
runners (`run_sim.py`, `run_robot.py`, the Control Room) **take off** after the header, before the
first scan, and **land** when exploring is done; its stop letter means **land**, never motors
off (the Control Room's ALL OFF button reads LAND for it). It maps a flat slice of the room at its
flying height: anything lower is invisible to it, and it can fly over it. Simulated, 3 runs
each, the esp32 and esp32-lidar fits:

| Arena | With optical flow (`flow`) | Gyro and accelerometer only (`imu_only`) |
|---|---|---|
| E | 92-97 % mapped, home 12-17 cm, 0.3-2.3 bumps, 0.5-1.3 min | 92-96 %, 12-15 cm, 2-4 bumps, 1.4-2.4 min |
| E+ | 97 %, 10-14 cm, 1-4 bumps, 1.8-2.5 min | 88-92 %, 12-13 cm, 8-9 bumps, 2.5-2.9 min |
| Course 1 | 93-94 %, 25-27 cm, 4-12 bumps, 2.3-3.8 min | 85-92 %, 14-88 cm, 5-14 bumps, 2.8-5.4 min |

(Those were before heights; with them, see above.) Every run fits a small quad's 5-8 minutes of
flight. For a quad a bump is likely a crash: more
clearance (`clearance_m`, any profile; 3 cm normally) halved them on Course 1 at 8 cm but
cost 10 % coverage and added bumps in E+, so the example keeps 3 cm; the bumps come from
drift, which an optical-flow sensor and distance sensors that stop it before a wall fix.

**To add a robot:**
1. Learn its channels and what each move does with `../Control-Room/Robot-Probe/` (live video helps;
   for a quadcopter, **propellers off** first).
2. Copy its kind's example folder (`../../Car/Example-Car/` for wheels, `../../Hexapod/Example-Spider/`
   for legs, `../../Flying/Example-Quadcopter/`, `../../Arm/Example-Arm/` for an arm) to `<Kind>/<Name>/`, take out `"example": true`,
   rename its profile and fill in its size, moves and command letters. Its `robot.json` names the
   profile, its **wiring** (`"paths"`: `"wiring"`: which channel and AD port each part is on,
   `{"servos": {...}, "sensors": {...}}`, the parts from `../Control-Room/Robot-Probe/outlines.js`;
   set in the Control Room, robot ✎) and the probe's driver for it (`"probe"`). Then run
   `profiles.py`: `robots/index.json` (the Control Room's menus read it) is **generated** from the
   robot folders, and `check_all.py` fails until it's up to date.
3. Measure each move (the RoboNova's routine is in `Humanoid/RoboNova1/Mission/Calibration.md`) and put the
   distances and spreads in.
4. `run_sim.py --robot robots/<yours>.json --compare` to see what to expect.
5. Make its controller answer the letters with the report lines in `rnmap/protocol.py`,
   then `run_robot.py --robot robots/<yours>.json --port COMx`.

## Connecting the real robot

**Built and tested on the PC; not yet run on the robot:**
- `../../Humanoid/RoboNova1/Programs/current/Mapping-Robot.bas` on the robot takes one letter per move over Bluetooth,
  runs that library move, and reports.
- `run_robot.py` on the PC sends the explorer's moves and maps the replies live.

1. Upload `Mapping-Robot.bas`. Set its sensor constants first (`SENSOR`, `DIST_PORT`,
   `HAS_PAN`).
2. Pair the robot's Bluetooth module in Windows and note its outgoing COM port.
3. **By hand first:** in a Bluetooth serial terminal, type `?` (sensor), `R` (scan), `W`
   (walk). Each reply ends with `D`. Save the terminal's log;
   `map_log.py robot.log --arena arenas/arena_e.json` turns it into a map.
4. **Live:** `run_robot.py --port COM5`. Each move is printed as it goes, and
   `out/live_map.png` is redrawn after every move. Ctrl-C stops it.

**To rehearse without the robot:** `run_robot.py --sim 6`. A simulated robot speaks the
program's exact protocol: letters in, raw sensor numbers out.

**Serial port:**
- `run_robot.py`'s serial transport (`../Links/transports/serial.py`) uses pyserial if it's installed,
  otherwise Windows' own COM-port handling (standard library only, so any Python runs it).
- The project's `.venv` has pyserial. To make one elsewhere: install Python from python.org
  (on Windows, `winget install Python.Python.3.13 --scope user`), then
  `python -m venv .venv` and `.venv\Scripts\pip install pyserial`.

## Sharing with the Control Room

`rnmap/` is written to be shared:
- standard library only
- no file or screen access (callers pass in the arena and odometry as data, and get PNG bytes
  back)
- one entry point per job: `Mapper.feed(line)`, `Explorer.next_move(mapper)`,
  `score(...)`, `render(...)`.

The Control Room (`../Control-Room/`) can run it unchanged in the browser with **Pyodide** (Python
compiled to WebAssembly). The page does the robot link (Web Serial) and the screen, and calls
`rnmap` for the map and the next move, so the browser and the PC run identical mapping code.
(The earlier plan was an Android app with Chaquopy; the Control Room replaced it.)
