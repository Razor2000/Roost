# 0054: A Model page for every robot, and its Sim readiness

| | |
|---|---|
| **Status** | In progress (everything on the PC done 2026-12-01; the robot check is the maintainer's) |
| **Opened** | 2026-11-24 |
| **Robots** | Any (shared); the RoboNova first, then a new robot such as the spider |
| **Area** | The Control Room (a robot's pages), simulation, the stages (`../../Software/stages.json`) |
| **Issue** | (none yet) |

Brings back a page under every robot for its simulation, as a **Model** tab (the maintainer's name,
2026-11-24: on Real it shows the robot, not a simulation), always there, not only while something is
open in it. It shows the robot as well as the project can draw it today, moves it as the robot is told
to move, and has the buttons that get a new robot to where it can be simulated well (and on to
ROS 2 later). It builds on [0049](0049-a-new-robot-drawn-from-its-kind.md) (the body diagram and
its growing URDF, Decision 0039), [0046](0046-a-simulation-for-every-stage.md) (a simulation for
every stage) and [0050](0050-ros2-hand-over-from-the-stages.md) (the ROS 2 hand-over).

## The problem

Under a robot, the **Simulation** tab only shows while a move, a set of moves or a run is open in
it (opened from the Move library, Experiments or an arena's ✎ dialog), and only for a robot with a
move library and an exported model: today, the RoboNova. Any other robot has no place to see
itself. A new robot (the spider, made by `addrobot.py` from its demo robot) has a body drawing and
nothing else, so there's no way to see whether the drawing is right, and nothing says what's
missing before its simulations are worth trusting: lengths and masses guessed, ranges guessed, no
moves as keyframes, no physics model. Those pieces are made on different pages (the body diagram,
the probe, Calibrate, the Move library, the physics) with nothing showing them in order, which is
where someone with their own robot gets lost.

## The idea

A **Model** tab under every robot, beside Map and Move library, in three parts. It takes the
Simulation tab's place: what opened there (a move, a set, a run) opens here.

### 1. The robot, drawn as well as it can be

The best model the robot has, saying which it is:

| What the robot has | What's shown | Labelled |
|---|---|---|
| Only its kind's outline (no `body.json`) | The outline, as the probe draws it | "Its kind's outline: not this robot yet" |
| A body drawing (`body.json`, 0049) | **The simple robot view**: the drawing, each joint a marker that turns about its axis, front view (and side view if drawn) | "The body drawing: lengths guessed" (or measured, once Calibrate has measured them) |
| A block URDF (made from the drawing, Decision 0039) | The 3D view (`urdf-viewer.html`), each link a block | "Blocks: the drawing's lengths and masses" |
| A URDF with meshes (the RoboNova's) | The 3D view, meshes where they exist, blocks for the rest | "The model" |

The view switches by itself as the robot gets a better model; nothing is chosen.

### 2. What it's being told to do

The model moves as the robot is **told** to move: every command sent on its link, Sim or Real
(Direct control's buttons, a library move sent, the probe's jogs, a program's moves when the link
reports them), is turned into joint targets and shown. **Only what the link reports is shown**
(the maintainer, 2026-11-24): while a program runs on the controller, the page says it's running and
shows the moves it reports, never a guess from the program's source. A move letter becomes its keyframes (the move
library); a jog becomes that joint's new position; a command it can't turn into a pose is listed
beside the view, not guessed.

It is a picture of **commands, not of the robot**: on Real it says "told, not measured". Where a
robot reports its servos' positions, **the read pose is drawn too, from the start** (the maintainer,
2026-11-24): the told pose faint, the read pose solid, so a joint that didn't get where it was told
shows at once. Only the read pose is a measurement. The page **sends nothing**: it only listens to what the other pages send.

What's already here stays: a move, a set or a run opened from the Move library, Experiments or an
arena plays here as now (the simulation player), and a stage's simulation from 0046, once built,
plays here too.

### 3. Its Sim readiness

Down the side, its **Sim readiness** (the maintainer's name, 2026-11-24): the steps that make the
robot's simulations trustworthy, in order, each a button.
Each says **ready**, **documented** (from the maker's manual or a datasheet, not yet checked on the
robot), **guessed** (the demo robot's numbers, scaled) or **missing**, why, and which
stage gives it; pressing one opens the page that does it (the body diagram, the probe, Calibrate's
page, the Move library), never a second copy of that page. The draft list:

| Step | Makes | From (stage, proposal) | Until it's done |
|---|---|---|---|
| The body drawing | `body.json`: the tree, axes, channels | 1 Bring-up (0049) | The kind's outline |
| Its size | Link lengths, and so the block URDF | The maker's manual or drawing where it has them (documented), 1 Bring-up (0049's size step), 5 Calibrate (measured) | Scaled from the demo robot |
| Its weight | Each part's mass, the pack's | 3 Power, 5 Calibrate (weighed) | Scaled from the demo robot |
| Zero and ranges | Each joint's centre and range | 4 Zero; 12 Finds its limits (measured) | The servo model's half travel |
| Its sensors placed | Where each sensor sits and points | 1 Bring-up (the drawing's arrows), 5 Calibrate | On the drawing, unmeasured |
| Its moves as keyframes | The move library | 6 Its moves | Nothing to simulate but jogs |
| The physics model | The MuJoCo model from the URDF (`Software/Simulation/physics/`) | Made from the steps above | No physics (moves shown, not balance-checked) |
| Meshes (optional) | A part's block swapped for its CAD mesh | Any time (Decision 0039) | Blocks |
| **Matches its simulation** | One script run in both, the differences shown | 7 Matches its simulation | The simulations are a guess |

When the last is passed, the robot's simulations are **good**: the moves in the physics match the
robot closely enough to trust them for Use it and beyond. The same list then continues with
**Described in ROS 2** and **Runs in ROS 2** (stages 15 and 16), whose pieces 0050 says how to
make; until 0050 is built those two are shown, greyed, with "not built yet (proposal 0050)".

## The design

Worked out 2026-11-24 (the work's first step), its four choices the maintainer's. It's built on
what's there: the link (`js/link.js`), the probe's own link (`Robot-Probe/probe.html`), the
outlines (`Robot-Probe/outlines.js`), the body drawing (`Software/body.py`), the URDF viewer
(`Software/Simulation/urdf/urdf-viewer.html`) and the stages' statuses (`js/stages.js`).

### The tab and its address

- **Model**, under every robot, between Move library and Film; never hidden. Its section is
  `model` (`#robot/<Kind>/<Name>/model`); the old `simulate` (`#…/simulate`, `openViewer`,
  Experiments' `{viewer}` message) opens Model, so nothing that links to the Simulation tab breaks.
- **Two modes, one view:** **Live** (the default: the robot as it's told and as it reads back) and
  **Playing** (a move, a set or a run opened from the Move library, Experiments or an arena, in the
  simulation player as now). Playing shows a bar above the view, *Playing: bow_pose* with
  **← Back to live**; opening the tab by its name always opens Live.

### The layout

```
+----------------------------------------------+----------------------+
| Live · The body drawing: lengths guessed      | Sim readiness        |
|                                              | ✔ The body drawing   |
|            (the model: the simple            | ~ Its size  guessed  |
|             robot view or the 3D view)        | ~ Its weight guessed |
|                                              | ✗ Its moves  missing |
|                                              |   ...                |
+----------------------------------------------+ ░ Described in ROS 2 |
| Told  > W  walk_forward (frames 1-6)          | ░ Runs in ROS 2      |
| Read  ch 2  left knee  118 (told 120)         |                      |
| Not shown: "#3P1500T300" (not decoded)        |                      |
+----------------------------------------------+----------------------+
```

The model fills the left; **Sim readiness** is a column on the right (below the model on a phone);
the **told and read lines** under the model, newest first, the last 50 kept. The label above the
model says which model it is (the table in **The idea**) and, on Real, "told, not measured".

### The simple robot view (no URDF yet)

Drawn from the robot's `body.json`, on its kind's outline or its photo (`views`), in an SVG:

- **A stick figure:** each part a dot at its `at` spot, a line to its parent. A joint turning in the
  view's plane (roll seen from the front, pitch seen from the side, yaw seen from above)
  swings everything hanging from it about its dot, by the told angle.
- **A dial** on a joint turning out of the view's plane (a humanoid's pitch in the front view): a
  small arc across its range, a faint needle at the told angle and a solid one at the read angle.
- With a second view (`views.second`), the two are drawn side by side.
- **No drawing yet:** the kind's outline from `outlines.js`, still, labelled "Its kind's outline: not
  this robot yet", and Sim readiness's first step ringed.
- The drawing code lives in **`Robot-Probe/outlines.js`** (a `drawBody(svg, body, view, pose)`
  beside the outlines), so the probe, the ✎ dialog's wiring drawing and Model draw a body the same
  way.

Once the robot has a URDF (`robot.json`'s `"paths": "urdf"`), the 3D view (`urdf-viewer.html`,
`?live=1`) is shown instead, the told pose sent to it as a message (`{pose: {channel: value}}`), the
same values its `setFrame` sets from a library move now.

### The told and read poses

- **What's heard:** every command the app's link sends (`exchangeNow` in `js/link.js`, which Direct
  control, Send, the Move library and Map all go through), and every command the probe's own link
  sends. Built 2026-11-24: the app's link announces each letter (a `linksent` event); the probe posts
  what it did rather than its raw lines (its drivers speak bytes: Probe.bas's and the Maestro's are
  binary), `{probe: "told" | "read" | "off", channel, value, centre, perDeg}` in its driver's units.
  Model listens to both; nothing else changes in either.
- **Turned into a pose** by a small module, **`js/told.js`**, kept free of the page so it's tested
  alone:
  - a **move letter**: its move in the profile (`moves_json`, by `code`) and, if it's in the move
    library, its frames, played at the move's speed, ending on its last frame;
  - a **servo the probe set**, that channel's value in its driver's units (`perDeg` from its range:
    roboBASIC's 10-190 is 1 a degree, the SSC-32's 600-2400 µs 10);
  - anything else listed as *not shown*, with why. When proposal 0041's dialects come (G-code), each
    adds a decoder for its lines in `told.js`.
- **Values to angles:** each channel's value turned into degrees by the body drawing's part on that
  channel (its centre and its range), the way the URDF viewer's `toDeg` does.
- **Read pose:** a reply that measures a servo's position (the probe's *Find servos*, *Hold here*
  and its reply to a jog, on Probe.bas and the probe's demo robot) is drawn solid beside the told
  pose's faint one, from the start. The SSC-32's and the Maestro's replies are the pulse they're
  sending, not a measurement, so they're not drawn as read (the drivers' `caps.measures`). The RoboNova's mapping
  program reports no positions, so while mapping there's no read pose, and the label says so.

### Sim readiness

A list worked out by **`js/readiness.js`** (`readiness(robot, variant, stages)`: each step's state,
why, the stage it comes from and the tab or page that does it), from what the app already reads
(the robot's `robot.json` paths, its `body.json`, its move library, the variant's stage statuses
from `js/stages.js`). Nothing about it is stored.

- **ready** (✔): there, and the stage that measures it is robot-tested on this variant;
- **documented** (◐, added 2026-11-26): there, its stage not robot-tested yet, but every value of
  it from a document: each part's `"documented"` in `body.json` (`{field: where it came from}`, the
  maker's manual or drawing, a datasheet), or measured. Its stage still checks it. Used by Its size
  (lengths), Its weight (masses) and Zero and ranges (ranges); a step only partly documented is
  guessed, saying how many are and which are still a guess;
- **guessed** (~): there, but its stage isn't robot-tested yet (the demo robot's numbers, scaled);
  a demo robot's are ready, as its stages are (Decision 0035);
- **missing** (✗): not there (no `body.json`, no move library, no URDF);
- **greyed** (░): not built yet (stages 15 and 16 until 0050), saying which proposal;
- **optional** (○, added while building): Meshes, ready once the robot names a CAD model
  (`robot.json`'s `"paths": "model"`), else blocks, which is fine.

Each step is a button: pressed, it opens the tab or page that does it (Probe for the drawing and its
ranges, the project page's step for Zero and Calibrate, Move library, Experiments for the physics),
its title saying the step and why. The step whose stage is the robot's **now** (`now()` in
`js/stages.js`) is ringed, as on the project page.

## Why it's worth it

- **Every robot has a place to see itself** from the day it's added, and to see the drawing is
  right before anything moves (a wrong axis or parent shows at once).
- **Seeing what the robot is told** catches a wrong channel or a reversed joint on the screen, not
  on the robot (the Hazard Log's M9 is that risk for the arms; no humanoid entry says it yet).
- **One list of what's missing** before simulations can be trusted, in order, with the page that
  fixes each: the path a new robot takes from stock to Matches its simulation, and later to ROS 2.
- It's the place 0046's stage simulations play, and the place 0050's ROS 2 page can grow from.
- **Said once:** the project page's steps for stages 1-7, 15 and 16 link to their step in Sim
  readiness (the maintainer, 2026-11-24), rather than keeping a list of their own.

## What it would change

- **Stage 7's test** (`Software/stages.json`, *Matches its simulation*): gains how close counts as
  matching, so Sim readiness's last step is passed by a number, not by eye.
- **Shared or a robot's?** All shared (`Software/Control-Room/`, `Software/body.py`,
  `Software/Simulation/`). What a robot has is read through its `robot.json` paths (`body`, the
  URDF, the move library, its stage notes); nothing robot-specific in the engine.
- **The Simulation tab becomes Model** (`index.html`'s `simulate` section, opened as `#…/model`,
  with `#…/simulate` still opening it): no longer `onlyopen`; a new `js/model.js`
  for the three parts; the simple robot view drawn from `body.json` (the probe's outline drawing
  code, shared with it, so they stay the same).
- **The block URDF maker** (0049's step) is needed for the 3D view of a new robot; until it's
  built, a new robot shows the simple view only.
- **Commands to poses:** the link's dialect (the RoboNova's letters, later G-code, 0041) gives each
  sent line to this page; a small "told pose" module turns it into joint targets from the move
  library and the body drawing.
- **Each step's state** (ready, guessed, missing) worked out from the robot's files and its stage
  notes, not stored a second time.
- **The project page** (`js/project.js`): its steps for stages 1-7, 15 and 16 link to Model, at
  that step of Sim readiness.
- `../../Product/Site-Map.md` (Model always shown, in Simulation's place), `../../Product/Features.md`
  once built, the Control Room README, the Glossary (**Model** the tab, **Sim readiness** the list;
  its Control Room line names Model in Simulation's place).
- **Decisions it touches:** 0039 (one body drawing, one growing URDF: this shows it growing), 0034
  (the Roost and a page per robot), 0037 (ROS 2 in two stages), 0019 (any experiment a step needs
  is scheduled, never run from here).
- **Safety:** no new hardware, and the page never sends. A told pose drawn wrongly could mislead;
  so it's labelled "told, not measured" on Real, and a command it can't decode is listed, not
  guessed.
- Nothing from someone else.

### How close is close enough: a draft for stage 7 (2026-11-25)

Stage 7's test runs **one script** in the simulation and on the robot and compares where it went, how
long it took and what it drew. A draft of the numbers, for the maintainer to choose from; nothing is
in `Software/stages.json` until they do.

**What's compared**, at the end of the script (and the joints after each move):

| Compared | How it's measured on the robot | Why it matters |
|---|---|---|
| **Where it ended** | Its start and end marked on the floor (tape, or the camera's tracking, `Robot-Camera/`) | The mapper trusts each move's step and turn |
| **Its heading at the end** | The same marks, or the compass where it has one (stage 12) | A turn that's off sends every later step the wrong way |
| **How long it took** | The link's timestamps (each move's reply) | A slow or stalled move shows here first |
| **Each joint** | The read pose (the probe's readings, Model's *Told and read*), against the told | A joint that doesn't get where it's told makes every pose wrong |
| **What it drew** | Not at stage 7: a script here doesn't map yet. Judged at Map (stage 10) against the simulated map | |

**Three ways to set the numbers:**

- **A. Fixed numbers, per kind** (the same for every robot of a kind):

  | Kind | Where it ended | Heading | Time | Each joint |
  |---|---|---|---|---|
  | Humanoid, hexapod | within 15% of the distance walked, and never more than 0.15 m | within 15° | within 10% | within 5° of told |
  | Car | within 10% of the distance, at most 0.25 m | within 10° | within 10% | (steering) within 5° |
  | Arm | the tool within 5 mm | (none) | within 10% | within 2° (steppers: none read back, so the tool's position only) |
  | Quadcopter | within 0.30 m of where it was told to hover | within 15° | within 15% | (none) |

  Simple to read and to film; but a robot that varies a lot (a walker on carpet) may never pass, and
  one that varies little passes too easily.

- **B. Within its own simulation's range** (recommended): the script is run 30 times in the
  simulation (the project's usual 30 runs, each with its own seed, so the slips each move's profile
  says it has: the forward walk's ±10 mm a step and ±2°), and the robot's run must land **inside
  the range of those 30** for where it ended, heading and time; each joint within A's numbers. It
  asks exactly *does the simulation predict this robot?* and needs no number per kind. **With A's
  numbers as a ceiling on the range itself**, so a simulation that varies too much (a profile
  whose spreads are too wide) can't pass everything.

- **C. Measure first:** no numbers yet; the RoboNova runs its script, the differences are written
  down, and the numbers are set from what a good run looks like. The most honest, but stage 7 has
  no pass or fail until then, so Sim readiness's last step can't be ready for any robot.

**Chosen (the maintainer, 2026-11-25): B with A's ceiling, A's numbers as drafted, then checked by C.**
In `Software/stages.json`, stage 7's test and its `"match"`. **Recommended: B with A's ceiling, then checked by C.** Write B into stage 7's test now; when the
RoboNova first does stage 7, look at its numbers against A's and change them if they're plainly
wrong (a decision record if they change).

## How we'd know it works

- **PC-tested:** the view picks the right model for each demo robot, the spider (drawing only) and
  the RoboNova (URDF); a sent jog and a sent move letter move the right joints by the right amount
  (a test in the style of `test_home.mjs`, from recorded link lines); each step's state matches the
  robot's files.
- **Simulated:** the demo robot's commands, on the Sim side, drawn as they're sent.
- **Robot-tested** only when the maintainer drives the RoboNova on Real with the page open and the
  told pose matches what it does.

## Other ways

- **Keep the tab only-while-open:** a new robot never gets a view, and the steps have nowhere to live.
- **Put the steps on the project page:** it already has every stage's steps; this list is the
  model's side of them, and it needs the model beside it to make sense. So the project page's
  steps link here instead.
- **Show only the URDF:** a new robot has none for a while; the simple view is what it has on day one.

## Open questions

- ~~The tab's name~~ **Model** (the maintainer, 2026-11-24).
- ~~What to call the list of steps~~ **Sim readiness** (the maintainer, 2026-11-24; not "ladder", the
  physics' test ladder's word).
- ~~Read-back~~ **Drawn from the start**, beside the told pose, wherever positions are reported (the
  maintainer, 2026-11-24).
- ~~Program moves~~ **Only what the link reports**, never a guess from the source (the maintainer,
  2026-11-24).
- ~~The project page~~ **Its steps for stages 1-7, 15 and 16 link here** (the maintainer, 2026-11-24).
- ~~What "good" means~~ **Stage 7's test says it**, as numbers in `Software/stages.json` (the
  maintainer, 2026-11-24), per kind where kinds differ. Still open: the numbers themselves (how far
  off in where it went, in time, in each joint), settled with 0046.

## The work

In order. The 3D view of a new robot waits for 0049's step *The URDF from the drawing* (the block
URDF); everything before it works with the simple robot view alone.

- [x] **The page's design:** under **The design** above, 2026-11-24; the maintainer chose the stick
  figure with dials, the probe telling Model what it sends, measured meaning its stage is
  robot-tested, and Sim readiness down the right side.
- [x] **The Model tab:** the Simulation tab becomes Model, as **The tab and its address** says: the
  section `model`, never hidden; `simulate` (an address, `openViewer`, the `{viewer}` message)
  opens it; Live by default, its model's place and Sim readiness's column saying "Coming: proposal
  0054" for now; Playing with *← Back to live*. The Site map, the Glossary (Model; Sim readiness),
  the Control Room README, How does this work (`howto.js`).
  *Settled.* Touches: `Software/Control-Room/index.html`, `js/tabs.js`, `js/main.js`, `js/howto.js`,
  `sitemap.js`, `Software/Control-Room/README.md`, `Product/Site-Map.md`, `Development/Glossary.md`,
  `CHANGELOG.md`. Done when: `check_all.py` passes, and `index.html` has a `model` section and a Model
  tab button without `onlyopen`, `ROBOT_TABS` in `js/tabs.js` has `model` (not `simulate`), and
  `#robot/Humanoid/RoboNova1/simulate` opens Model (`main.js`).
- [x] **The simple robot view:** `posedBody` and `drawBody` in `Robot-Probe/outlines.js` (an SVG
  string, so the probe and the ✎ dialog can draw with it too; neither does yet), `js/model.js` showing
  it in Live (the variant's own drawing, else the robot's; every view side by side), the kind's
  outline for a robot with no drawing, the 3D view (`urdf-viewer.html`) for one with a URDF, each
  labelled. A joint told past its range is ringed red; the read figure takes the told angle of a
  joint with no reading. *← Back to live* now stops the player. Tests: `test_bodyview.mjs`. Done
  2026-11-24, PC-tested (the spider, the example humanoid and the RoboNova tried in the browser,
  posed by hand).
- [x] **The told pose:** `js/told.js` (a letter into its library move's frames, played over its
  time; a probe jog into its joint; what it can't show listed, saying why), heard from the app's
  link (`linksent` in `js/link.js`) and the probe (its `{probe: ...}` messages); the lines under
  the model; the 3D view posed by message (`urdf-viewer.html`'s `{pose}`, kept until it has
  loaded). Tests: `test_told.mjs`, on the RoboNova's profile, library and drawing. Done 2026-11-24,
  PC-tested (on Sim: the RoboNova's jump on its 3D model; the example humanoid jogged in Probe).
- [x] **The read pose:** the probe's measured replies (Probe.bas, its demo robot) drawn solid, the
  told pose faint; the SSC-32's and Maestro's echoes not counted as read. The mapping program reports
  no positions, so there's no read pose while mapping. Done 2026-11-24 with the told pose, PC-tested.
- [x] **Sim readiness:** `js/readiness.js` (`readiness(rb, body, library, stages)`, `good`), the column
  in Model (`drawReadiness` in `js/model.js`), the variant's stages read as the project page reads
  them (`readRobot`); a step that opens the project page opens it at its stage (`openOnStep` in
  `js/project.js`); the step at the robot's stage now ringed. Tests: `test_readiness.mjs` (made-up
  robots, the spider, the RoboNova, every demo robot). Done 2026-11-25, PC-tested in the browser
  (the spider and the RoboNova; *Its size* opened Calibrate on the project page).
- [x] **The project page links here** (done 2026-11-25 by the settled-step agent, checked against its
  done-test and tried in the browser on the spider: Calibrate's step lists its four, Dance's nothing;
  the link rings them on Model; PC-tested): a stage's open step on the project page says, under its
  actions, which Sim readiness steps come from it and their marks (*Its size ~, Its weight ~*), as
  a link that opens Model with those steps ringed. Only for the stages Sim readiness uses
  (`READINESS_STAGES`, exported from `js/readiness.js`: every step's measuring stages, which are 1
  Bring-up, 3 Power, 4 Zero, 5 Calibrate, 6 Its moves, 7 Matches its simulation, 12 Finds its limits,
  15 and 16); the others show nothing. Model rings them through a new
  `openOnReadiness(stage)` in `js/model.js` (it sets the stage to ring, then `openTab("model")`;
  the ring is the `.now` outline, cleared when the tab is next opened by its name).
  *Settled.* Touches: `Software/Control-Room/js/readiness.js`, `js/project.js`, `js/model.js`,
  `Software/Control-Room/test_readiness.mjs`, `Software/Control-Room/README.md`, `CHANGELOG.md`. Done
  when: `check_all.py` passes, and `test_readiness.mjs` checks `READINESS_STAGES` is exactly those
  nine stage keys (`bringup`, `power`, `zero`, `calibrate`, `moves`, `simcheck`, `limits`,
  `ros2model`, `ros2`) and that every step's `stage` is in it.
- [x] **How close is close enough:** B with A's ceiling (**How close is close enough** above), A's
  numbers as drafted, chosen by the maintainer 2026-11-25; written into stage 7's test and its `"match"`
  in `Software/stages.json`. Checking the RoboNova's first real stage 7 against them is part of
  doing stage 7 (its own proposal), not of this one.
- [ ] **On the robot:** the RoboNova driven on Real with Model open, the told and read poses
  matching what it does. *The maintainer's.*
- [x] **Done** (2026-12-01; the proposal stays In progress for the robot check): `../../Product/Features.md` (Model, Sim readiness), the changelog, this proposal
  marked Done. *Settled.* Touches: those files. Done when: `check_all.py` passes.

## Discussion

- 2026-11-24, the maintainer: asked for the Simulation page back under each robot, showing the
  simple robot view until there's a URDF, then the URDF, modelling what the robot is being told to
  do; and for it to be where the buttons are that build each stage up to ROS 2, starting with
  getting a new robot to where good simulations can be run.
- 2026-11-24, the maintainer: the tab is **Model**; the list is **Sim readiness**; the page shows only
  what the link reports (no guessing a program's moves from its source); the project page's steps
  for stages 1-7, 15 and 16 link to their step here.
- 2026-11-24, the maintainer: the read pose is drawn beside the told pose from the start; how close
  is close enough for Matches its simulation goes in stage 7's test.
- 2026-11-24, the maintainer: **Accepted**, in the order under **The work**. Decision
  [0041](../Decisions/0041-the-model-tab-shows-what-the-link-says.md) records the trade-offs.
- 2026-11-24, the maintainer: the design's four choices: a stick figure with dials, the probe tells
  Model what it sends, a value is measured once its stage is robot-tested, Sim readiness down the
  right side. The design is written; the Model tab is now a settled step.
- 2026-11-24: the Model tab built by the settled-step agent and checked against its done-test (the
  old `#…/simulate` address opens Model; Live, Playing and *← Back to live* tried in the browser on the
  RoboNova and the spider). PC-tested. *← Back to live* hides the player without stopping it.
- 2026-11-24: the simple robot view built. + is anticlockwise as drawn until the drawing's arrows say
  which way + is (left and right joints may need opposite signs then); the probe and the ✎ dialog
  still draw the outline their own way, and could switch to `drawBody` later.
- 2026-11-24: the told and read poses built. The probe posts what it did, not its raw lines (its
  drivers speak bytes), so no decoder per probe driver was needed; G-code (0041) will need one.
- 2026-11-25: Sim readiness built. A fifth state, optional (○), for Meshes; *Meshes* counts as
  ready when the robot names a CAD model (the RoboNova's OpenSCAD block model), which says it has
  one, not that every part is meshed. The next step, the project page linking here, is settled.
- 2026-11-25, the maintainer: stage 7 judged by B (inside the range of 30 simulated runs) with A's
  per-kind numbers as a ceiling, the humanoid's as drafted. Decision 0041 updated.
- 2026-11-26, the maintainer: the body drawing is step 1, so why would its size be a guess when the
  manual has the drawing, size and possibly weight? Asked for both: the RoboNova's drawings take
  their lengths from the manual's drawing (p.10, as the block model already had them), and Sim
  readiness gets a state between guessed and ready, **documented** (◐), for values from a document
  that the robot hasn't checked yet. Each part says where its value came from (`body.json`'s
  `"documented"`, beside `"measured"`). The RoboNova's size is 14 of 16 joints from the manual: the
  shoulder rolls' 7 mm is the block model's estimate (the drawing hides the pitch servo), so Its size
  stays guessed until that's measured, and says so.
