# Glossary: what we call things

One meaning per word, so the docs, the code and the Control Room say the same thing. Where a word
has two names (one shown, one inside the code), both are here. Written 2026-11-19; when a new
idea needs a name, add it here first.

## The project

| Word | Means | Where it's defined |
|---|---|---|
| **Roost** | The project: Robots On One Software Tree, one set of software for every home robot | [`../README.md`](../README.md) |
| **Mission** | What the project, or one robot, is for, and the steps to get there | [`../Mission/`](../Mission/README.md); each robot's `Mission/` |
| **Series** | One robot's part of the mission, filmed: 1 the RoboNova, 2 the arms, 3 any robot (a spider) | [`../Mission/README.md`](../Mission/README.md) |
| **Engine** | Shared code that works for any robot (`Software/`), usable from the command line and the tests as well as the Control Room. Never holds one robot's specifics | [`../Software/README.md`](../Software/README.md) |
| **Decision** | A record of a trade-off someone might want to reverse (`Decisions/NNNN-*.md`) | [`Decisions/`](Decisions/README.md) |
| **Proposal** | A feature or big change, written and discussed before the work starts (`Proposals/NNNN-*.md` for the software, a robot's own in its folder's `Proposals/`; one numbering for all): Discussing, Accepted, In progress, Done, Parked or Declined. Smaller things are **issues** (bug, idea, safety) | [`Proposals/`](Proposals/README.md) |
| **Feature** | Something the product does for the person using it, with its status | [`../Product/Features.md`](../Product/Features.md) |

## Robots

| Word | Means | Not to be confused with |
|---|---|---|
| **Robot** | A real machine with a folder `<Kind>/<Name>/` and a `robot.json`. Its **name** is that path: `Humanoid/RoboNova1`, `Arm/Thor` (`Software/robots.py`) | A *profile* (below): the mapper's description of one |
| **Kind** | The folder a robot sits in, by what sort of machine it is: `Humanoid/`, `Arm/`, `Car/`, `Hexapod/`, `Flying/` (Decision 0026). Every kind has its folder, even before its first robot (`Flying/` waits for its first real quadcopter) | A profile's `"kind"` field, lower case: `humanoid`, `arm`, `car` and `hexapod` live in the folder of the same name; `quadcopter` lives in `Flying/`, which also holds what flies but isn't a robot (the weather balloon) |
| **`robot.json`** | A robot's manifest: where the engines find its profile, model, URDF, moves, programs and settings | |
| **Body diagram** | A robot's body, drawn (its `body.json`, `Software/body.py`, proposal 0049): each **part** on its kind's outline or its photo, with what it hangs from (its **parent**), how it turns (its **axis**: pitch, roll, yaw, grips, drives) and how far (its **range**, narrow until found). The one description of its body: the wiring and joint map are made from it | The *outline*: the probe's drawing of a kind, which a body diagram starts from |
| **Body channel** | A channel the robot's own body drawing gives a joint: the joints its moves drive (Decision 0045). A part a variant's drawing adds names the add-on it comes with (`"addon"`), and is never on a body channel; a variant's **channels** are the body's and its add-ons' (`robots.Robot.channels`) |
| **Profile** | How a robot moves and senses, for the mapper and the Control Room (JSON: moves, odometry, sensors, `"maps"`). Its **id** is the file's name (`robonova1`). The example profiles (`car-example`, `hexapod-example`, `quadcopter-example`) describe robots that don't exist yet | The robot's *name* (`Humanoid/RoboNova1`): experiments and saved results use the profile id |
| **`"maps": false`** | Doesn't map: a profile for a robot that doesn't drive round an arena (the arms; the Baja King until measured), or an arena no experiment uses (the table top) | |
| **Add-on** | A piece of hardware a robot can be fitted with (a sensor, the grip, the LCD backpack, SwivelHips, a battery, the ESP32 head), in one format ([`Software/addons.py`](../Software/addons.py)): its **settings** (one add-on set up many ways: a sonar's list of sensors, each pointing its own way) and its **impact** (weight, power, ports and channels, what it gives). **Generic** ones for the demo robots in `Software/Addons/`; a real robot's are real parts, in its `Addons/<Folder>/addon.json` | |
| **Variant** | The robot as fitted, which robot included: some add-ons, each set up by its settings, on one **unit**: **stock** first, every other one made **from** another (proposal 0048, Decision 0033). Each is a folder of its robot's, `Variants/<Folder>/variant.json` (proposal 0115): its id is the folder's name in small letters (`Gyros-Head` is `gyros-head`; a folder named otherwise, `RoboNova-1B`, is in robot.json's `"variants"` `"folders"`), and what's about all of them (about, weight, the channels its moves use, the main one, their order) is robot.json's `"variants"`. Its own files sit beside it (its drawing `body.json`, `compiled.json`, ...): one it hasn't got is the nearest up its `from` line's, else the robot's own (`robots.py` `variant_file`). Each variant has its own status on every stage; it keeps the one it was made from's where its add-ons don't change a stage. A **big change** (a controller, body or power add-on, a channel its moves use, or add-ons over 5% of the robot's weight) starts every stage again. Its **main** variant is the one shown when none is named | A *stage*: a variant is what the robot is fitted with; a stage is what it can do, and its test |
| **Unit** | Which physical robot a variant is, a name (`"unit"` in its `variant.json`: `"RoboNova-1"`, `"RoboNova-1B"`); left out, the unit of the one it's made from, and for one made from none, the robot's only one (proposal 0115). Two variants of one unit are one robot fitted two ways; of two units, two robots of one design. From another unit's variant a variant keeps the design (how a stage is done, its program, PC-tested or simulated), never robot-tested or a stage's records: those are measured on each robot (`Software/robots.py` `unit`, `notes`) | A *variant*: one unit can be many variants over time; a *robot* (folder): one design, any number of units |
| **Build** | Retired (proposal 0091): the move library's old name for a set of add-ons fitted at once, with their weight. A variant's weight and the moves it can do are worked out from its add-ons (`Software/Simulation/physics/weights.py`) | |

| **Port** | A kind of socket on a controller (or on a controller add-on, which brings ports of its own): `servo`, `analog_in`, `digital_in`, `i2c`, `uart`, `display`, `ir`, `buzzer`, `program`, `usb`, `wifi`, `ble`, listed in the robot's `robot.json` with a count, which way it goes and what it **carries**; add-ons fill them by kind and count. **Built-in** ports (the buzzer, the programming jack) are listed but never counted (`Software/ports.py`, proposal 0080) | A *channel*: a servo's number on the controller |
| **Link** | How the PC (or a phone) reaches a robot while its program runs: a **transport** and a **dialect**, chosen separately, each one file in `Software/Links/` (proposals 0041, 0080). Not an add-on: an add-on is hardware |
| **Transport** | What moves a link's bytes and nothing else: serial, the demo robot, the simulator, later Bluetooth LE and Wi-Fi (`Software/Links/transports/`) |
| **Dialect** | What a link's bytes mean: the **letters** (one letter in, report lines out, `D` when done: `Software/Links/dialects/letters.md`), G-code, or a controller's own (Get-It-Working.bas, the SSC-32, the Maestro). One with no version given is version 1. Each program says which it speaks (a roboBASIC program's `' Speaks:` line, a firmware build's `"speaks"`), not its port. Each dialect also says **how it's driven** | Its port |
| **How it's driven** | Where a move is kept and who keeps time (proposal 0109, section B), one of three, each dialect saying which (`"drives"` in `Software/Links/links.json`) and when ALL OFF is heard (`"stop"`: *between moves*, *between steps* or *at once*). Control shows it beside the link | The link (what carries the bytes) |
| **Stored moves** | Driven by a move's name: the move is kept in the robot's program, which answers when it's done (the letters, `Mapping-Robot.bas`). It can be told only the moves in its program, and hears ALL OFF between moves | The move library (the PC's) |
| **Targets** | Driven a step at a time: a joint's or a group's target, a G-code line, each answered (the probe's dialect, G-code, the SSC-32, the Maestro). The PC keeps the move | Streamed |
| **Streamed** | Driven by every joint's target many times a second, with no answer: the PC keeps the move and the time, and the robot must stop by itself if the stream goes quiet. None yet | Targets |
| **Move player** | What will play a library move down a link that's driven by targets or streamed, step by step, and say *done* as stored moves do (proposal 0109; built when the first robot driven that way needs it) | A program's stored moves |
| **Carries** | What a port can carry, four words: **programs** (a program goes onto the controller), **commands** (it is told what to do while it runs), **readings** (numbers come back while it runs), **status** (where it is in its program) (`Software/ports.py`) | |
| **Mount** | A place on a robot's body that one part fills (a humanoid's head, chest or shoulder; a car's roof or bumper), listed for each kind in `Software/Addons/mounts.json` with how many parts it takes (proposal 0087) | A *port*: a mount is where a part sits, a port is where it plugs in |

## Stages and runs

| Word | Means | Not to be confused with |
|---|---|---|
| **Phase** | One of the four groups of stages: **Get it working** (1-7), **Use it** (8-11), **Use it advanced** (12-14), **Hand over** (15-16) (`Software/stages.json`) | The explorer's *phase* inside the mapper's code (route, explore, home): what it's doing in one run |
| **Stage** | One of the 18 steps every robot goes through, numbered 1-18 in order, each with a test worded for any robot: Switch on, Native program control, Power, Zero, Calibrate, Its moves, Matches its simulation, Talks to the Control Room; Dance, Route, Map, Find; Finds its limits, Advanced moves, Handles things, Launches things; Described in ROS 2, Runs in ROS 2 (`Software/stages.json`, proposal 0048, Decisions 0033 and 0037; the first two renamed by proposal 0061: they were Bring-up and Its language; Talks to the Control Room and Launches things added by proposals 0095 and 0093, 2026-12-01). A stage a variant hasn't what it needs for (a link, a grip, a launcher) is **greyed**: not counted for it, and it never holds up the next one. Shared by every robot; each variant's **notes** (in its `variant.json`) say how it does each one and hold its records; its status is worked out from them (Decision 0056) | A *variant*: new hardware is a variant, never a stage |
| **The stop tried** | Stage 8's *Try ALL OFF*: ALL OFF sent with the link open, and the person's answer to *did every servo go limp?*, recorded in the variant's notes on the stage (`stop`, proposal 0106). Never the demo robot's |
| **The link test** | Five minutes of *Identify* once a second from Control's to-do: the round trips (median, 95 %, max) and the dropouts, recorded in the variant's notes on the stage (`link`, proposal 0106). Never the demo robot's |
| **Use type** | Use it's four stages are its types of use: **Dance** (moves only, no sensing), **Route**, **Map**, **Find** (the last three are the modes, below); what it maps or finds by is its variant's add-ons | |
| **Session** | One filmed run of one stage's program (`Zero-Check.bas`, a course run): always one stage, and a retake is another session (`Mission/sessions.json`; the camera page's *Session* picker) | A *stage*: a stage may have several sessions |
| **Step** | A numbered part of a session, announced by its program (`STEP n` on the LCD, `N <n>` over Bluetooth) and found in the video by the camera page | A *stage*; the *steps* of a move are its frames |
| **Check** | One of the Get it working stages' filmed tests, each with its own program (`Zero-Check.bas`, ...; for a robot that talks back, kept inside its link program and run from the Probe's *Filmed checks*: RoboNova proposal 0116); also the automatic checks of `check_all.py`, and the static **balance check** of a move | |
| **Arena** | A space described in metres for the simulator and the Control Room: walls, boxes, heights, the start, and optionally a route and a finish (`Software/Mapping/arenas/`). Arena E, E+, A (Course 1), the Table top. The project's word for an "environment" | A *course* |
| **Obstacle course** | A real layout on the floor that a robot is filmed on (Course 1, the walk-round in `Media/Private/005.mp4`); its copy in the simulator is an arena (Arena A) | The *courses* of `Mission/Courses.md` (below) |
| **Courses** (easy, medium, hard) | The three **levels** of task every robot is filmed doing (`Mission/Courses.md`): show-off moves, gymnastics, the obstacle course and mapping | |
| **Mode** | What a run tries to do in an arena: **map mode** (explore, map, go home), **route mode** (follow the arena's route in order, then explore, then home), **find mode** (only the finish is known: find the way). The Control Room's Map tab has a *Mode* picker | On the command line: `--mode map`, `--mode route`, `--mode find` (`run_sim.py`, `run_robot.py`) |
| **Run** | One attempt, simulated or real: one arena, robot (profile), variant (the simulator's key), mode and seed | |
| **Simulator's key** | Gone (proposal 0091, step 3c): the simulator's old name for a sensor fit (`"6"`, `"7L"`, `"6low"`). The simulator runs a **variant**, its fit worked out from its add-ons (`Software/Mapping/rnmap/fit.py`; the Control Room reads them from `Software/Mapping/fits.json`) | |
| **Seed** | The number that makes a simulated run's chance (slips, sensor noise) repeatable | |
| **Experiment** | Many runs at once (`Software/Mapping/experiments/*.json`), **scheduled** into the queue and **started** by the maintainer (Decision 0019); its results tables are in `Software/Mapping/results/` | |

## Moves and programs

| Word | Means |
|---|---|
| **Move** | One entry in a robot's move library (`moves.json`): servo positions, frame by frame, with which builds it's valid for and its balance check |
| **Walk style**, **dance** | Moves put together for a purpose (`walk_styles.json`, `dances.json`) |
| **Routine** | A sequence of moves a program runs (`routines.json`); the 2009 programs' own `GOSUB` routines too |
| **Program** | What runs on a robot's own controller, in its own language (roboBASIC `.bas` for the RoboNova; G-code for the Thor). Most are generated: never edit one by hand |
| **Firmware** | The controller's own software underneath the programs (`firmware.json`). The RoboNova's is never reflashed (Decision 0004) |

## Tools

| Word | Means |
|---|---|
| **Control** | The page under a robot where you talk to it and see it answer (proposal 0055): the link and the readings always in view on the left, and a work area with three parts. **Connect** is the link column (port, baud, Connect, Identify, Ping ×5), **Probe** the probe's page inside Control (find and jog servos and sensors) and **Direct control** the **Drive** part (a button and a key per move). "The probe" stays the name of the page itself (`Robot-Probe/probe.html`), which also opens on its own. The old `connection`, `probe` and `remote` addresses open Control on that part |
| **The Control Room** | The **Robot Control Room** (`Software/Control-Room/`), in a browser on a PC or a phone; its pages (the probe, the camera page) are in its folder. Beside its logo: the Roost (⌂) and the project's pages (Experiments, Timeline, Machine, API, Site map, Glossary: this table); under a robot: its project page and its pages (Control, Program, Map, Move library, Model; Film while open). Never "the web app" |
| **Gamepad** | A USB game controller in the PC (proposal 0100): tried on the **Gamepad** tab (`gamepad-test.html`), then on Control's Drive part its stick walks and turns and its buttons are moves, one always ALL OFF; it drives only once it has been seen to press its four directions and that button. What each does for a robot is its **gamepad file** (`gamepad.json`, named in its `robot.json`); a known pad's buttons are named in `Software/Control-Room/gamepads.json` |
| **The Roost** | The Control Room's home: every robot as a box, an empty box to add one, the demo robots at the bottom (proposal 0047). Also the project's name (above). A robot or a variant **taken out of the Roost** is listed in `roost.json` and hidden, its files kept (Decision 0038); never "deleted" |
| **Project page** | One robot's page in the Control Room, for one variant: where it is, its next steps, each step's **actions** (Connect, upload a program, run it, film it) with **Sim** and **Real** (the demo robot or the robot), Film this step (proposal 0047) |
| **Demo robot** | A robot folder with `"example": true` (the example humanoid, car, spider, quadcopter): simulated only, never Real, its variants made from the generic add-ons. Also the simulated robot the Control Room's Sim side talks to |
| **The probe** | `Software/Control-Room/Robot-Probe/probe.html`: learn a new robot's servos and sensors; in the Control Room it's the **Probe** tab. Its program on the robot (the RoboNova's `Get-It-Working.bas`) is in the robot's own `Software/Robot-Probe/` |
| **Start layout** | How a robot of a kind is laid out, by hand with its servos off, before the stages done lying down over its link (2 to 4): a humanoid's is a T pose on its front, legs straight and a little apart. Find servos checks it; nothing drives a robot to it (`Software/stages.json` `"layouts"`, proposal 0107) |
| **The camera page** | `Software/Control-Room/Robot-Camera/camera.html`: film a robot with a tracking overlay (the Control Room's Film tab) |
| **The player** | `Software/Simulation/player/`: records simulated moves and runs as videos |
| **Model** | The tab under every robot, in the Simulation tab's place (proposal 0054): **Live** (the robot as it's told to move; coming) and **Playing** (a move, a set or a run in the simulation viewer) |
| **Talks back** | Whether a robot can send to the PC while its program runs (proposal 0061): on if its controller can (`robot.json`'s `"talks_back"`) or one of its add-ons gives it a link (the RoboNova's Bluetooth module); worked out, never typed. Every robot has a link from stage 2 (proposal 0109, Decision 0058): one that doesn't talk back is held at stage 2, saying what would give it one | "active communication", "two-way link" |
| **How it talks** | What a variant answers by while its program runs, worked out from its filled ports (proposal 0080, `Software/robots.py` when built): **live**, **signs only** or **nothing**. *Talks back* is the page's name for live | |
| **Live / Signs only / Nothing** | The three answers to *how it talks*. **Live**: a port carries commands and readings both ways and the PC reaches it by a transport (the Bluetooth module, the USB-TTL lead, the ESP32 head). **Signs only**: no live link, so it answers by one sign the person picks, beeps (heard by the microphone) or the LCD (read from the video). **Nothing**: it says nothing while it runs | The Model tab's *Live* (the robot as it's told to move) |
| **Leaves** (a stage's) | The information a stage collects, and the state each item must reach (`"leaves"` in `stages.json`, proposals 0061 and 0117): the stage is robot-tested once every one is met by values measured on this robot and its records are good. There is no done button (Decision 0056) | |
| **Information list** | Everything a robot's stages collect, each item once: its name, whose it is (the design's, shared by every robot of that design, or this robot's own), the stage that collects it (`"information"` in `stages.json`, proposal 0117) | |
| **Sim readiness** | The list down the side of the Model tab: the information list's items in the order the stages collect them, each ready, documented (from the maker's manual or a datasheet, or measured on another robot of the same design: not yet checked on this one), guessed or missing (proposals 0054, 0117) |
| **Run record** | What was run on a stage, when, and how it went (`"run"` in a stage's note: date, status, note, how), from the Control Room where it ran or typed against the film. A stage that collects only its run (Dance, Route, Map, ...) gets its status from it (proposal 0117) | A status typed into a note: there is none |
| **Add a robot** | The page (`addrobot.html`, proposal 0049) that makes a new robot's folder from one variant of one of its kind's examples, or from a robot here by a body change (**made from**), through `Software/addrobot.py` |
| **Composed drawing** | A variant's body drawing worked out when it's read, not kept in a file: the drawing of the variant it was made from with the parts its add-ons bring, each at its mount (`Software/body.py` `drawing()`, proposal 0049). A variant whose body is more than its add-ons has a file of its own, a full copy, checked for drift |
| **Made from** (a robot) | The robot a new one was made from by a body change (Decision 0045): `robot.json`'s `"made_from"` names it and the variant. The new robot shares its add-ons and documents and carries over its notes on stages 1 and 2; everything after starts again |

## Status words

Exactly three, with a date (`Testing.md`): **PC-tested** (runs on the PC, with the demo robot
or tests), **simulated** (in the mapping simulator or the physics simulation), **robot-tested**
(the maintainer ran it on the robot). Nothing is "working" on a robot until it's robot-tested. A stage's status is worked out,
never typed (Decision 0056): robot-tested once what it leaves is measured on this robot and its records are good (dated by the
latest), else the best of its run record; a robot-tested from another robot of the same design is never carried. The demo robots
are the one exception: they're marked robot-tested so they're ready to use, though they never run on a robot
([Decision 0035](Decisions/0035-demo-robots-marked-robot-tested.md)).

## Two names inside the code

Two things keep a key of their own inside the code, because the key is part of every saved
result (Decision 0025). Everything shown (pages, tables, docs) uses the variants' names.

| Where | Says | Means |
|---|---|---|
| `rnmap/sim.py`, `run_sim.py`, experiments, saved results | (the old) simulator keys (`"6"`, `"6low"`, `"7L"`) | a robot's variants (`robonova1/gyros-head`), run from their add-ons |
| the old list of robot builds, `--build`, saved physics results | build keys (`s1_stock` ... `s7_dart`) | a variant (`stock`, `current`), its weight and what it can do from its add-ons |

## Words to avoid

| Avoid | Say instead | Why |
|---|---|---|
| environment (for a space) | arena | "environment" is the Python environment (`uv sync`) and environment variables (`ROBOT=`) |
| level (for a stage) | stage | levels are the easy/medium/hard courses |
| web app | the Control Room | one name for it (Decision 0028) |
| Discovery (the tab) | the Probe part (of Control) | one name for the probe |
| course mode, running the course | route mode (or find mode) | "course" already means the real obstacle course and the three levels |
| build 1-7, the stage 13 build | the variant (stock, sensors, ...) | hardware is a variant, named for what it adds (Decision 0033) |
| a simulator key or a sensor as a stage ("stage 7", "stage 14low") | the variant (head, head-low) | sensors are variants; the old keys are gone (Decision 0033) |
| Scripted, Sees ahead, Scans around (as stages) | Route; Map on a variant with that sensor | the sensor stages became variants (Decision 0033) |
| working, works (on a robot) | PC-tested, simulated, robot-tested | the status words |
