# 0047: The Roost, and a page per robot

| | |
|---|---|
| **Status** | Done (Decision [0034](../Decisions/0034-the-roost-and-a-page-per-robot.md); `CHANGELOG.md` 2026-11-21; PC-tested) |
| **Opened** | 2026-11-21 |
| **Robots** | Any |
| **Area** | Control Room: Home, the top bar, every robot tab, Film |
| **Issue** | (none yet) |

Goes with [0048](0048-variants-from-add-ons.md) (variants built from configurable add-ons, and
fewer stages), which settles what a robot, a variant and a stage are; this one settles the pages.
**Replaces [0045](0045-robot-and-stage-first.md)** (robot and stage first): 0045's
real/simulated switch and "an example is always simulated" carry over; its robot and stage pickers
in the top bar don't. Changes [0037](0037-home-page.md) (Home) and [0046](0046-a-simulation-for-every-stage.md)
(where each stage's simulation is started from).

## The problem

The Control Room is laid out around the top bar's pickers (robot, link, arena, stage), with the
same tabs for everything: someone picks a robot and a stage, then hunts through the tabs for what
that stage needs. Nothing shows **one robot's whole project** in one place: where it is, what's
next, and what to do for each step. The project's own pages (Experiments, Timeline, Site map, ...)
sit in the tab bar beside the robot's, the arena picker is on every page though only the Map uses
it, and filming is a tab of its own rather than part of the step being filmed.

## The idea

Three levels: **the Roost** (every robot), **a robot's project page** (one robot, one variant),
and **its function pages** (Connect, Probe, ...) under it.

### The top bar

```
[logo] [⌂] Experiments · Timeline · Machine · API · Site map · Glossary        [Sim | Real]  ALL OFF  ?
```

- **The logo** links to the project on GitHub (once published, [0030](0030-publish-and-host.md)).
- **⌂** goes back to the Roost (Home).
- **The project's links** (today's Project tabs) sit beside the logo, out of the robot's way.
- **No robot picker and no stage picker:** the robot is chosen in the Roost, the stage on its
  project page. Switching robot is going home and picking another box.
- **A Sim | Real switch** (0045's), for the robot whose page is open: Sim is the demo robot,
  Real the serial link (Bluetooth LE or Wi-Fi later, [0027](0027-ble-or-wifi-link.md)), with
  Home's safety note. **A demo robot is always Sim:** Real is shown off, saying it has no robot
  to plug in. **On the hosted copy** Real is shown off for every robot, saying to download Roost
  and run it on your PC to connect one. So is a variant with a generic add-on whose part isn't
  chosen yet (0048). On the Roost and the project's pages the switch is hidden.
- **No arena picker:** the arena is chosen on the Map page, the only place that needs one.

### The Roost (Home)

The robots as **nest boxes in rows and columns**, a small logo (the kind's, `<Kind>/logo.svg`, or
the robot's own) and the basics in each:

```
┌───────────────┬───────────────┬───────────────┬───────────────┐
│ [humanoid]    │ [arm]         │ [arm]         │ [car]         │
│ RoboNova-1    │ Moveo         │ Thor          │ Baja King     │
│ stage 7 of 15 │ stage 1       │ stage 1       │ not started   │
│ 3 variants    │ 1 variant     │ 1 variant     │ 1 variant     │
├───────────────┼───────────────┼───────────────┴───────────────┘
│ [spider]      │      +        │
│ Spider        │  an empty box │
│ not started   │  Add a robot  │
╞═══════════════╧═══════════════╧═══ Demo robots ═══════════════╕
│ [humanoid] Example humanoid │ [car] … │ [spider] … │ [quad] … │
└─────────────────────────────┴─────────┴────────────┴──────────┘
```

- Each box: logo, name, where its main variant is **now** (its first stage not robot-tested),
  how many variants, and a dot for its status word. Click it: its project page.
- **The boxes wrap to the screen's width** (one column on a phone), the empty box last, the demo
  row below.
- **The empty box** adds a robot: [0002](0002-add-a-robot-step-by-step.md)'s steps, starting
  with its kind and name.
- **The demo robots** sit in a row of their own at the bottom, smaller, labelled as demos.
- Below the Roost, as today: the mission in a line, and where everything is.

### A robot's project page (`#robot/Humanoid/RoboNova1`, or `…/<variant>`)

- **Its name, logo, and variant picker**, with **+ New variant from this one** (0048: a copy of
  this variant with add-ons added, removed or reconfigured).
- **The track:** the phases and their stages (0048's simplified list) with this variant's status
  on each, **now** marked, and **the next steps** after it in order.
- **Each step** (a stage, opened from the track; now's is open) shows:
  - its test, in words for any robot, and this robot's note on how it does it;
  - **its actions, in order**, each a button that opens the function page it needs, set up for
    it. For example *Zero*: "Connect" → "Upload Zero-Check.bas" → "Film it to confirm";
    *Use it, map*: "Connect" → "Let the Control Room run it" (the Map page, mode map);
  - **Sim and Real buttons** on every step: run its actions on the demo robot or on the robot.
    For a demo robot only Sim. Sim is [0046](0046-a-simulation-for-every-stage.md)'s simulation of
    that stage (or its labelled film until there is one);
  - **🎥 Film this step:** opens the camera page with this robot, variant and stage's session
    ready (`Mission/sessions.json`), replacing the Film tab;
  - its status word and date, changed behind a **✎** on the step (a small editor with Save, so
    nothing is marked by a stray click; today's ✎ Stages dialog moves onto the page).
- The robot's other links: its folder's README, its proposals, its wiring.

### Function pages, under a robot

Today's robot tabs become pages under the robot's project page, reached from a step's actions
or from a small row of links on the project page: **Connect** (today's Connection), **Probe**,
**Direct control**, **Program**, **Map** (with its arena picker), **Move library**, and
**Simulation** while something is open. They're only reached under a robot (a demo robot for
someone just browsing moves), never from the top bar. Their address carries the robot (`#robot/Arm/Thor/probe`),
so a link opens the right robot. A breadcrumb shows where you are: ⌂ › RoboNova-1 (stock) › Probe.

**Removed:** the Film tab (filming starts from a step), the top bar's robot, stage, link and arena
pickers, the ✎ Robot, Stage and Arena dialogs as separate dialogs (their content moves onto the
project page and the Map page).

### Actions as data

A stage's actions are data beside it in `Software/stages.json` (shared: "connect", "upload a
program", "film to confirm", "the Control Room runs it", each naming the page it opens), and a
robot's stage notes fill in its own (which program, which move). A new robot or stage changes a
file, not code.

**The format (a draft to check).** Each stage in `Software/stages.json` gains a list of actions,
in order; `{…}` is filled from the variant's stage notes:

```jsonc
{"key": "zero", "name": "Zero", "test": "…",
 "actions": [
   {"do": "connect"},
   {"do": "upload", "program": "{program}", "say": "Upload the zero check"},
   {"do": "film", "say": "Film it to confirm"}
 ]}
```

and the robot's notes for that stage (per variant, 0048) say what fills it:

```jsonc
"zero": {"program": "Zero-Check.bas", "status": "robot-tested", "date": "2026-11-14"}
```

**The kinds of action** (`"do"`), each opening one page set up for it:

| `do` | Opens | Set up with | In Sim | In Real |
|---|---|---|---|---|
| `connect` | Connect | the robot's link | the demo robot connects | the serial link, with the safety note |
| `probe` | Probe | which servos and sensors to expect (the variant's add-ons) | the demo robot answers | the robot answers |
| `upload` | Program | a program (`program`) | a simulated download, the model running it | roboBASIC's download, or the robot's own tool |
| `move` | Move library or Direct control | a move, dance or routine (`move`) | the physics plays it | sent to the robot |
| `run` | Map | a mode (`route`, `map`, `find`) and the arena chosen there | the simulator runs it | the robot runs it, the Control Room driving |
| `readings` | Direct control | which readings (voltage, current) | the simulated readings | the robot's readings |
| `check` | the Simulation page or the Move library | a PC check (`balance`, `compare`, `limits`) | runs on the PC | runs on the PC, on the robot's recorded run |
| `film` | the camera page | the session (`Mission/sessions.json`) for this robot, variant and stage | records the simulation (the player) | the camera, with tracking |

An action with nothing to fill for this variant (no program named yet) shows greyed with what's
missing; an action a page can't do yet links its proposal.

**Each stage's actions** (shared; the robot's notes fill in the names):

| Stage | Actions |
|---|---|
| Bring-up | connect → probe → film |
| Its language | connect → upload `{program}` → film |
| Power | connect → upload `{program}` (a hold-and-move test) → readings → film |
| Zero | connect → upload `{program}` → film |
| Calibrate | connect → upload `{program}` → check `compare` (and correct the model) → film |
| Its moves | connect → move (each in the library, in turn) → check `balance` → film |
| Matches its simulation | run `{script}` in Sim → the same on Real → check `compare` → film (needs both: its Sim and Real buttons are one each half) |
| Dance | connect → move `{dance}` → film |
| Route | connect → run `route` → film |
| Map | connect → run `map` → film |
| Find | connect → run `find` → film |
| Finds its limits | connect → move (step by step, Direct control) → check `limits` (written down) → film |
| Advanced moves | connect → move `{move}` → check `balance` → film |
| Handles things | connect → move `{routine}` → film |
| ROS 2 | (no page yet: [0032](0032-ros2-jazzy.md)) → film |

**Sim and Real** run the same list: Sim against the demo robot, Real against the robot with its
safety note first. Film is always last, so every step can end on film; it's offered, not required.

## Why it's worth it

It puts the mission in front: pick your robot, see where it is and what to do next, and do it,
real or simulated, with filming one click from the step. The project's own pages stop competing
with the robot's. Anyone can open a demo robot and walk the whole track in Sim.

## What it would change

- **Shared or a robot's?** All in `Software/Control-Room/` (the pages, `js/choices.js`,
  `home.html`, `home.json`, the router) and `Software/stages.json` (the actions). Each robot's
  notes add its own actions' details (its stage notes, through `robot.json`).
- **Pages:** Home becomes the Roost; a new project page per robot; the robot tabs move under it;
  the Film tab goes; the Project tabs become top-bar links. `Product/Site-Map.md` and
  `Product/Features.md` are rewritten for it, and the Control Room README.
- **Addresses change:** `#map` becomes `#robot/<Kind>/<Name>/map`. Old `#tab` addresses open the
  last robot's page, so bookmarks still land somewhere.
- **Decisions to read first:** 0007 (the Control Room), 0022 (pages served, not one file), 0028
  (its name and folder), 0032 (the stages), 0025 (simulator keys).
- **Safety:** no new hardware. Real keeps Home's safety note and ALL OFF on every page; a step
  past where the variant is warns on Real (0045's rule).

## The work

- [x] The top bar: the logo, ⌂ and the project's pages beside it; Sim | Real, Connect, ALL OFF for the robot open; no robot, stage or arena picker
- [x] The Roost (`home.html`, `home.js`): a box per robot, wrapping; the empty box; the demo robots at the bottom; the mission in a line; where everything is
- [x] A project page per robot (`js/project.js`; `serve.py` `/api/robot`): variants and ＋ New variant (`/api/variant`, `/api/robot/addons`), the track, the next steps, each step's actions, Sim and Real, Film this step, the status behind a ✎
- [x] Each stage's actions in `Software/stages.json`, filled from the variant's notes (`robots.py` `fill_actions`, checked by `action_problems`); the RoboNova's programs named in its stock variant's notes
- [x] The robot's pages under it, their address carrying the robot (`#robot/<Kind>/<Name>/<page>`); old `#tab` addresses still open
- [x] The arena and the demo robot's simulated sensors only on the Map page; Film opened from a step (the camera page picks the stage's session)
- [x] Tests (`test_home.mjs`, `test_serve.py`, `test_sitemap.mjs`), the Site map, Features, the Control Room README, the Glossary; PC-tested in the browser pane

## How we'd know it works

- `test_home.mjs`: the Roost shows every robot once, demo robots only in the bottom row, and the
  empty box; every stage has at least one action, each opening a page that exists; a demo robot
  never offers Real; old `#tab` addresses still open a page.
- PC-tested in the browser pane: Roost → RoboNova → now's step → each action in Sim, and Real
  showing its safety note; a demo robot's whole track in Sim; at phone width too.

## Other ways

- **0045 as written** (robot and stage pickers first in the top bar): keeps one set of tabs for
  everything, and the stage is still something you pick rather than somewhere you are.
- **Keep Film as a tab as well:** two ways in; the step knows the session, the tab doesn't.

## Open questions

- None left (2026-11-21).

## Discussion

- 2026-11-21, the maintainer: project links beside the logo (the logo to GitHub) and a home
  button; a Roost of small boxes with an empty one to add a robot, demo robots at the bottom; a
  project page per robot with where it is and its next steps, function pages under it, each step a
  list of actions with Sim and Real buttons; no quick robot change in the header but a quick
  Sim/Real switch (never Real for a demo); the arena only on the Map page; the Film tab replaced by
  a link to film a given step.
- 2026-11-21, the maintainer answered: the Roost's boxes wrap to the width; the Move library and
  Simulation only under a robot; a step's status changed behind a ✎; on the hosted copy Real is
  shown off with the reason.
- 2026-11-21, the maintainer checked the drafts: the actions' format and every stage's list as
  drafted; Film last on every stage, offered but not required for robot-tested.
- 2026-11-21, the maintainer: Accepted, with 0048; 0045 is replaced. Decision 0034.
- 2026-11-21: built (PC-tested in the browser pane: the Roost, the RoboNova's page and its variants, an action opening Program, Film this step picking the Zero session, a demo robot never Real, a new variant checked).
