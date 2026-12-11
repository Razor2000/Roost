# Site map

Every page of the **Robot Control Room** and how they link, then where the project's docs are.
What each tab does in detail: [`../Software/Control-Room/README.md`](../Software/Control-Room/README.md).
This page is also the Control Room's **Site map** tab, where every tab name opens that tab.

## The Control Room

**Address:** http://127.0.0.1:8770/ once `serve.py` is running (`Start-Control-Room.bat`,
`.command` or `.sh`). The project's pages open from their name after `#`
(`.../Software/Control-Room/index.html#timeline`), a robot's from its folder
(`index.html#robot/Humanoid/RoboNova1`, its project page; `.../RoboNova1/map`, one of its pages). A
hosted copy (a static site, no `serve.py`) has every page, but can't save to the project, run
experiments or reach a robot (Real is off there).

```mermaid
flowchart TB
  start["Start.html<br/>(opened from disk)"] --> app
  subgraph app["index.html: the app"]
    direction TB
    bar["Top bar: logo (GitHub) · ⌂ the Roost · the project's pages<br/>Sim | Real · Connect · ALL OFF · Machine · API · Gamepad · ? How does this work"]
    home["home<br/>(the Roost: a box per robot)"]
    subgraph project["The project's pages (beside the logo)"]
      mission
      timeline
      sitemap["sitemap<br/>(Site map: this page)"]
      glossary
      experiments
    end
    subgraph pc["On the right (beside How does this work)"]
      machine
      api
      gamepad
    end
    subgraph robotpages["Under a robot (#robot/Kind/Name)"]
      robot["robot<br/>(its name: its project page, variants, the track, each step's actions)"]
      robot -- "All variants ›" --> variants["variants<br/>(the family tree: change, make main, take out; no tab of its own)"]
      robot --> control["control<br/>(the link and readings; Probe, Drive, Terminal)"]
      robot --> program
      robot --> map["map<br/>(the arena and simulated sensors chosen here)"]
      robot --> library["library<br/>(Move library)"]
      robot --> checks["checks<br/>(its checks: what fails and what it holds back)"]
      robot -- "Film this step" --> film["film<br/>(only while open)"]
      simulate["simulate<br/>(only while open)"]
    end
  end
  home -- "a robot's box" --> robot
  home -- "a box's ✗ mark" --> checks
  home -.-> homePage["home.html<br/>(the hosted copy's front page)"]
  control -.-> probePage["Robot-Probe/probe.html"]
  control -- "See it in 3D ›" --> model
  film -.-> camera["Robot-Camera/camera.html"]
  film -.-> player["Simulation/player/sim-player.html"]
  library -- "▶ Simulate" --> simulate
  experiments -- "▶ a result" --> simulate
  simulate -.-> urdf
  machine -.-> machinePage["machine.html"]
```

In the diagram, solid boxes are tabs, and a dotted line is a page shown inside a tab, which also opens on
its own (on the Site map tab, the tabs are drawn in their two bars instead, from the app's).

### The tabs

The tab's name (for `#name`) is in brackets.

| Bar | Tab | What's on it | Needs |
|---|---|---|---|
| The project | **The Roost** (`home`) | The ⌂ beside the logo. Every robot as a box (a small logo, where its main variant is now, how many variants), wrapping to the width; an empty box (＋ Add a robot) that lists what's here and not in the Roost: robots taken out (Put it back), folders with no robot.json yet, each kind and its demo robot; the demo robots in a row at the bottom; a robot taken out of the Roost (`roost.json`) isn't shown; where everything is (`home.html`, `home.json`). A box opens the robot's project page. Opens by itself the first time; after that the app opens where it was | |
| The project | **Mission** (`mission`) | What the project is for, drawn from [`Mission/README.md`](../Mission/README.md) (`mission.html`) | |
| The project | **Timeline** (`timeline`) | Variants, the software's size by day, what happened and why | |
| The project | **Site map** (`sitemap`) | This page: the tabs in their bars (drawn from the app's), the pages and dialogs, where the docs are | |
| The project | **Glossary** (`glossary`) | What the project calls things, drawn from [`Development/Glossary.md`](../Development/Glossary.md), with a box to find a word (`glossary.html?q=arena` opens with one found) | |
| The project | **Experiments** (`experiments`) | The queue, ▶ Start, + New (the options, no name), + Move check (by variant), + Everything, Results (arena, physics: by variant, in pages), Up to date? | `serve.py` to run |
| On the right | **Machine** (`machine`) | This PC and the experiments' speed | `serve.py` |
| On the right | **API** (`api`) | Every `serve.py` route, with *Try it* for the read-only ones | `serve.py` to try |
| On the right | **Gamepad** (`gamepad`) | Checks a USB gamepad's stick and buttons before it drives a robot: the stick in eight directions, each button with a count of presses, each axis, a log; sends nothing (`gamepad-test.html`; also *Test a gamepad ›* in Control's Drive part) | A gamepad plugged in |
| Under a robot | **The robot's name** (`robot`) | The robot's project page (`js/project.js`, proposal 0047): its variants (**✎** changes this one; **＋ New variant from this one**: its add-ons ticked, each one's settings, *Check* says what it redoes, *Save*; **Take out** of the Roost, nothing deleted; **All variants ›**; *Take it out of the Roost* for the robot, proposal 0052), what it's fitted with and what it redoes; the 15 stages in their phases with this variant's status, now ringed, the next steps; one step open: its test, how this robot does it, its **actions** in order (each opening its page), **▶ Sim** and **▶ Real**, **🎥 Film this step**, its status (worked out, Decision 0056) and **✎** (how it's done, its note, a run record) | `serve.py` for each variant's full status, the ✎ and new variants (the hosted copy shows the main variant's own notes) |
| Under a robot | **Variants** (no tab: *All variants ›* on its project page, `#robot/<Kind>/<Name>/variants`) | Its variants as a family tree (`js/variants.js`, proposal 0052): each under the one it was made from, what it adds, what it redoes, where it is now, how many stages it's robot-tested on itself; **Open**, **✎**, **★** make main, **＋** a new one from it, **Take out**; below, those out of the Roost with **Put back** | `serve.py` for the buttons (the hosted copy shows the tree) |
| Under a robot | **Control** (`control`) | One page to talk to the robot and see it answer (proposal 0055; the old `connection`, `probe` and `remote` addresses open it on that part). A side column always in view: the link (port and baud, Connect, the dot, what the robot runs, the reply time), the readings, and the last 5 lines in from any part. The work area has **Probe** (the probe: find and jog servos and sensors, with *See it in 3D ›* to the Model tab's Live view; on Real it sends through the page's one link), **Drive** (a button per move, *? Sensor*, *Scan*) and **Terminal** (every line sent and received, Identify, Ping ×5, letters to send). It opens on the part that fits what the robot runs and offers (never forces) another when that changes; only the part shown takes keys | Chrome or Edge (Web Serial) for a real robot; a gamepad on its Drive part, with the **Gamepad…** dialog (`js/paddialog.js`, proposal 0100: a move per direction and button, ALL OFF's button, saved in the robot's gamepad file) |
| Under a robot | **Program** (`program`) | The robot's programs, their settings and checks; Firmware below | `serve.py` for the programs |
| Under a robot | **Map** (`map`) | The arena and the demo robot's simulated sensors (the only place they're chosen), the map, Start exploring / ■ Stop, one move, mode, look-around | Connect; a robot that maps |
| Under a robot | **Move library** (`library`) | Every move, its page with every frame, the variant picker, Send, ▶ Simulate | Connect to Send |
| Under a robot | **Checks** (`checks`) | Its checks (proposal 0099, `Software/checks.py`): each, passed, failed (and why) or not run yet, a variant's own where it runs once per variant; since when it fails and the change since its last pass (the files in its folder, or what was saved); what it holds back (stages, moves mapping leaves out, out-of-date results, programs); **Run the fast ones**, **Queue** a slow one (it runs at the Experiments tab's Start), **Rerun** for out-of-date results (queued too). The fast ones run on opening, after a save and when a file in its folder changes. The project page shows their summary beside the stages; the Roost marks a robot's box when one fails (the mark opens this tab) | |
| Under a robot | **Model** (`model`) | Always shown, in the Simulation tab's place (proposal 0054; the old name `simulate` still opens it). **Live** (the default): the robot drawn as well as it can be (its URDF in 3D, else its body drawing as a stick figure with dials, else its kind's outline), moved as it's told on the link and by the probe, what it reads back solid, the told and read lines under it; a key under the body drawing saying what each mark is; **Sim readiness**: the steps to good simulations, each ready, documented (measured by hand or from a document), a guess, missing, optional or not built yet, each opening the page that does it; **Measure…** (or **Check measurements…** once none is a guess) under Its size and Its weight opens the **Measure** dialog (proposal 0059): every length and the weight on one page, coloured by where each came from, what to measure and where (ringed on the drawing), a box for each, then a review and **Accept**. **Playing**: the simulation viewer, for a move, a set or a run opened from the Move library, Experiments or an arena's ✎ dialog, with *← Back to live* | |
| Under a robot | **Film** (`film`) | Camera (opened from a step's **Film this step**, saying which robot, variant and stage, with its session); Simulation videos (the player); shown from then until its × | A camera for Camera |

Away from a robot (the Roost, the project's pages) the robot bar and its controls hide; ALL OFF stays while connected.

### The dialogs (the ✎ buttons)

| ✎ | Shows | From it |
|---|---|---|
| **Simulated sensors** (on the Map page) | The demo robot's sensor fit chosen (one of the robot's variants, by name, run from its add-ons) and its variants in a table; the sensor, heading and position-fix tables | |
| **Robot** | The profile, its moves and variants; **Wiring** (the robot drawn, channels and ports); **Stages** (its main variant's notes on each shared stage: how it does it, its program, a note, a run record (status, date, what happened); its status is worked out from them; Save writes them into its `variant.json` and README.md's robot table) | Use in this session, Keep, Open a file…, Download, Save to the project |
| **Measure** (Measure… under a Sim readiness step on Model) | Every length and the weight on one page, each row coloured by where its value came from (a guess, measured, from a document, with a key); a left and right pair as one row (*⇋ both sides*, taken as mirrors) unless *Sides differ*; the row picked says what to measure, from which shaft to which, ringed on the body drawing; a new value and how it was got; the same part on other variants' drawings | Review and Accept: written into the body drawings |
| **Arena** | The arena to scale, in 3D with **▶ Fly through**, its results, **Watch a run here** | ✎ Edit the route; the same buttons as Robot; *Show the table* opens Experiments |

### Pages that also open on their own

| Page | What | Opened from |
|---|---|---|
| [`Start.html`](../Software/Control-Room/Start.html) | The start page, straight from disk: how to start the server on this system, then a link into the app | A bookmark, or the browser's start page |
| [`machine.html`](../Software/Control-Room/machine.html) | Machine, as a browser start page | The Machine tab |
| [`gamepad-test.html`](../Software/Control-Room/gamepad-test.html) | **Gamepad test**: any USB gamepad shown live (its stick in eight directions, each button with a count of presses, each axis, a log); sends nothing | The Gamepad tab; Control's Drive part, *Test a gamepad ›* |
| [`Robot-Probe/probe.html`](../Software/Control-Room/Robot-Probe/probe.html) | The probe | Control, Probe part |
| [`Robot-Camera/camera.html`](../Software/Control-Room/Robot-Camera/camera.html) | The camera with robot tracking | Film, Camera |
| [`urdf-viewer.html`](../Software/Simulation/urdf/urdf-viewer.html) | The 3D model, and the simulation viewer (`?physics=<move>&variant=<variant>`) | Model (Live, Playing), Move library |
| [`sim-player.html`](../Software/Simulation/player/sim-player.html) | The simulation player, *Record to file*, *Record all* | Film, the Move library's set buttons |
| [`addrobot.html`](../Software/Control-Room/addrobot.html) | **Add a robot** (proposal 0049): five steps (Kind, Body: the drawing changed there, Controller, Size and weight, Check and create), each value grey while it's the example's; each change checked by `serve.py` (nothing written); **Create** writes the folder and opens its project page; on the hosted copy, **Download answers.json** | The Roost's ＋ box (*＋ Start a new robot*, each kind's *Start from this kind*); a project page's *＋ New robot from this one* (a body change). With `?edit=`: a robot's drawing changed and saved, from the ✎ dialog's *Change its drawing…* |
| [`addaddon.html`](../Software/Control-Room/addaddon.html) | **Add an add-on** (proposal 0112, step A1): pick the robot and an add-on to start from (a generic one or any robot's own), change its name, id, part, type, weight, power, ports, what the robot must have, mounts, what it gives and its folder, the whole `addon.json` beside the form, either changing the other; each change checked by `serve.py` (nothing written), with what fitting it changes; **Create** writes `Addons/<Folder>/addon.json` and a README into the robot's folder. On the hosted copy it says it needs the PC (step A5) | The variant dialog's *＋ A new add-on…* (`?robot=` picks the robot) |
| [`experiments.html`](../Software/Control-Room/experiments.html), [`timeline.html`](../Software/Control-Room/timeline.html), [`api.html`](../Software/Control-Room/api.html), [`sitemap.html`](../Software/Control-Room/sitemap.html), [`glossary.html`](../Software/Control-Room/glossary.html) | The Project tabs | Their tabs |

Every page has **? How does this work** (hidden when shown inside the app).

### The API

`serve.py` answers the pages under `/api/...`: Server, Machine, Experiments, Results, Programs,
Simulation, Files. The one description is [`openapi.json`](../Software/Control-Room/openapi.json)
(also at `/api/openapi.json`); the API tab draws it.

## The docs

| To find… | Go to |
|---|---|
| What the project is, and the robots | [`../README.md`](../README.md) |
| The plan and the series | [`../Mission/`](../Mission/README.md) |
| Each robot | Its folder, `<Kind>/<Name>/README.md`: [`../Humanoid/RoboNova1/`](../Humanoid/RoboNova1/README.md), [`../Arm/Moveo/`](../Arm/Moveo/README.md), [`../Arm/Thor/`](../Arm/Thor/README.md), [`../Car/Tamiya-Baja-King/`](../Car/Tamiya-Baja-King/README.md), [`../Hexapod/Spider/`](../Hexapod/Spider/README.md), [`../Flying/`](../Flying/README.md) |
| The shared engines | [`../Software/`](../Software/README.md) |
| What it does | [`Features.md`](Features.md) |
| What's next | [`../NEXT-STEPS.md`](../NEXT-STEPS.md) (the software), and each robot's `Proposals/` (its own) |
| What changed | [`../CHANGELOG.md`](../CHANGELOG.md) |
| Ideas being discussed | [`../Development/Proposals/`](../Development/Proposals/README.md) (the software's; it links to each robot's) |
| Why it is the way it is | [`../Development/Decisions/`](../Development/Decisions/README.md) |
| How to change it | [`../CONTRIBUTING.md`](../CONTRIBUTING.md), [`../Development/`](../Development/README.md) |
| What the words mean | [`../Development/Glossary.md`](../Development/Glossary.md) (the Control Room's Glossary tab) |
| Safety | [`../Development/Hazard-Log.md`](../Development/Hazard-Log.md) |
