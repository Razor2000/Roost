# 0091: The simulation built from each variant's add-ons

| | |
|---|---|
| **Status** | Done (2026-11-29; accepted by the maintainer 2026-11-28; step 5's move of the export handed to [0046](0046-a-simulation-for-every-stage.md); PC-tested) |
| **Opened** | 2026-11-28 |
| **Robots** | Any (every robot and demo robot; the RoboNova first) |
| **Where** | On the PC |
| **Area** | Simulation: the mapping simulator (`Software/Mapping/rnmap/sim.py`, `batch.py`, `sim-stages.json`), the physics (`Software/Simulation/physics/`, each robot's `builds.json`), the player's data; the add-ons (`Software/addons.py`, every `addon.json`); the Control Room's Experiments and Model pages |
| **Issue** | (none yet) |

Follows [Decision 0044](../Decisions/0044-results-go-stale-with-their-variants-add-ons.md)
(results go out of date when a variant's add-ons change). Goes with
[0087](0087-what-a-variant-has-room-for.md) (what a variant has room for: its mounts give where a
sensor sits), [0046](0046-a-simulation-for-every-stage.md) (a simulation for every stage),
[0054](0054-a-model-page-for-every-robot.md) (Sim readiness) and
[0086](0086-the-example-humanoids-on-the-physics-check.md) (the example humanoids' builds) and
[0089](0089-physics-before-the-arena.md) (physics before the arena: a run uses only the moves that
passed on its variant's build, which here becomes the variant's own weights).

## The problem

What a robot carries is written down **three times**, and the simulations read the two copies that
aren't the variant's:

1. **The variant's add-ons** (`variants.json`): the real list, with each add-on's settings (a
   sonar's direction, how many sensors). Nothing simulated reads it.
2. **The mapping simulator's keys** (`rnmap/sim.py` `STAGES`, 18 of them): fixed sensor fits
   typed into the code ("4": a front sonar; "6x": an IR sensor on a pan servo and a compass). Each
   variant names one by hand (`"sim"`), and that's all the simulator knows about it.
3. **The physics' builds** (each robot's `builds.json`): a second list of add-ons with names of its
   own (`grip_left`, `lcd_case`, `chest_sensors`), their weights and where they sit. Each variant
   names one by hand (`"build"`).

So:

- **Settings are ignored.** Two sonars angled ±30° are simulated only because a key for exactly that
  exists (4t). Angle them ±45°, or add a third, and the simulator can't follow.
- **Parts outside the key are missing.** The RoboNova's Current is simulated as key 4, the chest
  sonar alone: the LED pair and light sensor of its as-found electronics aren't in it.
- **The copies drift.** Stock's add-ons now include the IR receiver; its build `s1_stock` is still
  empty, and nothing noticed until Decision 0044 made the results go stale. The player's data still
  runs key 6 (with SwivelHips), which no RoboNova variant uses any more.
- **A new variant can only be what a key already is.** A real robot's new sensor needs a new key in
  the simulator's code, and a new build typed by hand, before it can be simulated at all. The demo
  car, spider and quadcopter borrow the RoboNova's keys.
- **Going stale says "look", not "this changed".** Decision 0044 makes a result stale when its
  variants' add-ons change, but a rerun gives the same numbers unless someone picks a new key.

## The idea

**The variant's add-ons are the only list. The simulator and the physics build what they need from
them**, each add-on saying how it's simulated, its settings placing it.

### 1. Each add-on says how it's simulated

The add-on format's `"simulate"` (free-form today) becomes a real section:

```jsonc
// the MaxSonar EZ1 (the RoboNova's Addons/Sonar-MaxSonar-EZ1/addon.json)
"simulate": {
  "sensor": "maxsonar-ez1",          // a sensor model, from the shared list (below)
  "pans_deg": [0]                    // fixed; a pan servo's sweep for a scanner
}
// a generic distance sensor: one per item of its "sensors" setting, each at its own
// direction_deg and height_m (the settings it already has)
"simulate": {"sensor": "from-setting:kind", "per": "sensors"}
// the compass, the IMU
"simulate": {"heading": "compass"}
// UWB, beacons, an overhead camera
"simulate": {"fix": "uwb"}
// the IR receiver, a display, the Bluetooth module: nothing the simulator models
"simulate": null
```

**The sensor models** move out of the code into one shared file, `Software/sensors.json` (the
maintainer, 2026-11-28): `SENSORS`, `FIXES` and the heading sensors as they are today (a cone or a
ray, its range, noise, scan time), keyed by the part (`maxsonar-ez1`, `sharp-gp2y0a02`, `vl53l5cx`,
`ld06`), not by a stage. The same entry holds how the robot's own program reads that part (0080,
section 3b), so each sensor's facts are written once. A new sensor is an entry in that file, not a
change to the simulator.

**Where it sits** comes from its **mount** (0087, built): each kind's mounts get a typical height
(a humanoid's head higher than its chest, a car's roof than its bumper), scaled by the robot's own
drawing where it can be, so a height is written once per mount, not per add-on; an add-on's own
setting (a direction, a `height_m`) still wins where it's given (the maintainer, 2026-11-28).

### 2. A variant's fit is worked out from its add-ons

`Software/Mapping/rnmap/fit.py`: `fit(robot, variant)` → every sensor with its model, direction and
height, the heading sensor, the position fix, and the body's moves (the profile's move set: the
RoboNova's `stock` or `power_yaw`). The simulator takes a fit, not a key: `SimRobot(arena, profile,
fit, ...)`. An experiment is already by variant (0079), so it names variants and works out their
fits.

**The body's moves are the robot's own** (the maintainer, 2026-11-28, following 0078): a robot has
one body and one move set, and a variant never changes it. The RoboNova's `power_yaw` move set
(SwivelHips) belongs to a RoboNova-with-SwivelHips robot made from it, not to a variant.

**Anything sensing that can't be simulated is said, not dropped:** an add-on that gives touch,
distance, scan, heading or position with no `"simulate"` is listed as *not simulated* on the
variant's Sim readiness (0054) and by `check_all.py`, so a gap is seen.

### 3. The physics reads the same add-ons

An add-on already has `mass_g` and `at` (where its weight sits, on a link of the model). The
physics' build for a variant becomes **its add-ons' weights**, worked out the same way; the extra
facts in `builds.json` (`channels`, `in_model`, `requires`, `contacts`) move into the add-ons they
belong to, and `builds.json` goes (or is generated, for anything still reading it).

**Which moves a variant can do is worked out, never typed** (the maintainer, 2026-11-28): a move says
what it needs (a free right hand, its back clear for a roll), and each add-on what it takes (its
channels, 0087's mounts, the contacts it `blocks`), so a move needing a free right hand is left out
on a variant with the dart launcher, without a mark per build.

### 4. What a result is made from

A run's fingerprint is its **fit** (the worked-out sensors, heading, fix and body), not a key; a
physics cell's is the variant's weights. So:

- an add-on change that changes the fit (a sonar turned to 30°) makes its results stale **and**
  runs them again with different numbers;
- one that doesn't change the fit (the IR receiver on Stock) makes them stale (Decision 0044 stays),
  but the cache already has every run, so bringing them up to date computes nothing.

### 5. The old keys

Decision 0025 kept the simulator's keys because they were in every saved run's fingerprint. With
fits, they're no longer needed: each becomes a **set of add-ons** a variant can be made from (the
generic ones in `Software/Addons/`). The extras no variant uses become **generic add-ons** too
(the maintainer, 2026-11-28), for any robot: UWB position fixes (4u), IR beacons (6b), an overhead
camera (6o), a laser rangefinder on a pan servo (6r), two angled sonars (4t: the generic distance
sensor with two items). `sim-stages.json` goes. Every saved result is worked out again once (scheduled, Decision 0019).

### 6. The player's data, by variant

The RoboNova's player data runs the courses by variant (its main variant and the one after), not
keys 4 and 6, and the export moves to `Software/` so any robot can have it (with 0046).

## Why it's worth it

- **One list of what a robot carries.** Change a variant's add-ons, or a setting, and the
  simulation follows; nothing to keep in step by hand.
- **Every variant simulated as it is,** with the parts the old keys left out, so a stage's
  *simulated* means the variant really was.
- **A new robot's sensors are simulated by adding them,** not by a code change: what 0049's
  *add a robot* and series 3, *any robot*, need.
- **Gaps are visible:** a sensor that can't be simulated is named.

## What it would change

- **Shared or a robot's?** Shared: the format (`addons.py`), the sensor models (`sensors.json`),
  `fit.py`, the simulator and the physics reading fits, the freshness fingerprints, the Control
  Room. **Each robot's:** its add-ons' `simulate` sections and the facts moved from its
  `builds.json`; the RoboNova's player export.
- Files: `Software/Mapping/rnmap/sim.py` (the `STAGES` and `SENSORS` dicts go), `Software/sensors.json`
  (new), `rnmap/fit.py` (new), `batch.py` (jobs by fit), `sim-stages.json` (goes), `stages.py`;
  `Software/Simulation/physics/` (builds from add-ons), `cells.py`; every `addon.json` and
  `builds.json`; `export_sim.py`; the Control Room's Experiments page and Sim readiness.
- **Decisions:** replaces 0025's "the simulator keeps its own keys"; changes 0014 (robot builds)
  and 0033 (variants name a key); keeps 0044. A new decision record when it's accepted.
- **Results:** every saved result is out of date once and worked out again (the experiments' cache
  can't be reused across the change, since runs are fingerprinted differently).
- **Safety:** no hardware.

## How we'd know it works

- **Same fit, same numbers:** for each old key, a variant made of the add-ons it becomes gives the
  same results as the key did (the same seeds, within the runs' spread). Tested in
  `Software/Mapping/test_fit.py`, then the arena tables compared before and after.
- **A setting changes the run:** two sonars at ±30° and at ±45° give different fits and different runs.
- **The physics:** each variant's weights match what its build had (`test_physics.py`), with Stock
  gaining the IR receiver's 4 g.
- **Nothing sensing is silently dropped:** `check_all.py` lists every sensing add-on without a
  `simulate` section.
- PC-tested and simulated; nothing on a robot.

## Other ways

- **Keep the keys, check them against the add-ons:** each key says what it gives
  (`sim-stages.json` already does), and `check_all.py` fails when a variant's key gives something
  its add-ons don't, or misses something they give. Cheap and catches the worst drift, but settings
  still can't be simulated and every new sensor still needs a key. Not taken, even as a first step:
  straight to fits (the maintainer, 2026-11-28).
- **Generate `builds.json` from the add-ons,** keeping the physics as it is: fixes the physics'
  drift alone.
- **Leave it, with Decision 0044's stale marking** as the reminder to pick a new key: what there is now.

## Open questions

All answered by the maintainer on 2026-11-28 (under **Discussion**); the text above says what was
chosen.

## The work

Step 1 is phase 3 (pulled forward with 0080, whose programs read the same file); the rest is phase 4,
landing just before 0089, which then takes this proposal's word for a variant's build. Each step is
PC-tested; the results it makes stale are scheduled, never run (Decision 0019), and pressed Start
once after 0089.

- [x] **1. The sensor models in one file, and the add-ons' `"simulate"`:** `Software/sensors.json`
  (the simulator's sensor, heading and fix models, keyed by the part, with how a program reads each:
  0080 section 3b) in place of `rnmap/sim.py`'s dicts, the simulator reading it with the same
  numbers (a run's score unchanged); `"simulate"` in the add-on format checked by `addons.py` (a
  sensor model that's in the file, a heading, a fix, or null); every sensing add-on with one, or
  listed as not simulated by `check_all.py`. *Needs judgement* (the file's shape). Done 2026-11-28
  (PC-tested): `Software/sensors.json` has 8 parts (the bump switch, the MaxSonar-EZ1, three Sharps,
  the VL53L5CX, the LD06, the TFmini: beam, range, noise, a multi-zone part's own beams, and the name
  its program reports, `EZ1`), the 2 heading sensors and the 3 fixes; `rnmap/sim.py` builds its stage
  kits from it (a part, how it's pointed, its scan time, an override: the low VL53L5CX's 1.5 m), the
  dicts identical to before and `run_robot.py --sim 6` scoring the same; the page's Python gets the
  file (`SHARED_FILES`). `"simulate"` names a part, a heading or a fix, or one chosen by a setting
  (`{"setting", "choose"}`, per item with `"per"`), with fixed `pans_deg` and the old `sim` key until
  step 3; every sensing add-on has one but five, which `check_all.py` names (the arms' wrist IR and
  the Baja King's sonar: parts not known; its GPS: no GPS model; the RoboNova's as-found electronics:
  one of their four sensors is a model). How a program reads each part joins the entries with
  0080's E4. `test_robots.py` 139.
- [x] **2. A variant's fit:** `rnmap/fit.py`, `fit(robot, variant)`: each sensor with its model,
  direction and height (its mount's typical height, a setting winning), the heading, the fix, the
  robot's own move set; the kinds' mount heights in `Software/Addons/mounts.json`. `test_fit.py`:
  for each old key, a variant of the add-ons it becomes gives the same fit. *Needs judgement.* Done
  2026-11-28 (PC-tested), with the maintainer's two answers: a mount's height is **a share of the
  robot's height** (`mounts.json` `"heights"`, times the mapping profile's `height_m`, to the
  centimetre: the RoboNova's head 0.87 of 0.31 m is 0.27, its chest 0.17, low front 0.06), and an
  add-on's **height setting has no default**, so it wins only where it's set (the MaxSonar's 0.25 m
  default was 8 cm above where every simulation has put it). A LiDAR looks from 5 cm above its mount
  (`sensors.json` `above_mount_m`), a scanner's stops follow its sensor (a sonar head 5, an IR or a
  laser head 7: `pans_deg` chosen by a setting). `test_fit.py` (in `check_all.py`): 17 of the 18 old
  keys give the same sensors, angles, heading, fix and height (within 1 cm: the ToF head's 0.28 is
  the mount's 0.27); **7low waits for step 3** (the ESP32 head's low ToF isn't in its `simulate` yet);
  every variant of every robot works out a fit; a GPS fix and the as-found sensors named as not
  simulated. The simulator doesn't read fits yet (step 3).
- [ ] **3. The simulator and the experiments by fit:** `SimRobot` takes a fit; `batch.py` jobs and
  fingerprints by fit; the old keys become generic add-ons (UWB, IR beacons, an overhead camera, a
  laser rangefinder on a pan servo, two angled sonars) and `sim-stages.json` goes; the decision
  record (Decision 0046). Every result stale once. *Needs judgement.* Split 2026-11-28 (36 files use
  the keys), done in order:
  - [x] **3a. The simulator takes a fit:** `SimRobot(arena, profile, fit)` (an old key still works
    until 3c); a fit's sensors become its kits (one per add-on, part and height, their angles
    together); a kit's scan time from the parts (`sensors.json` `read_s` per fixed sensor, a pan
    servo's `pan_stop_s` per stop); the header and readings from the kits. Done when: each old key's
    add-ons, as a fit, map within the runs' spread of the key (`test_fit.py`). Done 2026-11-28
    (PC-tested): `kits_of_fit()` in `rnmap/sim.py`; each kit carries its own height (a key's from the
    profile, as before); `sensors.json` gains each part's `read_s` and `pan_stop_s` 0.3, and a fit's
    sensors their `scan_s` (`rnmap/fit.py`); `run_sim.py` and the player's export ask the robot
    whether it only feels its way. Every old key's add-ons, as a fit, gave **the same coverage seed
    for seed** (17 keys, 3 seeds, 200 moves, arena E); `test_fit.py` keeps one seed each (25 checks).
    A key's run is unchanged (`run_robot.py --sim 6` scores as before). A run's time now adds up from
    the parts where a fit is used (a fixed sonar 0.15 s a reading, not 0.2).
  - [x] **3b. Runs and experiments by variant:** `run_sim.py` and `simrun.py` take a robot's variant;
    an experiment names variants, a job and its fingerprint are its variant's fit, a table's rows its
    variants; every result stale once, the reruns scheduled. *Settled* (2026-11-28, the maintainer:
    **one row per variant**, and **an experiment may name "what if" add-ons**). The design:
    - **A run is a robot's variant, or a what if.** A job is `{"arena", "robot", "variant", "mode",
      "seed", "max_moves"}` (`robot`: the profile name, `robonova1`; `variant`: one of its robot
      folder's variants, from `profiles` entries' `"robot"`), or for a what if the same with
      `"whatif": {"name", "addons": [{"addon", "settings"?}]}` and `"variant"` the what if's name.
    - **`simrun.run_job`** works out the fit (`rnmap.fit.fit(rb, variant)`; for a what if, with
      `rb.fitted` given its add-ons through `addons.settings`) and runs `run_sim.run(arena, prof, fit,
      ...)`. `run_sim.py`'s command line gains `--variant` (and keeps a key until 3c).
    - **The cache is by fit:** `batch.fingerprint(job, code)` hashes the code, the arena and the
      profile as now, then `{fit (without "robot", "variant", "not_simulated"), mode, seed,
      max_moves}`, so two variants with the same fit share their runs (each still its own row). The
      fit for a job is worked out once per (robot, variant or what if) per batch, not per seed.
    - **Rows:** `row_key` is `(arena, robot, variant, mode)`; a row carries `"variant"`, `"name"`
      (the variant's name, or the what if's) and `"whatif": true` for one; `"stage"` goes from new
      rows. `row_fingerprint(fps, robot, variant)` adds `stands_for(robot, variant)`: that variant's
      add-on list's fingerprint (`variants.json#variants.<id>.addons`, Decision 0044), nothing extra for
      a what if (its add-ons are in its fit). `robots.addon_sections()` gains a `variant` argument.
      A saved row with no `"variant"` (made before this) is out of date, shown by its old stage name.
    - **Experiments** (`check_spec`, `jobs`, `spec_of`, `summary`, `inputs`, `everything_spec`):
      `"variants"` (`"robonova1/current"`, as now) and/or `"whatifs"` (`[{"robot", "name", "addons"}]`,
      each add-on known to that robot, its settings checked, the name lower-case letters, digits and
      dashes and not one of its variants'). An old spec with `"robots"` and `"stages"` (the queue's)
      is read as those robots' variants whose `"sim"` is one of those stages (until 3c), so the queue
      still runs. `options()` drops `"stages"`; `smoke.json` names `robonova1/gyros-head`.
    - **Tables and the rest:** the Markdown tables show the variant's name (a what if's marked
      "(what if)"); `freshness.py` keys rows and `stale_rows` by variant; `replay.py` and serve.py's
      replay route take `variant` (and a what if from its row); the Control Room's Experiments page
      (`experiments.js`) shows and filters by the row's name, its **+ New** by variants only (what
      ifs come from experiment files for now: a form is the Control Room's work, phase 5).
    - **Tests:** `test_batch.py`: jobs by variant; two variants with one fit share a fingerprint, two
      fits don't; a what if runs and is checked (an unknown add-on, a bad name refused); an old
      stages spec becomes its variants; a row goes stale when its variant's add-ons change and not
      when another variant's do; `test_freshness.py` and `test_replay.py` by variant.

    Touches: `Software/Mapping/` (`batch.py`, `simrun.py`, `run_sim.py`, `freshness.py`,
    `replay.py`, `experiments/smoke.json`, their tests, `README.md`), `Software/robots.py`,
    `Software/Control-Room/serve.py`, `Software/Control-Room/experiments.js` (and `openapi.json` if a
    route's parameters change). Done when: `check_all.py` passes but "Saved simulation results up to
    date" (every row now stale), the tests above pass, and `batch.py schedule`'s queue still lists
    its items. Never run `batch.py run` or `start` (Decision 0019): the maintainer presses Start.
    Done 2026-11-28/29 by the settled-step agent, checked against the done-test (`test_batch.py` 59,
    `test_freshness.py` 44, `test_replay.py` 13, `test_serve.py` 83; the queue lists its 13 items, the
    old stages specs read as their variants; every arena table out of date, "saved before runs were by
    variant"). Its own calls: a what if's row keeps its add-ons (to rerun or watch it); `options()`
    names the old keys for old rows (`old_stages`) and still offers only variants with a `"sim"` until
    3c; a replay recording says whose it is when read (FORMAT 2), since two variants can share one;
    the fit cache lasts 10 s, so a running server sees changed files; `test_serve.py` changed with it;
    the player page (`sim-player.html`) still sends `stage=` and waits for step 5. Checking it found
    the RoboNova's Current had become touch only: its MaxSonar is one of the as-found electronics,
    which had no `"simulate"`; it has one now (the MaxSonar item; its tilt, LED pair and light sensor
    named as not simulated), so Current is a front-sonar run again, and Gyros, compass, turning head
    has its as-found sonar beside the IR head. A fit's main sensor is now the one pointed most ways
    (the IR head before that fixed sonar), the low ones last.
  - [x] **3c. The keys go:** the Control Room's demo robot by variant (the stage picker becomes the
    variant picker), `transports/sim.py`, `app.py`, the player's export, `stages.py`,
    `sim-stages.json` and each variant's `"sim"`; the extras are the generic add-ons' settings (UWB,
    beacons and a camera: `position`; a laser on a pan servo: `scanner`; two angled sonars:
    `distance`); Decision 0046. *Settled* (2026-11-29, the maintainer: **the page reads a generated
    fits file**; **"Your own stage" is dropped for now**, phase 5's what-if form bringing it back; **a
    profile with no robot folder runs its kind's demo robot's variants**). Step 5 (the player's data
    by variant) is folded in, since the export reads the keys. The design:
    - **`Software/Mapping/fits.json`** (generated: `make_fits.py`, or `rnmap/fit.py`'s `__main__`;
      listed in `Development/generated.json`; a test fails when it's stale, as `links.json`'s does):
      `{"about", "robots": {profile name: {"robot": folder, "main": variant, "variants": {id: {"name",
      "fit"}}}}, "kinds": {kind: its demo robot's profile name}}` for every mapping robot with a
      folder. The page's Python gets it (`MAPPING_FILES`).
    - **The simulator:** `rnmap/sim.py` loses `STAGES`, `Stage` and the kit table `SENSORS` (the
      `HEADING` and `FIXES` tables stay, from `sensors.json`); `SimRobot(arena, profile, fit, ...)`
      takes only a fit. `run_sim.py` takes `--robot` and `--variant` (`--compare`: every variant of
      the robot); `run_robot.py --sim VARIANT` (with `--robot`); `simrun`, `replay`, `map_log` by
      variant only. `check_all.py`'s "Simulator still maps": the RoboNova's `gyros-head`, over 80 %.
    - **The demo robot:** `transports/sim.py` opens with `{"arena", "profile", "fit", "seed"}`; its
      header names each sensor by its part's `"reports"` (`S EZ1`); a fit whose sensors have no
      `"reports"` (a ToF, a LiDAR) can't be the demo robot, as today. `app.py` takes the fit (the page
      passes it from `fits.json`): `Session(PROF, ARENA, FIT, ...)`; `config_json`, `demo_stages` and the
      custom-stage code go. `python.js`'s **Simulated sensors** menu lists the robot's variants from
      `fits.json` (value: the variant id), one the demo can't speak shown off with why; a profile with
      no folder lists its kind's demo robot's. `stageVariant` and the stage→body rule go (the move set
      is the robot's own: the fit's `moves`). The **✎ beside it** keeps the variants' details, without
      "make your own"; `stagesedit.js`'s own-stage form goes (`Product/Features.md`' **Your own stage**
      row removed, `Product/Site-Map.md` if it names the form).
    - **Choices and pages:** `choices.js`, `stages.js`, `readiness.js`, `robotvariants.js`,
      `project.js`, `tabs.js`, `home.html` and the Experiments page stop reading `sim-stages.json`;
      where they said what the demo robot can simulate of a stage (Map, Route, Find), it's the variants
      whose fit the demo can speak.
    - **The keys go:** `stages.py` and `sim-stages.json` (to the Recycle Bin); each variant's `"sim"`
      (every `variants.json`; `robots.py` `VARIANT_KEYS` and `addon_sections(sim=)`; `addrobot.py`);
      `"sim"` in add-ons' `"simulate"` (`addons.SIMULATE_KEYS`); `batch.py`'s reading of old
      `"robots"`/`"stages"` specs and its `old_stages`, once **the queue's specs are rewritten as the
      variants they stand for** (a one-time change to the queue file, nothing run).
    - **The player's data by variant (step 5):** `export_sim.py` runs its courses on the robot's
      main variant and the one after it (by `variants.json` order), not keys 4 and 6; the player page
      (`sim-player.html`) asks and shows by variant. Moving the export into `Software/` stays with 0046.
    - **Tests:** every test that named a key names a variant (`test_links.py`, `test_app.py`,
      `test_readiness.mjs`, `test_home.mjs`, `test_car_driver.py`, `test_fit.py`'s key comparison
      becomes a record of what each key became, kept only as the comparison already made, or removed);
      `fits.json` up to date; the demo robot by fit (a sonar variant speaks `S EZ1`; a LiDAR variant
      refused); a folderless profile gets its kind's demo variants.

    Touches: the files named above. Done when: `check_all.py` passes but "Saved simulation results
    up to date"; `npm run typecheck`; no `"sim"` in any `variants.json`; `grep` finds no `STAGES` or
    `sim-stages` outside the changelog, decisions and proposals; the queue lists its items as
    variants. Never run `batch.py run` or `start`, nor `export_sim.py`'s export (queued: the maintainer
    presses Start). Done 2026-11-29 by the settled-step agent, checked against the done-test
    (`check_all.py` but the queued results; typecheck clean; no `"sim"` left; the queue's 9 specs
    rewritten as variants, a backup kept). Its own calls: the demo robot refuses a touch-only fit, a
    part with no `"reports"` and more than one extra sensor (Gyros speaks `S GP2Y0A02` and `S2 EZ1`);
    a kind's demo robot is its first mapping example; the probe gets its old kit names from the
    variant's sensors; old rows read as each of their robot's variants until rerun; `test_fit.py`
    keeps a record of what each key became, plus a settings test (sonars at ±30° and ±45° differ).
    Clicked through in the browser 2026-11-29 (the menu, a sonar, IR and turning-head variant mapping, a LiDAR
    one refused, the ✎ dialog, the Experiments page). Left for later: `Mission/Overview-Video/storyboard.json`
    names `course1_route_6`, which becomes `course1_route_gyros-head` once the player data is made
    again; the old player data files (`course_4`, `course_6`, `tour_4`, `tour_6`) are no longer made.
  - [x] **3d. 7low:** the ESP32 head's low ToF (its `low_tof` setting) in its `"simulate"`. Done 2026-11-29
    (PC-tested), with the maintainer's two answers: the low ToF is **its own add-on**,
    `Humanoid/RoboNova1/Addons/Low-ToF/` (`low-tof`: a VL53L5CX on the `low_front` mount, an I2C port, its
    mass and power counted; the ESP32 head's `low_tof` setting gone), and it **keeps the old key's 1.5 m**:
    an add-on's `max_m` setting cuts its part's range (`rnmap/fit.py`). `test_fit.py`: all 18 old keys give
    a fit the simulator runs; 7low is the head's ToF (0.27 m, 4 m) and the low one's 8 zones (0.06 m,
    1.5 m). No variant fits it, so nothing goes stale. That it needs the ESP32 head isn't checked yet
    (step 4 brings `builds.json`'s `requires` into the add-ons).
- [x] **4. The physics from the add-ons:** a variant's weights from its add-ons' `mass_g` and `at`;
  `builds.json`'s other facts (channels, in_model, requires, contacts) into the add-ons; the moves a
  variant can do worked out from what moves need and add-ons take; an add-on that needs another (the low
  ToF the ESP32 head, 3d). Designed 2026-11-29 with the maintainer's answers: **what a model already
  weighs is the model's** (`robot.json` `"model_includes"`, add-on ids: the RoboNova's URDF is the robot as
  found, its left grip, dart launcher and as-found electronics in it; the examples' block models nothing);
  **a need is said by what an add-on gives**, never by its id (a move's, and an add-on's on another);
  **a move's needs and contacts are with the move** (its library entry); **only the variants are checked**
  (`builds.json` goes, its old ladder of builds no variant has with it); **a weight with no `at` sits at its
  mount**, where each model says its kind's mounts are (`robot.json` `"mounts_at"`, an add-on's own `at`
  winning, or only **an offset above its mount**: `{"above_mount": [x, y, z]}`, the link and point from the mount, as
  a LiDAR sits 2 cm over the scanner's head point, answered 2026-11-29); the as-found electronics weigh
  **40 g**, as `builds.json` has them (their add-on already makes 40 g: 5 g a sensor, four, and 20 g once). Split in three:
  - [x] **4a. A variant's weights:** `Software/Simulation/physics/weights.py`, `weights(robot, variant)`:
    `[(link, kg, point or None)]` as `physics.py`'s build list is now: each fitted add-on's `mass_g`
    (times its items, as `addons.impact` adds it) at its `at`, else at its first mount's `mounts_at`; each
    of `model_includes` not fitted taken off (negative), with its link dropped when the add-on says
    `"own_link": true` (the dart launcher). `robot.json`: the RoboNova's `"model_includes"` and
    `"mounts_at"` (from `builds.json`'s points: head, chest, back, low front, hands, battery); each example
    humanoid's `"mounts_at"` (from its `builds.json`); `robots.py` reads both (`ROBOT_KEYS`, checked:
    a mount of its kind, a link of its URDF). The RoboNova's add-ons gain what `builds.json` had:
    `hitec-grip` no `at` of its own (each hand's weight at its mount: `hand_l`,
    `hand_r`), `dart-launcher` `"own_link": true`, `lcd-backpack` `"presses"` (its back note),
    `scanning-head` `"recentred_by_moves": true`; the generic `lidar` `"at": {"above_mount": [0, 0, 0.02]}`
    (`addons.py` knows the three new impact keys and the offset `at`); the links an `own_link` add-on
    takes away from `absent(robot, variant)`; `builds.json`'s `exclusive` isn't carried (the grip and the dart
    launcher already clash on channel 15, 0087's check). Nothing reads `weights.py` yet. *Settled.*
    Touches: `Software/Simulation/physics/weights.py` (new), `test_weights.py` (new, in `check_all.py`),
    `Software/robots.py`, `Software/addons.py`, `Humanoid/RoboNova1/robot.json`, the two example humanoids'
    `robot.json`, the RoboNova's `Addons/{Gripper-Hands,Dart-Launcher,LCD-Display,Head-Pan-Tilt}/addon.json`,
    `Software/Addons/lidar.json`,
    `Software/Addons/README.md` (the format), the READMEs of the files
    changed. Done when: `test_weights.py` passes: for each variant that had a build (the RoboNova's Stock
    as `s1_stock`, Current as `as_found`; each example humanoid's stock, ok, good) its weights equal the
    build's, link for link to the gram and point for point, but Stock's 4 g IR receiver (at its mount);
    Gyros-head gets weights (it had no build); a fitted add-on with no `at` and no mount is an error, named;
    `check_all.py` passes but "Saved simulation results up to date". Done 2026-11-29 (PC-tested) by the
    settled-step agent, checked against the done-test (`test_weights.py` 15; the RoboNova's Stock and Current and each
    example humanoid's stock, ok and good weigh what their builds did, link for link and point for point). Its own
    calls: the weights are summed by (link, point), zeros dropped, the model's add-ons taken off at their default
    settings; `absent(robot, variant)` gives the `own_link` links. The IR receiver and the Bluetooth module, which
    `as_found` never weighed, are **in the RoboNova's model** (`model_includes`, the maintainer, 2026-11-29): Current
    weighs exactly what `as_found` did, Stock 5 g less than `s1_stock` (no Bluetooth module); `hitec-grip` got no `"channels": [9]`
    (its `channels_each` already gives 9 and 15, and the key would put 9 on a right-only grip: `test_robots.py`);
    `check_all.py` lists `test_weights.py`; `robots.py`'s `weights_problems` checks the two `robot.json` keys.
  - [x] **4b. What a move needs, with the move:** a move's `"requires"` (add-on names) becomes `"needs"`:
    what an add-on gives, as `"dart"`, `"hip_yaw"`, or at a mount, `{"gives": "grip", "mount": "hand_l"}`;
    the add-ons gain those words in `gives` (`dart-launcher` `dart`; `swivelhips` `hip_yaw`); its
    `"contacts"` stay in the move. `validity(robot, variant, move)` in `weights.py`: `{"valid", "why",
    "warn"}` as `build_library.py` works it out now (a need no fitted add-on gives; a contact a fitted add-on
    `blocks`; a fitted add-on's `presses` a warning; `recentred_by_moves` a channel the move sets);
    `build_library.py` and `basic_moves.py` write `needs` and `contacts`, never reading `builds.json` for
    them; the RoboNova's `library/moves.json` rewritten once (`requires` → `needs`, nothing else). An
    add-on's `fits.needs` may name gives words too (`low-tof` needs `onboard`), checked by `addons.py`'s
    variant check (0087) like ports. *Settled.* Touches: `weights.py`, `test_weights.py`,
    `Humanoid/RoboNova1/Software/Simulation/moves/{build_library.py,library/moves.json,test_builds.py}`,
    `Software/Simulation/moves/basic_moves.py` (and the example humanoids' generated move libraries, made
    again), `Software/addons.py`, the add-ons named, `Software/Addons/README.md`. Done when: each move's
    validity on each variant that had a build equals its old `builds` entry (valid, why, warn) for that
    build; `low-tof` without the ESP32 head is refused, naming `onboard`; no `requires` in any move
    library; `check_all.py` passes but "Saved simulation results up to date". Done 2026-11-29 (PC-tested) by the
    settled-step agent, checked against the done-test. It rebuilt `library/moves.json` with `build_library.py`,
    which changed 27 designed moves' frames by a servo unit or two (the library was made before the 2026-11-27 URDF
    change, so a rebuild no longer gives the same moves: found, not fixed); the old file came back from the Control
    Room's offline copy and only its `requires` became `needs` (its `README.md` made again from it). A port kind
    named in `fits.needs` stays a port need (`display` is both: the LCD backpack needs the port). The done-test passes (`test_weights.py` 25, `test_builds.py` 9: every move's validity on the
    RoboNova's Stock and Current and each example humanoid's stock, ok and good equals its old `builds` entry; `low-tof`
    without the ESP32 head refused, naming `onboard`; no `requires` in any move library). Its own calls: the gives words
    `dart` and `hip_yaw` join `addons.GIVES`; `fits.needs` keys that are gives words are checked by `addons.fit()` (another
    fitted add-on must give it); the `needs` and `contacts` of the RoboNova's moves are constants in `build_library.py`
    (`NEEDS`, `CONTACTS`), the old `builds` entries still reading `builds.json` until 4c; `why` lines name the add-on by its
    own name (`needs: grip at hand_l`, `Dart launcher (right hand, the owner's build) is in the way (hands)`), so the test
    compares them without names; the Control Room's `library.js` still reads `m.requires` (4c).
  - [x] **4c. The readers by variant, and builds.json goes:** `physics.py` takes a variant's weights
    (`--variant`, not a build); `cells.py`, `matrix.py`, `freshness.py`, `batch.py` (a move check's jobs and
    fingerprints by variant: its weights and its add-ons' `blocks`/`presses`), `serve.py` (+ Move check
    names variants), the Control Room's `library.js` (a move's valid/why per variant, from `weights.py`'s
    validity in the library's `"variants"` in place of `"builds"`) and `robotvariants.js`; `addrobot.py`
    (a new robot gets `mounts_at`, not a `builds.json`); `check_all.py`; `make_timeline.py` (the robot track's
    planned items are the RoboNova's variants not yet robot-tested, not the build ladder); each variant's
    `"build"` and `robots.py`'s reading of it; the three `builds.json` (to the Recycle Bin) and `paths.builds`.
    Decision 0014 marked replaced by 0046, which gains a paragraph on this step. The physics results
    stale once, the reruns scheduled. *Settled.* Touches: the files named, their tests, the READMEs,
    `Product/Features.md` where it says builds. Done when: `check_all.py` passes but "Saved simulation
    results up to date"; `npm run typecheck`; `grep` finds no `builds.json` nor `"build":` outside the
    changelog, decisions and proposals; `matrix.py --variant current --moves bow_pose` (a test's own small run)
    gives the result the `as_found` build gave; the queue's physics items name variants. Done 2026-11-29 (PC-tested)
    by the settled-step agent, checked against the done-test (`check_all.py` but the queued results; typecheck clean;
    `grep` finds `builds.json` and `"build":` only in the saved results' own text, the Hazard Log's M8 pointer and
    the firmware record's own builds; `test_physics.py` and `test_batch.py`: `bow_pose` on Current stays up and is
    the run on the model itself, as the `as_found` build was; the queue's three physics items are by variant).
    Its own calls: `matrix.py` takes `--variant` (comma-separated) and `--moves`, and writes `results.json` keyed by
    variant; a cell's fingerprint is the variant's add-on list, its weights and whether it can do the move, worked out
    live (`cells.valid`), so a variant the library doesn't list yet is checked too; the LCD backpack's box is drawn
    for the variant that fits the add-on named in `robot.json` `physics.backpack.addon`; a move's page, the viewer
    and `/api/physics/run` say `variant`; the library's `"variants"` for the RoboNova were written into the file by
    a text edit of the `"builds"` lines (`build_library.add_variants` makes them in future): Current keeps the
    library's own `check` and margin numbers (it weighs what `as_found` did; a rebuild on today's URDF gives
    `jump` as `marginal`), Stock and Gyros-head were worked out on today's URDF; the example humanoids' libraries
    were made again; `variants.json` lost `"build"` (and a variant is no longer kept from edits for a build);
    `addrobot.py` gives a new humanoid its demo's `mounts_at` scaled and a library with its stock variant; the
    timeline's robot track lists the RoboNova's variants not yet robot-tested. Left for the queue: the saved
    physics results (their text still names `builds.json` and the old keys until Start).
- [x] **5. The player's data by variant,** the export moved into `Software/` (with 0046). The by-variant
  part is folded into 3c (2026-11-29); the move of `export_sim.py` into `Software/` is **handed to 0046**
  (the maintainer, 2026-11-29), built when 0046 is.
- [x] **6. The Control Room:** the Experiments page by variant, Sim readiness listing what isn't
  simulated (with 0054). The Experiments page was done in 3b. Done 2026-11-29 (PC-tested, browser-checked):
  Sim readiness gains **Its sensors simulated** after Its sensors placed (`js/readiness.js`, its fifth
  argument the variant's fit from `Software/Mapping/fits.json`, read by `js/model.js`): ✔ when every sensing
  add-on the variant fits is modelled, else ░ not built yet naming each one (the RoboNova's Current:
  `as-found-electronics`), and ░ when the simulator has no fit for the robot (the arms, the Baja King).
  ░, not ✗: what the simulator can't model yet doesn't stop its simulations counting as good (the maintainer,
  2026-11-29). `test_readiness.mjs` 48 (made-up fits; the RoboNova's Current and Stock).

## Discussion

- 2026-11-28, the maintainer: different variants have different add-ons, which should give different
  results; the simulation should be worked out from them (after Decision 0044, which makes results
  go stale when a variant's add-ons change).
- 2026-11-28: the robot's own programs reading the add-ons the same way (each sensing add-on's `"program"`
  section beside its `"simulate"`) is in [0080](0080-the-controller-and-how-it-talks.md), section 3b.
- 2026-11-28, the maintainer, on the open questions: the sensor models in one shared file,
  `Software/sensors.json`, holding the simulator's model and the program's reading code for each part;
  the body's move set the robot's own (0078), never a variant's; which moves a variant can do worked
  out from what moves need and add-ons take, never typed; no interim check of keys against add-ons,
  straight to fits; the extras as generic add-ons. The text above is changed to match.
- 2026-11-28, the maintainer, on the last two: a sensor's height **from its mount, a setting
  overriding** (0087's mounts are built); **this lands before 0089**, which takes its word for a
  variant's build. **Accepted**, whole: step 1 in phase 3, the rest in phase 4 (**The work**).
