# 0106: The stage in Control: its to-do where the work is, the stop and the link tested and recorded

| | |
|---|---|
| **Status** | Done (accepted by the maintainer and built 2026-12-02, PC-tested on Sim; on the robot: the maintainer's) |
| **Opened** | 2026-12-02 |
| **Robots** | Any that talks back (the RoboNova first: stage 8 is its next on the real robot) |
| **Area** | Control Room: Control (`js/control.js`, `js/link.js`, `index.html`), the project page's stage (`js/project.js`); `Software/robots.py` (stage actions), `serve.py`; `Software/stages.json` |
| **Issue** | (none yet) |

## The problem

Stage 8, *Talks to the Control Room* (`Software/stages.json`), is the first time the Control Room
moves the robot. Its test asks for things the page doesn't help with:

- **Its to-do is on another page.** Its seven steps (upload the live probe; lay it down and try ALL
  OFF; every joint and sensor answers; its readings live, the round trip and dropouts over five
  minutes; the script again on the robot; drive for a minute; film) are listed on the robot's
  project page. The work is in Control. Going back and forth to see what's next is easy to get
  wrong with a hand near the switch.
- **"Try ALL OFF before anything else" leaves nothing behind.** It's a `none` action ("no page
  yet"): the stop is the first thing to prove, and nothing records that it was tried, how, or that
  every servo went limp.
- **"The round trip and any dropouts over five minutes recorded"** has no tool. Control has
  *Ping ×5* and a reply time; nothing runs for five minutes, counts what didn't come back, or keeps
  the numbers. Proposal [0073](0073-the-link-latency-drop-outs-range.md) (the link in simulation)
  will want exactly these numbers.

## The idea

**1. The stage's to-do in Control.** When the robot's current stage (its summary's `now`) has
actions that open Control (`probe`, `move` on `control:drive`, `readings`, and the stop below),
Control shows that stage's to-do above its work area, one row per action, in order:

```
Stage 8, Talks to the Control Room                                   3 of 7
 ✓ The live probe, made for its link, onto it                (Program ›)
 ✓ Lay it down, a hand near its switch: try ALL OFF          tried 14:02, all limp
 ▸ Connect, then every joint and sensor answers              (Probe, here)
   Its readings live; the round trip and dropouts, 5 minutes  [Start the link test]
   Matches its simulation's script again                      (Map ›)
   Drive for a minute on the mat                              (Drive, here)
   Film it                                                    (Film ›)
```

A row whose page is Control opens that part here; one elsewhere links to it. A row is ticked by
hand, or by what it records (the two below). The ticks are kept in this browser; the records go
in the variant's stage notes (`variants.json`, through `serve.py`), as the body sign-off writes
its own (`js/signoff.js`). **Nothing here marks a stage robot-tested:** that stays the
maintainer's done button on the project page, as now.

**2. The stop, tried and recorded.** A new action, `stop` ("Try ALL OFF"), in place of stage 8's
`none` row. With the link open, the row asks for the top bar's ALL OFF (or Esc) to be pressed, sees
it sent (the bytes and the time), then asks: *Did every servo go limp?* **Yes** records it;
**No** says to switch the robot off at its switch, and records that too:

```json
"talks": {"stop_tried": {"date": "2026-12-03 14:02", "how": "ALL OFF button", "sent": "the probe's all-off",
          "all_limp": true}}
```

The rows after it stay greyed until a *yes* is recorded (they can still be done by hand from
their parts: this only orders the list).

**3. The link test.** The `readings` row runs a five-minute test: every second, the link's own
no-op question (the letters dialect's `?`, the probe's identify; each dialect names one), timed,
with a live line of round trips and a count of those that didn't come back within a timeout.
At the end it records the numbers, and the person can stop it early (recorded as such):

```json
"talks": {"link_test": {"date": "2026-12-03 14:10", "minutes": 5, "sent": 300, "answered": 298,
          "round_trip_ms": {"median": 41, "p95": 88, "max": 230}, "dropouts": 2, "link": "Bluetooth module (Promi-ESD)"}}
```

**4. Readings by name** are proposal [0105](0105-the-probe-lists-the-variants-sensors.md)'s (the
side column's Readings show the variant's sensors by name, as the probe will).

## Why it's worth it

- The first session with the real robot is the riskiest: the list in front of you, the stop first
  and proved, and nothing to remember.
- The stop working is the one fact every later stage relies on; recorded with its date, it can be
  pointed to, and tried again when something changes (a new link, a new program).
- The link's numbers come from the robot, not a guess, and are ready for 0073.

## What it would change

- `Software/stages.json`: stage 8's `none` row becomes `stop`; `Software/robots.py`: the `stop`
  action kind (its page: Control) and what it records.
- `js/control.js`: the stage's to-do above the work area; `js/link.js`: the stop's record (ALL OFF
  sent, then the question) and the link test (its timer, its line, its numbers).
- `serve.py`: a route writing a stage's records into the variant's stage notes (or the one the
  body sign-off uses, widened).
- `Software/Links/dialects/*.js`: each dialect's no-op question for the link test.
- `js/project.js`: the project page's stage shows the same records.
- Docs: the Control Room's README, `Product/Features.md`, `Development/Glossary.md` (the stop
  tried, the link test), `Development/Hazard-Log.md` reviewed (the stop's test).

## How we'd know it works

- On Sim with the RoboNova: Control shows stage 8's seven rows; *Try ALL OFF* on the demo keeps
  a stop on the page (never written: the records are the robot's), the rows after it come alive; the link test on the demo runs (a shorter one in a test)
  and records its numbers; nothing marks the stage robot-tested.
- A test (`test_control.mjs` or the stage's own) for the to-do's order, what each row opens, and
  the records' format.
- On Real (the maintainer's): stage 8 done from Control alone, the stop and the link test
  recorded in the RoboNova's stage notes.

## Other ways

- **Leave the to-do on the project page, and link to it from Control.** Less work; the back and
  forth stays.
- **Record the stop by the ALL OFF button alone** (no question). It only proves the bytes went out,
  not that the servos let go: the person is the only one who can see that.

## Open questions

Answered by the maintainer on 2026-12-02.

1. **A stage with no Control rows** (most of them): show nothing in Control, or a line naming the
   stage and linking to its page? **A line naming it, with a link to it on the project page.**
2. **The stop's greying:** should the rows after the stop wait for its *yes* (as proposed), or only
   be marked? **They wait for the yes** (still doable from their own parts: it orders the list).
3. **The link test's pace and timeout:** a question a second and 1 s to answer, or the link's own
   (a slower Bluetooth link may need longer)? **A question a second;** each waits as long as
   *Identify* does (3 s on a real link) before it counts as a dropout.
4. **Where the records go:** the variant's stage notes (as proposed), or a file of their own per
   session (with the film, `film`'s session)? **The variant's stage notes.**

## The work

Accepted by the maintainer on 2026-12-02 ("add them in", with 0105), built on `fix/probe`.

- [x] **1. The records in the stage notes:** `Software/robots.py` allows a note's `stop` and `link` (checked:
  their fields and types), `serve.py` a route writing one into the variant's notes (`POST /api/stage-record`),
  tests in `Software/test_robots.py` and `Software/Control-Room/test_serve.py`. *Needs judgement.*
- [x] **2. The `stop` action:** `Software/robots.py`'s action kinds, stage 8's `none` row in
  `Software/stages.json`. *Settled.* Touches: those two files. Done when: `check_all.py` passes and stage 8's
  second action is `stop`.
- [x] **3. The to-do in Control:** `js/stagetodo.js` (the rows, free of the page: `test_stagetodo.mjs`) and
  `js/control.js` (drawn above the work area; a line and a link for a stage with no Control rows). *Needs judgement.*
- [x] **4. Try ALL OFF:** `js/link.js` says when ALL OFF went out; the row asks *Did every servo go limp?* and
  records the answer. *Needs judgement.*
- [x] **5. The link test:** `js/link.js`, five minutes of *Identify* a second, its line and numbers, recorded;
  the probe let go of the link for it and given it back after. *Needs judgement.*
- [x] **6. The project page shows the records** (`js/project.js`). *Needs judgement.*
- [x] **Done:** `Product/Features.md`, the Control Room's README, `Development/Glossary.md`, the Hazard Log
  reviewed (M5 already asks for ALL OFF tried first; nothing changed), the changelog (2026-12-02).

## Discussion

- 2026-12-02: built: on Sim the stop and the link test run on the demo robot and are kept on the page only, never
  written into the robot's notes (a demo's numbers would be a false record).
- 2026-12-02: accepted by the maintainer with 0105, open questions answered (above), to build on `fix/probe`.
- 2026-12-02: from the maintainer's question, getting Control ready for the real robot: items 2 to
  4 of the suggestions (the stage's to-do, the stop recorded, the link test); item 5 (readings by
  name) went into 0105; items 1 and 6 (the mapping session off on Real until stage 8; one
  scrollbar) were built straight away (changelog, 2026-12-02).
- 2026-12-02: proposal [0107](0107-get-it-working-over-the-link.md) (Discussing) would change this: for a robot that talks back, stages 2 and 3 done over the link, stage 2 marking itself. Nothing here changes until it's accepted.
- 2026-12-03: proposal [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) would change this: the link test moved to stage 2, straight after *Try ALL OFF*, and the stop timed in mid-move at stage 8. Nothing here changes until it's accepted.
