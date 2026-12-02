# Features

What Roost can do today, by area. **Status** uses the project's words: *PC-tested* (run on the
PC), *simulated* (run in the simulator), *robot-tested* (run on the real robot, with the date).
Nothing here works on a robot unless it says robot-tested. Numbers (coverage, moves, runs) are
in the generated results tables ([`../Software/Mapping/results/`](../Software/Mapping/results/)),
not here; each feature's details are in the README it links to.

What's planned is in the proposals: the software's in
[`../Development/Proposals/`](../Development/Proposals/README.md), put in order by
[`../NEXT-STEPS.md`](../NEXT-STEPS.md); each robot's in its folder's `Proposals/`, in order there.

## The idea in one line

Learn a robot, describe it once, simulate it, drive it, map with it, and hand it over to ROS 2,
with the same software for every robot ([`../Mission/`](../Mission/README.md)).

## Robots

| Feature | What it does | Robots | Status |
|---|---|---|---|
| **One folder per robot** | `<Kind>/<Name>/` holds everything about a robot; its `robot.json` tells the engines where its profile, model, moves and settings are ([`../Software/robots.py`](../Software/robots.py)) | All | PC-tested |
| **Profiles** | How a robot moves and senses, for the mapper and the Control Room; example profiles for a humanoid, a car, a hexapod, a quadcopter and an arm ([Mapping](../Software/Mapping/README.md)) | All; the arms and the Baja King don't map yet | PC-tested |
| **What a variant weighs and can do** | A variant's weight from its fitted add-ons, and which moves it can do from what each move needs and each add-on gives or blocks (`Software/Simulation/physics/weights.py`; in place of the old builds, [Glossary](../Development/Glossary.md)) | RoboNova, the example humanoids | Simulated |
| **The Roost** | The Control Room's home, and the hosted copy's front page: every robot as a box (a small logo, where its main variant is now, how many variants), an empty box to add one, the demo robots at the bottom, and where everything is; the mission on a **Mission** tab of its own ([`mission.html`](../Software/Control-Room/mission.html)) ([`home.html`](../Software/Control-Room/home.html), proposal 0047) | Any robot | PC-tested |
| **A project page per robot** | One robot, one variant (and the robot it was made from by a body change, and those made from it: links, Decision 0045): its variants (and a new one made from the current one, its add-ons and settings checked first), the track with now and the next steps, each step's actions in order (each opening its page), Sim and Real, Film this step, its status behind a ✎ ([`js/project.js`](../Software/Control-Room/js/project.js), proposal 0047); **Talks back** with its explanation on mouse-over, choosing each stage's to-do list, and each Get it working stage's done button, held until the Sim readiness it leaves is met; stage 2's sign-off of the body drawing, every joint and sensor ticked against the probe or the show-me film (proposal 0061) | Any robot | PC-tested |
| **Managing variants and robots** | Change a variant (its name, about, add-ons; stock's add-ons stay), make one main, take a variant or a robot out of the Roost and put it back: nothing is deleted, [`roost.json`](../roost.json) lists what's out ([`Software/roost.py`](../Software/roost.py), Decision 0038). A **Variants** page under each robot (opened from its project page, *All variants ›*): the family tree, what each adds and redoes, where each is now ([`js/variants.js`](../Software/Control-Room/js/variants.js)). The Roost's ＋ box lists robots taken out, folders with no robot.json yet and each kind (proposal 0052) | Any robot | PC-tested |
| **Sim or Real** | One switch in the top bar for the robot whose page is open: the demo robot, or its link; never Real for a demo robot, a part not chosen yet, or the hosted copy. No robot, stage or arena picker: the arena is chosen on the Map page (proposal 0047) | Any robot | PC-tested |
| **Stages and phases** | Every robot's life in steps: the 18 stages every robot goes through ([`stages.json`](../Software/stages.json): Switch on, Native program control, Power, Zero, Its moves, Talks to the Control Room, Dance, Route, Map, Find, Handles things, Launches things, Described in ROS 2, Runs in ROS 2, ...), each with a test, in four phases (proposal 0048); a stage a variant hasn't what it needs for (a link, a grip, a launcher) greyed on its project page and left out of its count, on the Home tab and in the README's robot table too (proposal 0093); stages 1 to 7 by native programs, the link tested at stage 8 (proposal 0095) | Any robot | PC-tested |
| **A robot's checks** | What's true of each robot as it is now, on its **Checks** tab: every check that applies to it (by what it has, plus its own and its own code's tests), passed or failed and why, since when and what changed since it last passed, and what it holds back (stages, the moves mapping leaves out, out-of-date results, programs); a summary on its project page and a ✗ mark on its box on the Roost. The fast ones run on opening its page, after a save and when a file in its folder changes; the slow ones only queued for Start ([`Software/checks.py`](../Software/checks.py), proposal 0099, Decision 0050) | Any robot | PC-tested |
| **Variants and add-ons** | A robot's variants: stock first, each other one made from another with some add-ons, each set up by its settings (one sonar or four, each pointing its own way); each variant has its own status on every stage, keeping the one it was made from's where its add-ons don't change a stage, and starting again on a big change. Add-ons in one format with their impact (weight, power, ports, what they give), generic ones for the demo robots ([`Software/Addons/`](../Software/Addons/README.md)) and each real robot's real parts (the RoboNova's: [`Addons/`](../Humanoid/RoboNova1/Addons/README.md), its variants: [`variants.json`](../Humanoid/RoboNova1/variants.json)), checked against its controller's ports (proposal 0048), each sensor on a pin its settings choose and checked against two on one pin, and a part held off the robot weighing nothing but still drawing current (proposal 0094); each variant simulated from its add-ons, those the simulator can't model named in Sim readiness (*Its sensors simulated*, proposal 0091); every variant has a drawing, its own or composed from the one it was made from and its add-ons' parts, and a full copy that's drifted from its parent is caught (proposal 0049); a humanoid's drawing can have a side view (the demo humanoids do), which places the model's parts forward and back | Any robot | PC-tested |

## Drive and map (the Control Room)

| Feature | What it does | Status |
|---|---|---|
| **Runs in a browser** | One app on a PC or an Android phone, nothing to install, works offline after the first visit; light or dark ([Control Room](../Software/Control-Room/README.md)) | PC-tested with the demo robot |
| **Connect and test the link** | In Control's side column: Web Serial over Bluetooth or USB; *Identify* (which program answered and the dialect it speaks), *Ping ×5*, a checklist when nothing answers (and the raw terminal, Control's Terminal part); Real offered only when the variant has a live link the page can use, once its ports say so | PC-tested with the demo robot |
| **Control: one page to connect, probe and drive** | One page under a robot in place of the Connect, Probe and Direct control tabs (proposal 0055): the link, what the robot runs, its readings and the last 5 lines in always in view; Probe, Drive and Terminal as its parts. The probe sends through the page's one link (no second port, nothing to disconnect between parts); it opens on the part that fits what the robot runs and offers another when that changes, never switching by itself; only the part shown takes keys (Esc is ALL OFF everywhere); *See it in 3D ›* opens the Model tab; the old addresses still open it | PC-tested with the demo robot |
| **The demo robot** | A simulated robot speaking the real robot's protocol, to try everything without one | PC-tested |
| **Direct control** (Control's Drive part) | A button and a key for each of the robot's moves, and its readings (distance, battery, tilt, blocked or fallen) | PC-tested with the demo robot |
| **The Model tab** | Under every robot, always shown (proposal 0054): **Live**, the robot drawn as it's told on its link (every letter sent, each servo the probe sets; what the probe measures back drawn solid over the faint told pose; on Real, "told, not measured"), from its URDF in the 3D view, else its body drawing as a stick figure with dials, else its kind's outline, each labelled; **Playing**, a move, set or run opened from the Move library or Experiments, with *← Back to live*. The lines told and read are under it; it only listens and sends nothing ([Control Room](../Software/Control-Room/README.md)) | PC-tested |
| **Sim readiness** | The list down the Model tab's side: the steps that make a robot's simulations trustworthy, in order, each with its state (ready, documented, guessed, optional, missing, or not built yet), why, and the page that does it, as a button; the step at the robot's stage now is ringed; worked out from its files and stage statuses, never stored ([Control Room](../Software/Control-Room/README.md)) | PC-tested |
| **Mapping** | The robot explores on its own and the map is drawn as it goes, with the same Python as the PC (Pyodide). Three modes: map, route (the arena's waypoints), find (only the finish known) | PC-tested with the demo robot; simulated |
| **Safety stops** | ALL OFF (Esc) always enabled; LAND for a flying robot; stops for a low battery, a stuck or fallen robot, or no reply, set in its `robot.json` | PC-tested with the demo robot |
| **Robot and arena editors** | Edit a profile, its wiring, an arena and its route (drawn, in 3D, with a fly-through); keep your own in the browser, download, or save to the project | PC-tested |
| **One place for the choices** | The robot, its variant and summary, Sim or Real, the connection, the Map page's arena, stage, run and look-around and the open tab are kept in one small module (`js/state.js`, proposal 0075, Decision 0048), so every tab reads them and hears a change the same way and none sees a new robot with the old variant; the pages in iframes get theirs through one bridge (`js/bridge.js`); a reload comes back as it was. Nothing the person sees changed | PC-tested |
| **What it can do** | The project page's card (it was How it talks): how it answers, what it senses (each by its add-on and pin, marked where its programs can't read it), what it can be told by and how many commands, which of its programs it runs and what the others need (proposal 0080, step E7); then its controller's ports, what's in each and how the PC reaches it (a key for the marks), the answer (live, signs only, nothing) and the sign picked where it has two; Control's link column names the live ports; the Program tab says which build it needs; the Variants page's Budget column (`uart 1/1`), from `GET /api/variant/fit` (proposal 0080, group D) | PC-tested |
| **The variant dialog** | ✎ and ＋ New variant: the budget bar (ports, mounts, current, used/have) and what it would redo, worked out as you change it; the fitted add-ons each a settings form (the JSON behind a toggle), ✕ and Swap for…; the add-ons to add by type with a search, one that won't fit greyed with why; Save off while anything is over; Stock can change too, with a warning naming what goes out of date, queued again on Save (proposal 0087, 0080's D2 and D3) | PC-tested |
| **Gamepad test** | The Gamepad tab beside Machine (and *Test a gamepad ›* on Control's Drive part): any USB gamepad the browser finds, its stick in eight directions (each marked once seen), each button lit with a count of presses, each axis, and a log; a d-pad, two axes or a hat on one axis; a known pad's buttons by name (`gamepads.json`); sends nothing (proposal 0100) | PC-tested |
| **A gamepad on Drive** | On Control's Drive part a USB gamepad drives the robot: the stick walks and turns, the shoulder buttons step sideways, the other buttons are its moves, one button always ALL OFF; a held direction goes again only once the robot has answered; nothing more once the pad or the page is gone; it drives only once seen to press its four directions and its ALL OFF button; the **Gamepad…** dialog picks a move per direction and button, saved in the robot's gamepad file; humanoids and the demo robots for now (proposal 0100) | PC-tested |

## Learn a robot

| Feature | What it does | Status |
|---|---|---|
| **The probe** | Connect to a controller (the RoboNova's `Probe.bas`, SSC-32, Maestro, a demo), find its servos and sensors, jog each joint beside live video, drag each onto a drawing of the robot ([Robot-Probe](../Software/Control-Room/Robot-Probe/README.md)) | PC-tested with the demo |
| **The 3D model** | The robot's URDF, a slider per joint, any library move as a pose ([Simulation](../Software/Simulation/README.md)) | RoboNova: simulated |
| **Measure what's guessed** | From Sim readiness (the Model tab) or a stage's step, one page with every value the stages enter, in their order: the whole robot's overall size and weight, every joint's length, the power ramp's four figures and every joint's zero (proposal 0061), each row coloured by where its value came from (still a guess, measured, from a document) so all can be checked at once; a left and right pair is one row, taken as mirrors unless told the sides differ; the row picked says what to measure in words, from which shaft to which, ringed on the body drawing; a box for any new value and how it was got (a ruler, calipers, a scale, or a document); old and new side by side, written into the body drawings only on Accept (proposal 0059) | PC-tested |

## Moves and programs

| Feature | What it does | Status |
|---|---|---|
| **The move library** | Every move, balance-checked, with every frame, which variants can do it, and the programs that use it; search, sort, filter; send one to the robot | PC-tested; the moves themselves simulated |
| **Generated programs** | A robot's programs are made from the move library, never hand-edited (Decision 0002), made for the variant's ports and add-ons by the roboBASIC maker where a template asks (proposal 0080 group E: answering by link, beeps or LCD, its sensors read on their pins, its commands from the robot's `commands.json`; what a program needs, and what a variant lacks, shown), one folder for each variant, at the top of the robot's folder (`Programs/<variant>/`, proposal 0060: only what's downloaded, the variant's own; the Program tab shows the chosen variant's); made for the chosen variant on the Program tab and at a stage's Upload step, checked, and written to its folder; made again when a variant is saved; made in the page on the hosted copy, to download (proposal 0096); settings changed and regenerated from the Program tab ([Programming](../Software/Programming/README.md)) | PC-tested; `Calibration.bas` has run on the RoboNova (its README has the date) |
| **Checks before compiling** | Catches what the native tool (roboBASIC) would reject, and records what's compiled and what's on the robot; each program tagged with the dialect it speaks | PC-tested |
| **Firmware record** | Each controller's firmware as recorded, and which add-ons need which. Information only: never flashes (Decision 0004) | PC-tested |
| **Arm moves** | Checks an arm's moves against its joint limits and makes its G-code; sends nothing yet ([Arm](../Software/Arm/README.md)) | PC-tested |

## Simulate

| Feature | What it does | Status |
|---|---|---|
| **The arena simulator** | Runs any robot round any arena, with slips and sensor noise repeatable by seed; heights ("2.5D") ([Mapping](../Software/Mapping/README.md)) | Simulated |
| **Physics** | MuJoCo: does a move stay up, on each variant? The test ladder ([Simulation](../Software/Simulation/README.md)) | Simulated (the RoboNova) |
| **Add a robot** | A page of five steps that makes a new robot from one variant of one of its kind's examples (or from a robot already here, by a body change): what's still the example's shown grey, each change checked by the script before anything is written, **Create** writing its folder; on the hosted copy, the answers to run on a PC ([`addrobot.html`](../Software/Control-Room/addrobot.html), proposal 0049): its drawing changed on the page, each part picked, dragged, renamed, given its channel, axis (and which way), range and length, added, taken off or mirrored to the other side; a photo of the robot to draw over; and a robot already here has its drawing changed the same way, saved after a review that checks its wiring and joint map | Any robot | PC-tested |
| **The spider on the physics** | The example spider's model made from its drawing (its legs lifting the right way seen from above, a ball under each foot), its micro servos, a desk's friction, and it standing in its pose in MuJoCo; the support polygon's margin for any legged robot; its moves made from its model (the tripod walk and turn, the wave walk, sit), each frame's balance checked, walking and turning in the physics (proposal 0082) | Hexapod | PC-tested |
| **The quadcopter on the physics** | The example quadcopter as a desktop micro quad (75 mm, 35 g, 1S): its thrusts and their twist in MuJoCo, a hover sheet (thrust to weight, hover throttle, amps, minutes), a simple flight controller (height, place, tilt, heading), flights written as targets (`flights.json`) and a verdict (flies, can't lift off, leaves the box, tips, lands off, no headroom); its flights on the move check, a column per variant ([physics](../Software/Simulation/physics/README.md), proposal 0083) | Quadcopter | PC-tested; its move check scheduled |
| **The car on the physics** | The example car as a desktop car (22 cm, 400 g, 2S): its wheels on their own joints, its drive through a differential and its steering servo in MuJoCo, turning in the bicycle-model sum's circle; drives written as steps (`drives.json`) and a verdict against its mapper's profile (its circle, its stopping distance); its drives on the move check, a column per variant ([physics](../Software/Simulation/physics/README.md), proposal 0084) | Car | PC-tested; its move check scheduled |
| **Drops** | An arena's edges that are drops (a desk's): a simulated robot falls off one, no sensor sees one, and the explorer keeps a car its stopping distance away; the table top's edges, drawn dashed red in the arena editor ([Mapping](../Software/Mapping/README.md), proposal 0084) | Any robot | PC-tested |
| **The arm on the physics** | The example arm clamped to a desk in MuJoCo: its block model upright at zero, its servos' torque, its moves as the arm engine has them, a pick and place carrying 0, 50 and 100 g; a verdict (holds, carries, over torque, hits the desk, drops it); its moves on the move check, a column per variant ([physics](../Software/Simulation/physics/README.md), proposal 0085) | Arm | PC-tested; its move check scheduled |
| **Physics before the arena** | An arena simulation runs only on moves the physics check passed, moved by what it measured (proposal 0089, Decision 0047): each mapper move names its physics check; each measured 10 times with the estimates varied (passes in 9 of 10); a run refused (no model, a failing get-up, too little left to drive it) or its move check queued first; a what if measured on its add-ons' weights; + New greys what can't run, the Move library shows the measured numbers, each arena table says which physics it used ([Mapping](../Software/Mapping/README.md)) | Any robot that maps | PC-tested; every move check and arena table to make again (Start) |
| **A model from the drawing** | A block URDF made from a robot's body drawing, for one with no 3D model yet: the example humanoids' first, and every humanoid made from them; every drawing, front, side or above, makes one MuJoCo loads; a 3D model's meshes put on the drawing's links by servo channel, and a match test saying how far the drawing is from the model, joint by joint ([urdf](../Software/Simulation/urdf/README.md), proposals 0086 and 0049) | PC-tested |
| **Basic moves** | A humanoid's first moves designed from its model (stand, walk, side-step, turn, get up), the smallest step that walks found in the physics; inherited, made again, by a humanoid made from an example ([moves](../Software/Simulation/moves/README.md), proposal 0086) | PC-tested; designed in the physics (simulated) |
| **Watch any run** | Click a results row or cell to watch it on the plan or the 3D model, one seed or all at once | PC-tested |
| **The simulation player** | Plays moves and sets of moves, and records them to video for the series | PC-tested |

## Experiments and results

| Feature | What it does | Status |
|---|---|---|
| **Scheduled experiments** | Many runs at once, queued by anyone and started by the maintainer (Decision 0019). An experiment has no name: + New picks the arenas, each robot's own variants and the modes, and the queue shows a summary; + Everything is every robot's every variant (proposal 0079) | PC-tested |
| **Move check** | Every library move in the physics simulation on each of a robot's variants (on the weights its add-ons give), queued like an experiment; what the moves do is its result, not a test of the software | PC-tested |
| **Results tables** | One table per arena, a row per robot, variant and mode ([results/arenas](../Software/Mapping/results/arenas/)), and the physics results a column per variant; shown a page at a time (50 rows by default), filtered the same way everywhere | Generated |
| **Up to date?** | Every saved result knows what it was made from and says when that changed; rerun only what's out of date ([`freshness.py`](../Software/Mapping/freshness.py)) | PC-tested |
| **Machine** | This PC's cores, processor, memory and graphics cards, and the experiments' speed | PC-tested on Windows |

## Film and tell the story

| Feature | What it does | Status |
|---|---|---|
| **The camera page** | Records video with a live overlay, tracking the robot from two coloured stickers ([Robot-Camera](../Software/Control-Room/Robot-Camera/README.md)) | PC-tested with the demo |
| **The timeline** | The robot's variants, the software's size by day, what happened and why ([Timeline](../Development/Timeline/README.md)) | PC-tested |
| **The series** | Each robot filmed from stock to its finished job ([Filming](../Mission/Filming.md)) | Under way |

## For developers

| Feature | What it does | Status |
|---|---|---|
| **The site map** | Every tab, page and dialog, and where the docs are, as the Control Room's Site map tab, drawn from [`Site-Map.md`](Site-Map.md); a test keeps it in step with the app's tabs | PC-tested |
| **The glossary** | What the project calls things, as the Control Room's Glossary tab, drawn from [`Glossary.md`](../Development/Glossary.md), with a box to find a word | PC-tested |
| **Proposals** | All planned work, from features still being discussed to agreed tasks, one file each with its checklist and status: the software's in [Proposals](../Development/Proposals/README.md), put in order by [`NEXT-STEPS.md`](../NEXT-STEPS.md); each robot's in its folder's `Proposals/` | |
| **The API** | Every route `serve.py` answers, described in OpenAPI 3.1 and drawn in the API tab with *Try it* ([`openapi.json`](../Software/Control-Room/openapi.json)) | PC-tested |
| **One check script** | `check_all.py` runs every automatic check; CI runs it on GitHub ([Development](../Development/README.md)); its tests run on frozen test robots only ([`Software/Testbots/`](../Software/Testbots/README.md)), so a change made in the app never makes it fail (proposal 0099) | PC-tested |
| **Three systems** | Windows, macOS and Linux from one set of files ([Platforms](../Development/Platforms.md)) | PC-tested on Windows |
| **Code that teaches** | Every file explained; *? How does this work* on every page (Decision 0029) | Under way |

## Not yet

Planned, not built: mapping on the real robot, ROS 2 (stages 17 and 18, Decisions 0008 and 0037), the arms and the
Baja King driven from the Control Room, the spider, anything that flies (beyond the example quadcopter in the physics). Their order:
[`../NEXT-STEPS.md`](../NEXT-STEPS.md) for the software, and each robot's `Proposals/` for its own.
