# 0119: Rules in config, not code: kinds, stages, add-on words and controllers in files

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-12-11: "start 119"); Done 2026-12-11: every part built, PC-tested |
| **Opened** | 2026-12-11 (written at the maintainer's request, from [`../Config-vs-Code-Report.md`](../Config-vs-Code-Report.md)) |
| **Robots** | Any: a new kind, add-on type or controller without editing an engine |
| **Area** | The project: `Software/` (robots.py, addons.py, addrobot.py, checks.py, the physics and mapping engines, the program makers), the Control Room's JavaScript, `Software/stages.json`, `Software/sensors.json`, `Software/Addons/` |
| **Issue** | (none yet) |

## The problem

A robot's own figures are mostly in its files already: no engine names a real robot, and an add-on of a type
the software knows needs only its `addon.json`. The **rules one level up** are still written in Python and
JavaScript, often twice, so anything new at that level means editing engines
([the report](../Config-vs-Code-Report.md) lists each, with its lines):

- **A new kind** (a spider that walks for real, a boat): about 12 places. There's no list of kinds, and a
  kind the physics doesn't know quietly becomes a "walker".
- **A new stage, or a new add-on effect:** which add-on change redoes which stage is a rule in
  `addons.py` (`stages_for`), and stage keys and numbers are typed into `checks.py`, `robots.py`,
  `addrobot.py` and `readiness.js`. Reordering `stages.json` changes some of them without warning.
- **A new add-on type or gives word** (a camera, say): 4 to 6 lists across `addons.py`, `robots.py`,
  `maker.py` and `addaddon.js`.
- **A second controller or language** (an Arduino, an SSC-32 robot of our own): the MR-C3024's board facts,
  command letters and baud are constants, and the sensor formulas are code beside `sensors.json`.
- **A robot made from an example** inherits its gait and engine limits only by being of the same Python
  module, not from its example's files.
- **Rules kept equal by tests:** about five tables exist in both Python and JavaScript.

## The idea

Six files or sections, each read by Python and served to the page (never copied into JavaScript), each
replacing the tables the report lists. Done in this order, which starts with what would block the second real
robot (the real robot first, `NEXT-STEPS.md`):

**A. `Software/kinds.json`: one entry a kind.** Its top folder, what its "size" is (height, reach, length,
span), its physics engine and the moves it must have, its move designer, its test robot, its figure in the 3D
arena, its gamepad policy, and whether it moves about (today's `fixed_kinds` moves here). An unknown kind is an
error, never a humanoid or a walker.

```jsonc
"hexapod": {"folder": "Hexapod", "size_is": "span", "engine": "walker", "must": ["forward_walk", "left_turn"],
            "designer": "hexapod_moves", "testbot": "Software/Testbots/hexapod", "figure": "hexapod",
            "gamepad": "later", "moves_about": true}
```

**B. The stage rules in `stages.json`.** Each stage says what redoes it (`"redo_when": ["ports", "channels"]`,
`["mass", "blocks"]`, `["gives:grip"]`), whether a robot made from another carries it (`"carries"`, in place of
"stages 1 and 2" by number), and which checks hold it up (`"blocked_by"`). The "big change" rule (its add-on
types and the 5%) goes beside them.

**C. `Software/Addons/types.json`: the add-on words.** Each type (big or not) and each gives word: whether it
senses, how a greyed stage says it ("needs a grip"), what a variant can show it by (beeps, LCD), and how a
program reads it. The format's own words (`IMPACT_KEYS`) stay in `addons.py`: they're the format, not data.

**D. A controller file.** `robot.json` `"controller"` names one (`Software/Controllers/mr-c3024.json`): its
channels and servo groups, the units it moves in, its command letters, the probe's step limits, its baud. The
probe, the link dialects and the program makers read it; the dialects stay Python (proposal 0041), their
numbers move out. The sensor formulas (raw to distance, the no-reading value) join each part's entry in
`sensors.json`.

**E. Gait and engine limits in the example robots' `robot.json`.** The humanoid's and spider's gait, the
get-up keyframes, the quadcopter's tilt and battery share, the car's slip, the arm's tip offset: a section each
in their example's `robot.json`, so a robot made from it inherits them and can change them ("Examples are the
base"). The engines keep defaults only where a robot has none.

**F. One shared roboBASIC maker.** The RoboNova's and the RoboZak's `regenerate_all.py` are near twins; one
in `Software/Programming/robobasic/`, driven by `robot.json` `"programming"` (its programs, which are
automatic, which moves only the dart launcher may run), leaves each robot only its templates.

**G. One joint model** (the maintainer, 2026-12-11: "every kind uses body.json for its joints"; Decision 0057).
Every robot of every kind has a `body.json`, and its joints, wheels and motors, with their numbers, are parts
in it: the car's `"drive"` numbers on its wheels, drive motor and steering servo; the quadcopter's `"thrust"` on
its motors (a motor type's curve said once, each motor naming it, not copied four times); an arm's joint limits on
its joints. How a controller addresses a joint (an arm's G-code axis letters and units, its gripper command and
G-code settings) isn't the body's: it goes with the controller file (part D). The kind blocks go once their
numbers have moved, and the real Moveo, Thor and Baja King each get a drawing made from their kind's example.

## Why it's worth it

The Moveo, the Thor, the Baja King and the spider each need at least one of these: a kind the physics treats
right, a controller that isn't an MR-C3024, an add-on word the RoboNova never needed. Each part removes a place
where adding a robot means editing an engine, and with it the JavaScript copies that only tests keep equal.

## What it would change

- **Shared or a robot's?** All shared (`Software/`). Each robot's files change only where a figure moves into
  them (E's sections in the examples; F's `"programming"` lists in the RoboNova's and RoboZak's `robot.json`).
- Files: `Software/kinds.json`, `Software/Addons/types.json` and `Software/Controllers/` new; `stages.json` and
  `sensors.json` grow; `robots.py`, `addons.py`, `addrobot.py`, `checks.py`, the physics and mapping engines'
  kind tables, `probe.py`, `protocol.py` and the dialects read them; `serve.py` serves them; `addrobot.js`,
  `arena3d.js`, `paddrive.js`, `addaddon.js`, `readiness.js`, `stagetodo.js` and `control.js` read what's served.
  No new page or tab.
- Decisions: [0003](../Decisions/0003-robot-agnostic-stdlib-core.md) (robot facts never hard-coded: this takes
  it a level up), [0029](../Decisions/0029-teaching-comments-and-json-comments.md) (the new files may carry
  comments, except where the page's Python reads them as plain JSON),
  [0050](../Decisions/0050-the-developers-check-never-reads-a-robot-the-app-can-change.md). Proposals
  [0080](0080-the-controller-and-how-it-talks.md) (D adds a controller file to what 0080 put in `robot.json`),
  [0041](0041-links-as-plug-ins.md) (the dialects stay plug-ins) and [0114](0114-real-add-ons-from-ideal-ones.md)
  (its categories and C's types should be one list: answer together).
- **Safety:** no new hardware. D moves the probe's step limits (how far a walk, nudge, rock or move goes in one
  command) and E the gait, so both change what moves the robot: each program made after must come out byte for
  byte the same before it's downloaded, as step 1 of the report did. The dart launcher's rule is already one fact
  (its add-on's `never_grouped`, done 2026-12-11).
- Nothing from anyone else.

## How we'd know it works

- For each part, everything the software makes comes out the same before and after: every program byte for byte,
  every robot's stages and statuses, the move libraries, the physics and mapping tables (the way
  `split_variants.py` was checked).
- A test that adds a kind, a stage, an add-on word and a controller **in a test folder's files only** and sees
  them work: the test that says "no code needed".
- `check_all.py` checks every kind, stage, word and controller named anywhere exists in its file.
- The JavaScript tests read what's served, with no copies left to compare.

All PC-tested; nothing here needs the robot, but the programs made after D and E are downloaded only after the
byte-for-byte check.

## Other ways

- **Leave it until a second kind needs it** ("generalise later"). That's this proposal's order: A to D are the
  parts the Moveo, Thor and Baja King need first. Doing nothing leaves about 30 places to edit for each.
- **One big config file.** Easier to find, but a kind, a stage and a controller change for different reasons
  and at different times; separate files keep each change small.
- **Python plug-ins for kinds** (as the dialects are). Right where behaviour differs (an engine, a designer),
  which `kinds.json` names; wrong for the figures and words, which are data.

## Open questions

1. ~~**The joint model:**~~ answered (the maintainer, 2026-12-11): every kind uses `body.json` for its joints
   (part G, Decision 0057).
2. **0114 and C:** one list of add-on families and types, or two?
   *Answered (the maintainer asked for it to be answered, 2026-12-11):* two, each said once where it belongs. The
   **types** (and the gives words) are what an add-on is to the robot: what it redoes, whether it senses, how a
   greyed stage names it, how a program reads it. They go in `Software/Addons/types.json` (part C). The **families**
   (0114's sonar, IR, ToF, laser) are how a sensor behaves in the simulator, so they stay with the sensor models in
   `Software/sensors.json`, each family naming the one type it belongs to (`"type": "distance"`), so it's checked
   against `types.json` and never listed twice. C doesn't wait for 0114, which is still Discussing.
3. ~~**D's controller files:**~~ answered (the maintainer, 2026-12-11): **one per board** (the MR-C3024, an
   SSC-32, an Arduino Mega). What depends on the firmware a board runs (Marlin's or GRBL's G-code axis letters and
   units, a gripper command) is that robot's own: its `robot.json` `"controller"` section, beside the board it names.
4. **How much of B is worth it:** `redo_when` for every stage, or only the stages an add-on changes today?
   *Answered (the maintainer asked for it to be answered, 2026-12-11):* only the stages an add-on changes today, the
   ones `addons.stages_for` names. A stage with no `"redo_when"` is never redone by an add-on change, which is what
   an empty list on the other four would say. `"carries"` and `"blocked_by"` go on each stage they apply to.
5. **E's sections:** in each example's `robot.json`, or a file of their own beside it (`gait.json`) that a robot
   made from it copies? *Answered (the maintainer asked for it to be answered, 2026-12-11):* in each example's
   `robot.json`, a section each (`"gait"`, `"get_up"`, `"flight_limits"`; the car's slip and damping in its
   `"physics"`), because Add a robot already copies an example's `robot.json` sections and the results' fingerprints
   already name a `robot.json` section, so a new file would need both again. A number that belongs to a part goes on
   that part in its drawing instead (Decision 0057): the foot's length and width on the feet, the arm's tip on its
   gripper.

## The work

Every part is built (2026-12-11): A, B1, C1, D1, D2, E1, F1, G1, G2 and G3.

- [x] **A1: `kinds.json`'s format, and its first readers.** The format, then `addrobot.py`, `roost.py`, the physics' `kind_of` (both), `cells.py`, `matrix.py`,
  `physics_ready.py` and `testbots.py` reading it. *Needs judgement* (the format).
- [x] **A2: The page reads the kinds.** `serve.py` serves `kinds.json`; `addrobot.js`, `arena3d.js` and
  `paddrive.js` read it, their tables gone. *Settled once A1 is done:* Touches: those four files and their tests.
  Done when: `check_all.py` passes, and `test_addrobot_page.mjs` adds a kind from a served file.
  *Built:* `Software/kinds.json` (folder, size, how the physics measures its moves and what it can't map without,
  engine, block model, test robot, gamepad, 3D figure) and `Software/kinds.py` (an unknown kind is a ValueError, never
  quietly a walker; `problems()` checks the file, `test_kinds.py`). Read by `addrobot.py` (folders, a demo's size, the
  block model), `roost.py` (`kinds()` also lists a kind's folder that's there with no robot yet), `measure.py`
  `kind_of`, `physics_ready.py` (`must()`), `testbots.py` (each kind's test robot, the engines' defaults) and
  `cells.py` (which engine checks a robot's moves). The page fetches the same file (`js/kinds.js`, as it fetches
  `stages.json`: plain files, so the hosted copy has it too; nothing for `serve.py` to add): `addrobot.js`
  (`kindFolders()`, the size words), `paddrive.js` (`padWhy` from the kind's `"gamepad"`) and `arena3d.js`
  (`figureOf`: its figure, key line, eye height, whether it flies), their tables gone. `fixed_kinds` stays in
  `stages.json`: it's a stage rule (part B).
- [x] **B1: The stage rules in `stages.json`.** `redo_when`, `carries`, `blocked_by` and the big-change rule;
  `addons.stages_for`, `checks.SHARED`, `readiness.js` `OTHER_STAGES` and the stage-number tests replaced, every
  variant's redo lists the same before and after. *Needs judgement* (question 4 answered: `redo_when` only where an
  add-on redoes the stage today). *Built:* on 14 stages `"redo_when"` (words of an add-on's impact: `ports`,
  `channels`, `power`, `mass`, `blocks`, `sensing`, `drives`, `talks_back`, `new_program`, `gives:<word>`), `"carries"`
  on Switch on and Native program control, `"blocked_by"` (the shared checks' keys), `"sim_readiness"` on the four
  steps that aren't information items, and `"big_change"` (its add-on types and the 5%). `addons.stages_for` and
  `redo` read them (what each word means stays in `addons.REDO_WHEN`: the impact's format), `checks.SHARED` takes its
  stage stops from `"blocked_by"` (a robot's own checks keep theirs), `robots.notes` carries by `"carries"` (not
  stages 1 and 2 by number), `readiness.js` reads `"sim_readiness"` off the steps. `robots.stage_rule_problems()`
  checks them (check_all). Every variant's redo list, notes and stage statuses, every add-on's redo and every check's
  stops the same before and after (235 compared).
- [x] **C1: `types.json` for the add-on words** (question 2 answered: the types and gives words here, 0114's
  families with the sensor models, each naming its type); `addons.py`, `robots.py` (`SENSES`, `NEED_WORDS`, `SIGNS`,
  `can()`'s grip), `maker.py` and `addaddon.js` reading it. *Needs judgement.* *Built* (2026-12-11):
  `Software/Addons/types.json` holds the 13 types, the 14 gives words (each saying whether it senses, whether mapping
  uses it, how a program reads it, how a greyed stage says it, and the drawn axis that gives it: a hand that grips) and
  the two signs; `addons.py` (`TYPES`, `GIVES`, `SENSING`, `words_problems()`, run by `check_all.py`), `robots.py`
  (`SENSES`, `NEED_WORDS`, `SIGNS`, `SIGN_WORDS`, `can()`), the roboBASIC maker (`READS`, `NOT_YET`) and, through
  `js/addonwords.js`, the Add an add-on page and the project page's signs read it. 293 results the same before and
  after (every variant's sensors, links, what it can do and summary, every roboBASIC plan, every add-on's check); the
  one difference is `SENSES`' order, which nothing depends on. `maker_files.py` now unloads the repository's modules
  before each robot too, so `types.json`, read as `addons.py` is imported, is in the hosted copy's list.
- [x] **D1: The MR-C3024's controller file**, and `probe.py`, the probe dialect, `told.js`'s probe units and
  `control.js` `PROBE_BOARDS` reading it; every Get-It-Working program byte for byte the same. *Needs judgement*
  (the format); it moves the probe's step limits (how far a walk, nudge, rock or move goes in one command) into a
  file, so it waits for the maintainer's go-ahead and is never settled. *Built* (the maintainer's go-ahead,
  2026-12-11): `Software/Controllers/mr-c3024.json` (the board: servos, reads, values, centre, unit, zero range, its
  ERX baud; the probe's letters, arming bytes, pace and every step limit) and `Software/controllers.py` (`load`,
  `of(rb)`, `problems()`); `robot.json` `"controller"` names its board (`"board": "mr-c3024"`: the RoboNova, the
  RoboZak, the test RoboNova; `robots.py` checks it). `probe.py` (the maker, its 41 baud lines too) and the probe
  dialect read it; the answers' letters stay the protocol's, in both. Every Get-It-Working program byte for byte the
  same. `maker_files.py` now unloads each robot's imports, so a file read at import is listed for every robot (the
  RoboZak's list is 41 files, not 46: it had carried modules only the RoboNova's maker uses). Not moved: `told.js`'s
  `ROBOBASIC` (the move library's unit, not the board's: the report's correction), `probecheck.js`'s `NUDGE_BY` (how
  far stage 2 chooses to nudge, inside the board's limit) and `control.js`'s `PROBE_BOARDS` (the page's own probe
  drivers, by name).
- [x] **D2: The sensor formulas into `sensors.json`**, `protocol.py`'s table and `sim.py`'s EZ1 branches gone;
  the mapping tests' results the same. *Needs judgement* (the formula's format). *Built:* each reporting sensor's
  `"raw_cm"` (`{times}`, or `{over, scale, plus, then}`, and `no_reading`); `protocol.py` builds its table and the
  inverse from it, `sim.py` sends each sensor's own no-reading count. The same numbers for every raw count 0 to 255
  and every distance tried.
- [x] **E1: The examples' gait and engine limits into their `robot.json`**, every example's move library and
  physics results the same (scheduled, never run here: Decision 0019). *Needs judgement* (question 5 answered:
  sections of `robot.json`, a part's numbers on its part); it changes moves, so never settled. *Built* (the
  maintainer's go-ahead, 2026-12-11): the example and test humanoids' `"gait"` and `"get_up"` (`basic_moves.py`), the
  spiders' `"gait"` (`hexapod_moves.py`), the quadcopters' `"flight_limits"` (`flight.py`, and the move check's and
  measure runs' limits), the cars' `"roll_damping"` and `"drive_slip"` in `"physics"` (`drive.py`); on the drawings, a
  humanoid's sole (`"sole_long"`, `"sole_wide"` on each leg's lowest joint: `block_urdf.py`) and an arm's gripper tip
  (`"tip_mm"`: `arm_physics.py`). Each engine keeps its numbers as defaults for a robot that says none (the RoboZak
  and the RoboNova among them); Add a robot copies `"gait"` and `"get_up"` with the simulation sections.
  `robots.motion_problems()` checks their shape. Every example's and test robot's block model, move library and
  standing pose, and all 84 arm, car and flight physics checks the same before and after (106 compared); their saved
  physics results are scheduled again, as their fingerprints name the new sections.
- [x] **F1: One shared roboBASIC maker**, the RoboNova's and RoboZak's `regenerate_all.py` reduced to their
  templates; every program byte for byte the same. *Needs judgement.* *Built:* `Software/Programming/robobasic/
  regenerate.py` holds what both did (which programs each variant holds, the plain Get-It-Working.bas from a robot's
  servo directions and add-ons, writing CRLF latin-1 in place or into a folder, the command line); the RoboZak's
  keeps only its one program, the RoboNova's its templates, listings, dart rule and filming sessions. All 28 of the
  RoboNova's files and the RoboZak's one byte for byte the same.
- [x] **G1: The car's and the quadcopter's numbers in `body.json`.** `body.py` takes a wheel's size, a drive
  motor's speed and torque, a steering servo's speed and gain, a motor's spin and its type's thrust curve (said
  once in the drawing, each motor naming it); `drive.py` and `flight.py` read them, `"drive"` and `"thrust"` gone
  from the examples and test robots; the body editor and `serve.py`'s save take the new keys. Done when:
  `check_all.py` passes and both engines' numbers (`drive.py`'s and `flight.py`'s hover sheet) are the same
  before and after. *Needs judgement* (the keys).
  *Built:* a wheel's `radius_mm` and `width_mm`, a motor's `top_speed_m_s` and `torque_nm`, a servo's or
  stepper's `speed_deg_s`, a steering servo's `steer_kp`, a motor's `spin` and `motor_type` (the drawing's
  `"motor_types"`: its curve, `yaw_mm`, `lag_s`), checked by `body.py`. `drive.py` (`drive_numbers()`), `flight.py`
  (`motor_type()`) and `block_urdf.py` (each wheel its own size) read them; the example car's and quadcopter's
  blocks moved into their drawings (the test robots' too), and the results fingerprint names the drawing, not the
  blocks. Both engines' numbers, the hover sheets and both block URDFs are the same before and after. Add a robot
  scales a wheel's size with the car (a new car had no `"drive"` before, so its physics couldn't run). The body
  editor keeps the new keys when it saves (it doesn't show them as fields yet).
- [x] **G2: The Baja King's drawing**, made from the example car's, its own numbers where its files have them.
  *Needs judgement.* *Built:* `Car/Tamiya-Baja-King/body.json`, the example car's scaled to its size (2.18 times,
  by its profile's radius), steering channel 0 and the drive motor channel 1 as `Computer-Control.md` has them;
  its motor's speed and torque and its steering speed left out until Calibrate measures them; its sensors not
  drawn (not fitted).
- [x] **G3: The arms' joints in `body.json`**: limits on the joints, the G-code addressing in each arm's
  `"controller"`; `arm_moves.py` and `arm_physics.py` read them; the Moveo's and Thor's drawings, from the example arm's,
  their limits from their `"arm"`; their G-code the same byte for byte. *After D1* (the Arduino Mega's board
  file; Marlin's and GRBL's letters and units in each arm's `"controller"`, open question 3's answer). *Built:* a
  joint's part takes `"limit_deg"` (its `range_deg` within it: `body.py`); `robot.json` `"controller"` `"gcode"` holds
  each joint's axis letters, units and name in order, the gripper's command and the G-code settings (`robots.py`
  checks its shape); `"arm"` keeps only `margin_deg`. `arm_moves.arm_of` puts them together for the engine, the
  physics and the arm checks. The Moveo and the Thor are drawn (the example arm's drawing scaled 1.3, lengths
  guessed; one channel a joint, the gripper last: the Moveo's controller now [0, 5]). Every move's G-code for every
  arm and variant, the checks and the arm physics' 54 verdicts the same; the Moveo and Thor now have joint channels.
  No board file for the Arduino Mega: nothing in code was the Mega's (its letters are the firmware's).

## Discussion

- 2026-12-11, Claude (at the maintainer's request): written from the report's items 2 to 7; its item 1 (the
  RoboNova's own figures out of code) was done the same day as a fix, with no proposal (Decision 0053), and one
  of its findings corrected: the servo centre (100) is the move library's unit, not a robot's figure, so it stays.
