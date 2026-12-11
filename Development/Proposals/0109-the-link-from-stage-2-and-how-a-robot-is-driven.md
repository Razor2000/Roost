# 0109: The link from stage 2 for every robot, and how a robot is driven (stored moves, targets, streamed)

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-12-11: "Accept 0109 with those answers"); [Decision 0058](../Decisions/0058-a-link-from-stage-2.md) |
| **Opened** | 2026-12-03 |
| **Robots** | Any |
| **Area** | The stages (`Software/stages.json`, `Software/robots.py`); the links (`Software/Links/`); Control Room: Control and its Drive part, the project page; each robot's `variants.json` notes |
| **Issue** | (none yet) |

## The problem

Two things, from the maintainer (2026-12-03).

**1. The link is tested at stage 8, and relied on from stage 2.** Since proposal
[0107](0107-get-it-working-over-the-link.md), a robot that talks back does stages 2 to 4 over its
link: the stop, the probe, the power ramp, the zero pose. The link's own test (five minutes of
round trips and dropouts, proposal 0106)
is still at stage 8, *Talks to the Control Room*, after six stages have used it. The ramp switches
on every servo over a link nobody has yet timed.

And every stage that uses the link keeps a second to-do list for a robot that can't talk back
(`actions_without`: stages 2, 3, 4, 15 and 16), with programs and pages behind it that are written
or planned and used by no robot on the bench: the show-me probe (RoboNova
[0076](../../Humanoid/RoboNova1/Proposals/0076-show-me-probe.md)), a native power ramp
([0077](../../Humanoid/RoboNova1/Proposals/0077-power-ramp.md)), listening for beeps and reading
the LCD from the video ([0080](0080-the-controller-and-how-it-talks.md)'s group F, with a download).

**2. "Talks back" says nothing about how the robot is driven.** The RoboNova's programs loop
waiting for a command, play a whole move from their own memory, and answer when it's done; each
command waits about 2 s to be read (0107, A4c). Other controllers take a joint target at a time,
or a stream of targets many times a second, with the move kept on the PC. The software knows a
link's transport and dialect, but not which of these a dialect gives, so:

- Control's Drive offers the same things whatever the robot can do;
- nothing says how long the stop can take to be heard, which differs a great deal between them;
- stage 8's test (*Drive works for a minute on the mat*) is the same words for a robot that can
  only be told *walk forward* and one that could be posed live.

## The idea

### A. Every robot has a link from stage 2

**Yes, assume it; deal with a robot that can't when one comes up.** Every robot here either has a
link or isn't at stage 2 yet:

| Robot | Its link |
|---|---|
| The RoboNova (Current; gyros-head) | The Bluetooth module on ERX/ETX |
| The Moveo and Thor arms | USB, G-code |
| The Baja King | None today (an RC receiver); its ESP32 (USB, Wi-Fi) is designed, and is what puts it on the computer |
| The spider | Controller not chosen |
| The RoboNova's Stock | None: the one variant that would be held (open question 2) |
| The demo robots | All talk back |

A controller with no link at all is rare, and the answer for one is nearly always a cheap add-on
(a USB-TTL lead). This is the project's own rule, *generalise later*: the no-link path was built
ahead of a robot that needs it.

So:

- **Stage 1, Switch on, needs no link** (as now).
- **Stage 2 is where the link is proved,** and it gains the link test. Its list becomes: the
  program onto it; *Try ALL OFF*; **the link test** (five minutes: the round trip and any
  dropouts, recorded as now, the record moving from stage 8's notes to stage 2's); Find servos;
  the layout; the nudge; the sensors; film. The link test comes straight after the stop and before
  anything moves, with every servo off: a link that drops is found before the nudge and the ramp
  rely on it.
- **One list a stage.** `actions_without` goes from stages 2, 3, 4, 15 and 16, and
  `"needs": "talks_back"` from stage 8, Map, Find and Runs in ROS 2: from stage 2 on, every stage
  assumes the link stage 2 proved.
- **A variant with no link is held at stage 2,** not greyed: the stage says *needs a link* and
  what would give it one (its controller's empty port and the add-ons that fill it, from
  `robots.py`'s `talks()` and `links()`, which already work this out). Greying would be wrong
  here: a greyed stage is left out of the count and never holds up the next one.
- **Talks back stays worked out** (never typed), and becomes what stage 2 asks for rather than
  what picks between two lists.
- **What stops being built or kept up:** the show-me probe, the native power ramp, the
  microphone and LCD reading (0080's group F and its *signs only* builds), and the Stock builds
  of the stage programs. Parked, not deleted: what would bring them back is a real robot that
  can't be given a link.

### B. How a robot is driven: three ways, named

A link carries commands; **what a command can be** depends on the program on the robot, so it's
the dialect's to say (the dialect is already each program's, 0080). Three ways, by where the move
is kept and who keeps time:

| How it's driven | The move is kept | The PC sends | It waits for an answer | The stop is heard | Today |
|---|---|---|---|---|---|
| **Stored moves** | On the robot, in its program | A move's name (a letter) | Yes, *done*, after the whole move | When the program next looks: between moves, or where a move checks | The letters (`Mapping-Robot.bas`, the Baja King's sketch) |
| **Targets** | On the PC | One step at a time: a joint's or a group's target, a G-code line; the robot does the motion to it | Yes, after each step | Between steps (or at once, where the firmware has an immediate stop, as Grbl's `!`) | The probe's dialect (`Get-It-Working.bas`: about 2 s a command), G-code, the SSC-32 and the Maestro as used now |
| **Streamed** | On the PC | Every joint's target (or a speed), many times a second, at a steady rate | No | At once, and the robot must stop by itself if the stream goes quiet | None yet (an ESP32's own firmware, a flight controller's setpoints, ROS 2) |

**The move is what everything above the link speaks.** The mapper, Drive, a dance, a stage's
script all ask for *this move, tell me when it's done*, as the letters do now. Each dialect meets
that in its own way:

- *stored moves*: it sends the name and waits (today's code, unchanged);
- *targets* and *streamed*: a **move player on the PC** plays the library's move down the link,
  step by step or at the stream's rate, and says *done*.

So no engine above the link changes for a new kind of controller, and the RoboNova's way isn't a
special case: it's one of three. What only some ways can do is **offered only there**:

| | Stored moves | Targets | Streamed |
|---|---|---|---|
| Moves it can be told | Those in its program | Any in the library ([0028](0028-send-any-move-live.md) becomes this) | Any in the library |
| Jog or pose one joint | Only if the program has a command for it | Yes | Yes, live |
| Drive with a stick | A held direction, sent again after each *done* ([0100](0100-a-gamepad-on-direct-control.md)) | The same | In proportion, continuously |
| Its joints read back | When it reports | After each step | Continuously |
| A slow link costs | A wait before each move starts | A pause between steps | The move itself goes wrong |

**Each dialect says which it gives,** with the facts the pages and the stages need: how it's
driven; when the stop is heard (`"between moves"`, `"between steps"`, `"at once"`); for
*streamed*, its rate and what the robot does when the stream goes quiet. A sketch, in the dialect's
file and so in the generated `links.json`:

```jsonc
"letters": {"drives": "stored", "stop": "between moves"},
"probe":   {"drives": "targets", "stop": "between steps"},
"gcode":   {"drives": "targets", "stop": "at once"}
```

Control shows it beside the link (*Stored moves: the stop is heard between moves*), and Drive
offers what that way can do.

**Streamed isn't built yet** (generalise later): no real robot here is driven that way today. The
names, each dialect's line and the tests below are written now so the first one (most likely the
Baja King's ESP32, or the RoboNova's ESP32 head) fits without another change to the stages.

### C. Stage 8 becomes the driving test

With the link test at stage 2, stage 8 keeps the script read back and Drive, and gains the test of
*how it's driven*. No stage is added, dropped or renumbered: there are still 18.

| | |
|---|---|
| **Name** | **Driven from the Control Room** (in place of *Talks to the Control Room*) |
| **Test** | Driven from the Control Room the way its program allows (stored moves, targets or streamed). How long from a command to the move starting, and to its answer, recorded. **ALL OFF sent in the middle of a move: how long until every servo is limp, recorded.** Streamed only: the rate it keeps, and the stream stopped on purpose (it stops by itself, and how soon). Matches its simulation's script run again with its joints read back (within its kind's `joint_deg`). Drive works for a minute on the mat |
| **Records** | `drive`: how it's driven, the two times, the stop's time in mid-move, and for streamed the rate and the quiet-stream stop |

The stop in mid-move is the number that matters most, and it isn't measured anywhere today: stage
2's *Try ALL OFF* is tried with nothing moving.

## Why it's worth it

- The link is proved before anything relies on it, and once.
- One to-do list a stage: less to build, test and explain, and the unbuilt work for robots that
  can't talk back (two programs, a microphone listener, a text-reading download) isn't needed.
- The stop's real reach in time is known and written down for each robot.
- A robot with a faster controller gets the things it can do (any move, live posing) without the
  mapper or the stages knowing the difference; the RoboNova keeps working exactly as it does.
- It's the step before ROS 2: *Runs in ROS 2* (stage 18) is a streamed robot by another name.

## What it would change

- **Shared or a robot's?** Shared: the stages, the dialects' lines, the move player when the
  first *targets* robot plays a library move (the arms, 0025), Control's pages. A robot's: its
  variants' notes, and which of its programs are still made (the RoboNova's part would be a
  proposal in its folder: Stock, 0076, 0077, the Stock builds).
- `Software/stages.json`: stage 2's list (the `readings` row), no `actions_without`, no
  `"needs": "talks_back"`; stage 8's name, test and rows (a new action kind, `drive`, and its
  record). `Software/robots.py`: a variant with no link held at stage 2; the `link` record on
  stage 2, the `drive` record; `fill_actions` without the second list. `Software/addons.py`'s
  `stages_for`: what a changed link redoes (open question 4).
- `Software/Links/dialects/*`: each one's `drives` and `stop`; `make_links.py`, `links.json`
  (generated); `Software/Links/README.md`.
- Control Room: `js/stagetodo.js`, `js/control.js` (the link's line; Drive by how it's driven),
  `js/link.js` (the stop timed in mid-move), `js/project.js`.
- Each robot's `variants.json`: stage 8's `link` records move to stage 2's notes; notes for a
  variant with no link.
- **Earlier choices it changes** (each gets a dated line; nothing in them changes until this is
  accepted):
  - 0095: stage 8 optional, greyed with no link; a link
    change redoes stage 8 alone.
  - 0061 and [0107](0107-get-it-working-over-the-link.md):
    the second list for a robot that doesn't talk back.
  - 0106: the link test's stage.
  - [0080](0080-the-controller-and-how-it-talks.md): *signs only* as a way to do a stage (its
    group F and the beeps and LCD builds); the ports and *how it talks* stay.
  - Decisions to read first: 0033 (the stages), 0042 (a stage passes when its Sim readiness
    does), 0054 (get it working over the link).
  A decision record goes with it when it's accepted: it's a trade-off someone might reverse (a
  robot with no link).
- `Development/Glossary.md`: **how it's driven**, **stored moves**, **targets**, **streamed**,
  **move player**; *Talks back* and stage 8's rows changed. Not "live" (taken: *how it talks*)
  and not "real time".
- **Safety** (`../Hazard-Log.md`, the maintainer's review): the stop's reach. With stored moves
  ALL OFF isn't heard until the program looks, so the switch stays the stop in mid-move, and the
  page must say so. A streamed robot must stop by itself when the stream goes quiet (a dropped
  link otherwise leaves it at its last target, or moving). Stage 8's mid-move stop is done on the
  mat, a hand near the switch.
- Nothing from anyone else.

## How we'd know it works

- **PC-tested:** `test_robots.py` (one list a stage; a variant with no link held at stage 2 with
  what to fit; the `link` record on stage 2; the `drive` record), `test_links.py` (every dialect
  says how it drives and when the stop is heard; `links.json` up to date), `test_stagetodo.mjs`,
  the page tests.
- **On Sim:** stage 2 with the link test and stage 8's driving test on a demo robot, kept on the
  page only.
- **Robot-tested** when the maintainer takes the RoboNova's Current through stage 2 with the link
  test in it, and later stage 8.

## Other ways

- **Leave it** (two lists, the link tested at 8): nothing to do, and the no-link path goes on
  costing work for no robot.
- **Move the link test and drop stage 8** (17 stages, Drive into *Its moves*): the stages were
  renumbered on 2026-12-01; and driving wants a test of its own, more so with three ways to do it.
- **Keep the second lists but stop adding to them:** they'd rot quietly; a held stage that says
  *fit a link* is honest.
- **Make every robot streamed** (the PC plays every move): the MR-C3024 reads a command about
  every 2 s, so the RoboNova can't be, and stored moves are the safer way on a slow link.
- **Build streamed now:** ahead of any robot that needs it.
- **Two ways, not three** (stored moves and "real time"): G-code and the probe's commands are
  neither: the move is on the PC, but each step waits for its answer.

## Open questions

*Answered 2026-12-11 (Claude's answers, at the maintainer's request), and accepted as they stand by the maintainer
the same day ("Accept 0109 with those answers"), question 2's included:*

1. **Assume a link from stage 2** (section A): agreed? Claude's view: yes.
   *Answer:* yes. Every robot here has a link or isn't at stage 2, bar the RoboNova's Stock (question 2).
2. **The RoboNova's Stock variant:** held at stage 2 until it's given a link, or given the USB-TTL
   lead (or the Bluetooth module) only for *Get it working*? The series goes from stock to
   mapping, so which is filmed matters; it's the maintainer's.
   *Answer (accepted by the maintainer):* held at stage 2, saying *needs a link* and what would give it one. A
   lead fitted only for *Get it working* would make it a variant with a link (Decision 0045's rule), so it wouldn't
   be Stock any more. The series films stage 1 on Stock (the second RoboNova, 0115) and carries on from stage 2 on
   Current, which has the Bluetooth module.
3. **The parked no-link work:** leave the files where they are, marked parked (proposed), or take
   the Stock builds out of `Programs/` now?
   *Answer:* leave them, marked parked: the RoboNova's 0076 and 0077 Parked with what would bring them back, the
   Stock builds kept as the maker makes them. Nothing is deleted for a robot that may still come.
4. **What a changed link redoes:** stage 2's stop and link test only (proposed), all of stage 2,
   or stage 8 as well?
   *Answer:* all of stage 2, and stage 8 as well. Since proposal 0119 part B, what redoes a stage is said per stage
   (`stages.json` `"redo_when"`), not per row: stage 2 gains the link words stage 8 has now (`"drives"`,
   `"talks_back"`). Stage 8 keeps them, because its stop in mid-move is timed over the link.
5. **The names:** *stored moves*, *targets*, *streamed*; stage 8 as *Driven from the Control
   Room*, and its key (`talks` kept, or `driven` with the notes moved).
   *Answer:* the three names as written, and stage 8 named *Driven from the Control Room*. Its key stays `talks`:
   a key is never shown, and renaming it would move the notes in every variant for no gain.
6. **The mid-move stop at stage 8:** which move (proposed: one step forward, on the mat), and is
   it tried once or three times?
   *Answer:* one step forward, on the mat, a hand near the switch, tried three times and the longest time recorded.
   With stored moves the time depends on where the program is in its move when ALL OFF arrives, so one try could
   be the lucky one. Its Hazard Log line is the maintainer's.
7. **Stages 5 to 7** (Calibrate, Its moves, Matches its simulation) still download a native
   program and are filmed. With a link assumed, should their moves be started from Control too,
   or is that a later proposal? Proposed: later.
   *Answer:* later, in its own proposal (stage 5's part is already 0110's).

## The work

In order: the stages and records (A), then each dialect's line and Control's (B), then stage 8's test (C); the
move player with the first robot that needs it. Every step *needs judgement* (each changes what a stage asks of a
real robot); none is Settled.

- [x] **A1: One list a stage, the link proved at stage 2.** `Software/stages.json`: stage 2's list gains *the link
  test* straight after *Try ALL OFF*, before anything moves (the five-minute round trip and dropouts, its `link`
  record moving from stage 8's notes to stage 2's); `actions_without` gone from stages 2, 3, 4, 15 and 16;
  `"needs": "talks_back"` gone from stage 8, Map, Find and Runs in ROS 2; stage 2's `"redo_when"` gains `"drives"`
  and `"talks_back"` (question 4; stage 8 keeps them). `Software/robots.py`: a variant with no link held at stage 2
  (not greyed), saying *needs a link* and what would give it one (`talks()`, `links()`); `fill_actions` with one
  list. Each robot's variants' notes: stage 8's `link` records moved to stage 2's (`split`-style, every robot's
  statuses compared before and after). The Control Room: `js/stagetodo.js`, `js/project.js`. *Needs judgement.*
  Done 2026-12-11, PC-tested: `stages.json` (stage 2's `"held_without": "talks_back"`; the `link` item collected at
  stage 2); `robots.py` (`needs_link()`, a held stage's `"held"`; one list in `fill_actions`, `stage_records` and
  `stage_status`; `stage_rule_problems` rejects a leftover `actions_without`); the project page (`js/project.js`,
  `js/stages.js`: one list, a held stage says so, *Turn off for now* gone). No variant had a `link` record in its
  notes, so none moved. Every variant compared before and after (176 entries): the one status that changed is the
  RoboNova Current's stage 2, robot-tested 2026-12-03 to not started until its link test is run on the robot (the
  maintainer, 2026-12-11: stage 2 needs it); the four variants with no link (the RoboNova's and the test robot's
  Stock, the Baja King's, the spider's) held at stage 2 rather than greyed at 8, Map, Find and ROS 2.
- [x] **A2: The no-link work parked** (question 3): the RoboNova's 0076 (the show-me probe) and 0077 (the native
  power ramp) Parked, with what would bring them back; 0080's group F (signs only, the microphone and LCD reading)
  parked in 0080; the Stock programs left as the maker makes them. *Done with the acceptance, 2026-12-11*, but for
  0080's group F, which goes with A1 (it changes what the project page offers). Group F parked in 0080 with A1,
  2026-12-11.
- [x] **B1: How each dialect drives** (section B): each dialect in `Software/Links/dialects/` says `"drives"`
  (`"stored"`, `"targets"` or `"streamed"`) and `"stop"` (`"between moves"`, `"between steps"`, `"at once"`);
  `make_links.py` and `links.json` (generated); Control shows it beside the link, and Drive offers what that way
  can do. `Development/Glossary.md`: *how it's driven*, *stored moves*, *targets*, *streamed*, *move player*.
  *Needs judgement.* Done 2026-12-11, PC-tested: `DRIVES` and `STOP` in each dialect's `.py` (the letters stored
  moves heard between moves; the probe targets between steps; the SSC-32 and the Maestro targets at once); a
  streamed one needs `RATE_HZ` and `QUIET`; `make_links.py` copies them into `links.json` and `problems()` checks
  them (`test_links.py`). Control says it under the link once connected (`js/driving.js`, `js/link.js`;
  `test_links.mjs`). One change from the sketch in section B: G-code is *between steps*, not *at once*, because
  nothing here sends Grbl's `!` or Marlin's `M112` yet; it becomes *at once* when ALL OFF sends one. Drive's offer is
  unchanged: Drive speaks the letters, stored moves, which offer the moves in the program as before; what targets
  add (any library move) waits for the move player.
- [ ] **C1: Stage 8 the driving test** (section C, questions 5 and 6): named *Driven from the Control Room*, key
  `talks` kept; its test and its `drive` record (how it's driven, command to start and to answer, the stop in
  mid-move, and for streamed the rate and the quiet-stream stop); `js/link.js` times ALL OFF in mid-move: one step
  forward on the mat, three tries, the longest kept. *Needs judgement*; it touches the stop, so its Hazard Log
  line (the stop's reach with stored moves; a hand near the switch) is the maintainer's before it's built.
- [ ] **The move player**, when the first robot driven by *targets* plays a library move (the arms, proposal 0025):
  not before (generalise later).
- [ ] **On the robot:** the RoboNova's Current through stage 2 with the link test in it, then stage 8's driving
  test. The maintainer's.

## Discussion

- 2026-12-03, the maintainer: a new proposal for how the robots talk back to the Control Room
  (stage 8 now): it should happen in stage 2 if possible; should a link be assumed always, and
  robots that can't communicate dealt with when one comes up? And how to deal with the different
  kinds of communication: the RoboNova plays moves and loops waiting for the next command, where
  other controllers could be controlled in real time.
- 2026-12-03, Claude: yes to assuming it (section A: every robot here has a link or isn't at
  stage 2, bar the RoboNova's Stock); the link test into stage 2 before anything moves; three
  ways of being driven, named and said by each dialect, with the move as what the engines speak
  (section B); stage 8 kept as the driving test, with the stop timed in mid-move (section C).
- 2026-12-04: question 7's stage 5 is taken up by proposal [0110](0110-calibrate-after-the-link.md) (Accepted 2026-12-04).
- 2026-12-11, the maintainer: "Answer question 0109 first". Claude answered the seven questions above; question 2
  is the maintainer's to confirm, and the proposal stays Discussing until the maintainer accepts it.
- 2026-12-11, the maintainer: "Accept 0109 with those answers". Accepted, with question 2's answer (Stock held at
  stage 2); Decision 0058 written; the work above.
