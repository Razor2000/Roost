# 0107: Get it working over the link: the probe is stage 2, a power ramp is stage 3, Zero is read back at stage 4, one program for all three

| | |
|---|---|
| **Status** | In progress (accepted by the maintainer 2026-12-02; part A built the same day, PC-tested, A5 the maintainer's; [Decision 0054](../Decisions/0054-get-it-working-over-the-link.md)) |
| **Opened** | 2026-12-02 |
| **Robots** | Any that talks back (the RoboNova's Current variant first: its Bluetooth module). One that doesn't keeps today's lists |
| **Area** | The stages (`Software/stages.json`, `Software/robots.py`); Control Room: Control, the probe, the Measure dialog, the project page; the RoboNova's programs (`Humanoid/RoboNova1/Software/roboBasic/make_probe.py`) |
| **Issue** | (none yet) |

## The problem

On 2026-12-02 the maintainer took the RoboNova through the stages as they stand, on film:

- **The probe worked, and nothing said so.** It found the servos and read the sensors over
  Bluetooth, saved nothing unless *Save findings* was pressed (into Downloads), and completed no
  stage: Native program control (stage 2) still wanted a show-me film and three ticks by hand for
  every joint, and the probe over a link counted only at stage 8.
- **The power test fell over.** `Power-Test.bas` stood the robot up, leaning back, and folded it
  into a bow until it fell (RoboNova proposal 0004). It ran before the zero check, because Power
  is stage 3 and Zero is stage 4. It now lies down, as a stopgap.
- **The film couldn't say which step it was on.** The program announces steps by beeps; the
  recordings had no sound, and the camera page's step log counted the person's movement.
- **Each stage wanted another program downloaded** with roboBASIC and its cable.

## The idea

For a variant that talks back, the first stages are done **over its link, lying down, from
Control**, with one program on the robot.

**Stage 2, Native program control, is the probe.** A probe that answers already shows the program
was compiled and downloaded in the robot's own language, and that it talks. The stage's to-do, in
Control, each row saved as it's done (no Save button):

1. **Try ALL OFF** before anything moves: it went out, and every servo went limp (as stage 8's row
   does today).
2. **Find servos:** every joint in the variant's drawing answers on its channel with a position.
3. **Nudge each joint:** one at a time, a little and back, slowly. The read-back must change and
   return. The drawing highlights the joint being nudged and the person presses a key for *that's
   the one* (or *no*). One press a joint: a left and a right plug swapped passes every automatic
   check, and only a person sees it.
4. **Read the sensors:** every sensing add-on of the variant returns a value on its port.
5. **The joints' lengths:** only those still guessed are asked for, in the Measure dialog, each
   saved as it's entered.

When all five are in, the drawing is signed off (*probe, every channel answered and moved,
<date>*) and the stage is marked **robot-tested** with the date, on Real only. A row that fails
says which joint or sensor, and what to fix (its channel or port in the drawing).

**Stage 3, Power, is a ramp over the link, lying down** (the RoboNova on its front: its switch is on its back)**.** The Control Room switches the
servos on and moves them in steps: none, one, then more, up to all at once. Each step it shows
its number and what's moving, reads the robot's own battery reading, and asks the person for the
watt meter's peak and lowest voltage, typed in. It stops by itself if the battery reading sags
below the variant's warning. What it records: what it draws holding, the most it drew, at which
step, and the voltage then. It measures servos moving freely, not carrying the robot: the loaded
peak is measured at Its moves (stage 6), once the zeros are right.

**One program for all three: `Get-It-Working.bas`.** `Probe.bas` grows the ramp's and the zero pose's commands (hold or
move a group of channels) and takes that name, so stages 2 and 3, and stage 8's link test, need
one download. The moves stages keep their own programs: they carry the move library, and they
stand the robot up. Zero (part C) is the exception: it stands only while held.

**Stage 4, Zero, over the link as well** (part C): the same program puts the robot in its zero
pose, slowly, while the person holds it, and reads each joint back; the Control Room shows each
joint's reading against where it was sent, and left against right, and the person enters each
zero as now. It needs no download, and it checks the stance before anything stands by itself.

**Stage 8, Talks to the Control Room, keeps** the five-minute link test, the script read back and
Drive on the mat. Its stop and probe rows move to stage 2.

**A variant that doesn't talk back** (the RoboNova's Stock) keeps today's lists: the show-me
probe on film for stage 2, a native power program for stage 3 (`actions_without`).

## Why it's worth it

The robot's own answers are better evidence than a film and ticks, and they're there the moment
the probe runs. The Control Room knows which step it's on, so nothing has to be worked out from
beeps or movement afterwards. Nothing in stages 2 and 3 can make the robot fall. One download
covers the lot.

## What it would change

- **Shared or a robot's?** The stages, the to-do, the records and the ramp's page are shared
  (`Software/`). The program is the RoboNova's (`make_probe.py`, its `robot.json`'s
  `for_variants`); the probe dialect (`Software/Links/dialects/probe.py`) gains the group commands.
- **Stages:** stage 2's and 3's `actions` become the link's lists, and today's become their
  `actions_without`; stage 8 loses its stop and probe rows. No stage is added, dropped or
  renumbered. New action kinds: `servos`, `nudge`, `sensors`, `ramp`.
- **Records** in the variant's notes (as `stop` and `link` are, proposal 0106): `servos`, `nudge`,
  `sensors`, `ramp`. The probe's findings are also written to the robot's `Media/Probe/` after
  each button.
- **Earlier choices it changes:**
  - Proposal [0095](0095-talks-to-the-control-room.md): "stages 1 to 7 are done by native
    programs; the link is stage 8's". The program is still native; where there's a link it
    answers over it from stage 2.
  - [Decision 0042](../Decisions/0042-a-stage-passes-when-its-sim-readiness-does.md) and proposal
    [0106](0106-the-stage-in-control-the-stop-and-the-link-tested.md): "robot-tested is the
    person's done button". Stage 2 (and 3) mark themselves once every row is recorded on Real;
    the gate on Sim readiness stays.
  - Stage 2's sign-off (proposal [0061](0061-get-it-working-step-by-step.md)): three ticks a
    joint become the nudge's read-back and one key press.
  - The RoboNova's [0077](../../Humanoid/RoboNova1/Proposals/0077-power-ramp.md) (a
    `Power-Ramp.bas`) is replaced for a variant that talks back, and kept for Stock;
    [0076](../../Humanoid/RoboNova1/Proposals/0076-show-me-probe.md) (the show-me probe) is
    Stock's only.
  A decision record goes with it when it's accepted.
- **Safety** (`../Hazard-Log.md`, for the maintainer's review): the nudge is the first time the
  Control Room moves the real robot, so ALL OFF is proved first and the rows after it wait; one
  joint at a time, a few units, slowly, lying down; never the dart trigger's channel (G1). The
  ramp moves every servo at once, lying down, inside each joint's range in the drawing. A program
  that can move everything must not take the Bluetooth module's own `CONNECT` and `DISCONNECT`
  lines for commands (RoboNova proposal [0097](../../Humanoid/RoboNova1/Proposals/0097-the-bluetooth-connect-message.md)):
  the group commands are only obeyed after an arming command, which a stray line can't spell.

## How we'd know it works

- **PC-tested:** the to-do's rows and records (`test_stagetodo.mjs`), the comparison of the
  probe's answers with the drawing, the stages' lists and records (`test_robots.py`,
  `test_serve.py`), the program in the roboBASIC interpreter (`test_probe.py`: a group command
  ignored until armed).
- **On Sim:** the whole of stage 2 and the ramp on the demo robot, kept on the page only.
- **Robot-tested** when the maintainer takes the Current variant through stage 2, then stage 3,
  with the new program.

## Other ways

- **Only auto-save the probe's buttons** (what was asked first, 2026-12-02): saves the findings,
  but stage 2 still wants the film, and stage 3 still stands the robot up.
- **Swap Power and Zero:** fixes the order, but renumbers the stages again, and a power test that
  needs balance is still the wrong test for a robot not yet zeroed.
- **Keep one program a stage:** nothing to build, a download between each.

## Open questions

Settled by the maintainer, 2026-12-02:

- **The program's name:** `Get-It-Working.bas`, in place of `Probe.bas` (its dialect stays `probe`).
- **Zero over the link too:** yes, as part C below, after A and B.
- **The nudge:** 5 units each way.
- **The meter:** typed in at each step of the ramp.
- **The ramp's steps** (2026-12-03): everything off, left arm, both arms, arms and left leg,
  everything, everything held still; a rock of 3 units each way; stopped when the volts fall 15%
  below the first step's.

Still open:

- **The Hazard Log's lines** for the nudge and the ramp (B3): the maintainer's.

## The work

In two parts: stage 2 needs nothing new on the robot, so it comes first.

**A. Stage 2 by the probe**

- [x] **A1. The records and the lists:** `servos`, `nudge`, `sensors` in `robots.py` (records,
  action kinds), stage 2's `actions` and `actions_without`, stage 8 without its stop and probe
  rows, their checks. *Needs judgement* (the records' fields).
  Done 2026-12-02: `RECORDS`, `RECORD_OF`, `record_good` (`test_robots.py`); `Software/stages.json`.
- [x] **A2. The probe says what it found:** after Find servos and Read the sensors it sends its
  answers to Control, which compares them with the variant's drawing, saves the findings to the
  robot's `Media/Probe/` and records the row. *Needs judgement.*
  Done 2026-12-02: `js/probecheck.js` (`test_probecheck.mjs`), `js/control.js`, `/api/probe-findings`
  (`test_serve.py`). A sensor counts as read when its reading isn't 0 or 255 (the probe's own rule);
  on the demo robot only the sensors the simulator models are asked for.
- [x] **A3. The nudge:** each joint in turn, 5 units each way and back, slowly, the read-back
  checked, the drawing highlighting it, one key press. *Needs judgement* (movement).
  Done 2026-12-02: the probe's *Nudge each joint* (Y, N, A for again; ALL OFF or Esc stops it; a
  nudge stopped part-way records nothing). On Real it's refused until the stage's stop is recorded
  as working. With `Get-It-Working.bas` (B1) it moves slowly; with the old `Probe.bas`, at its jog's speed.
- [x] **A4. The lengths asked for and saved at once,** the sign-off written, the stage marked
  robot-tested on Real. *Needs judgement* (a status word).
  Done 2026-12-02: the Measure dialog's *Save* from the stage's list (`direct`); the sign-off through
  `/api/body`; `/api/stage-done` checks every record again before it marks (`test_serve.py`).
  PC-tested, and tried on Sim on the RoboNova's Current (every row done; nothing written on Sim).
- [x] **A4a. The start layout** (the maintainer, 2026-12-02, after the first run on the robot): each kind's layout
  in `Software/stages.json` (`"layouts"`: the humanoid's is a T pose on its front, legs straight and a little
  apart), laid by hand with the servos off, never driven to. Find servos' readings are held to it (each joint
  within its tolerance, 20 units to begin with, of where its drawing's `joint_map` puts that angle; the ankles and
  grips aren't held to it), recorded as the stage's `layout` row; on Real the nudge is refused until that row is
  good; and a joint the layout says is free one way only (lying on its front: a knee bends, a hip goes back) is
  nudged that way and back, never into the mat. Control and the Probe show the layout's words; the demo robot lies
  in it. Done 2026-12-02: `js/probecheck.js` (`layoutExpect`, `layoutRecord`), `robots.py` (`layout`,
  `layout_problems`), `test_probecheck.mjs`, `test_robots.py`. PC-tested, tried on Sim. The numbers are the
  model's: what the robot reads lying in it is the first evidence for Zero.
- [x] **A4b. The nudge, in the servos' list** (the maintainer, 2026-12-02, after the second run on the robot: 16 of
  18 joints passed; the left grip and the left hip roll didn't follow, pressed against something; some knee moves
  still jumped; the buttons gave no sign of what they'd done). The nudge is now one way and back (in place of
  "each way", above), and the other way only when the read-back didn't follow the first: a joint blocked one way
  still passes. The question is asked in the joint's own row, which also shows found, off the layout, and its
  nudge's result; each row has its own Nudge, and **Nudge the rest** takes only the joints with no pass yet (the
  last record's passes are kept). A joint that didn't follow isn't asked about. Each button says what it did under
  the buttons and brings the list into view. A servo that reads more than 8 units from Find servos' reading as it's
  switched on is switched off again and not moved (the jump's cause isn't known: each joint's numbers and time are
  now saved with the findings, to find it). The layout's words say the feet hang over the table's edge. Done
  2026-12-02: `Robot-Probe/probe.html`, `js/probecheck.js` (`nudgeWays`, `nudgeFollowed`, `holdAgrees`,
  `nudgeResults`), `test_probecheck.mjs`. PC-tested, tried on Sim. No change to `Get-It-Working.bas`.
- [x] **A4c. The nudge in one command** (2026-12-03, after the third run: all 18 joints passed, stage 2's four
  records good; a joint took 7 to 14 s). Each command waits about 2 s to be read (the main loop's `ERX` takes that
  long to find nothing, and the next command arrives just after it starts looking), and a nudge was four commands.
  Version 4 adds `P <ch> <100+by>`: on where it reads, out, back, off, answering start, out and back (10 units at
  most). Done 2026-12-03: `make_probe.py`, the probe dialect, `commands.py` (`nudge`), `probe.html`, their tests.
  PC-tested. The same wait will cost each step of the ramp (B2) one command's worth: keep its steps to one command.
- [ ] **A5. On the robot:** the Current variant through stage 2. *The maintainer's.*

**B. Stage 3 by the ramp, and one program**

- [x] **B1. The group commands,** armed first, in `make_probe.py` and the probe dialect; the
  program under its new name for the variants that talk back. *Needs judgement.*
  Done 2026-12-02 (brought forward: the maintainer had the power test on the robot, so the next
  download is this one): `Get-It-Working.bas` in place of `Probe.bas`, protocol version 2
  (`make_probe.py` says each letter). New: `V` the pace, `W` one servo slowly (the nudge uses it),
  `Y` to arm, then `U` rocks every held servo together (the ramp's load), `Q` and `M` send held
  servos to targets together (part C's zero pose). Only a servo that is held, so one that answered
  with a position, is ever rocked or moved; never ch 16 (hazard G1); Z or the remote's Power key
  stops a slow move part-way; none of the new letters is in the Bluetooth module's own lines, and
  the arming bytes aren't text (0097). The slow moves are SERVO in a loop with DELAY, the manual's
  own example (command manual p.91); its variables come to 65 bytes of the 256 it allows (p.23).
  PC-tested in the roboBASIC interpreter (`test_probe.py`, `test_commands.py`); not yet compiled or
  run on the robot. How fast the controller runs the loops isn't known until it is.
- [x] **B2. The ramp in Control:** its steps, the meter typed in, the stop on a sag, its record.
  *Needs judgement.* Done 2026-12-03 (the maintainer: "build both"): each kind's ramp in
  `Software/stages.json` (`"ramps"`; the humanoid's steps are the first guess, below, still the
  maintainer's to change: everything off, left arm, both arms, arms and left leg, everything,
  everything held still). Stage 3's list over the link: the program already on it, ALL OFF tried
  again, the ramp, the film; the native power program stays for a robot that can't talk back
  (`actions_without`). In the Probe, **Power ramp** arms the program, switches each step's servos
  on one at a time where they read, rocks every held servo 3 units each way, and waits for the
  volts and amps typed in; it stops (ALL OFF) when the volts fall 15% below the first step's, at
  Stop, ALL OFF or Esc (nothing recorded then). Run to its end it's recorded (`ramp`), the
  drawing's power is written from it (holding: the held-still step; the most, its step, the volts
  then) and the stage marks itself. No battery reading: the controller has none to give, so the
  volts are the meter's. `robots.py` (`ramp`, `ramp_problems`, the record), `commands.py` (`arm`,
  `rock`), `js/probecheck.js` (`rampSteps`, `rampSagged`, `rampRecord`, `rampPower`),
  `probe.html`, their tests. PC-tested, tried on Sim. Each step costs a command's 2 s wait per
  servo switched on.
- [x] **The joints' lengths moved to stage 4** (the maintainer, 2026-12-03: they can't be measured
  truly until the joints are at their zeros): stage 2 leaves the drawing signed off only; Zero's
  list asks for the lengths after the zeros, and its gate wants them.
- [ ] **B2a. `Power-Test.bas` dropped for a variant that talks back,** once the ramp is built (the maintainer,
  2026-12-02): out of `for_variants` for them, its session and guide for a variant with no link only.
  *Needs judgement* (what Stock keeps).
- [ ] **B3. The Hazard Log's lines** for the nudge and the ramp. *The maintainer's.*
- [ ] **B4. On the robot:** the new program compiled and downloaded; stage 3. *The maintainer's.*
**C. Stage 4, Zero, over the link**

- [x] **C1. The zero pose held and read back:** stage 4's list for a robot that talks back, each
  joint's reading shown against where it was sent and against its other side. *Needs judgement*
  (movement: it stands only while held). Done 2026-12-03 (the maintainer: "build zero over the
  link"), with the commands the program already had (`H`, `Y`, `Q`, `M`: nothing to compile). In
  the Probe, **Zero pose**: lying in its start layout, every joint is switched on where it reads
  and given its zero (the drawing's `zero`, else the centre, 100) as a target, nothing moving;
  then the person lifts and holds it, and Move sends them all there together, 5 units a command,
  and reads them back. Each joint shows where it was sent, what it reads (flagged more than 6
  out) and what its other side reads; − and + trim a joint a unit at a time; Save records it
  (`zeropose`) and writes the values as the drawing's zeros; it's held until ALL OFF. Stage 4's
  list over the link: the program already on it, ALL OFF tried again, the zero pose, the joints'
  lengths, the film; the native zero check stays for a robot that can't talk back. It can be run
  again after the stage is done. `js/probecheck.js` (`zeroPlan`, `zeroRecord`, `zeroChanges`),
  `commands.py` (`target`, `go`), `probe.html`, their tests. PC-tested, tried on Sim.
  Changed the same day (the maintainer: every servo at 100 gives nothing to trim against; the
  RoboNova's own software worked to the T pose; and it must hang free, not lie on a table, to show
  that everything is truly in line): the pose is the kind's start layout's (`"pose"`: a
  humanoid's T pose), each joint sent to where its zero and its `joint_map` put that angle; a
  trimmed joint's zero is its value less the pose's turn (an arm out at 90 degrees); a joint with
  no angle in the drawing (a grip) is held where it lies and gets no zero. A camera to trim
  against is proposal [0108](0108-the-camera-at-zero-and-the-joints-measured-from-photos.md).
  Then (the maintainer, the same day: the T pose needs a stand or costs a hand; sat down would
  show the two sides the same): each kind has **zero poses** to pick from
  (`Software/stages.json` `"zero_poses"`), each with a picture
  (`Software/Control-Room/Robot-Probe/poses/`). The humanoid's first is **Sat, legs out**: set by
  hand with the servos OFF, back against a box, legs flat on the table, soles against a book,
  arms hanging; every joint is read (one command), left shown beside right, then **Confirm**
  switches each servo on where it read and reads them all again (one that moved wasn't resting
  true), and everything goes off. The T pose, hanging free, stays as its second. Save is offered
  once confirmed. `robots.py` (`zero_poses`, `zero_pose_problems`), the record's `pose`. PC-tested,
  tried on Sim. Corrected the same day (the maintainer: the ankle is in the middle of the foot;
  the URDF's foot runs 43 mm behind the ankle and 57 mm ahead): flat on a table the heels would
  lift the legs, so it sits on a thick book, feet beyond its edge, soles against a second book.
  **The standing test** (the maintainer's idea, built on his go-ahead, 2026-12-03) is the stage's
  last probe row (`stand`): once the zeros are saved, the zero panel offers it, with its picture.
  Its pose is the robot's standing pose (`robot.json` `standard_pose`), each value shifted by how
  far that joint's zero was found from where the drawing had it (`standPlan`); the servos are
  switched on where they lie, the person lifts it, it goes there slowly, they set it on its feet
  with a hand close in front and one behind, and say whether it stands true. Recorded (`stand`:
  good only when it stood true with every reading near). Its Hazard Log line is the maintainer's
  (B3): this is the first time since its fall that anything here stands it up. The T pose is slow on the
  robot: about 2 s a command, so over a minute lying down to switch on and target 18 servos, then
  about 2 s for every 5 units of the furthest joint's travel while it's held.
  Changed 2026-12-04 (the maintainer, from his film of the RoboNova sat against a box: its legs
  don't lie flat, their undersides being brackets and wiring, and nothing sets how hip, knee and
  ankle share a bend, so reading it gave no true zero): **Sat, legs out is taken out; the T pose,
  hanging free, is the only zero pose**, and the read-with-servos-off way of finding zeros with
  it. The panel is steps along its top: (1) lying down, everything off, every joint read; (2)
  each switched on where it reads, the robot lifted, and it goes to the pose **only while the
  Move button is held down** (let go: it stays held where it has got to); (3) every servo in one
  table, left beside right, each with − and + (1 unit, or 5) that move it as pressed; (4) the
  **position checks** (`Software/stages.json` `"zero_checks"`: arms down, arms forward, sat in
  the air, each with its picture), still held, each worked out from the zeros as nudged and answered true or not (a
  nudge afterwards clears the answers); (5) Save, lower it, ALL OFF. The checks' answers are kept
  in the record (`checks`); one that isn't true doesn't make it bad, as it may be the drawing's
  joint map (a direction or a scale), not a zero. PC-tested, tried on Sim.
  The same day (the maintainer: the standing test's button couldn't be found): it's the panel's
  sixth step, **Go to the standing test**, offered once the zeros are saved: still held, it goes
  to its standing pose worked out from the zeros as nudged. Run by itself later, it stays on the
  opening screen.
- [ ] **C2. On the robot:** stage 4, held from behind. *The maintainer's.*

**Done**

- [ ] **B5. Done:** `Product/Features.md`, `Product/Site-Map.md`, the decision record, the older
  proposals' text changed to match.

## Discussion

- 2026-12-02, the maintainer: with the RoboNova's Bluetooth module, the probe should confirm that
  native program control works, that it talks, that its servos return values, can be moved
  slightly and return new values, and that it has the sensors its variant and add-ons say, since
  they return values: all of that becomes stage 2. Stage 3, lying down, moves one servo through to
  all at once to check the total power, also over Bluetooth. Size checks on joints are part of
  this and ask the user. And: one program, "get-it-working", holding every command, so the stages
  step through without a new download each time?
- 2026-12-02, the maintainer (asked about the first, smaller version): mark the stage
  automatically; *answered* is enough for the sign-off; the lengths in the Measure dialog, saved
  at once.
- 2026-12-02, Claude: agreed, with four additions written in above: ALL OFF proved before the
  nudge; one key press a joint (swapped left and right plugs); stage 8 keeps the link test and
  Drive; the meter still read by the person, and a lying-down ramp isn't the loaded peak. One
  program: yes for the stages done lying down over the link; the moves stages keep theirs.
- 2026-12-02, the maintainer (the open questions, asked one by one): the program is
  `Get-It-Working.bas`; Zero over the link too, as part C; the nudge 5 units each way; the meter
  typed in at each step.
- 2026-12-02, the maintainer: accepted.
- 2026-12-02, the maintainer: the RoboNova lies on its **front** for these stages: its on/off switch is on its
  back, and has to be in reach. The stages' lists say *with its switch in reach*; the RoboNova's notes say its
  front. `Power-Test.bas` (the stopgap, for a variant with no link) was written for its back, switch underneath:
  its moves aren't safe face down (folding the hips pushes the knees into the mat and lifts the body), so its
  guide now says its stop is the bench supply, and it waits to be redone or dropped once the ramp is built.
- 2026-12-02, the maintainer: drop `Power-Test.bas` for Current once the ramp is built (step B2a); no face-down version of it.
- 2026-12-02, on the robot (the maintainer; filmed with sound): stage 2's stop and Find servos recorded (all 18
  joints answered). The nudge ran through: 11 joints moved and were confirmed, 7 didn't follow (the hips', knees'
  and ankles' pitch on the right, three shoulder and elbow joints): the robot lay folded, legs tucked and arms by
  its sides, so some joints pushed into the mat or each other, and some swung far. Each move took about 10 s to
  answer: the program looked for a stop on the link at every unit, and each look waits about 2 s. Fixed in the
  program (version 3: no look part-way, short commands). The maintainer: agree a layout to start from, as for the
  arms later: for a humanoid a T pose, legs a little apart, so every joint has room.
- 2026-12-03: proposal [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) would change this: the link test into stage 2, and no second list for a variant that doesn't talk back (it's held at stage 2 until it has a link). Nothing here changes until it's accepted.
