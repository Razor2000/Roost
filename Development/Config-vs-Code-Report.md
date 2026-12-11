# How much is set in config, and how much in code (review, 2026-12-11)

A read-only review of `Software/`, the Control Room, and the robot folders. It asks how much
of what makes each robot, kind, variant and add-on behave is set in `robot.json`,
`variant.json`, `addon.json`, `Software/stages.json`, `Software/sensors.json` and
`Software/Addons/*.json`, and how much is fixed in Python or JavaScript. The goal is to add a
robot, kind, variant or add-on by editing config alone. No code was changed. Line numbers are
as of the commit `1846a6d`.

## The verdict

| Layer | What it controls | Verdict |
|---|---|---|
| **A robot** of an existing kind | channels, ports, servo units, physics, drive, thrust, arm joints, G-code | **Mostly config.** No real robot's name is used in an engine's code. A few RoboNova figures are left as defaults (below). |
| **A variant** | its add-ons, and its notes on each stage | **Config.** Statuses are worked out from records, not typed. |
| **An add-on** | mass, power, ports, channels, mounts, what it gives, sensor model | **Config for one of a known type.** A new *type* or *gives* word needs code in about 4 to 6 places, in both Python and JS. |
| **A stage** | applies, needs, leaves, actions, ramps, zero poses, layouts, information | **Mixed.** The stage list is data, but which add-on change redoes which stage, and several stage keys, are fixed in code. |
| **A kind** (humanoid, arm, car, hexapod, quadcopter) | engine, figure, size, gamepad, move designer, folder | **Code.** There's no kinds file. A new kind needs edits in about 12 places. |
| **A controller or language** (roboBASIC, MR-C3024, SSC-32, G-code) | command letters, centre, units, baud, sensor read formulas | **Code.** The dialects are Python plugins, which is good for new ones, but their numbers are constants. |

**In short:** the per-robot and per-variant layers are in good shape, as Decision 0003 intended.
The hard-coding sits one level up, in rules about **kinds**, **add-on types**, **stages** and
**controllers**. That's where to work next.

## What's already set in config

- **stages.json:** every stage's `applies`, `needs`, `leaves` and `actions` (one list a stage since proposal 0109);
  `fixed_kinds`; the per-kind start layouts, power ramps, zero poses, zero checks and standing
  tests; the information each stage collects.
- **Add-ons:** the whole impact format (mass, power, ports, channels, `per`, `once`,
  `channels_each`, `mounts_each`, `pins_from`, `off_robot_when`, `provides`, a per-add-on `redo`),
  `fits.kinds`, and sensor models through `sensors.json`. `Addons/mounts.json` gives each
  kind's mount heights and where parts are drawn.
- **robot.json:** the controller's channels, ports and supply; `servo`, `physics`,
  `electrics`, `drive`, `thrust` and `arm`; the paths to profiles, moves, firmware and checks.
  `talks_back`, `made_from` and `programming` are also here.
- **The arm engine** (`Software/Arm/arm_moves.py`) is driven entirely by `robot.json` `"arm"`.
- **Experiments and arenas** (`Mapping/experiments/*.json`, `arenas/index.json`).
- **Discovery:** robots are found by folder, demo robots by `"example": true`, the default
  robot from `roost.json`, and add-ons by folder.
- **Link dialects** are loaded as plugins (`Links/dialects/*.py`). A new controller needs no
  engine change.

## What's set in code, worst first

### 1. Kinds: there's no single list of them

*Done 2026-12-11: `Software/kinds.json`, proposal 0119 part A.*

A new kind means editing all of these:

| Where | What's fixed |
|---|---|
| `Software/addrobot.py:88` `FOLDERS` and `js/addrobot.js:22` `KINDS` | kind → top folder, twice. `roost.py:157` works kinds out from folders instead. |
| `js/addrobot.js:26` `SIZE_IS`, `addrobot.py:161-167` `_demo_size`, `:113` `ARM_REACH_M` | what "size" means for each kind |
| `addrobot.py:403`, `:483-484` | only humanoids get a generated block simulation |
| `Simulation/physics/measure.py:62` and `Mapping/physics_ready.py:46` | the same `kind_of()`, twice. Any kind other than car or quadcopter silently becomes "walker", a hexapod included. |
| `physics/cells.py:55-67` | picks the engine from which `paths` exist, a second, different way of deciding the kind |
| `physics/matrix.py:52-57` and elsewhere, `measure.py:144-149` | FLYING/DRIVING/ARMING branches |
| `physics_ready.py:39-42` `MUST` | the moves each kind must have |
| `Mapping/testbots.py:27-40` | the test robot and engine module for each kind |
| `js/arena3d.js:154-156`, `:181`, `:199-235`, `:264` | the 3D figure, colours and eye height for each kind. An unknown kind is drawn as a humanoid. |
| `js/paddrive.js:21-24` `padWhy()` | gamepad policy for each kind |
| `drive.py:50`, `flight.py:58`, `arm_physics.py:47` | a default robot path in each engine |

`hexapod_moves.py` has no caller apart from its own command line.

**Fix:** a `Software/kinds.json` with one entry for each kind, holding its folder, size word,
engine, required moves, move designer, test robot, figure, gamepad policy and whether it moves
about (`fixed_kinds` would move here). Python and JS would both read it.

### 2. Which add-on change redoes which stage is a rule in code

*Done 2026-12-11: each stage's `"redo_when"`, `"carries"`, `"blocked_by"` and `"sim_readiness"`, and the big-change
rule, in `stages.json` (proposal 0119 part B).*

`addons.py:474-493` `stages_for()` names the stages to redo by key: ports or channels redo
bringup; mass redoes moves, simcheck, dance, limits and advmoves; sensing redoes route, map and
find; and so on. The rule for a "big" add-on is also in code: `BIG_TYPES` (`:122`) and
`BIG_SHARE` (`:126`).

Stage keys are also typed into these places:

- `checks.py:282-307` `SHARED`
- `js/readiness.js:29` `OTHER_STAGES`
- `robots.py:461` and `addrobot.py:445`: the test `st["n"] in ("1","2")`. Stage numbers come
  from list position, so reordering stages.json changes this without warning.

**Fix:** give each stage in stages.json a `"redo_when"` (for example `["ports", "channels"]`,
`["mass"]` or `["gives:grip"]`), a `"carries_to_made_from"` flag and a `"blocked_by"` list of
checks.

### 3. Add-on types and "gives" words are listed in several places

To add a new type or gives word (a camera, say), edit all of these:

- `addons.py:120-125`: `TYPES`, `GIVES`, `SENSING`
- `robots.py:1005` `SENSES`: a different list, which adds tilt and light
- `robots.py:1285` `NEED_WORDS`
- `robots.py:1348` `SIGNS` and `SIGN_WORDS`
- `robots.py:576-589` `can()`: special handling for "grip"
- `js/addaddon.js:10-13`: a copy of `TYPES` and `GIVES`
- `Programming/robobasic/maker.py:53` `READS`, and its `("heading","scan")` list at `:160`

**Fix:** one `Software/Addons/types.json`, giving for each word whether it senses, its "needs"
wording, whether it's big, and how it's read. Serve it to the page rather than copying it. *Done (0119 C): which
types are big stayed in `stages.json`'s big-change rule (part B).*

### 4. Controller and language details are constants

*Done 2026-12-11: the MR-C3024's file (`Software/Controllers/mr-c3024.json`) and the sensor curves in
`sensors.json`, proposal 0119 D1 and D2.*

- `Programming/robobasic/probe.py:16-38`:
  - board facts: `N = 32`, `SERVOS = 24`, `ZERO_RANGE`, `ARM = (165, 90)`
  - command letters, step limits, and `DIRS` "the RoboNova's"
- `Links/dialects/probe.py:24-30` repeats `ARM` and the letters.
- `CENTRE = 100` in `balance.py`, `basic_moves.py`, `hexapod_moves.py` and `js/told.js`
  `ROBOBASIC` is **not** a robot's figure, though it looks like one. It's the move library's own
  unit: a library frame is in roboBASIC values, and the joint map measures each joint from 100
  (`model_deg_at_100`). It stays in code unless the library's format changes. *(Corrected
  2026-12-11, while doing step 1.)*
- `Mapping/rnmap/protocol.py:9-52` `SENSORS`: beam type and range for 4 sensor models, which
  repeats `sensors.json`. The raw→cm formulas are code, and `Links/transports/sim.py` has
  `!= 'EZ1'` branches.
- The baud is fixed at 4800 in `transports/serial.py:27` and `run_robot.py:59`, while
  `maker.py` reads it from `robot.json`.
- `addons.py:128` `PROGRAM_LANGUAGES = ("robobasic",)`, and AD-only reads at `addons.py:672-682`.
- `js/control.js:38` `PROBE_BOARDS`.

**Fix:** a controller file (or a `controller` section that `robot.json` names), holding
channels, centre, units, command letters, limits and baud. Move the sensor formula coefficients
and no-reading values into `sensors.json`, which already has a `"robobasic"` field.

### 5. Gait, get-up and physical numbers in the move designers and engines

*Done 2026-12-11: the examples' `"gait"`, `"get_up"` and `"flight_limits"` in their `robot.json`, the car's in its
`"physics"`, the sole and the gripper tip on their drawings (proposal 0119 part E). The engines keep defaults.*

| Where | What's fixed |
|---|---|
| `Simulation/moves/basic_moves.py:50-63` | `CHANNELS = 24`, and the gait: bend, lift, step, side, scuff, yaw, `SPEED`, `HOLD_MS` |
| `basic_moves.py:74-89` | the get-up keyframes |
| `hexapod_moves.py:48-57`, `:117` | the gait, and exactly 6 legs |
| `urdf/block_urdf.py:76-87` | `FOOT_LONG`/`FOOT_WIDE` ("the RoboNova's"), and default part masses |
| `flight.py:61-74` | max tilt, usable battery share, headroom, test box |
| `drive.py:52-53` | roll damping, slip |
| `arm_physics.py:51` | `TIP_MM` |

**Fix:** move each into a section of the example robot's `robot.json` (for example
`"gait": {...}` or `"flight_limits": {...}`), so a robot made from that example inherits it and
can override it (as in "Examples are the base").

### 6. The RoboNova's figures in shared UI and in its own scripts

*Done 2026-12-11 (step 1, below; the makers in proposal 0119 F1).*

- **The shared UI uses the RoboNova's channels.** `js/library.js:250-251` `JOINT_GROUPS` is
  its channels (left leg 0-4, right leg 18-22, …), and is wrong for any other humanoid. It
  should be grouped from `body.json` parts.
- **Its own scripts repeat its add-ons' channels.**
  `Humanoid/RoboNova1/Simulation/moves/build_library.py` has these:
  - `:53` `TRIGGER_CH = 16` and `:645` `DART_CH = 16` repeat the Dart-Launcher's `addon.json`
  - `:295-298` `YAW_CH` repeats SwivelHips
- **The dart trigger's rule is fixed in code.** `make_probe.py:91` `NEVER = (16,)` holds the
  hazard rule (Hazard Log G1). It's stated again in the Dart-Launcher's note. It would be
  safer as an add-on flag (`"never_grouped": true`) that every maker obeys.
- **The two roboBASIC makers are near twins.** `RoboNova1/.../regenerate_all.py` and
  `RoboZak/.../regenerate_all.py` (186 and 103 lines) each hold their own `DIRS`, `NEVER`
  and program lists (`AUTOMATIC`, `DART_MOVES`). A shared maker driven by `robot.json`
  `"programming"` and each joint's direction in `body.json` would remove both.

### 7. Two joint models

*Done 2026-12-11: every kind draws its joints in `body.json` (Decision 0057, proposal 0119 part G); an arm's
G-code addressing is its `"controller"` `"gcode"`.*

- Arms keep their joints in `robot.json` `"arm"`, cars in `"drive"` and quadcopters in
  `"thrust"`. Humanoids and hexapods use `body.json`.
- `Arm/Moveo`, `Arm/Thor` and `Car/Tamiya-Baja-King` have no `body.json`. Readiness, wiring,
  measure and sign-off, which read the drawing, have nothing to work on for them.

Bringing them all into `body.json` (kind blocks kept only for what the drawing can't hold, such
as G-code) would let every page treat every kind alike. This is the biggest piece of work here,
and a choice that's yours.

### 8. Rules written twice, in Python and in JS

These are kept equal only by tests:

| Python | JS |
|---|---|
| `robots.py` `RECORD_OF` and `RECORD_BAD` | `js/stagetodo.js` |
| `robots.py` `ACTIONS` "about" | `stagetodo.js` `SAYS` |
| `robots.py:1160` `item_values` | `js/readiness.js:69-81` `VALUES` (and `serve.py:570` `MEASURABLE`) |
| `addons.py` `TYPES` and `GIVES` | `js/addaddon.js` |
| `addrobot.py` `FOLDERS` | `js/addrobot.js` `KINDS` |

**Fix:** once items 1 to 3 are in JSON, have `serve.py` serve them, and the JS reads them
rather than copying them.

### 9. Smaller points

- **Copied figures.** `Example-Humanoid`, `Example-Humanoid-18` and RoboZak copy the RoboNova's
  `servo`, `physics` and `electrics` (their notes say so), so they will drift apart. They could
  name a base robot instead.
- **Naming.**
  - RoboNova `robot.json` has both `servo` (an object) and `servos` (text).
  - It has a top-level `talks_back: false`, while its Current variant talks back over Bluetooth.
- **Free text that repeats data.** The Current variant's `about` spells out channels and AD
  ports that `body.json` holds.
- **Small constants.**
  - `addons.py:594`: an add-on joint's default `range_deg [-45, 45]`
  - `body.py:519` retypes sizes that `SIZE` holds
  - `rnmap/fit.py:32` `LOW = ("low_front",)`, a mount name
  - `Filming/make_sessions.py:67`: simulated AD values

## Fine as code

Leave these where they are:

- **Project conventions:** the status words, the variant id `stock`, and the validation bounds
  (ramp rock 1-5, tolerance 1-90).
- **Pure algorithm:** cone/ray maths in `rnmap/sim.py`, the queue's job types, `batch.py`
  limits and seeds, and roboBASIC's `GROUPS` (`reader.py`), which is language grammar.
- **The record schemas and `ACTIONS`.** A new action needs UI code anyway, so moving them into
  JSON gains little.
- **Documentation tables** in `js/howto.js` and `js/tabs.js`.

## Suggested order

The real robot comes first, so this order starts with what touches the RoboNova, then what
would block the second real robot.

1. **The RoboNova's own data out of code.** *Done 2026-12-11.*
   - The servo directions are each robot's `robot.json` `"programming"` `"dirs"`.
   - The add-ons name their channels (`"channel_names"`), and the dart trigger is
     `"never_grouped"`; the makers read both.
   - The Move library groups channels by limb from the body drawing.
   - The servo centre stays in code: it's the library's unit (item 4).

   The shared roboBASIC maker followed in proposal 0119 F1.
2. **`Software/kinds.json`**, replacing the 12 kind tables, served to the page. *Done (0119 A).*
3. **`redo_when` and stage flags in stages.json**, replacing `stages_for`, `SHARED`,
   `OTHER_STAGES` and the stage-number test. *Done (0119 B).*
4. **`Software/Addons/types.json`** for types and gives words, in one place. *Done (0119 C).*
5. **Controller files** and the sensor formulas in `sensors.json`. *Done (0119 D).*
6. **Gait and engine limits** into the example robots' `robot.json`. *Done (0119 E).*
7. **One joint model** (`body.json` for arms and cars too): chosen by the maintainer (Decision 0057), part G
   of proposal 0119. *Done.*

Items 2 to 6 are each a few days' work with a new config file: they're proposal
[0119](Proposals/0119-rules-in-config-not-code.md) (Discussing), with the leftover from item 1, one shared
roboBASIC maker. Item 1 was a fix and needed none. Item 7 is your decision (0119's open question 1).
