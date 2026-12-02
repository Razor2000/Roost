# 0037: A home page for Roost

| | |
|---|---|
| **Status** | Done |
| **Opened** | 2026-11-19 |
| **Robots** | Any |
| **Area** | Control Room (a new **Home** tab), and the hosted copy's front page (proposal 0030) |
| **Issue** | (none yet) |

## The problem

There is no front door. The Control Room opens on **Connection**, a tab for someone with a robot
on a cable; the hosted copy (proposal 0030) would open there too. Someone new, a viewer of the
series, or the maintainer coming back after a month has to piece the project together from
`README.md`, `Mission/`, each robot's README, the Timeline tab and the Site map tab. Four
things have no single place:

- **The mission**: what Roost is for, in a few lines, with the overview video (Decision 0010
  already calls it "a trailer for the home page", but there's no home page).
- **How the app is meant to work**: the top bar has four pickers (robot, link, arena, stage) and
  nothing says which to choose first, or that without a robot you pick the demo robot and
  everything else still works.
- **Each robot's life and where it is now**: the RoboNova's stages 1-14 are in
  `Software/Mapping/stages.json`, but the other robots have only a sentence (`"status"` in their
  `robot.json`, and again, in other words, in `README.md`'s robot table). Nothing shows every
  robot on the same path, or which step each has reached.
- **How the pages fit together, in the order you use them**: the Site map tab lists every tab by
  group (Robot, Workshop, Project), which is where they are, not when you need them.

## The idea

**One page that is both** the Control Room's **Home** tab (first in the tab bar) and the hosted
copy's front page. `index.html#home` always opens it.

**It opens by itself only the first time** the Control Room is opened in a browser. After that
the app opens on the last tab used (or the one named after `#`), so someone about to drive the
robot gets Connection straight away. Whether Home has been seen is remembered in the browser
(`localStorage`, a per-viewer convenience: if it's lost, Home simply shows once more).

**An ℹ button** in the top bar, beside **? How does this work**, opens Home at its guided start
from any tab. The two differ: **?** explains the tab you're on; **ℹ** explains the whole app and
helps you set it up.

Four parts, top to bottom:

### 1. The mission

- The overview video once its real clips exist (proposal 0011); until then the course photo
  or `Media/roost-social-preview.png`.
- The mission in a few lines, **read from `Mission/README.md`** (its opening paragraph and the
  three series), drawn by the Control Room's Markdown reader (`js/markdown.js`), never copied
  into the page. A link to the whole of `Mission/`.

### 2. How this works, and what to pick (the guided start)

A short walk through the app, a question at a time, that **sets the top bar's pickers** as you
answer and ends by opening the tab you need. Each answer can be changed later in the top bar;
the guide says which picker it set. It asks the **same questions on a phone** as on a desktop,
laid out to fit. On the **hosted copy** (no `serve.py`) it **leaves out** every choice that needs
the server (for example Program and uploading), so nothing offered there fails.

| Question | The choices | Sets |
|---|---|---|
| **Do you have a robot here?** | No: try it with the **demo robot** (simulated in the browser, nothing to plug in). Yes, on a **USB cable** or a **Bluetooth serial** port: the **serial** link (Chrome or Edge; Web Serial). Later, Bluetooth LE or Wi-Fi (proposal 0027) | the link picker |
| **Which robot?** | Every robot folder, with its photo and where it is in its life (part 3); a robot that doesn't map yet says so | the robot picker |
| **Where will it run?** | An **arena** (a simulated space, or the real course measured into one); shown to scale. Skipped for a robot that doesn't map | the arena picker |
| **What has the robot got fitted?** (to be asked second, after the robot, with a real/simulated switch after it: [0045](0045-robot-and-stage-first.md), Discussing) | All 21 **stages**, in their four phases, each by its name, the one it's at now picked for you from its stage notes. The ones the demo robot can simulate can be picked, with their variants ("front sonar", "IR on a pan servo + compass", ...); the rest are shown but off, saying why (no sensing yet, or not simulated yet). The top bar's stage picker offers the same | the stage picker |
| **What do you want to do?** | Find its servos and sensors → Probe. Move it yourself → Direct control. Run one of its programs → Program. Explore and map → Map. Try moves without the robot → Move library. Compare runs → Experiments. Film it → Film | opens that tab |

Each step says why it matters in one line (for example: the stage decides which sensors the
explorer may use). The guide's questions and choices are data the page reads (the robots,
arenas and stages from the files the pickers already use), so a new robot or arena appears in it
by itself. With a real robot on the serial link it also points at the safety habits from
`Development/Hazard-Log.md` (robot held or lying down, hand near the switch, **ALL OFF**).

### 3. The robots, and where each one is

One row per robot, from `Software/robots.py`'s list (so a new robot folder appears by itself):
its name, kind, series and photo, and a **track** of its life, its current step marked "now".
What the track's steps are is the first thing to agree (**Phases and stages: to agree**, below).
Each step shows one of the project's status words: **not started**, **PC-tested**,
**simulated**, **robot-tested (date)**, and a film icon where that step is on film.

- **Next for this robot**: the first open proposal in its folder's `Proposals/README.md`,
  linking to it.
- **Last on film**, and a link to the robot's part of the Timeline tab.

**Where "now" comes from:** each robot's **stages file** (in its folder, named in its
`robot.json` under `"paths"`; **D, refined**, below), which gives every stage its phases and its
status word and date. "Now" is the first stage not yet robot-tested, so it's never typed
separately, and the free-text `"status"` in `robot.json` goes.

- **Every robot has a stages file, from the start.** A robot folder without one isn't a robot:
  `Software/robots.py` refuses it and `check_all.py` fails, so a new physical robot can't be
  added without its stages (proposal 0002 writes them first, from the phases). The simulated
  example robots (the car, hexapod and quadcopter, which become robot folders of their own under
  proposal 0001) have stages files too, beside their profiles, so every kind of robot has stages before a real one of that
  kind arrives.
- **Variants don't count towards "now".** A stage is robot-tested when its own build is; its
  variants (10s, 11b, 12L, ...) show under it with their own status, but a stage is never held
  back, or counted as passed, by them.
- **The stages file is the source of each stage's status and date.** You set them there; the
  Timeline tab reads them from it, and `README.md`'s table is made from it. It's its own
  file, named in `robot.json`'s `"paths"`: one file, one job (proposal 0001). (It was first
  kept out because any change to `robot.json` marks the physics results out of date; under
  0001 only the sections a result reads will.)

**Photos:** each robot folder has a `photo.jpg` (a fixed name), the maintainer's own; until it
has one, Home shows its kind's `logo.svg`.

**`README.md`'s robot table is generated from the same files**, by a script (like the results
tables from `batch.py`), between two marker comments in `README.md` that say "generated: don't
edit"; `check_all.py` fails if the table is out of date. One fact, one place: the robot's
stages file.

### 4. Where everything is, in the order you use it

The robot's life again, now as a path through the Control Room and the docs: under each step,
the tabs, pages and docs you use for it, in order, each a link. A sketch, by the six phases this
proposal first had; the real one follows the phases agreed below:

| Step | In the Control Room | In the docs |
|---|---|---|
| Learn it | Connection, Probe | adding a robot (proposal 0002), `Software/Control-Room/Robot-Probe/` |
| Describe it | ✎ Robot (profile, Wiring) | the robot's `robot.json`, its `README.md` |
| Simulate it | Move library, Simulation, Experiments | `Software/Simulation/`, `Software/Mapping/results/` |
| Drive it | Direct control, Program | the robot's programs |
| Map with it | Map, ✎ Arena, ✎ Stage | `Mission/Courses.md` |
| Hand over to ROS 2 | (not yet) | proposal 0032 |
| In every step | Film (if there's a camera) | `Mission/Filming.md` |
| Look back | Timeline, Machine, API, Site map | `CHANGELOG.md`, `Development/Decisions/` |

The real one is written once, as data the page reads (shared with the guided start's last
question). The Site map tab stays the full reference of every tab, page and dialog; Home is the
guided tour, and links to it.

## Phases and stages: to agree

The first draft gave every robot six **phases** (learn, describe, simulate, drive, map, ROS 2)
beside the RoboNova's **stages**. Two numberings for one life is one too many, so this has to be
settled before the proposal is Accepted. It touches Decision 0025 (stages 1-14). The change is
cheap, though: the simulator keeps its own keys and only `stages.json` maps them to what's
shown, so renumbering what people see re-runs no experiments.

**What there is today** (`Software/Mapping/stages.json`): **14 stages** in four groups, written
for the RoboNova:

| Group | Stages |
|---|---|
| Pre-map: getting the robot working | 1 Bring-up, 2 Battery check, 3 Zero-point check, 4 Simple calibration, 5 Advanced calibration |
| The stock robot | 6 Scripted course, 7 Feel its way (touch) |
| Built back up | 8 Front distance sensor (with the grip, LCD, tilt sensor, Bluetooth), 9 Power and turning, 10 Scanning head and heading sensor, 11 Position fixes from outside, 12 ESP32 sensor head |
| Hand over to ROS 2 | 13 ROS 2, 14 Beyond |

(The maintainer remembered 12 stages; `stages.json` has 14.)

### What the stages really are

Read as a list for every robot, the 14 split into three kinds:

- **Stages 1-7 are already general.** Every robot needs them; only how it does them is its own.
  The zero-point check is the clearest case: the RoboNova's servo zero points, the Moveo's
  home pose (set by hand, since it has no limit switches), the Thor's homing, the Baja King's
  steering centre and throttle neutral (`Car/Tamiya-Baja-King/Computer-Control.md`, first
  power-up). The same goes for bring-up, the battery check, calibration (the RoboNova's steps
  and turns, an arm's reach measured against its model, the car's distance per press), a
  scripted run, and reacting with only what it came with.
- **Stages 8, 10, 11 and 12 are mostly sensor make-ups.** Each adds a way of knowing something:
  what's ahead (8), its heading and what's around it (10), where it is (11), and a sensor head
  that can see more (12). What's fitted for each is hardware, which the project already calls a
  **build** (`builds.json`), and the choice of sensor is already a **variant** (10s sonar, 12L
  LiDAR). Stage 8 also bundles the grip, LCD and Bluetooth because that's the RoboNova's order
  of work, not because they belong to "seeing ahead".
- **Stage 9 is a body upgrade** (LiFePO4 and hip yaw: power and turning), the RoboNova's own.
  Other robots have their own upgrades (limit switches on an arm, a better speed controller on
  the car) at their own points.

Mapping, simulating and filming aren't steps at all: they happen **in every phase**. Every
sensing phase is tested by mapping with what the robot has; every phase is simulated where
there's a model and filmed where there's a camera.

### The options

- **A. One shared list of stages for every robot**: today's 14, reworded so they fit any robot,
  and a robot marks the ones that don't apply.
  - For: one numbering everywhere; 1-7 already fit.
  - Against: 8-12 are the RoboNova's build order. A car would want heading before distance, an
    arm has no "position fixes from outside", and the sensor make-ups (8 with its grip and LCD)
    would have to be pulled apart anyway. The list becomes the RoboNova's with holes.
- **B. A few shared phases, each robot's own stages inside them**: the four groups renamed (Get
  it working, Use it as it is, Build it up, Hand over to ROS 2), and every robot numbers its own
  stages inside them.
  - For: every robot lines up on four boxes; each robot's detail is its own.
  - Against: it hides what's shared. Every robot would write its own zero-point check,
    calibration and scripted-run stages under its own numbers, so Home couldn't say "the arm is
    at the point the RoboNova reached in October". Four boxes are too coarse to show progress.
- **C. The six verbs of the first draft** (learn, describe, simulate, drive, map, ROS 2), with
  stages only for robots that have them.
  - For: the mission's own words.
  - Against: it mixes things done once (describe it) with things done in every phase
    (simulate, map, film), and it's a second numbering beside the stages.
- **D. More base phases, shared by every robot; each robot's stages are how it gets through
  them; the sensor make-ups become builds and variants** (suggested, and taken further below at
  the maintainer's word, 2026-11-19). Option A with the RoboNova's build order taken out.

### D, refined

**Six rules:**

1. **A phase is a capability with a general test**, worded for any robot: "every joint at its
   zero, or homed; left matches right", "it turns to a heading and holds it". The phases are
   shared (one file in `Software/`), in three groups, and each says which kinds of robot it
   applies to.
2. **Phases are named, not numbered.** Each has a short key (`zero`, `heading`) and a name
   ("Zero", "Knows its heading"). Numbers would read out of order on any robot that does the
   sensing phases in a different order (the car gets its heading before it sees ahead), and a
   second numbering beside the stages is what C was criticised for.
3. **A stage is the robot's own, numbered in its own order**, and says which phase or phases it
   passes. A stage is the robot's way through them: its program, its session(s), its build and
   its pass mark. The **RoboNova's stages become 1-16**: 1-5 stay; a new **stage 6, Its
   moves**; today's 6-11 move up one (7-12); a new **stage 13, Handles things**; today's 12-14
   move to 14-16 (the full list is under **The base phases**). Decision 0025 is amended: the
   simulator's keys and saved runs don't change, only the numbers shown, and the tables are
   rewritten from the saved runs without re-running anything. Today's stage 8, the bundle (now
   9), passes two phases: Bring-up (its Bluetooth and tilt sensor) and Sees ahead; the grip
   leaves it (rule 6).
4. **Builds and variants stay what they are:** the hardware a stage needs, and a different
   sensor for the same job. The sensing phases are what the robot *can do*; the build is what's
   fitted to do it.
5. **Anything particular to one robot or kind is a stage, not a phase.** What it can do with
   its own body (a quadcopter's take-off and landing, a walker's or spider's gaits, getting up
   after a fall) is one of its stages under **Its moves**. A body upgrade with no shared phase
   (the RoboNova's power and turning, now stage 10; an arm's limit switches) is the robot's own
   extra: it shows on the track between the phases where the robot does it, marked as its own.
6. **Handles things is every robot's last stage before Hand over** (the maintainer,
   2026-11-19): whatever it grips, carries, places or launches, the dart launcher included, is
   one stage after all its sensing stages, so every robot's track ends the same way into Hand
   over. A phase sits on the track at its **first** stage, and a later stage may pass an
   earlier phase again (the RoboNova's stage 14 scans around better, with 14L); the rule, and
   its check, look only at each phase's first stage.

**What Home shows:** each robot's track is the shared phases, in the order that robot passes
them (its first stage for each), with the robot's stages under them. A phase's status is worked
out from its stages: **robot-tested (date)** when every stage that names it is; otherwise the
best of **simulated**, **PC-tested** or **not started** among the stages not yet robot-tested,
with a count when some are ("simulated; 1 of 3 stages robot-tested"), so a phase uses only the
project's status words; **not for this robot** when the phase doesn't apply to its kind. Because the phases are shared, Home can
line the robots up: every robot's "Zero" in one column.

**The 12-or-14 question goes away:** the RoboNova has 16 stages; the shared list has as many
phases as there are capabilities, below.

### The base phases

Fourteen, in three groups (Get it working, Use it, Hand over), agreed with the maintainer
(2026-11-19). "Applies to" is by kind; the last four columns are each robot's stage for it,
agreed with the maintainer (2026-11-19): the RoboNova's new numbers; the Moveo's, Thor's and
Baja King's stages files are written from their columns, in that order (the car's heading
before it sees ahead); the simulated examples (car, quadcopter, spider) get a simple stages
file, one stage per phase that applies, in phase order.

| Phase (key) | Its test, for any robot | Applies to | RoboNova (stage) | Moveo / Thor | Baja King | Quadcopter, spider |
|---|---|---|---|---|---|---|
| **Get it working** | | | | | | |
| Bring-up (`bringup`) | It talks to the PC; every motor and sensor answers in the probe; it's described (profile, `robot.json`); where it moves about, it runs untethered (its own battery, a wireless link); where it can fall or fly, it knows its tilt | all | 1, and 9 (Bluetooth, tilt sensor) | Marlin or GRBL answers, each axis jogs | ESP32 answers; servo and motor on the stand; ESP32 Wi-Fi; rollover (IMU) | yes; radio link; holds level |
| Power (`power`) | It holds and moves without the voltage sagging; what it draws is measured | all | 2 | stepper supply under load | battery under load | yes |
| Zero (`zero`) | Every joint at its zero, or homed; left matches right | all | 3 | home pose (Moveo, by hand), homing (Thor) | steering centre, throttle neutral | yes |
| Calibrate (`calibrate`) | Its real movement measured against its model, and the model corrected | all | 4 (simple), 5 (advanced) | reach and repeatability | distance and turn per press | yes |
| Its moves (`moves`) | Every move in its library checked (balance, self-collision) and run on the robot without a fall or a hit; the robot's own ways of moving are its stages here | all | 6 (the rebuilt moves: Decision 0027, proposal 0004; getting up after a fall) | `moves.json` through the G-code driver (proposal 0025) | drive commands at each speed | quadcopter: take-off and landing; spider: its gaits |
| **Use it** | | | | | | |
| Scripted (`scripted`) | A fixed routine or course, done with no sensing | all | 7 | a fixed pick and place; "touch this point" | drive a pattern | yes |
| Sees ahead (`ahead`) | A distance sensor: it stops before things, and maps by it | all | 9 (front sonar; 9t two sonars) | wrist IR: a workspace map | front sonar | yes |
| Knows its heading (`heading`) | It turns to a heading and holds it | all that move about | part of 11 (compass) | not for an arm (its joints know) | IMU | yes |
| Scans around (`scan`) | It sees all round without turning its body | all | part of 11 (pan IR; 11s, 11r, 11low), 14L | a camera over the workspace | LiDAR | yes |
| Knows where it is (`position`) | It fixes its position from outside, or from its own map | all that move about | 12 (12u, 12us, 12b, 12o) | not for an arm | UWB or GPS | yes |
| Handles things (`handles`) | It grips, carries, places or launches something light; always its last stage before Hand over | all | 13 (the grip, build 8a, then the dart launcher) | pick up a ball of paper | carry or tow a light load | quadcopter: drop or pick up something light; spider: carry or grip |
| **Hand over** | | | | | | |
| Thinks on board (`onboard`) | Its own computer runs its sensors (and later the map) | all | 14 (ESP32 head) | a board on the arm (an ESP32 or a Pi) reads the wrist IR and the camera and reports over one link | the car's ESP32 | flight controller |
| ROS 2 (`ros2`) | It runs as a ROS 2 robot | all | 15 | `moveo_ros` | yes | yes |
| Beyond (`beyond`) | Whatever comes next | all | 16 | | | |

**The RoboNova's own:** two stages with no shared phase are its extras: stage 8 (feel its way
by touch; today's 7: few robots come with senses of their own, so it isn't a phase) and stage
10 (LiFePO4 and SwivelHips: power and turning; today's 9). Build 8b (LCD backpack and voltmeter: shows its state) is
part of the front distance sensor stage's build (now 9), not a stage, and passes no phase of
its own.

**The RoboNova's stages, old and new:**

| Today | New | Stage | Phases |
|---|---|---|---|
| 1-5 | 1-5 | Bring-up, Battery check, Zero-point check, Simple and Advanced calibration | Bring-up, Power, Zero, Calibrate |
| (none) | 6 | Its moves (new) | Its moves |
| 6 | 7 | Scripted course | Scripted |
| 7 | 8 | Feel its way (touch) | (its own extra) |
| 8 | 9 | Front distance sensor, with the LCD, tilt sensor and Bluetooth (the grip leaves) | Bring-up, Sees ahead |
| 9 | 10 | Power and turning | (its own extra) |
| 10 | 11 | Scanning head and heading sensor | Knows its heading, Scans around |
| 11 | 12 | Position fixes from outside | Knows where it is |
| (none) | 13 | Handles things (new: the grip, then the dart launcher) | Handles things |
| 12 | 14 | ESP32 sensor head | Thinks on board (and Scans around, with 14L) |
| 13 | 15 | ROS 2 | ROS 2 |
| 14 | 16 | Beyond | Beyond |

Variants move with their stage (8t to 9t; 10s, 10r, 10low, 10x, 10n, 10nx to 11...; 11u, 11us,
11b, 11o to 12...; 12L, 12low to 14L, 14low).

**What was agreed (2026-11-19):**
- **Calibrate is one phase**, with simple and advanced as two of the RoboNova's stages: the
  capability is the same, only the pass mark differs.
- **"Its moves" is a phase of its own**, after Calibrate: every robot needs a checked move
  library before a scripted run. Anything particular to one robot's way of moving is its stage
  here (rule 5).
- **Untethered and knowing its tilt are part of Bring-up**, not phases of their own, so the
  RoboNova passes Bring-up at two stages (1 and 9) and shows "1 of 2 stages robot-tested" until
  both are.
- **Stage 11 (today's 10) passes two phases** (heading, scan), because they're different
  capabilities that other robots get at different times.
- **"Thinks on board" is in Hand over**, since it's the step that makes ROS 2 possible.
- **Nothing is missing:** a quadcopter's take-off and landing and a spider's gaits are their
  stages under Its moves, not shared phases.
- **No "Its own senses" phase:** reacting with only what it came with is the RoboNova's own
  extra (stage 8), since most robots come with no senses of their own.
- **Thinks on board applies to arms too:** a board on the arm runs its sensors.
- **One set of groups:** the RoboNova's stages are grouped by the shared phases' three groups;
  the four groups in `Software/Mapping/stages.json` go.
- **Mapping isn't a phase.** Every sensing phase is tested partly by mapping with what the robot
  has (the explorer, the experiments); the map is how "sees ahead" or "scans around" is shown to
  work, not a step after them.

### What goes where

| What | Where | Read by |
|---|---|---|
| The shared phases: key, name, group, test, applies to | `Software/phases.json` (new; every robot's, so not in `Mapping/`) | `Software/robots.py`, the Control Room |
| A robot's stages: number, title, phases, build, program, sessions, status and date | its folder, named in `robot.json` `"paths"` as `"stages"`; the RoboNova's moves out of `Software/Mapping/stages.json` | `Software/Mapping/stages.py`, the Control Room, the `README.md` table script |
| The simulator's keys and what each shows | stays in `Software/Mapping/stages.json` (`"sim"`), unchanged | `stages.py` |

The simulator's keys and saved results stay valid: only `"shown"` changes (key 3 shows 8, key 4
shows 9, ..., key 7 shows 14), and the tables are rewritten from the saved runs. Moving its stage list into its folder fits the rule that an engine never
holds one robot's specifics. `check_all.py` checks that every robot (and every simulated
example) has a stages file, that every stage names real phases, that a phase marked "not for" a
kind isn't claimed by a robot of that kind, and that each robot's Handles things stage is its
last before Hand over (by each phase's first stage).

**Decision record:** [Decision 0030](../Decisions/0030-phases-and-stages.md) (Accepted with
this proposal) records the trade-off between named phases and numbered ones, and
between shared stages and the robot's own. It **amends** 0025 (the stage list moves into the
robot's folder; 1-5 keep their numbers, and with two new stages, Its moves (6) and Handles
things (13), the RoboNova's stages become 1-16) rather than reversing it.

### Phases, stages and filmed sessions: the words

The filming has its own level too (`Software/Filming/`, `Humanoid/RoboNova1/Mission/Checks.md`):
a **session** is one filmed run of one program (the zero-point check, the calibration), and a
session is split into **steps** (`STEP n` on the LCD, `N <n>` over Bluetooth), which the camera
page finds in the video. They nest:

| Level | What it is | Whose | Example | Shown on Home as |
|---|---|---|---|---|
| **Phase** | A capability every robot works towards, with a general test; named, not numbered | Shared (`Software/phases.json`) | Zero | The track, one box per phase, in the robot's order |
| **Stage** | A robot's way through one or more phases: its program, sessions, build and pass mark; numbered in the robot's order | The robot's | RoboNova stage 3, Zero-point check (phase: Zero) | Under its phase, ticked or "now" |
| **Build** | What's fitted for a stage (hardware); a different sensor for the same job is a **variant** | The robot's (`builds.json`) | the stage 11 build, variant 11s | On the stage |
| **Session** | One filmed run of one stage's program (or a course run); always one stage, and a retake is another session | The robot's (its `sessions` file) | `Zero-Check.bas`, filmed 2026-11-20 | The film icon on its stage; opens the video and its breakdown |
| **Step** | A numbered part of a session, announced by the program and found in the video | The session's | Step 4: stand on one foot | Only inside the session's breakdown (the camera page) |

So filming hangs off a stage, not a phase of its own: a stage is robot-tested when a session of
it was run on the robot, and "on film" when that session was recorded. **A session belongs to
exactly one stage:** a run that tests two stages is filmed as two sessions. Today the camera
page's picker is labelled **Stage** but chooses a session; it's renamed **Session**, and
`Development/Glossary.md` gains **phase**, **session** and **step**. A stage with no programmed
session yet (bring-up; the course runs) is filmed as a plain recording, without steps.

## The work

Built in parts, each checked before the next (the maintainer, 2026-11-20):

- [x] **The phases and every robot's stages** (PC-tested 2026-11-20: `Software/test_robots.py`,
  `check_all.py` "Phases and stages"): `Software/phases.json`; a `stages.json` in every robot
  folder, examples too, named in `robot.json` `"paths"` (the free-text `"status"` gone);
  `Software/robots.py` refuses a robot without one and works out "now" and each phase's status;
  the RoboNova's stages 1-16 in its folder, `Software/Mapping/stages.json` keeping only the
  simulator's keys, now shown as the new numbers and with the phases each gives; the results
  tables rewritten from the saved runs (`batch.py tables`, nothing run).
- [x] **Every doc renumbered** (2026-11-20; the simulator's keys, decision records and file names left as they were) (the RoboNova's stages from 6 on: 6-14 become 7-16; the builds'
  names; generated files remade, never edited), and `Development/Glossary.md` (**phase**,
  **stage**, **session**, **step**); the camera page's **Stage** picker renamed **Session**.
- [x] **`README.md`'s robot table generated** from the stages files (PC-tested 2026-11-20:
  `Development/make_robot_table.py`, between two marker comments; a short `"summary"` in each
  `robot.json`; `check_all.py` fails if it's out of date).
- [x] **The Home tab** (PC-tested 2026-11-20: `test_home.mjs`; `test_robots.py` runs `js/phases.js`
  against `robots.py` on every robot; checked in the browser pane, in the app and on its own
  without `serve.py`, at desktop and phone width): `home.html`, `home.js`, `home.json`, the ℹ
  button, Home on the first visit and the last tab after; the Timeline puts each robot-tested stage
  on the robot track, dated from its stages file. Not yet: the overview video (until its real clips,
  0011, the social-preview picture stands in), a film icon per stage, and "last on film".

## Why it's worth it

- The series has somewhere to send viewers: the mission, the trailer, and where each robot is
  today, which is what the hosted copy (0030) is for.
- Someone opening the Control Room for the first time, with or without a robot, is walked to a
  working setup instead of an empty Connection tab.
- Adding a robot (0002) and the other series (2 and 3) get a path to follow that's the same for
  every robot, so the arms and the spider show up as "not started" on the same track as the
  RoboNova, rather than as a sentence in a table.
- "Where are we?" gets one answer, kept in one place per robot (its stages file), and
  `README.md` is made from it.

## What it would change

- **Shared or a robot's?** The Home tab, the guided start, the shared phases
  (`Software/phases.json`) and the "where everything is" data are shared. Each robot's stages
  file, photo and stage links are in its folder, reached through `robot.json` (**What goes
  where**, above).
- **Files:** `index.html` (a Home button first in the tab bar; the ℹ button in the top bar;
  open on Home the first time, then the last tab), a new `home.html` + `home.js` (like
  `timeline.html`, so it also opens on its own and works as the hosted copy's front page),
  `js/tabs.js` (remember the last tab), `serve.py` only if the page needs a route the Timeline
  or Programs routes don't already give (the robot list, the phases, each robot's stages file
  and `Proposals/README.md`). `Software/robots.py` reads the phases and each robot's stages and
  checks them; `Software/Mapping/stages.py` reads the RoboNova's stages from its folder; a script
  writes `README.md`'s robot table. Every robot gets a stages file and loses `"status"`. The
  camera page's **Stage** picker is renamed **Session**. The Timeline reads stage dates from the
  stages files.
- **Docs:** `Product/Site-Map.md` (the new tab, the ℹ button, Home's place in the diagram),
  `Product/Features.md`, `Software/Control-Room/README.md`, `Development/Glossary.md` (**phase**,
  **stage** reworded, **session**, **step**), `README.md` (its table generated), `CHANGELOG.md`,
  and every doc that names a RoboNova stage from 6 on (renumbered, 6-14 to 7-16). A proposal's
  file name is never changed, so `0018-compass-stage-10.md` keeps its name and its title says
  stage 11; [0032](0032-ros2-jazzy.md)'s title becomes "ROS 2 Jazzy at stage 15".
- **Decisions:** Decision 0030 (phases and stages, Accepted), amending 0025 (the RoboNova's
  stages become 1-16, with Its moves at 6 and Handles things at 13; the list moves into the
  robot's folder and each stage names its phases); 0027 (the rebuilt moves, the
  RoboNova's "Its moves" phase); 0028
  names the Control Room's tabs (Home would be added); 0010 (the overview video is for this
  page); 0022 (pages served, not one file).
- **Safety:** none new: the page only reads and sets the pickers; the guided start repeats the
  existing safety habits for a real robot.
- **Licences:** the video's music and voice are already in `THIRD-PARTY.md`; robot photos must
  be the maintainer's own (not from `Third-Party/`) to go on the hosted copy.

## How we'd know it works

- PC-tested: `test_app.py` (a first visit opens Home; a later one opens the last tab; `#name`
  always wins; ℹ opens the guided start); the guided start sets each picker it says it does, for
  the demo robot and for every robot folder; every robot folder shows on Home; a robot folder
  without a stages file is refused; every stage names real phases, none that's "not for" its
  kind; Handles things is each robot's last stage before Hand over; a phase's status is worked
  out right from its stages (all, some, none robot-tested), and "now" ignores variants;
  `README.md`'s table matches the stages files (in `check_all.py`); the Timeline's stage dates
  match the stages files; the RoboNova's saved results are unchanged and only the shown stage
  numbers move; every session names exactly one stage; `test_sitemap.mjs` (Home in the tab list).
- Every link in the "where everything is" data opens a tab or file that exists (checked like
  the Site map's links).
- In the browser pane, on a desktop and at phone width (the same questions), and in the hosted
  copy without `serve.py` (no choice offered that needs it); a robot with no `photo.jpg` shows
  its kind's logo; the guided start through to a demo-robot mapping run.

## Other ways

- **Make `README.md` the home page.** It already has the mission and the robot table, and
  GitHub shows it first. But it's text, can't guide anyone through the pickers, draw a track or
  play the video, and isn't in the Control Room or the hosted copy. It's made from the same data
  instead.
- **Grow the Site map tab** into a home page. It's the reference of where everything is; mixing
  in the mission, the guide and the robots' progress makes it a worse reference.
- **Grow the Timeline tab.** It's what happened and why, looking back; Home is where things are
  now and what's next. Each links to the other.
- **Use `Start.html`.** It's opened from disk before the server runs, to start it; it should
  stay small, and link to Home.
- **A guide on every tab's ? button** instead of one guided start. The ? help stays per tab; the
  order of the pickers and which tab to go to is about the whole app, so it lives in one place.
- **Open on Home every time.** Rejected by the maintainer (2026-11-19): only the first time.

## Open questions

None: all were answered by the maintainer on 2026-11-19 (Discussion, below). (There is no
simulated arm example today: the Moveo's and Thor's own stages files cover the arm kind.)

## Discussion

- 2026-11-19, the maintainer: asked for a home page that gives the mission a place, shows each
  robot's life with its phases and where it is now, and shows how all the other pages fit
  together, maybe in the order they're used.
- 2026-11-19: each robot's next steps moved from `NEXT-STEPS.md` to its own `Proposals/README.md`;
  "Next for this robot" reads from there now.
- 2026-11-19, the maintainer: **both** a Control Room tab and the hosted copy's front page.
  Opens on Home **only the first time**, and explains how the whole app is meant to work,
  helping pick the link (simulation or connection type), robot, arena and so on; an **info
  button** gets back to it. Phases or stages: "I think we have 12 stages": to organise and agree
  (above). **Filming is part of every phase**, if a camera is there. `README.md`'s robot table is
  **generated from the same data**.
- 2026-11-19, the maintainer: "phases vs stages vs film session stage": to be organised too;
  the three levels (phase, stage, session, with a session's steps) are set out above.
- 2026-11-19, the maintainer: the zero-point check is a general phase every robot needs, not a
  RoboNova stage; maybe a shared list of phases, each with a subset of a robot's stages; but many
  stages are different make-ups of sensors, so maybe more base phases. Written up above as
  option D, with a sketch of 13 base phases and the sensor make-ups as builds and variants.
- 2026-11-19, the maintainer: "refine D". Refined above: phases named, not numbered, each a
  capability with a general test; each robot's stages numbered in its own order and naming the
  phases they pass (so the RoboNova keeps 1-14, and Decision 0025 is amended, not reversed);
  seventeen draft base phases with a column for each robot; where each file goes.
- 2026-11-19, the maintainer: asked for the decision record as part of approving this
  proposal, which the maintainer will do separately: [Decision 0030](../Decisions/0030-phases-and-stages.md),
  Proposed until then.
- 2026-11-19: four contradictions fixed: the phases are seventeen, not sixteen; a phase's
  status uses only the project's status words (no "partly"); "where are we" is kept in the
  stages file, not `robot.json`; 8b is a build of stage 8, not an extra stage.
- 2026-11-19, the maintainer: every robot must have a stages file (a new physical robot can't
  be added without stages, and the simulated example of each kind will have them); variants
  don't count towards "now"; the dart launcher is under Handles things, which is every robot's
  last stage before Hand over. For the RoboNova that is a new stage 12 (the grip, build 8a, and
  the dart launcher), with the ESP32 head, ROS 2 and Beyond renumbered 13-15 (the maintainer's
  choice over keeping 1-14 or a lettered 11h).
- 2026-11-19, the maintainer, answering the open questions one at a time:
  - **"Its moves" is a phase of its own**, with a new RoboNova stage 6 for it and the later
    stages renumbered (so the RoboNova's stages are 1-16, Handles things now 13).
  - **Untethered and Which way is up go into Bring-up.**
  - **Thinks on board stays in Hand over.**
  - **Nothing is missing:** "anything robot specific isn't a base phase but a robot specific
    stage", so take-off and landing, gaits and getting up are robots' own stages under Its moves.
  - **Phases are named, not numbered.**
  - **A session is always one stage**, and the camera page's picker is renamed **Session**.
  - **The stages file is the source** of status and dates; the Timeline reads from it.
  - **The same questions on a phone.**
  - **One photo per robot**, `photo.jpg` in its folder (its kind's logo until then).
  - **The hosted copy hides** what won't work without `serve.py`.
- 2026-11-19, the maintainer: the phases in **three groups, not four**: "Use it as it is" and
  "Build it up" become one group, **Use it** (Scripted through Handles things), so the groups are
  Get it working, Use it and Hand over. The phases themselves don't change.
- 2026-11-19, the maintainer, on the last loose ends:
  - **Thinks on board applies to arms too**: a board on the arm (an ESP32 or a Pi) runs its
    sensors.
  - **"Its own senses" is dropped**, leaving fourteen phases; the RoboNova's touch stage (8) is
    its own extra.
  - **A phase sits at its first stage**; a later stage may pass it again (stage 14 and 14L),
    and "Handles things last before Hand over" is checked on first stages.
  - **The RoboNova's four groups go**: its stages are grouped by the three shared groups.
  - **The other robots' stages are agreed** as in the base phases table: the Moveo, Thor and
    Baja King as written; the simulated car, quadcopter and spider get a simple file, one stage
    per phase.
- 2026-11-19, the maintainer: **Accepted**, with Decision 0030, to be built straight after
  [0001](0001-one-robot-configuration.md) (the simulated examples' robot folders hold their
  stages files). Proposal file names keep their old stage numbers; titles are renumbered.
- 2026-11-20: built in four parts, each checked before the next; **Done** (the CHANGELOG's 2026-11-19
  entry). The guide offers only the stages the demo robot can do, read from the app once Python
  has loaded them.
- 2026-11-20, the maintainer: the guide's robots follow the link (the demo robot: every robot, examples
  too; a cable or Bluetooth link: only real robots); Home's robots section shows only the real
  robots, each with **Continue** (pick it up where you left off); a robot's stages are edited in
  its ✎ dialog (**Stages**); and an example humanoid (`Humanoid/Example-Humanoid/`). Built the same day.
