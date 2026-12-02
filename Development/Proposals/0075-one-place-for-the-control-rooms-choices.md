# 0075: One place for the Control Room's choices (a shared state module)

| | |
|---|---|
| **Status** | Done 2026-12-01 (accepted by the maintainer the same day; Decision [0048](../Decisions/0048-a-state-module-of-our-own.md)) |
| **Opened** | 2026-11-26 |
| **Robots** | Any (the Control Room's own code; nothing changes for a robot) |
| **Area** | Control Room: `Software/Control-Room/js/` |
| **Issue** | (none yet) |

## The problem

The Control Room's tabs share a handful of **choices**: the robot (and its variant), Sim or
Real, the arena, the demo robot's stage, the run and look-around. Today those live in four kinds
of places, and each tab finds out about a change its own way:

- **Hidden `<select>`s in `index.html` hold the state.** `robotSel`, `linkSel`, `arenaSel` and
  `stageSel` are named on 83 lines (2026-12-01: `linkSel` 23 lines
  in 9 files, `robotSel` 24 in 5, `stageSel` 26 in 6, `arenaSel` 10 in 5; 4, 12, 16 and 8 when this
  was written on 2026-11-26). The Roost chooses the robot by setting a hidden picker.
- **Fake `change` events keep them in step.** Thirteen places (2026-12-01) set a picker's value and then fire
  `dispatchEvent(new Event("change"))` (or call `onchange()`) so the code listening to it runs:
  Sim and Real are two buttons that set `linkSel` and pretend it was clicked (`js/main.js`,
  `js/project.js`, `js/editors.js`).
- **A mutable object beside them.** `chosen` in `js/util.js` holds the robot's profile and folder,
  and `js/project.js` writes the variant into it directly (`chosen.variant = …`), with a
  `variantchange` event fired separately.
- **Hand-made events for the rest:** `robotchange` (listened to in six modules), `variantchange`,
  `linkchange`, `stagesready`, `tabopen`, `stageschange`, `roostchange`, each named and fired by
  hand, so a new tab must know which ones to listen for.

Nothing is broken yet, but every new tab adds to this wiring, and the ways it fails are quiet: a
tab that reads a picker before the fake event has run, a variant set without its event, a choice
remembered in `localStorage` under one key and read under another. The next few proposals all add
tabs that depend on the robot and its link (0055 Control, 0056 ROS 2, 0050, 0051), so this is
the time to put the choices in one place, before those tabs are built.

## The idea

**One small module, `js/state.js`, holds the choices, and every tab reads them and hears about
changes the same way.** No framework and no build step (Decisions 0016, 0022): about a hundred
lines of plain, type-checked JavaScript, with no browser parts, so Node tests it.

```js
import { state } from "./state.js";

state.get().robot.folder            // read: what's chosen now
state.set({ link: "demo" });        // change: one or several choices at once
state.on("robot", r => redraw(r));  // hear: called with the new value whenever it changes
```

What it holds (each a value, replaced and never edited in place):

| Choice | Was | Remembered after a reload |
|---|---|---|
| `robot`: folder, name, profile, `robot.json`, probe, wiring | `chosen` in `js/util.js`, `robotSel` | Yes (today's rule) |
| `variant`: its id, name, part not chosen | written into `chosen` by `js/project.js`, `variantchange` | Per robot, as now |
| `link`: `"demo"` or `"serial"` (Sim or Real) | `linkSel` | Yes |
| `summary`: the robot's summary for its variant (`/api/robot`), fetched once when `robot` or `variant` changes | `S` in `js/project.js`; the Variants and Model tabs fetching it again | No (fetched again) |
| `connected`: whether the link is open | `linkchange` | No |
| `arena`, `stage`, `run`, `look` (the Map page's) | `arenaSel`, `stageSel`, `modeSel`, `lookSel` | Yes |
| `tab`: the open tab | `rcr.tab`, `tabopen` | Yes |

The rules, said once, in the module's opening comment:

1. **Only `set` changes a choice**, and a choice is a value: `set({robot: {...r}})`, never
   `state.get().robot.variant = x`. `get()` returns a frozen copy, so editing it in place fails
   loudly instead of quietly.
2. **Listeners hear after the whole change.** `set({robot, variant})` changes both, *then* calls
   the `robot` and `variant` listeners, so none of them sees a new robot with the old variant.
3. **Nothing is heard when nothing changed** (the same value as before), so a redraw can't set
   off a loop.
4. **What's remembered is listed in one place** (the table above), kept in `localStorage` through
   the existing `rcr.` helpers in `js/util.js`, read once at start-up.
5. **Things that happen are not choices.** A letter sent to the robot (`linksent`), a file saved
   on disk (`stageschange`, `roostchange`) are events, not state, and stay as they are; `state.js`
   holds only what's chosen now. (Whether they move later is an open question.)

**The pickers stay, as views.** The Map page's arena and stage menus still show and change the
choice: their `change` calls `state.set`, and a `state.on` puts the value back in the menu when it
changes elsewhere. The hidden ones (`robotSel`, `linkSel`) go: the Roost and the project page call
`state.set` instead. Nothing the person sees changes.

**A check keeps it this way.** `test_state.mjs` tests the module, and also reads every file in
`js/` and fails on the old patterns coming back: `robotchange`, `variantchange`, `linkchange`, a
fake `dispatchEvent(new Event("change"))`, or writing into `chosen`.

## Why it's worth it

- **New tabs are simpler and safer to add.** 0055's Control page, 0056's ROS 2 page and 0051's
  guided pages each need the robot, its variant and the link: with this they read three values
  and listen to three, the same way every other tab does.
- **It's the step before any bigger change.** If the Control Room ever does move to a framework
  (React, Preact) or a server pushing live state (telemetry, a ROS 2 bridge, 0032), the state is
  already in one place with one way in; the tabs are the only part to change.
- **It teaches** (0021): one module showing how an app shares state, small enough to read in one
  sitting, with `? How does this work` pointing to it.

## What it would change

- **Shared or a robot's?** Shared: the Control Room only. No robot's files change.
- **Files:** new `js/state.js` and `test_state.mjs` (added to `JS_TESTS` in
  `Development/check_all.py`); changed: `js/util.js` (`chosen` and `setRobot` go), `js/main.js`,
  `js/project.js`, `js/editors.js`, `js/link.js`, `js/remote.js`, `js/tabs.js`, `js/model.js`,
  `js/python.js`, `js/library.js`, `js/variants.js`, `index.html` (the hidden pickers go);
  `js/howto.js` (an entry for it); the Control Room's README (its Files table, and how its tabs
  share the choices). No new tab, page or dialog, so `Product/Site-Map.md` doesn't change.
- **Coding standards:** a line under "How every page behaves" (or the JavaScript section): *a
  choice more than one tab uses lives in `js/state.js`*.
- **Decisions:** keeps 0016 (no build step) and 0022 (served static files, nothing from
  outside). No library is added, so `THIRD-PARTY.md` doesn't change.
- **Safety:** none. ALL OFF and the stop buttons don't go through it: they stay wired directly,
  so a fault in the state code can never stop a stop.

## How we'd know it works

- **`test_state.mjs`** (Node, in `check_all.py`): set and get; listeners called once, after the
  whole change, and not when nothing changed; `get()` frozen; what's remembered written and read
  back (with `localStorage` missing, as in a private window); and the scan of `js/` for the old
  patterns.
- **`npm run typecheck`**: the state's shape is one JSDoc type, so a misspelt choice is an error.
- **PC-tested in the app's browser pane**, the same walk the README describes: the Roost, a
  robot, a variant and back, Sim and Real, the Map page's arena and stage, a reload keeping the
  choices, the Model tab following the link, with no console errors. Behaviour is meant to be
  unchanged, so `test_app.py` and the existing Node tests pass as they are.

## Other ways

- **Do nothing.** Works today; the cost grows with each tab, and the next four proposals add
  tabs.
- **A framework (React, Preact with `htm`, Lit).** Solves rendering as well as state, but React
  needs a build step (Decisions 0016, 0022), and even the no-build ones add a library and a way of
  writing pages that the whole app would then need to follow. The state problem comes first and
  is small; a rendering layer can be a later proposal, and it would sit on this module.
- **A ready-made store library** (Zustand, Redux, nanostores). Nanostores is under 1 kB and needs
  no build, but the module needed is about a hundred lines and the project prefers code that
  teaches over a dependency for something this small.
- **Keep the events, just name them in one file.** Tidies the names, but the state would still
  be in hidden pickers and a mutable object, which is the part that fails quietly.

## Open questions

All four answered by the maintainer on 2026-12-01 (Discussion); kept here with the answers.

- **The pages in iframes** *(answered: in this proposal, its last code step)* (the probe, the 3D model viewer, the camera, the simulation player)
  get the robot and link by `postMessage` today, each its own way. Should `state.js` also pass the
  choices they need to them (one bridge), in this proposal or a later one? It's the same problem,
  but those pages also open on their own and need to keep working without the app.
- **Files changed on disk** *(answered: they stay events)* (`stageschange`, `roostchange`): leave them as events (as proposed),
  or give the state a counter per kind of file that goes up on each save, so tabs listen to it
  the same way?
- **The project page's robot summary** *(answered: in the state)* (`S` in `js/project.js`, from `/api/robot`): stays that
  page's own, or goes in the state so the Variants and Model tabs stop fetching it again?
- **Is a decision record needed** *(answered: yes, written when it's accepted)* ("a small module of our own, not a store library or a
  framework")? Someone might want to reverse it later, so probably yes, written when it's
  accepted.

## The work

Proposed 2026-12-01 with the answers; each step leaves the app working, `test_state.mjs`'s scan
growing as each old pattern goes. Marks as in the proposals' README (*Settled* steps can go to
the settled-step agent once accepted).

1. [x] **The module and its test.** `js/state.js` (`get`, `set`, `on`; the rules above; what's
   remembered listed once, through the `rcr.` helpers) and `test_state.mjs` in `check_all.py`'s
   `JS_TESTS`: set and get, listeners once and after the whole change, none when nothing changed,
   `get()` frozen, remembered values with `localStorage` missing. Nothing uses it yet. *Settled.*
   Touches: `js/state.js`, `test_state.mjs`, `Development/check_all.py`. Done when: the test passes
   and `npm run typecheck` is clean.
2. [x] **The robot, its variant and its summary.** `chosen` and `setRobot` go from `js/util.js`;
   the Roost and the project page call `state.set`; `robotSel` goes from `index.html`;
   `robotchange` and `variantchange` listeners become `state.on("robot" | "variant")`; the summary
   fetched once into `summary`, and the Variants and Model tabs read it instead of fetching. The
   scan forbids `robotchange`, `variantchange` and writing into `chosen`. *Needs judgement* (eight
   files, the order things load in).
3. [x] **Sim and Real, and the connection.** `linkSel` goes; the Sim and Real buttons call
   `state.set({link})`; `linkchange` becomes `connected`. ALL OFF and the stop buttons stay wired
   directly. The scan forbids `linkchange` and `linkSel`. *Needs judgement* (the link code).
4. [x] **The Map page's pickers and the open tab.** The arena, stage, run and look menus become views
   (`change` calls `state.set`, `state.on` puts the value back); `tab` replaces `rcr.tab` and
   `tabopen`. The scan forbids a fake `dispatchEvent(new Event("change"))`. *Settled* once 2 and 3
   are in. Touches: `js/main.js`, `js/tabs.js`, `js/editors.js`, `index.html`, `test_state.mjs`.
   Done when: `test_app.py` and every Node test pass unchanged.
5. [x] **One bridge to the pages in iframes** (the maintainer's answer, 2026-12-01). `state.js` sends
   each embedded page the choices it says it needs (`robot`, `variant`, `link`) in one message
   shape, once when it says it's ready and again on each change; today's separate messages
   (`js/wiring.js`, `js/model.js`, the probe's `ready`) go through it. Each page still reads its
   URL (`?robot=`) first, so it keeps working opened on its own. *Needs judgement* (four pages,
   each tried embedded and alone).
6. [x] **Tried in the browser pane, then the docs.** The walk in "How we'd know it works"; the
   Control Room's README (Files, and how tabs share the choices), `js/howto.js`'s entry, the coding
   standards' line, Features, the decision record, the changelog, this proposal. *Needs judgement.*

**Done 2026-12-01, PC-tested.** Step 1 by the settled-step agent (`js/state.js`, `test_state.mjs`, in `check_all.py`). Step 2: `chosen`, `setRobot` and the hidden `robotSel` gone; `js/editors.js` `chooseRobot(file)` sets the robot; the summary fetched once by the project page (`robotSummary` in `js/project.js`) and read by the Variants and Model tabs. Step 3: `linkSel` and `linkchange` gone; Sim and Real set `link`, `setConnected` sets `connected`; the Move library's Send is called by `updateButtons` directly. Step 4: the Map page's menus are views (`pickerOf` in `js/util.js`); the open tab is `tab` (opening the tab already open goes through "" so its page draws again); the unused `setPicker` message went. Step 5: `js/bridge.js`; the probe says `{roost: "ready"}` and is sent its wiring that way. The model viewer, camera page and player still get their choices in their address and are opened again when they change, so they need no messages yet; the pose told to the model is a thing that happens (rule 5) and keeps its message. `test_state.mjs` forbids every old pattern. Step 6: tried in the app's browser pane: the RoboNova's project page, All variants, Model, Probe, Sim, the example car (Real off: a demo robot), the Map page's arena kept, the probe sent the car's wiring through the bridge, a reload back on the same robot, tab and arena, no errors from the app (Pyodide's CDN and the service worker can't be fetched in the pane). Not tried: Real with a robot connected, and a map run (Python wasn't reachable in the pane).

## Discussion

- 2026-11-26, Claude (asked by the maintainer): written after asking how close the Control Room
  is to needing a framework and a backend. The answer was: not yet, but its shared state is
  the first thing to fix, and fixing it doesn't need either.
- 2026-12-01, the maintainer, on the open questions: the iframe pages **in this proposal** (one
  bridge, step 5); files changed on disk **stay events**; the robot's summary **in the state**; a
  **decision record**, written when it's accepted. Claude recounted the problem against today's
  code (it has grown since 2026-11-26) and wrote **The work**.
