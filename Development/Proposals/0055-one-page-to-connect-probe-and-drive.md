# 0055: One page to connect, probe and drive the robot

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-12-01; steps 1 to 7 done the same day, PC-tested; step 8 is the maintainer's) |
| **Opened** | 2026-11-24 |
| **Robots** | Any (the RoboNova first: it has both a probe program and a mapping program) |
| **Area** | Control Room: the Connect, Probe and Direct control pages under a robot |
| **Issue** | (none yet) |

## The problem

Three of a robot's pages are really one job, *talk to the robot and see it answer*, split over
three tabs ([`../../Product/Site-Map.md`](../../Product/Site-Map.md)):

- **Connect** (`connection`): port and baud, Connect, Identify, Ping ×5, the raw terminal.
- **Probe** (`probe`): `Robot-Probe/probe.html` in a frame, with **its own** driver menu, baud,
  Connect and Disconnect, and the 3D model as a second view.
- **Direct control** (`remote`): a button per move, the robot's readings, every line it sends.

What that costs today:

- **Two connections for one robot.** The probe opens its own serial port, so the page says
  *disconnect above first*. Someone new connects on Connect, goes to Probe, and the port is busy.
- **Which page works depends on the program on the robot**, and nothing says so where it matters:
  Direct control needs `Mapping-Robot.bas`, the probe needs `Probe.bas`. Identify knows which one
  is there, but its answer is on the Connect page.
- **Bring-up hops between tabs:** Connect → Probe → back to Connect to check a reply → Direct
  control to try a move. The stage actions (0047: `connect`, `probe`, `move`, `readings`) open
  three pages for what is one sitting with the robot.
- **The same lines are shown twice:** the raw terminal (Connect) and *What the robot says*
  (Direct control) are both "every line it sends", in two places with two looks.

## The idea

**One page, *Control*** (`#robot/<Kind>/<Name>/control`), in place of the three, laid out as
**C** below (the maintainer's choice, 2026-11-24): a side column on the left, the work area on the
right. It has three parts:

1. **The link and the readings**, always in view in the side column: port (or the demo robot under
   Sim), baud, Connect, a dot, and once connected **what the robot runs** (Identify's answer, asked
   by itself on connecting) and the reply time; below that the robot's readings (battery, tilt, the
   sensors, the selected channel) and the last line in. They never scroll away while you jog or
   drive.
2. **The work area**, with **Probe | Drive | Terminal** across its top. It opens on the part that
   fits **what the program on the robot can do**:
   - `Mapping-Robot.bas` (or any program with moves): **Drive**: the move pad, the robot's moves,
     *? Sensor*, *Scan*, and the readings (distance, battery, tilt, state, pose).
   - `Probe.bas` (or an SSC-32, a Maestro): **Probe**: find the channels, jog each one, the live
     video, the drawing.
   - Nothing connected, or a program it doesn't know: **Terminal**, with what to check (today's
     advice under Identify).

   The part that doesn't fit the program shows dimmed, its tab saying what it needs:
   *"Drive (needs Mapping-Robot.bas)"*, and inside it *"Upload it (Program ›)"*. The page never
   uploads by itself.
3. **The terminal**, the third part: one place for every line sent (blue) and received, the raw
   bytes or as read, with a box to send letters. It replaces both the raw terminal and Direct
   control's log; the side column's *last line in* shows the newest line from any part.

**ALL OFF stays in the top bar**, where it is today, on every page.

**One link, shared.** The probe frame stops opening its own port inside the Control Room: it asks
the app's link to send and read for it (it already talks to the app by `postMessage` for the
wiring). Opened on its own, `probe.html` keeps its own Connect as now. With 0041, "what the robot
runs" becomes the link's **dialect** (letters v1 for the mapping program, the probe's commands,
SSC-32, Maestro), and the work area picks its part from the dialect.

**The 3D model** (Probe's second view today) moves to the robot's Simulation page (0054), which
already shows the robot moved as it's told on its link. Control can link to it: *See it in 3D ›*.

**Old addresses still work:** `#…/connection`, `#…/probe` and `#…/remote` open Control with that
part shown (`control?show=probe`), so bookmarks, the stage actions and the docs' links keep
working while they're changed.

### Three ways to lay it out (C chosen)

**A. Link strip, work area, terminal underneath.** Everything about the link in
one line, the work area as big as it can be, the terminal folded until wanted. On a phone the strip
wraps and the terminal folds by default.

```
⌂ › RoboNova-1 (stock) › Control                                   [Sim | Real]  [ALL OFF]
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ ● Connected  COM7 · 4800 baud   Runs: Mapping-Robot.bas   reply 38 ms   ↑212 B ↓1.4 kB  ✎ │
└──────────────────────────────────────────────────────────────────────────────────────────┘
 [ Drive ]  Probe (needs Probe.bas: Upload it ›)
┌──────────────────────────────────────────┐ ┌───────────────────────────────────────────┐
│ Moves (the keys work too)                │ │ What the robot says                       │
│            [ ▲ forward ]                 │ │  dist 412   battery 7.9 V   tilt 0        │
│ [ ◄ left ] [ ■ stand  ] [ right ► ]      │ │  state ready   moves 14   pose (1.2,0.4)  │
│            [ ▼ back   ]                  │ │                                           │
│ [wave] [bow] [sit] [get up] …            │ │  See it in 3D ›                           │
│ [? Sensor] [Scan]                        │ │                                           │
└──────────────────────────────────────────┘ └───────────────────────────────────────────┘
┌ Terminal ▾ ──────────────────────────────────────────────────────────────────────────────┐
│ > W          < OK W 412                                                                  │
│ > R          < R 412 398 377 …                                       [hex] [Clear]       │
│ [ letters to send…                                          ] [+CR LF] [Send]            │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

**B. Three steps down one page.** The order of bring-up: *1 Connect*, *2 Probe*, *3 Drive*, each a
card that folds to a one-line summary once done (✓ Connected, Mapping-Robot.bas, 38 ms). Clearest
the first time, and it matches the stages' actions; longer to scroll once you know the robot, and
the step you can't do (Probe with the mapping program on) sits in the way.

```
⌂ › RoboNova-1 (stock) › Control
┌ 1  Connect ✓  COM7 · 4800 · Mapping-Robot.bas · 38 ms ────────────────────── [open ▸] ┐
└───────────────────────────────────────────────────────────────────────────────────────┘
┌ 2  Probe   needs Probe.bas on the robot (now: Mapping-Robot.bas) ─ [Upload it ›] [▸] ┐
└───────────────────────────────────────────────────────────────────────────────────────┘
┌ 3  Drive ▾ ───────────────────────────────────────────────────────────────────────────┐
│  [ ▲ ]                      dist 412 · battery 7.9 V · tilt 0 · state ready            │
│ [◄][■][►]   [wave] [bow] [sit] [get up] …   [? Sensor] [Scan]                         │
│  [ ▼ ]                                                                                 │
└───────────────────────────────────────────────────────────────────────────────────────┘
┌ Terminal ▸  last in: R 412 398 377 …  ──────────────────────────────────────────────── ┐
└───────────────────────────────────────────────────────────────────────────────────────┘
```

**C. A side column with the link and the readings** (chosen). The link, what the robot runs and its readings
always in view down the left; the right is the work area with **Probe | Drive | Terminal** across
its top. Good on a wide screen (the readings never scroll away while jogging); on a phone the
column goes on top and it becomes A. It keeps three tabs, just inside one page.

```
⌂ › RoboNova-1 (stock) › Control
┌───────────────────────┐ ┌────────────────────────────────────────────────────────────────┐
│ ● Connected           │ │ [ Probe ]   Drive   Terminal                                   │
│ COM7 · 4800 baud      │ ├────────────────────────────────────────────────────────────────┤
│ Runs: Probe.bas       │ │ ┌ live video ────────────────┐  Channels                      │
│ reply 41 ms           │ │ │                            │   0 ● right shoulder   [−][+]  │
│ [Disconnect]          │ │ │      (the robot, filmed)   │   1 ● right elbow      [−][+]  │
│───────────────────────│ │ │                            │   2 ○ (nothing found)          │
│ Readings              │ │ └────────────────────────────┘   …                            │
│  battery 7.9 V        │ │ [Find servos] [Read sensors] [Snapshot]   step: [5 ▾]          │
│  tilt 0               │ │                                                                │
│  A/D 3: 512           │ │ Drawing: click where it moved ▸                                │
│───────────────────────│ │                                                                │
│ Last in: P 1 87       │ │                                                                │
└───────────────────────┘ └────────────────────────────────────────────────────────────────┘
```

**Chosen: C** (the maintainer, 2026-11-24). The readings and the link stay in sight while jogging
in the probe, which A scrolls away and B folds; the work area still opens on the part that fits
what the robot runs. A was the first suggestion (fewest clicks once you know the robot); B is
kept in mind for the first time with a robot, as the order of the stage actions.

## Why it's worth it

- Switch on (stage 1, *Switch on*, renamed from Bring-up by 0061: connect → probe → film) and the stages that drive the robot happen on
  one page, with one connection and nothing to disconnect between them.
- "Why don't the buttons do anything?" is answered where the buttons are: what the robot runs, and
  what this part needs instead.
- One terminal, so every line the robot sends is in one place whatever you're doing; handy for
  0051's command tester, which would grow out of it.
- Three tabs fewer under each robot (Connect, Probe, Direct control become Control).

## What it would change

- **Shared or a robot's?** All shared (`Software/Control-Room/`). What each program can do comes
  from the robot's `robot.json` and its programs (`probe`, the moves), as now; nothing is
  hard-coded per robot.
- `index.html`: the `connection`, `probe` and `remote` sections become one `control` section.
- `js/link.js`: the one link, with a way for the probe frame to send and read through it.
- `Robot-Probe/probe.html`: a *link from the Control Room* driver (`postMessage` to the app),
  used when it's in the frame; its own Connect stays for when it's opened alone.
- `js/remote.js`: the move pad and readings go into the work area; its log becomes the terminal.
- `js/tabs.js`: `ROBOT_TABS`, the old names opening Control with a part shown, `showProbe()`.
- `js/project.js` and `Software/stages.json`'s action pages: `connect`, `probe`, `move` and
  `readings` open Control (with `show=`).
- The 3D model view goes to the Simulation page (0054); until that's built, Control keeps it as a
  third choice in the switch.
- `Product/Site-Map.md` (the tabs table and the diagram; `test_sitemap.mjs` checks it against
  `index.html`), `Product/Features.md`, `Development/Glossary.md` (Connect, Probe and Direct control
  as parts of Control; "the probe" stays the page), the Control Room's `README.md`, and
  `Robot-Probe/README.md`.
- Decisions: none reversed. 0034 (a page per robot, its function pages under it) still holds; this
  only has fewer of them.
- **Safety:** no new hardware. Moving controls are put together, not added: the jog stays in small
  steps, ALL OFF stays in the top bar on every page, and the probe's *robot held or on a stand*
  note stays on its part. Check `../Hazard-Log.md` for any line that names the old tabs.

## How we'd know it works

- PC-tested: `test_sitemap.mjs` (the new tab, the old names gone from the doc); a test that the old
  addresses open Control with the right part; the probe frame's moves going through the app's link
  (the demo robot under Sim: jog a channel on Control, the reply in the terminal, no second port).
- In the app's browser pane: Sim, Connect, Drive a move, switch to Probe (the demo robot answers
  both), and the phone width.
- Robot-tested only when the maintainer has run it with the RoboNova: connect once, Identify says
  `Mapping-Robot.bas`, Drive works; upload `Probe.bas` (Program), Control now shows Probe without
  reconnecting.

## Other ways

- **Do nothing.** Three tabs work; the cost is the double connection and the hopping.
- **Only fix the double connection** (the probe uses the app's link, the tabs stay). The most
  useful single piece, and step 1 below either way, but the "which page works" question stays.
- **Connect into the top bar** (its Connect button opens a small panel with port, baud and
  Identify), Probe and Direct control stay. Saves one tab, but the terminal needs a home and the
  panel would hide the page you're working on.
- **Layouts A and B** (drawn above): A puts the link in one strip and the terminal underneath, B
  the three parts as steps down the page. Not chosen: in both, the readings scroll or fold away
  while jogging.

## Since it was written (2026-12-01)

- **0041 is built:** a link has a **dialect** (`Software/Links/dialects/`: letters, the probe, SSC-32,
  Maestro, G-code), so *what the robot runs* is the link's dialect, and the work area picks its part
  from it, as planned.
- **0075 is built:** the choices are in `js/state.js` (`link`, `connected`), and the pages in iframes
  get theirs through `js/bridge.js`. The probe's sends and replies are things that happen, not
  choices, so they get their own pair of messages (step 1), beside the bridge.
- **0054's Model tab is built** (in progress): its **Live** view shows the robot moved as it's told on
  its link, so the 3D model leaves the Probe part now (answered below).
- **0080's D5** changes the side column: it offers only the variant's live ports by name, or *Listen*
  (beeps) or *Watch* (the LCD) for a variant with none (the RoboNova's Current now). Control is built
  first with today's port and baud; D5 then changes the column.
- **0100** (Discussing) puts a gamepad beside the move pad, in the Drive part.

## Open questions

All but one answered by the maintainer, 2026-12-01 (Discussion); kept here with the answers.

- *(Answered: offer, one click.)* **Should the work area switch by itself** when Identify says the program changed, or only offer
  to (*"The robot now runs Probe.bas: show Probe?"*)?
- *(Answered: only the part shown takes keys; Esc, ALL OFF, works everywhere.)* **The keys:** the move pad's keys and the probe's jog keys overlap. Only the shown part takes
  keys, or different keys for each?
- *(Answered: the side column shows the last 5 lines in, from any part.)* **The terminal while probing:** with C it's a tab of its own, so the probe's replies are only in
  the side column's *last line in*. Enough, or a few lines of it under the probe?
- *(Left to the RoboNova: its own proposal if wanted.)* **Probe and the mapping program as one program** on the RoboNova, so nothing needs uploading
  to switch? That's the robot's question (its program memory), for its own proposal if wanted.
- *(Answered: the Model tab, now; Control links to it.)* **The 3D model:** wait for 0054, or keep it in Control's switch until then?

## The work

Written 2026-12-01 with the maintainer's answers; marks as in the proposals' README. Each step
leaves the app working. Moving controls are moved, not added: review `../Hazard-Log.md` before
step 2 (the jog and the move pad on one page; ALL OFF and Esc unchanged).

1. [x] **One link for the probe.** Inside the Control Room, `probe.html` gets a *Control Room link*
   driver: it sends `{probeSend: ...}` to the app and reads `{probeReply: ...}` back (things that
   happen, so beside `js/bridge.js`, not in it), and the app's link (`js/link.js`) sends and reads
   for it, so there's no second port. Opened alone, the probe keeps its own drivers and Connect.
   *Needs judgement* (the message format; what the probe's drivers need from a link).
2. [x] **The Control page, layout C.** One `control` section in place of `connection`, `probe` and
   `remote`: the side column (the link: port, baud, Connect, the dot, *what it runs* from the
   dialect and the reply time; the readings; the **last 5 lines in**), and the work area with
   **Probe | Drive | Terminal**, opening on the part the dialect fits, the other dimmed saying what
   it needs (*Upload it (Program ›)*). When Identify finds another program, the column **offers**
   the part that fits, one click; it never switches by itself. **Only the part shown takes keys**;
   Esc stays ALL OFF everywhere. The phone width puts the column on top. *Needs judgement* (the
   design's details).
3. [x] **One terminal.** The raw terminal and Direct control's log become the Terminal part: every
   line sent (blue) and received, raw or as read, a box to send letters. *Needs judgement.*
4. [x] **The 3D model to the Model tab.** The Probe part loses its 3D view; *See it in 3D ›* opens
   the Model tab's Live view. *Settled once step 2 is in.* Touches: `index.html`, `js/tabs.js`.
   Done when: `check_all.py` passes and the link opens Model on Live.
5. [x] **Old addresses and the stage actions** open Control with a part shown (`control?show=`).
   *Settled once step 2 is in.* Touches: `js/tabs.js`, `js/project.js`, `Software/stages.json`'s
   action pages. Done when: `check_all.py` passes and a test of the old addresses passes.
6. [x] **Tried in the browser pane:** Sim, Connect, a move on Drive, Probe answering through the
   app's link (the demo robot), the terminal, the offer, the keys, the phone width. *Needs judgement.*
7. [x] **The docs:** Site map, Features, Glossary, the READMEs (the Control Room's,
   `Robot-Probe/`), the hazard log's tab names, the changelog. *Settled once step 2 is in.* Done
   when: `check_all.py` passes (`test_sitemap.mjs` among it).
**Done 2026-12-01, PC-tested** (steps 4, 5 and 7 by the settled-step agent, checked against their done-tests). Step 1: `js/probelink.js` (`test_probelink.mjs`, 14): the probe on Real (`?link=app`) uses `AppSerial` in `probe.html`, sending `{probeSend}` and reading `{probeReply}`; while it has the link, the app's ALL OFF and Esc send its controller's own all-off (from `/api/command`) straight down the link, never the mapping stop letter. Steps 2 and 3: one `control` section in `index.html`, `js/control.js` (the parts, opening on what the robot runs, the offer, the keys, the last 5 lines in); the Terminal shows the bytes or the lines as read. Step 4: the 3D view gone from the Probe part, *See it in 3D ›* opens the Model tab on Live. Step 5: actions' pages `control` or `control:<part>` (`partOf` in `js/tabs.js`; `test_tabs.mjs`, 18); the old names still open Control on their part. Step 6, in the browser pane under Sim: `#…/remote` opened Control on Drive, Connect, a move from the pad, the last 5 lines in, the Terminal both ways, a move key ignored on Terminal and sent on Drive, Probe, `#…/probe` opened on Probe, *See it in 3D ›*, the project page's *Open Control's Probe*, the phone width (no sideways scroll), no errors from the app. Not tried: Real (the probe through the app's link, and its ALL OFF) needs the robot: step 8.

8. [ ] **Try it with the RoboNova:** both programs, one connection. *The maintainer's.*

## Discussion

- 2026-11-24, Claude (asked by the maintainer): written with three layouts; A suggested.
- 2026-11-24, Claude: the three layouts drawn in the Control Room's colours, on a design canvas
  kept by the maintainer (not in the repository; private until they share it):
  https://claude.ai/artifact/U8ECA3ne9BvPDDiajofU7D. A is shown with `Mapping-Robot.bas` on the
  robot (Drive live), C with `Probe.bas` (Probe live).
- 2026-11-24, the maintainer: go with layout C, and call it Control. (The text above is changed to
  match; the proposal stays Discussing until the maintainer marks it Accepted.)
- 2026-12-01, the maintainer, on the open questions: the work area **offers** to switch (one
  click), never by itself; **only the part shown takes keys**; the side column shows the **last 5
  lines in**; the **3D model goes to the Model tab** now. The one program for probe and mapping is
  left to the RoboNova. Claude added what's been built since (0041, 0075, 0054, 0080's D5, 0100) and
  wrote **The work**.
