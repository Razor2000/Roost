# 0110: Calibrate, after the link

| | |
|---|---|
| **Status** | Accepted 2026-12-04 (the maintainer: "accept as proposed"), question 1 answered the same day (part B's moves are in `Get-It-Working.bas`). In progress: part B's command and the Probe's row of stored moves are built, PC-tested; parts A and C aren't |
| **Opened** | 2026-12-04 |
| **Robots** | Any that talks back (the RoboNova first: stage 5 is its next after Zero) |
| **Area** | Stage 5, *Calibrate* (`Software/stages.json`); Control Room: the Probe (`Robot-Probe/probe.html`); the RoboNova's calibration programs and guides (`Humanoid/RoboNova1/Software/roboBasic/`, `Mission/Calibration.md`, `Mission/Checks.md`) |
| **Issue** | (none yet) |

## The problem

Stage 5 was written in November, before a robot that talks back did stages 2 to 4 over its link
(proposal [0107](0107-get-it-working-over-the-link.md)). It hasn't been touched since, and it no
longer follows from the stages before it:

- **It repeats, less well, what the link now does.** The RoboNova's routine
  (`Humanoid/RoboNova1/Mission/Calibration.md`) opens with eight steps that are stage 2's and
  stage 4's work: each servo moved +20 to see which way it turns (the nudge, with a key press a
  joint), the body's sizes off grid paper (the Measure dialog; proposal
  [0108](0108-the-camera-at-zero-and-the-joints-measured-from-photos.md)), and the poses its
  joint map is judged from.
- **It still uses the pose stage 4 dropped.** Step 2 is "every servo at 100", which gives nothing
  to judge by (the maintainer, 2026-12-03: why the zero pose became the T pose).
  `Calibration-Simple.bas` opens the same way.
- **It stands the robot by itself first.** Both programs start from the crouch and stand it up
  with nobody holding it, as its very first move. The RoboNova's last such stand ended in a fall
  (2026-12-02, in the old power test).
- **What stage 4 leaves open, nothing picks up.** A position check answered "it's off" may mean
  the drawing turns that joint by the wrong amount or the wrong way (its joint map), not a wrong
  zero. The record keeps the answer; no stage corrects the joint map from it.
- **Its test says "first, the zeros checked still right"** and nothing in its list does that.
- **Everything is read off film by hand,** including what the link can read: the distance sensor's
  curve and the touch test, typed from the LCD in shot.

## The idea

Stage 5 for a robot that talks back becomes three parts, each starting where the one before left
the robot. Nothing stands by itself until it has stood true in the person's hands.

**A. Held: its zeros still true, and its joint map corrected** (the Probe, the zero panel run
again in a *calibrate* way).

1. Read lying down, servos off; switched on where it lies; lifted; to its T pose **from the saved
   zeros** while Move is held. No nudging here: does it still hang true? If a limb is off, the
   stage sends the person back to Zero (stage 4), not on.
2. Each position check in turn (arms down, arms forward, sat in the air), as at stage 4. Where
   one isn't true, the joints that turned for it get **− and +**, and the person nudges until it
   is. A joint turned 90 degrees that needed, say, 6 units more has its scale corrected (units a
   degree); one that went the wrong way has its direction turned over. Save writes the joint
   map's corrections to the drawing, each marked measured, with the check it came from.
3. The standing test, as at stage 4, from the corrected map. Stage 5 doesn't go on until it
   stands true.

**B. On its feet: how far it walks and turns** (what only a free-standing robot shows).

4. Its walks and turns, filmed from above on the lane and the cross: first the short set (three
   forward, three turns each way), then the full set (`Calibration.md` steps 9 to 58), then the
   bow at three speeds. The robot starts each **standing, set on its feet by hand**, not from a
   crouch.
5. How they're started is the open question below: the native program cut down to these
   sections, or each move started from Control over the link.
6. The distances and angles are still read off the film (the camera page, its breakdown).

**C. Its sensors, over the link** (the Probe).

7. The distance sensor's curve: the board held at each distance, the distance typed, **Read**
   pressed; the reading is recorded against it. No LCD in shot.
8. The touch test: arms forward and held, the scale pressed on a hand, the weight typed at each
   reading the Probe shows; where the read-back first moves is recorded.

**What goes:** `Calibration.md` steps 1 to 8 and `Calibration-Simple`'s steps 1 to 3 (the
"every servo at 100" pose with them), for a robot that talks back. A robot that can't keeps its
native programs as they are (`"actions_without"`), until proposal
[0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) decides whether any robot is
left without a link.

## Why it's worth it

- The first time it stands at stage 5, it has just stood true in the person's hands.
- The joint map's scale and direction are measured, joint by joint, not guessed from a side view
  on grid paper. Every move, the balance check and the simulation rest on them.
- About ten of the routine's 25 minutes go, and two camera positions.
- The sensor's curve and the touch test become numbers in a record, not a transcription.

## What it would change

- **`Software/stages.json`:** stage 5's `"actions"` for a robot that talks back (the Probe's
  rows for part A and part C, the film and compare for part B); the present list becomes its
  `"actions_without"`.
- **The Probe:** the zero panel's *calibrate* way (from saved zeros, no nudging in the T pose,
  nudging in a check, the joint map saved); two small panels for the sensor curve and the touch
  test.
- **Records** (`Software/robots.py`, `js/stagetodo.js`): the joint map's corrections, the
  sensor's curve, the touch test.
- **The RoboNova:** `Calibration.template.bas` and `Calibration-Simple.template.bas` without
  their opening sections and starting from standing; `Mission/Calibration.md` and
  `Mission/Checks.md` rewritten to match; its sessions (`Mission/sessions.json`).
- **Proposal [0010](../../Humanoid/RoboNova1/Proposals/0010-calibration.md)** (run and film the
  calibration, Accepted): what it asks to be filmed becomes part B; its other numbers come from
  parts A and C. It stays agreed as written until this is accepted.
- **Safety** (`../Hazard-Log.md`): part A is held throughout, as stage 4. Part B is the first
  time it walks: its line is the maintainer's.

## How we'd know it works

- On the demo robot: a joint map made wrong on purpose (a scale 10% out, a direction turned
  over) is found by a position check and put right by nudging, and the drawing shows the
  corrected values.
- On the RoboNova: after part A, the simulated standing pose and the real one agree by eye from
  the side; after part B, its profile has measured step and turn numbers with their spread.

## Other ways

- **Leave stage 5 alone and only fix its words.** Cheap, but it keeps the unheld first stand and
  the dropped pose.
- **Fold the joint map's correction into stage 4.** Then Zero does two jobs, and a wrong scale
  found there would hold up the zeros. Keeping stage 4 to zeros and stage 5 to the model matches
  each stage's test.
- **Measure the joint map from photos** (0108's scale and overlay). Better numbers, but it needs
  0108 built first; part A works by eye today and can use the overlay when it comes.

## Open questions

1. **Part B's moves: the native program, or started from Control?** **Answered** (the
   maintainer, 2026-12-04: "Yes, in Get-It-Working"): a command in `Get-It-Working.bas` runs
   one of the moves stored in it, started from the Probe; the native programs stay for a robot
   that can't talk back.
2. **The short set first, or straight to the full set?** Agreed as proposed: keep the short set as its own
   run: three walks tell whether ten are safe to film.
3. **Should a wrong direction be corrected here at all,** or sent back to stage 2's nudge, which
   is where a joint's way is first settled? Agreed as proposed: corrected here, since stage 2 only shows
   that it moved, not which way the model calls positive.
4. **How far may a scale be corrected by eye** before it's flagged as more likely a wrong zero?
   Agreed as proposed: 15% either way.
5. **The touch test:** is it still wanted at stage 5, or is it its own later piece of work?
   Agreed as written in the idea: kept at stage 5, in part C.
6. **Battery or bench supply for part A?** Part B must be on the battery (the leads tug it).
   Agreed as proposed: part A on whichever stage 4 used.

## The work

- [ ] **1. The design of part A's panel and its record** (what a correction looks like in the
  drawing and in the notes), after stage 4's first real run. *Needs judgement.*
- [ ] **2. Part A in the Probe,** on the demo robot; stage 5's list over the link. *Needs
  judgement* (movement: held throughout).
- [ ] **3. Part C's two panels** and their records. *Needs judgement.*
- [x] **4a. Part B's moves in `Get-It-Working.bas`.** Done 2026-12-04, PC-tested, tried on
  Sim. The program (version 5) keeps the robot's stored moves (`robot.json` `"programming"`:
  `"stored_moves"`: the RoboNova's standing pose, forward and backward walk, left and right
  turn, left and right side-step) as the library's own subroutines, and `# <n>` runs the n-th
  to its end. It's refused unless armed and unless every servo those moves drive is held, so no
  leg is limp and none is switched on with a jump; afterwards each held servo's place is read
  back. A robot with no stored moves (the RoboZak) has the program it had. The link's `run`
  (`Software/Links/`, refused for a number the robot's program hasn't). In the Probe, the
  standing view (after Zero's *Go to the standing test*, or the standing test by itself) shows
  **Its stored moves** once it has stood true: a button a move, the joints read back after
  each. `Software/Programming/robobasic/probe.py`, the RoboNova's `make_probe.py` and
  `test_probe.py`, `dialects/probe.py`, `commands.py`, `serve.py`, `probe.html`.
  **Not in it yet:** the bows at three speeds (the bow's pose holds until told to stand, and it
  fell from it on 2026-12-02); stage 5's list in `stages.json` (it changes with part A); a
  record of what was run.
- [x] **4a2. The zero write test, a quick test** (the maintainer, 2026-12-04; to be replaced by
  the full write of a robot's zeros). Done 2026-12-04, PC-tested, tried on the demo robot. Does
  a zero written to the controller (roboBASIC's `ZERO`) shift where `SERVO` and `MOVE` put a
  servo, and what `MOTORIN` reads, and does it want the power cycled first? `Get-It-Working.bas`
  (version 6) takes `! 1` (write the left elbow's zero +10), `! 2` (measure: that servo alone to
  100 by `SERVO`, read, then by `MOVE`, read) and `! 3` (write the zeros back); the Probe's Zero
  pose has the three buttons and a table of results kept through a power cycle. **Not in the
  program until `robot.json`'s `"zero_test"` has `"now"`:** a `ZERO` line writes its whole
  group, so the test wants the six zeros the controller holds today for ch 6 to 11 (roboBASIC:
  Set Zero Point, Read), to write them back. *The six numbers are the maintainer's.*
  **2026-12-06:** the maintainer's photo of the window gives 16 of the controller's zeros
  (`Humanoid/RoboNova1/Mission/Checks.md`, stage 4), but not which side of the screen is the
  left arm, and the window has no box for ch 9, 10 or 11. The maintainer, the same day: the
  screen's right is the left arm, and 100 for the three with no box. So `"now"` is 100, 104,
  104, 100, 100, 100 and the test is in `Get-It-Working.bas` (PC-tested); it writes 100 to ch 9
  to 11 whatever they held. The program wants compiling and downloading again (4b).
- [ ] **4b. `Get-It-Working.bas` compiled and downloaded again** (it says its compiled size:
  the controller holds 32 KB). *The maintainer's.*
- [ ] **4c. The guides** (`Mission/Calibration.md`, `Mission/Checks.md`) and stage 5's list,
  with part A. *Needs judgement.*
- [ ] **5. The Hazard Log's line** for the first walk. *The maintainer's.*
- [ ] **6. On the robot:** stage 5. *The maintainer's.*
- [ ] **7. Done:** `Product/Features.md`, the changelog.

## Discussion

- 2026-12-04, Claude: written while the maintainer tried stage 4's new zero panel on the robot.
  What stage 4's first real run shows (how long a check takes at about 2 s a command, whether
  the position checks can be judged by eye) should be read into part A before it's accepted.
- 2026-12-04, the maintainer: "accept as proposed - but does it need to be a new program, or can
  this be part of our get it working program?" Accepted, with question 1 open again.
- 2026-12-04, Claude, on question 1: it can be part of `Get-It-Working.bas`, and that's the
  better way. **For it:** nothing to download between stages 2 and 5 (stage 5's list starts
  "its program is still on it", as 3 and 4 do); each walk or turn is started from the Probe, so
  the page knows which move ran and when, with no remote key between sections; the same ALL OFF;
  the joints can be read back after each move. Its size should fit: the controller holds 32 KB
  of compiled program, `Get-It-Working.bas` is 31 KB of text and the RoboNova's own start-up
  program, 102 KB of text, runs on it; the seven moves part B needs are about a quarter of
  `Calibration.bas`. roboBASIC says the compiled size when it's compiled: checked then, not
  known now. **Against it:** the program must be compiled and downloaded once more (it was
  compiled 2026-12-03); a stored move isn't interrupted by `Z` from the PC or by the remote's Power key (nothing
  looks at either until its subroutine returns), only by the robot's switch, so the stop is heard
  **between moves** (0109's words for
  it), and each command still takes about 2 s to be read; the moves are a robot's own, so its
  maker passes them in, as it does its servo directions (`Software/Programming/robobasic/probe.py`
  stays shared). It brings forward one piece of proposal
  [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (stored moves started from
  Control, its question 7), for these moves only.
- 2026-12-04, the maintainer: "Yes, in Get-It-Working". Step 4a built the same day.
- 2026-12-04, Claude, found while building 4a and **still to settle before 4b's first walk**: the
  library's moves are plain servo numbers, written for a robot whose zero points are set **in
  the controller** (roboBASIC's Set Zero Point). Stage 4 now writes each joint's zero to the
  drawing, not to the controller, and the standing test shifts its pose by them; a stored move
  isn't shifted. If the zeros found at stage 4 differ much from what the controller holds, a
  stored walk starts from a slightly different stance than the standing test's. Either the
  zeros found are also put into the controller (by hand, in roboBASIC), or the stored moves'
  numbers are shifted when the program is made.
- 2026-12-04, the maintainer, on writing the zeros to the controller as roboBASIC does: "rather
  than a separate program and as this will need to work through the control room - how about
  adding this in there now? as a quick test that we replace with the full write". Built as step
  4a2. What it's to find out: whether a written zero shifts `SERVO` as well as `MOVE` (the
  command manual says only "the standard point of the MOVE command"), whether `MOTORIN` reads
  shifted too, and whether it takes effect before the power is cycled. What it can't: whether
  `ZERO` takes a variable (its lines are constants, since one line the compiler refuses stops
  the whole program compiling), which decides whether the full write can come over the link or
  needs the program made again with the zeros in it.
