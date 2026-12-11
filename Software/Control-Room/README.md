# The Robot Control Room

**Status:** PC-tested with the demo robot (Chrome and Edge, on a PC and at phone width), and published as the
hosted copy (<https://razor2000.github.io/Roost/>), which does everything but save, run experiments and reach a
real robot (proposal 0112). What a real robot has done through it is in that robot's stage notes, robot-tested
with a date. The first day's tests are at the end of this page.

One page, `index.html`, that runs on a PC or a phone with nothing to install. It replaces the
earlier Android-app plan (`../../Development/Decisions/0007-control-room.md`).

| Tab | Does |
|---|---|
| **The Roost** (Home, the ⌂) | **Where to start** (proposals 0037, 0047): every robot as a box (a small logo, where its main variant is now, how many variants; `home.js`, from each robot's variants (`js/variantsfile.js`: from `serve.py`, else on the hosted copy each folder robot.json's `"variants"` lists, by its `"folders"` name or the default one, and a variant's own drawing from its folder, `fetchOwnDrawing`) through `js/stages.js`), wrapping to the width, with an empty box (**＋ Add a robot**: what's here and not in the Roost, from `/api/roost`: robots taken out, each with *Put it back*; folders under a kind with no `robot.json` yet; each kind with its demo robot) and the **demo robots** in a row at the bottom; a robot taken out of the Roost (`roost.json`, `Software/roost.py`) isn't shown; a box opens the robot's project page (by `postMessage`, or `index.html#robot/<folder>` on its own). Then **where everything is** (`home.json`). `home.html` opens on its own too: the hosted copy's front page. Opens by itself the first time this browser opens the app; then the app opens where it was |
| **Mission** (`mission.html`) | What the project is for: [`../../Mission/README.md`](../../Mission/README.md) drawn as a page (`mission.js`, through `js/markdown.js`), so it's written once |
| **The robot's name** (its project page, `#robot/<Kind>/<Name>`) | **One robot, one variant** (`js/project.js`, proposal 0047), from `serve.py`'s `/api/robot` (`Software/robots.py` summary): the variant picker, **✎** (change this variant: its name, about and add-ons, `/api/variant?edit=`; stock's add-ons stay, and a variant the move library or the simulator stands for), **＋ New variant from this one** (its add-ons ticked, each one's settings as JSON, *Check* says what it would redo, *Save* writes it: `/api/variant`), **Take out** (of the Roost: listed in `roost.json`, nothing deleted; refused, saying why, for stock, the main one and a parent) and **All variants ›**; *Take it out of the Roost* for the robot itself (proposal 0052); what it's fitted with and what it redoes; **Talks back: on / off** (proposal 0061: `/api/robot`'s `talks_back` and its why, in the mouse-over, worked out from its controller and add-ons); one to-do list a stage (proposal 0109); a variant that doesn't talk back is held at stage 2, saying it needs a link and which add-ons would give one (`"held"`, Decision 0058); a stage's to-do list ends with **what it collects** (each information item it leaves, its mark and why, from `gate()` in `js/readiness.js`); there is no done button: its status is worked out (Decision 0056, `stage_status` in `Software/robots.py`, `stageStatus` in `js/stages.js`), robot-tested once every row is met by values measured on this robot and every record its steps leave is good, else from its **run record**; stage 2 has **Sign off the drawing** (`js/signoff.js`): every joint and sensor of the variant's drawing, each ticked against the probe's answers or the named show-me film, then the sign-off (`"measured": {"channels": ...}`) written through `/api/body` after a review and Accept, which meets The body drawing's row; a *measure* action opens the Measure dialog at that step's rows (the overall size typed as height × width × depth, the power as the ramp's four figures, each joint's zero as its servo value; proposal 0061); the 15 stages in their phases with this variant's status (kept from the variant it was made from where its add-ons don't change a stage; from another physical robot's variant, another **unit**, only the design is kept, and what that robot had is said: "RoboNova-1: robot-tested 2026-11-12 (another robot: measure it on this one)", `js/stages.js` `otherUnit`), now ringed, and the next steps; one step open: its test, how this robot does it, its **actions** in order (`Software/stages.json`, filled from the variant's notes: Connect, a program to upload, a run in a mode, a check, film), each opening its page set up for it; **▶ Sim** and **▶ Real** (the actions with the demo robot or the robot); **🎥 Film this step** (the camera page with the stage's session); its status and date (worked out) and a **✎**: how it's done, its note, and a run record added (status, date, what happened), saved as the variant's own note. On the hosted copy: the main variant's own notes, nothing saved |
| **Control** (`control`, proposal 0055; its parts are what were the Connect, Probe and Direct control tabs, and `#…/connection`, `#…/probe` and `#…/remote` still open it on that part) | **One page to connect, probe and drive** (`js/control.js`). **Down the left, always in view:** the link (the port, or a port already allowed, the baud rate, connect with or without starting a mapping session, which asks for the sensor and makes a first scan: ticked on Sim, and on Real only once the variant's stage 8, Talks to the Control Room, is robot-tested, so until then connecting only asks what it runs; the dot and the reply time), **what the robot runs** (*Identify* sends `?` and says which program answered: Mapping-Robot with its sensor, or Get-It-Working.bas; *Ping ×5* checks the link is steady; if nothing answers, a checklist of what to try), the controller's firmware as recorded, the robot's readings (last distance, battery volts, tilt, blocked or fallen) and the **last 5 lines in**, from any part. **Above the work area, the stage's to-do** (proposal 0106, `js/stagetodo.js`): the robot's current stage, a row per action (one opening a Control part has *Show it here*, one elsewhere *Open ›*, the rest ticked by hand, kept in this browser); *Try ALL OFF* asks *did every servo go limp?* after ALL OFF goes out and records the answer, the rows after it waiting for a yes; once connected, how its robot is driven and when ALL OFF is heard, from its dialect's line in `Software/Links/links.json` (`js/driving.js`, proposal 0109: the probe's controller's while the probe has the link, else the letters); the link test runs *Identify* once a second for five minutes (the probe lets go of the link for it and takes it back) and records the round trips and dropouts. Both go in the variant's notes on the stage (`POST /api/stage-record`) on Real, and stay on the page only on Sim. A stage with no Control rows gets a line and a link. **The side column also lists the variant's sensors** by name and port, with the last reading the probe took on each (proposal 0105). **The work area** has **Probe** (the probe, `Robot-Probe/probe.html`: on Real it sends through the page's one link, `js/probelink.js`, so there's no second port; *See it in 3D ›* opens the Model tab's Live view), **Drive** (buttons for the robot's moves, built from its profile (`../Mapping/robots/`), with keyboard keys; *? Sensor*, *Scan*) and **Terminal** (every line sent, blue, and received, the bytes or as read; letters to send). It opens on the part that fits what the robot runs; when that changes it **offers** the other (one click), never switching by itself. **Only the part shown takes keys**; Esc is ALL OFF everywhere |
| **Program** | **The robot's own programs** (the RoboNova's roboBASIC; needs `serve.py`, `../Programming/`): each program with what it's for (its opening comment) and its state (compiled, changed since compiled, on the robot), its settings (a generated program's `CONST` lines: *Save settings and regenerate*), the checks before compiling (roboBASIC keywords used as names), *Open in roboBASIC*, the `.bas` to download, and *It compiled* / *It's on the robot* to record it. Compiling and downloading stay in roboBASIC. **Firmware** (below them; works without `serve.py`): each controller's firmware as recorded, the builds that exist and where, and which add-ons need which, from the robot's `firmware.json`. Information only: it never flashes anything (the MR-C3024 never is, Decision 0004) |
| **Map** | Explore on its own: the explorer picks each move, the robot reports, the map redraws. Start, stop, one move at a time, a new map; look-around option. **Before connecting** it shows an empty map of the arena chosen above with its walls as described (blue), redrawn when the robot, arena or stage changes. **Run:** *map it*, *course: waypoints* (follow the arena's route through every section) or *course: find your way* (only its finish is known), then explore, then home; shows the points reached (`../../Mission/Courses.md`). **Run and look-around can change while connected:** from the next move on, the map so far kept (the course's progress starts again from where the robot is). With the demo robot it also shows the score |
| **Probe** | The probe page (`Robot-Probe/probe.html`): find servos and sensors, jog them, and drag each onto a drawing of the robot. **Set up from the top bar:** the robot chosen there gives the drawing's outline (its profile's kind) and the name its findings are kept under; the link gives the controller (the demo robot, connected at once; or the robot's own driver from its `robot.json` `"probe"`; an example profile picks its board in the probe). **Robot model (URDF)**, for a robot that has one (`../Simulation/urdf/urdf-viewer.html`): the 3D model, a slider per joint with its channel, any library move as a pose |
| **Variants** (no tab: *All variants ›* on the project page; `#robot/<Kind>/<Name>/variants`) | **The family tree** (`js/variants.js`, proposal 0052): every variant under the one it was made from, what it adds (and drops), what it redoes, where it is now, how many stages it's robot-tested on itself; **Open** (its project page on it), **✎**, **★** make main (`/api/variant/main`), **＋**, **Take out**; then those out of the Roost, greyed, with **Put back** (`/api/roost`). On the hosted copy: the tree only |
| **Film** | **Opened from a step** (*Film this step* on a robot's project page; no tab of its own until then, and from then until its **×**, which stops the camera): **Camera:** the camera page with robot tracking (`Robot-Camera/camera.html?robot=<folder>&stage=<n>&step=<name>`, with the robot's name and variant: it says which step it's filming at the top, puts it in the labels on the video, and picks that stage's session, or free filming when the stage has none). **Simulation videos:** the simulation player's full list (`../Simulation/player/sim-player.html`) with *Record to file* and *Record all*, for the series |
| **Model** (proposal 0054; `#robot/<Kind>/<Name>/model`, the old `simulate` still opens it) | **Always shown**, in the Simulation tab's place. **Live** (the default, and what opening the tab by its name gives): the robot as well as it can be drawn, labelled with which it is: its URDF in the 3D view (`../Simulation/urdf/urdf-viewer.html`); else its **body drawing** (the variant's own `body.json`, else the robot's), each view side by side, as a stick figure: a joint turning in the view's plane (roll from the front, pitch from the side, yaw from above) swings what hangs from it, one turning out of it has a dial, a joint told past its range is ringed red, a part's name and channel on hover (`js/model.js`, `drawBody` in `Robot-Probe/outlines.js`); else its kind's outline. It **moves as it's told**: each letter the link sends (Control's Drive, Send, the Move library, Map) as its library move's frames, played over its time, and each servo the probe sets; what the probe measures back (Get-It-Working.bas, its demo robot) is drawn solid over the faint told pose. Under it, **Told and read**: each line, newest first (the last 50), saying what couldn't be shown and why (a command that isn't a move, a move with no keyframes); on Real, "told, not measured" (`js/told.js`). It only listens: it sends nothing. Under the body drawing, its key (`bodyKey` in `Robot-Probe/outlines.js`: only the marks it has). Beside it, **Sim readiness** (`js/readiness.js`): the steps that make its simulations trustworthy, in the order the stages collect them (the information list, `"information"` in `Software/stages.json`, sent in `/api/robot`'s `information` with where each value came from; proposal 0117): its overall size and its weight from 1 Switch on, the body drawing and its servo setup from 2 Native program control, its power from 3 Power, its zeros, size and ranges from 4 Zero (the ranges checked under load at 13 Finds its limits), its calibration, which moves it can run, the link, what's compiled, the battery pack (these last not holding simulations back), each saying what will collect it where nothing does yet, its sensors placed, its sensors simulated (from the variant's fit in `Software/Mapping/fits.json`: ✔ when the simulator models every sensing add-on it fits, else ░ naming those it can't, or none for a robot it has no fit for; proposal 0091), its moves as keyframes, the physics model, meshes, Matches its simulation; then the two ROS 2 stages, not built yet; proposal 0061), each ✔ ready, ◐ documented (every value of it measured by hand or from a document, the drawing's `"measured"` or `"documented"`: a ruler, the maker's manual, a datasheet; still to be checked by its stage; or measured on another robot of the same design, another unit: "from RoboNova-1, not yet measured on this one"), with a **Measure…** button under Its overall size, Its weight, Its size, Its power and Its zeros while any of their values is a guess (**Check measurements…** once none is): the Measure dialog (proposal 0059, `js/measure.js`) shows every length and the weight on one page, each row coloured by where its value came from (a guess, measured, from a document), a left and right pair as one row taken as mirrors (one value written to both, its source saying so) unless **Sides differ** or their values already differ, says what to measure for the row picked, from which shaft to which, ringed on the body drawing, and takes the numbers, written into the drawings on **Accept** (`POST /api/body`), ~ a guess until the stage that measures it is robot-tested on this variant (saying which values are), ✗ missing, ○ optional or ░ not built yet, with why; worked out from its files and stage statuses, never stored. The step at the robot's stage now is ringed; each opens the page that does it (a stage's step on the project page, Probe, Move library, Experiments); the project page's open step, for the stages that collect something (`readinessStages()`), links back here with its steps ringed (`openOnReadiness`). When every step is ready it says its simulations are good. The same file has each stage's **gate** (`gate(body, leaves, sameUnit)`, proposals 0061 and 0117, Decision 0056): the information items the stage `"leaves"`, each met only when every value it needs is recorded in the drawing as measured (✔) or measured or from a document (◐), a measurement from another unit counting as documented; what a stage's status is worked out on. **Playing:** the simulation viewer, opened from a link, under a bar *Playing: <what>* with **← Back to live** (which stops it): a library move or a set of them (Move library), one run of an experiment's row or all of its runs at once (Experiments, an arena's ✎ dialog). Play, ■ Stop, speed (1-8×), *Record to file* |
| **Checks** (proposal 0099; `#robot/<Kind>/<Name>/checks`) | **What's true of this robot as it is now** (`js/checks.js`, served by `GET /api/checks`, `Software/checks.py`): each of its checks (the shared ones by what it has: variants and add-ons sound, body drawings, firmware record, programs, the move library's variants and statuses, arm moves within their limits, the moves mapping may use on each variant, saved results up to date, sensors the simulator models; its own module's, `paths.checks`; and its own code's tests, `"tests"` in its robot.json), each ✔ passed, ✗ failed with why, or ○ not run yet; for a failing one since when and the change since its last pass (the files in its folder that changed, or what was saved in the app); what each holds back (stages, the moves mapping leaves out, out-of-date results, programs), and above them what all the failing ones hold back together. **The fast ones run** when the page opens, after a save in the app and when a file in its folder changes (the page asks again every 15 s; the server runs them only if the folder changed). **The slow ones are never run here:** **Queue** (one, or all) puts them on the Experiments queue, to run at Start (Decision 0019); **Rerun** queues out-of-date results. The record is out of git (`out/checks/`). The project page shows a summary under the stages (what fails, what it holds back, a link here); the Roost marks a robot's box ✗ when one fails (from the records, nothing run), opening this tab |
| **Move library** | **One list per robot, in two sets** (a *Set* column, and a filter): **basic** moves are its profile's, the ones the Drive buttons and the explorer use (role, letter, where it goes, spread, time, whether the explorer chooses it, its variants); **extended** moves are the rest of its move library (a robot with one, the RoboNova), called by its programs. A basic move that is also in the library (same name) shows both. For the example car, spider and quadcopter the basic moves are the whole library (the example humanoid has the RoboNova's profile, but no move library of its own). Searchable and sortable (click a column), filtered by set, origin, status, balance check and floor; counts of what's shown. **Send to the robot** is on a move with a letter only, and enabled only while connected (the demo robot or the real one); an extended move says it runs from a program downloaded onto the robot instead. A library move's page: the balance check (worst margin, and the frame nearest tipping), robot test, start and end pose, origin, source line, other names, the programs that use it, stride, and **every frame**: speed, hold and each servo by joint (left leg, right leg, arms), with what changed since the frame before highlighted. **▶ Simulate this move** (disabled, with the reason, for a move with no keyframes) plays it on the 3D robot model in the physics simulation (MuJoCo) on the variant picked above the list (or the first it can be done on), with the full HUD, power and the balance check side by side (`../Simulation/urdf/`); the buttons above the list play a set (seven moves, walk styles, dances, the easy and medium routines) in the simulation player. **Variant:** pick one of the robot's variants (each on the weights its add-ons give, proposal 0091) and the list shows its balance check and which moves it can't do (or hides them); each move's page has a table of its variants (the move library's `"variants"`, from `Software/Simulation/physics/weights.py`), with the reason when it's not valid |

**The Roost logo** (top bar, left; `../../Media/roost-logo.svg`) hops when the pointer is over it
and opens the project on GitHub in a new tab (`REPO_URL` in `js/util.js`; left empty, the logo
isn't a link).

**The top bar** (proposal 0047): the Roost logo, then **⌂** (the Roost) and the project's own pages
(Mission, Timeline, Site map, Glossary, Experiments); on the right, for the robot whose page is
open, **Sim | Real** (the demo robot, or the robot's link), Connect, ALL OFF, then **Machine** and
**API** (about this PC and the server) and *? How does this work*. **It stays in view** as the page scrolls, so ALL OFF is always one click away (its height is `--hdr`, for Control's side column and the Measure drawing, which stick below it). The probe's frame is as tall as its page (`iframe.fitframe`, `js/main.js`), so Control has one scrollbar. **Real is off** for a demo robot (nothing to plug in), for a variant with a generic add-on whose
part isn't chosen yet, without Web Serial (Chrome or Edge), and on the hosted copy (no `serve.py`); it
says which. There's no robot, stage or arena picker: the robot is chosen in the Roost (switching robot
is going back to it), the variant on its project page, and the arena and the demo robot's simulated
sensors on the Map page, the only place they're used. **Under a robot**, a bar has its pages: its name (and the variant
open), which is its project page, then Control, Program, Map, Move library
(then Model; Film only while open; its variants open from the project page, *All variants ›*); every address carries the robot
(`#robot/Humanoid/RoboNova1/control`; the old `…/probe`, `…/connection` and `…/remote` open Control on that part), and an old `#map` opens the robot chosen last. The pages follow
the robot's profile (the hidden robot picker the Roost sets): the Drive buttons and the map
follow it, and **Program**, **Control**'s Probe part, **Move library** and the recorded firmware show its folder. A
demo robot (`"example": true` in its `robot.json`) says it has none of those. **The arms (Moveo,
Thor) and the Tamiya Baja King** have folders but profiles that say `"maps": false`: Probe draws their
outline, the Program tab shows their firmware record, and Control's Drive part, Map and Connect say they
don't map instead of starting (`js/util.js` `mapsRobot`). While connected, the robot, arena and stage
are locked; the course is not.

**Waiting is shown.** Whatever the app is waiting for (Python loading, the map being made, the
robot's reply to a move, the programs, the move library, a check or a simulation) appears with
a spinner in the top bar after 200 ms, and in place where it will appear (`js/util.js`
`waitFor`, `loadingHTML`, `loadFrame`; the styles in `shared.css`, shared by every page).

**ALL OFF** (or **Esc**) stops exploring and sends the robot's servos-off command. For a
flying robot (the quadcopter profile) it reads **LAND** and sends the land command instead,
and connecting takes off before the first scan; finishing exploring lands it. Everything
that starts has a stop: Connect / Disconnect, Start exploring / ■ Stop, Ping ×5 / ■ Stop ping, and
the Simulate player's ■ Stop. Disconnecting clears Control's counters.

**A button can't be pressed twice:** one that starts something taking time (Connect, Identify, a
save, a rerun, Schedule, Start) shows a spinner and ignores presses until it's done (`js/util.js`
`onPress`); the stop buttons always work.

**A button that can't work now is disabled, and says why** (beside it and in its tooltip;
`js/remote.js` `updateButtons`). Everything that talks to the robot (Start exploring, One move,
the Drive moves, ? Sensor, Scan, Identify, Ping ×5, the Terminal's Send, the Move
library's Send) waits for Connect; while exploring, the moves and tests wait for ■ Stop. Connect
is disabled for a robot that doesn't map, and the port and baud for the demo robot. ALL OFF is
always enabled: a stop button is never greyed out. These are the project's rules for every page
(`../../Development/Coding-Standards.md`, "How every page behaves").

**The robot's problems show on any tab:** a banner under the tabs when it doesn't reply or has
fallen. A fall stops the explorer, since a fallen robot obeys only the get-up move; the banner
goes once it moves again, on Dismiss or on the next Connect. The Map tab shows its last report
(moved, blocked, fallen). Each robot's limits are in its `robot.json` (defaults without one):

| Warning | When | Then |
|---|---|---|
| **Battery low** | Its reading (`V`) reaches the pack's `warn_v` (`electrics.batteries`) | A warning, once a connection |
| **Battery empty** | It reaches the pack's `stop_v` | Exploring stops, and can't start again until you Connect again (Control's Drive part still works, to walk it back) |
| **Stuck** | Blocked (`B`) `warnings.stuck_after` moves in a row (5) | Exploring stops |
| **No reply** | Nothing within `warnings.reply_s`, or the profile's slowest move × 2 + 10 s | Exploring stops (the demo robot: 2 s) |
| **Wrong program or sensor** | On Connect, the robot answers as another program (`I …`: Get-It-Working.bas) or names a sensor the mapping code doesn't know | Mapping doesn't start; the link stays open |

The pack is the session's body variant's (`variant_battery`: the profile's `power_yaw` body runs on
LiFePO4), else `default_battery` (the real robot: NiMH until the LiFePO4 pack is fitted).

**? How does this work** (top bar) lists the clever things the open tab does, each explained in a
sentence or three with links to read more: the project's docs and the web's (MDN for the browser
features). The pages that also open on their own (camera, probe, model viewer, simulation player,
Experiments, Timeline, Machine, Start) have the same button, hidden when shown inside the app.
The explanations are in one place, `js/howto.js`; add to them there. This project is meant to teach
(`../../Development/Coding-Standards.md`, "Comments that teach").

**Profiles and arenas may have `//` comments** (Decision 0029): the editors show them, and
*Save to the project* and *Download* keep them (saved as typed); without comments a file is tidied
to 2-space JSON as before. `js/jsonc.js` reads them, as `../jsonc.py` does in Python.

**Light or dark** follows the system setting (`shared.css`). The camera, probe, robot model and
simulation player stay dark. **Choices come back after a reload:** the link, robot, arena, stage,
run, look-around, move limit and the Move library and Experiments filters, kept in this browser.
Nothing connects by itself. **Clickable rows** (the Move library, Program and stages) work with
Tab and Enter too.

**✎** opens details and an editor (the robot's from its project page, *Its profile and wiring*; the arena's and the simulated sensors' on the Map page):

| ✎ | Shows | Edit |
|---|---|---|
| **Simulated sensors** (demo robot, on the Map page) | The chosen variant (its sensors, heading sensor, position fix and moves, simulated results in arenas E and E+); **the robot's variants** in a table, each run as its add-ons say (its fit, from `Software/Mapping/fits.json`, proposal 0091; a profile with no robot folder runs its kind's demo robot's; click a demo row to pick it). The Map page's *Simulated sensors* menu offers the same variants (one the demo robot can't simulate, because its program reads only sonar and IR, shown off saying why) and follows the variant chosen on the robot's project page; the sensor, heading and position-fix tables | Nothing: the variants' add-ons are edited on the robot's project page (a stage of your own made up here went in step 3c; phase 5's what-if form brings it back) |
| **Robot** | The profile: moves (role, letter, distance, turn, spread, time), commands, variants. **Stages** (`js/stagesedit.js`): its main variant's notes on each shared stage, a row each under its phase (how it does it, status, the date it was robot-tested, a note); *Save to the project* sends them to `serve.py`, which checks them as `check_all.py` does, writes them into the variant's `variant.json` (the other variants and its opening comments kept) and README.md's robot table; or *Download*. **Wiring** (`js/wiring.js`): the robot drawn (its kind's outline), each servo or motor's channel and each sensor's AD port, set from a list; the probe and its demo robot use it, and a change in the probe shows here. Kept in this browser; *Save to the project* writes the file the robot's `robot.json` names (`"paths"`: `"wiring"`; an example's: its `robots/index.json` entry), or *Download*. The robot list (`js/robotlist.js`) reads each robot folder's `robot.json` for its profile, wiring, sessions and probe | The JSON, checked with the same code that loads it (`app.validate_profile`: every variant, the explorer can drive it). **Use in this session**, **Save to the project**, **Download**, **Undo edits** |
| **Arena** | Drawn to scale: walls, boxes, the start, the area to explore. **3D** (`js/arena3d.js`): the course in 3D, dragged to turn; **▶ Fly through** runs the chosen robot round it in the simulator (by its route if it has one; `app.simulate_run`) and follows it, with the robot drawn moving along (a humanoid stepping, a quadcopter flying, a car, a hexapod) and its trail; cameras: overview, follow, the robot's eye; ■ Stop; speed ×2 to ×32 | The JSON, redrawn as you type; checked (`app.validate_arena`: the start inside the map, the robot fits there; the route a list of [x, y] inside the map, and a waypoint too close to a wall or box noted, since a route run would skip it). **✎ Edit the route** under the plan: the waypoints (numbered, each with the 15 cm a run must come within) for the route runs (*course: waypoints*, experiments in `route` mode). Click the plan to add one (after the one selected, or at the end), drag one to move it (5 cm steps, Alt for any spot), right-click or Delete to remove it; a table to type each one's x and y and move it up or down the order; *Reverse* and *Clear*. Edits change only the text's `"route"` line. The same four buttons |

**Use in this session** keeps the edit in the page (the menu says "(edited)"); the next
*Connect* or *New map* uses it. **Save to the project** writes it to
`../Mapping/robots/` or `../Mapping/arenas/` and adds it to that folder's `index.json`; only
`serve.py` can do that (on the PC), so a copy elsewhere downloads the file instead. Run
`Development/check_all.py` before committing a saved file.

## How it works

```
the robot (Mapping-Robot.bas)  <-- Web Serial (Bluetooth or USB), 4800 baud -->  index.html
                                                                                     |
                                       Pyodide (Python in the page): app.py + rnmap + run_robot.py
                                       + ../Links/ (links.py, transports/sim.py: the demo robot)
```

- **The same mapping code as the PC.** The page loads `Software/Mapping/rnmap/` and
  `run_robot.py` unchanged into **Pyodide** (Python compiled for the browser) and drives them
  through `app.py`. Nothing is translated or copied.
- **The robot link** is Web Serial, in Chrome or Edge:
  - PC: a paired Bluetooth module, or a USB serial adapter.
  - Android: a paired Bluetooth module (Chrome 2025 and later).
- **The demo robot** is `run_robot.py`'s simulated robot, speaking the robot program's exact
  protocol (letters in, raw readings out), at any stage with sonar or IR.
- **Offline:** a service worker (`sw.js`) keeps every file it has fetched, Pyodide included,
  so after the first visit it works without a connection.
- **The one outside download:** Pyodide (314.0.8: Python 3.14) comes from its official CDN (jsDelivr), about 10 MB
  the first time. It's the only exception to the project's "no CDNs" rule
  (`../../Development/Coding-Standards.md`).

## Using it

1. **On this PC:** double-click `Start-Control-Room.bat` (in this folder; on macOS
   `Start-Control-Room.command`, on Linux `sh start-control-room.sh`: [`Platforms.md`](../../Development/Platforms.md)). It starts the server,
   opens http://127.0.0.1:8770/ and **restarts the server whenever the project's Python
   changes** (`watch.py`); for a page, script or data change just reload the page. In its
   window, **R restarts the server now** and Q stops it (on macOS and Linux, the letter then
   Enter); closing the window stops it too. Or start the server alone: `.venv/Scripts/python.exe Software/Control-Room/serve.py`.
   Use Chrome or Edge. (Opening `index.html` from disk doesn't work: browsers block its reads of
   the mapping files.)
2. **Try the demo:** *Demo robot*, pick a stage, *Connect*, then *Map*, then *Start exploring*.
3. **The real robot:**
   - Upload `Humanoid/RoboNova1/Programs/current/Mapping-Robot.bas`.
   - Pair its Bluetooth module, choose *Robot: Bluetooth or USB serial*, then *Connect*, and
     pick the port.
   - The app asks for the sensor (`?`) and a first scan (`R`), then the buttons and *Map* work.
4. **On a phone:** once the repository is public, its GitHub Pages copy (https is needed for
   Web Serial and the camera). Android Chrome; *Add to home screen* installs it.

**Choose the robot profile and the arena before connecting.** The arena gives the map's size
and the start; for a real course, add its arena file (`../Mapping/arenas/`) and list it in
`index.json` there. The menus come from `robots/index.json` and `arenas/index.json`.

**The tabs are in three groups.** **Robot** (Control, Program, Map, Film: the
order you use them) is about the robot chosen in the header. **Workshop** (Move library, and
Simulation while something is shown in it) needs no robot. **Project** (Mission, Timeline, Site map, Glossary, Experiments; Machine and API on the right), isn't about the
chosen robot at all: its pages hide the header's robot controls (ALL OFF stays while a robot is
connected). The arena picker is dimmed on tabs that don't use it.

**API** (tab, `api.html`): what the pages ask `serve.py` for. Every route, grouped (Server, Machine,
Experiments, Results, Programs, Simulation, Files): its parameters, what it takes, what it replies, and the
`fetch()` line a page uses for it. **Try it** on each route that only reads (GET): fill in the parameters,
*Send*, and see the reply (long replies cut at 20 kB). Routes that change things (POST) are described but
not sent from here. Drawn from [`openapi.json`](openapi.json), the API's one description, which
`test_serve.py` checks against `serve.py`'s route tables both ways. Without `serve.py` (a hosted copy)
it shows the reference only.

**Site map** (tab, `sitemap.html`): every tab, page and dialog, and where the docs are, drawn from
[`../../Product/Site-Map.md`](../../Product/Site-Map.md) (the one place it's written; `js/markdown.js`
reads it). The tabs are drawn in their groups from this app's own tab bar, so a new tab shows at once;
click one to open it. `test_sitemap.mjs` checks that the doc lists exactly the tabs `index.html` has.
Works hosted too. PC-tested in the app's browser pane (2026-11-19).

**Glossary** (tab, `glossary.html`): what the project calls things, one meaning per word, drawn from
[`../../Development/Glossary.md`](../../Development/Glossary.md) (the one place it's written; `js/markdown.js`
reads it). The box at the top finds a word: it keeps only the words (rows) that contain what's typed,
marks the matches, and hides a section with none; `glossary.html?q=arena` opens with a word found.
`test_sitemap.mjs` checks the doc draws. Works hosted too.

**Machine** (tab, `machine.html`; needs `serve.py`): this PC at a glance, every 2 s: its cores
(and how many the experiments use at once), how busy the processor is, memory in use, each
NVIDIA graphics card (use, memory, temperature, power, through `nvidia-smi`; another make
shows as not found), and the experiments: what's running, done of total, runs a minute, the
time left, the queue, and the speed of the last results written. **As a browser start page:**
`http://127.0.0.1:8770/Software/Control-Room/machine.html` (the page alone, with links into the
app's tabs), or `.../index.html#machine` (the whole app, opened on this tab; any tab's name works
after `#`). Either needs the server running: start it at login (`Start-Control-Room.bat` in the
Windows Startup folder) or the page says it can't reach it and keeps trying. PC-tested on
Windows (2026-11-19); the Linux and macOS readings are written but not yet tried there.

**Experiments** (tab): simulation runs scheduled to run in a batch (`../Mapping/batch.py`,
Decision 0019). Nothing runs until you press **▶ Start** (it shows *Starting…* until the runner
has begun, a second or two); *Stop after this experiment* or *Stop
now*; results already worked out are reused. Running them needs `serve.py`; a hosted copy still
shows the results tables. An experiment has **no name** (proposal 0079): it's the options picked,
and the queue shows a summary of them (*robonova1 stock, current · arena_e · map · 30 runs each,
up to 800 moves*). The buttons over the queue: **+ New** ticks the arenas, **each robot's own
variants** (its `Variants/` folders: a robot is only ever run as one of its variants, each from its add-ons), the modes, how many times to run each combination (seeds) and the move limit, shows the total and
**Schedule**s it (`POST /api/batch/schedule` with the options, checked by `batch.check_spec`;
nothing is written, nothing runs until Start; fewer than 30 times is a quick look, not in the
arenas' tables). **+ Everything** queues every arena and mode with every robot's every
variant (its `Variants/` folders), 30 runs each, as one set of options; press it again after adding a
robot, variant or arena. **+ Move check** queues the
physics simulation (`../Simulation/physics/matrix.py`): a robot, **which of its variants** (each on
the weights its add-ons give) and which moves (every one, or picked with a filter); only those cells
are worked out again. The physics results' columns are the robot's variants.

**One filter, the same everywhere** (the arena results and the physics results): a line per
group, its name, *All*, then each value with the number it would leave; press one to pick it,
again (or *All*) to undo; a search; how many are shown; *Clear the filter*. **Pages, the same
everywhere:** a table longer than 25 rows shows a page at a time (50 by default; 25, 50, 100 or
200, kept in this browser), with *‹ Prev*, the first and last pages and the two either side of
this one, *Next ›*, and *rows 51 to 100 of 648*; a change to the filter goes back to page 1, the
page refreshing every few seconds keeps it.
**Results** has two tabs. **Arena results**: a row per arena, robot, stage and mode, from each
arena's table (`../Mapping/results/arenas/`; empty until something has run in the new style, as
the intro says). The filter's groups are Arena, Robot, Stage, Mode (and
*Only out of date* when any are). **Physics results** shows every move on every variant, the same results the Move
library shows per variant, summed up: per variant (stays up, falls, gets up, fails, floor moves,
not valid), per move (e.g. "falls from Gyros-head on"), and the findings (what falls everywhere,
what starts falling as add-ons go on, the best and worst variant, the hardest push on the
backpack), with the filter's *Show* group (every move, falls somewhere, never falls, floor moves or
not valid, and out of date when any are; *Robot* too with more than one) and a search by move name.
**Click any cell to watch that run** on the 3D
robot model (the Model tab, Playing: `../Simulation/urdf/urdf-viewer.html?physics=<move>&variant=<variant>`,
simulated by `serve.py`, `/api/physics/run`). **Watching
runs:** each row of a results table has **▶** (one run: pick its seed, with each seed's result
when the table has them) and **▶ All** (every run of the row at once on one plan, each its own
colour and trail, with a scoreboard). They're simulated again by `serve.py`
(`../Mapping/replay.py`): the same runs as the table, unless the simulator has changed since it
was written. An arena's ✎ dialog has **Watch a run here** (the robot chosen above, any stage
and mode, one seed or 30). **An arena's ✎ dialog lists the results for that arena**: its own table first
(`../Mapping/results/arenas/`, with its state and **↻ Rerun now**, which queues just its out-of-date
rows); *Show the table* opens the arena results here, filtered to that arena. The stage strip (the
stages ✎ dialog) shows the RoboNova's map results in arenas E and E+ from those arenas' tables:
the stages its variants stand for, once run. Saving an arena or
a robot offers to rerun the saved results it puts out of date, the arenas' tables among them.

**Up to date?** Much of the app shows results worked out earlier, so each saved result knows
what it was made from and says when that has changed (`../Mapping/freshness.py`, asked through
`serve.py`'s `GET /api/freshness`): the experiments' tables, each arena's table (proposal 0079:
its rerun queues just the out-of-date rows, as options with no name), each robot's physics
results and its simulation player data. The Experiments tab's **Up to date?** card lists them (up to date,
out of date and why, *not tracked* for one saved before results recorded this, queued), with
**↻ Rerun now** on each and **↻ Rerun everything out of date** (queue and start; only what changed
is worked out again). Elsewhere: **⚠ N out of date** in the tab bar opens that card; an
out-of-date table has a banner and its changed rows marked; out-of-date physics cells have a
dashed outline (and an *out of date* tag in the Move library, whose move page has **↻ Recheck
this move**); an arena's ✎ dialog and the Stage dialog show a badge and ↻; **saving a robot or
an arena** offers to rerun the experiments it changes; and the simulation viewer, opened from a
results row, says whether the run it simulated still **matches the table** (✓ or ✗ with the
difference), and for its own data whether that's out of date. A hosted copy can't check (no
`serve.py`) and shows the results as saved.

**Your own robots and arenas** (the ✎ dialogs): **Keep** uses it and keeps it in this browser
(IndexedDB), so it's still there next time and listed as "yours"; **Open a file…** (or drop a
file onto the dialog) reads one from your device; **Download** saves it as a file; **Forget
mine** goes back to the project's own. **Save to the project** appears only when the app is
served by `serve.py` on this PC (it asks `GET /api/info`); a hosted copy (GitHub Pages or any
static site) can't write, says so, and keeps yours in the browser instead. In a private window
the browser may store nothing: the dialog says so, and **Download** is the way to keep them.

**Hosted (a static site, no `serve.py`):** everything works except saving to the project and
running and watching experiments (the tables still show), and the simulation player's data
for moves and the series videos (`player/data/` in the robot's folder, 21 MB, generated and kept
out of git) isn't there unless it's published with the site; the player says which command makes it. The project's
hosted copy is https://razor2000.github.io/Roost/ (proposal 0030): `.github/workflows/pages.yml` publishes it on
each push to `main`, with the player data made there. To try it the hosted way:
`.venv/Scripts/python.exe -m http.server 8780 --bind 127.0.0.1` from the repository, then
http://127.0.0.1:8780/Software/Control-Room/.

**First time with the real robot:** start on the **Connection** tab: *Identify* should say
"Mapping-Robot". If it doesn't, it lists what to check.

## Files

**How the tabs share the choices** (proposal 0075, Decision 0048): every choice more than one tab uses (the robot, its variant and summary, Sim or Real, whether the link is open, the Map page's arena, stage, run and look-around, the open tab) is in `js/state.js`, and only there. A tab reads `state.get()`, changes a choice with `state.set` and hears it with `state.on`; a menu showing a choice is a view of it (`pickerOf`); the pages in iframes get theirs through `js/bridge.js`. Listeners hear after the whole change, never when nothing changed. ALL OFF and the stop buttons never go through it, and things that happen (a file saved, a letter sent) stay events.

| File | What |
|---|---|
| `index.html` | The app's page: the header, the tabs and the edit dialogs (no script of its own) |
| `js/main.js` | Start-up: loads the modules below (plain ES modules, no build step; all type-checked by `npm run typecheck`) |
| `js/util.js` | Small helpers (`$`, `log`, `esc`; `pickerOf`, a menu as a view of a choice) |
| `js/state.js` | The choices the tabs share, in one place (proposal 0075, Decision 0048): the robot and its variant, the robot's summary (`/api/robot`), Sim or Real, whether the link is open, the Map page's arena, stage, run and look-around, the open tab. `state.get()` reads them (frozen), `state.set({...})` changes one or several, `state.on(name, fn)` hears a change; what's remembered after a reload is listed once in it. `test_state.mjs` tests it and fails if the old wiring (hidden pickers, fake `change` events, `robotchange` and the like) comes back |
| `js/bridge.js` | One way for the pages in iframes to get the choices they need: a page says `{roost: "ready"}`, the app sends `{roost: {...}}` then and on each change (the probe: its robot's wiring). Each page still reads its address first, so it works opened on its own |
| `js/python.js` | Pyodide: the mapping code and `app.py` running in the page; a mapping session |
| `js/link.js` | The link to the robot (Web Serial or the demo robot), commands, ALL OFF, and Control's link column |
| `js/control.js` | The Control tab's parts (Probe, Drive, Terminal), the part that fits what the robot runs, and the offer to switch |
| `js/probelink.js` | The probe frame sending and reading through the app's one link (messages `probeSend`, `probeReply`; proposal 0055) |
| `js/remote.js` | Control's Drive part (move buttons, what the robot says) and the Map tab (the map, exploring) |
| `js/gamepad.js` | Reading a gamepad and drawing it (proposal 0100): the direction from a d-pad, two axes or a hat, presses counted, a pad's card; the Gamepad tab (`gamepad-test.html`) and the Drive part use it; known pads' button names in `gamepads.json` |
| `js/paddrive.js` | A gamepad driving the robot on Drive: the defaults from its moves, ALL OFF's button acted on at once, a held direction again only after the robot's answer, nothing once the pad or the page is gone, armed only once its four directions and ALL OFF were seen (Hazard Log M5, M11); `test_gamepad.mjs` |
| `js/paddialog.js` | The Gamepad… dialog: a move per direction and button, ALL OFF's button, Reset; saved in the robot's gamepad file (`GET`/`POST /api/gamepad`), or this browser on the hosted copy |
| `js/library.js` | The Move library tab |
| `js/program.js` | The Program tab (`/api/programs`) |
| `js/firmware.js` | The Program tab's Firmware card and Control's recorded firmware, from the robot's `firmware.json` |
| `js/editors.js` | The edit dialogs: stages, robot profiles, arenas |
| `js/arena3d.js` | The arena in 3D and the fly-through |
| `js/store.js` | Your robots and arenas, kept in this browser (IndexedDB); whether this copy can save to the project |
| `js/fresh.js` | Whether the saved simulation results are up to date (`/api/freshness`), the tab bar's **⚠ N out of date**, and queueing them again |
| `js/tabs.js` | The tabs, in three groups (below) |
| `app.py` | The Python side: a mapping session (feed lines, next move, map picture, status) and the demo robot |
| `test_app.py` | Tests `app.py` on the PC: a whole demo mapping session, the stage tables, the profile and arena checks (the route too), custom stages, running Course 1 both ways, and `app.py` with only the files the browser gets (part of `Development/check_all.py`) |
| `test_serve.py` | Tests `serve.py`'s save: new and replaced files, the index, and that it refuses other folders, path tricks, other file types, `index.json`, broken JSON, and a `robot.json` whose profile is outside the repository; a robot's own profile and wiring saved where its `robot.json` says; the simulation player's recordings (part of `check_all.py`); and that `openapi.json` lists exactly the routes `serve.py` answers, and a live server answers as it says (400, 404, 405) |
| `sw.js`, `manifest.json` | Offline support and installing to a home screen; the icon is the Roost logo, [`../../Media/roost-logo.svg`](../../Media/roost-logo.svg) |
| `Start-Control-Room.bat`, `Start-Control-Room.command`, `start-control-room.sh`, `watch.py` | Start the server from a double-click (Windows, macOS; the `.sh` on Linux, PC-tested on Windows only); `watch.py` restarts `serve.py` when any `.py` under `Software/` or a robot's folder changes (checked once a second), and stops if the port is already taken |
| `serve.py` | The local server (this PC only): serves the repository read-only, and answers the pages through its API (`/api/...`, two route tables). The only writes: edited robots, arenas and wiring (`POST /api/save`, checked, into their folders only) and the player's recordings (`POST /api/player/save`, into `Media/Video/Simulation/` only); the experiments and programs routes go through their engines' checks |
| `openapi.json` | **The API's description** (OpenAPI 3.1): every route, what it takes and returns. Served at `/api/openapi.json`; plain JSON (no comments) so any OpenAPI tool reads it |
| `api.html`, `api.js` | The **API** tab: draws `openapi.json` as a reference, with *Try it* for the routes that only read (GET) |
| `key.js`, `test_key.mjs` | **A diagram's key**, laid out the same on every page (`DiagramKey.html(items)`: each mark small, beside what it means; its style `.diagram-key` in `shared.css`). Every drawing has one (`../../Development/Coding-Standards.md`, principle 7), each made beside the code that draws it, listing only the marks it has: the map (`rnmap/png.py`'s `key()`), the robot's wiring, the arena's plan and 3D view (`Arena3D.key`), the body drawing (`bodyKey` in `Robot-Probe/outlines.js`), the probe's demo robot, the camera's overlay, the Timeline's charts and cards, and the 3D robot model; the simulation player paints its into each frame so recordings keep it |
| `shared.css` | The colours and base styles shared by the app, the camera page, the model viewer, Experiments and Timeline |
| `timeline.html`, `timeline.js` | The **Timeline** tab: robot variants, the software's size by day, what happened and why (`../../Development/Timeline/`; edit `timeline.json` there to override) |
| `Start.html` | **The start page, opened straight from disk** (no server needed; bookmark it or make it the browser's start page): says which start file this system needs (Windows, macOS or Linux) and how to start it, with its full path to copy; what the browser can tell about this machine (cores, its graphics); and, once `serve.py` answers on port 8770 (it checks every 3 s by loading the Roost logo), the link to the Control Room and the Machine tab. A browser can't run the start file from a link, so it says where it is instead |
| `gamepad-test.html` | **The gamepad test** (proposal 0100): any USB gamepad, read by the browser's Gamepad API and drawn live: the stick (from a d-pad, the first two axes, or a POV hat on one axis) with each of eight directions marked once seen, each button by number with its presses, each axis, a log. One file, no server needed, sends nothing; not linked from the app yet. Not yet tried with a real pad (the Picade Player X: the maintainer) |
| `machine.html`, `machine.py` | The **Machine** tab: this PC's cores, processor, memory and NVIDIA graphics cards, and the experiments' speed (`GET /api/machine`; standard library only; also a browser start page) |
| `sitemap.html`, `sitemap.js`, `js/markdown.js`, `test_sitemap.mjs` | The **Site map** tab: `../../Product/Site-Map.md` drawn as a page, with the tabs from `index.html`'s tab bar as links; `markdown.js` is a small Markdown reader (headings, tables, lists, code, links; text escaped); the test (Node.js, part of `check_all.py`) checks the reader and that the doc and the app list the same tabs |
| `mission.html`, `mission.js` | The **Mission** tab: `../../Mission/README.md` drawn as a page |
| `glossary.html`, `glossary.js` | The **Glossary** tab: `../../Development/Glossary.md` drawn as a page, with a box to find a word (hides the rows without it, marks the matches) |
| `addrobot.html`, `js/addrobot.js` | **Add a robot** (proposal 0049): five steps, Kind (the examples and their variants, or `?from=<robot>&variant=` for a robot made from one by a body change), Body (the drawing it starts with, changed here: `js/bodyedit.js`; a **Front / Side** switch where the drawing has a side view; a part picked on the drawing or in the list, dragged to move it; its name, channel or port, what it hangs from, how it turns and *the other way*, its range, where it points, its length; **+ Add** a part hanging from the picked one, **Take off** with or keeping what hangs from it, **Mirror** a limb to the other side (names, drawing and roll/yaw turned round, channels moved by a number given); **a photo** of the robot drawn over (made smaller in the page, written into its folder at Create as `photo-front.jpg`, with a note that it's published); each part grey while it's the starting drawing's; kept unscaled, and sent with every length not typed scaled to its size), Controller, Size and weight, Check and create; each value grey while it's the example's, **Reset** to put it back; each change checked by `POST /api/addrobot?check=1` (nothing written), problems under their step; **Create** writes the folder (`Software/addrobot.py`) and opens its project page. The answers are kept in the browser until Create or *Start again*. On the hosted copy, step 5 gives `answers.json` to run on the PC. Opened from the Roost's ＋ box and a project page's *＋ New robot from this one*. With `?edit=<robot>&variant=<id>` (the ✎ dialog's *Change its drawing…*) it's only the drawing's editor, for a robot already here: its review (what's added, changed, taken off: `POST /api/body?whole=1&dry=1`) and **Accept and save**, checked as `check_all.py` checks it (its wiring and joint map must still agree). `test_addrobot_page.mjs`, `test_bodyedit.mjs` |
| `addaddon.html`, `js/addaddon.js` | **Add an add-on** (proposal 0112, step A1): the robot (`?robot=`), an add-on to start from (`GET /api/addaddon/starts`), a form for the common fields and the whole file as text, each change checked (`POST /api/addaddon?check=1`), **Create** (`POST /api/addaddon`). Without `serve.py` it says it needs the PC. Its pure parts tested by `test_addaddon_page.mjs` |
| `experiments.html`, `experiments.js` | The **Experiments** tab: what's scheduled, Start and Stop, progress, + New (the options, no name), the results a page at a time (`../Mapping/batch.py`; needs `serve.py`) |

## The robot side

The app talks to `Mapping-Robot.bas` (one letter per move; protocol in
`../Mapping/rnmap/protocol.py`). Two more programs could learn the same letters later:
- **`Routines.bas`**, so the app can start the easy and medium course routines. Today they
  start from the IR remote.
- **`Owner-Safe-Start.bas`.** It already understands the Hitec Bluetooth gamepad's one-byte
  codes (from the earlier Android plan):

  | Button | Code | Does |
  |---|---|---|
  | Up / Down | 69 / 66 | Walk forward / backward |
  | Left / Right | 68 / 67 | Step left / right |
  | L / R | 71 / 70 | Turn left / right |
  | A | 73 | Fire the dart (bow with no launcher) |
  | B | 74 | Load / unload (sit with no launcher) |
  | C | 72 | Sonar walking on/off |
  | D | 65 | Dart launcher fitted / not fitted |
  | Start | 75 | Sit + servos off / stand |

**Telemetry:** a short status line about once a second (battery, tilt, sensors) would let
the Drive part show live readings between moves. It isn't in the robot programs yet.

## Not covered

iPhones and Firefox have no Web Serial. On those, the demo robot, the simulation viewer, Film and the move
library work; the real robot needs Wi-Fi (the ESP32 head of the esp32 variant, with a WebSocket).

## The first tests (2026-11-14)

In Chrome, the demo robot mapped arena E in 143 moves (95 % covered, home within
8 cm), exactly as the same code does on the PC. No console errors; works at phone width.
`test_app.py` (the demo robot round Course 1 both ways, a quadcopter, the fly-through's runs, and that `app.py` loads with only the files the browser gets) and `test_serve.py` test its Python side and the server on the PC. The Connection tab and the stage,
robot and arena pages were tested with the demo robot (Identify, Ping 5 of 5, the raw
terminal; every profile and arena), with no console errors. The edit buttons and the
fuller move library were tested the same day: a custom stage driven by the demo robot, an
arena edited, checked, used and saved through `serve.py` (then removed), every move's frames;
no horizontal scroll at phone width.
