# 0061: Get it working, step by step: each stage a to-do list and the Sim readiness it leaves

| | |
|---|---|
| **Status** | Done 2026-12-01 (accepted by the maintainer, 2026-11-26, with its open questions answered; the RoboNova's show-me probe and power ramp handed to its proposals 0076 and 0077, `NEXT-STEPS.md` phase 6) |
| **Opened** | 2026-11-26 |
| **Robots** | Any (the RoboNova first) |
| **Area** | `Software/stages.json`, the project page's steps, Sim readiness (`js/readiness.js`), the robots' programs |
| **Issue** | — |

## The problem

Get it working's first stages ask too much at once, and say too little about when each one is
done. Bring-up (stage 1) needs a program on the robot, its link up and every motor and sensor
answering in the probe before it can pass. So the first time someone switches a robot on, they
get no step they can tick. Its language (stage 2) is the same download done a second time.
Power (stage 3) measures a hold-and-move test (`Power-Test.bas`), but nothing finds out what the
power can really give. No stage says what it leaves in Sim readiness (proposal 0054). The list
fills in from the stages, but a stage can pass while its numbers are still a guess.

The maintainer (2026-11-26): the first steps should be switch it on, native program control, then
power, then zero and calibration. Each one gets a list of what to do, and each ends with Sim
readiness set to a given state.

## The idea

**Each stage gets two things on its step of the project page:** its **to-do list** (its
`actions`, as now) and **what it leaves in Sim readiness**: a small table of the Sim readiness
steps it's for and the state each must reach (a new `"leaves"` in `stages.json`, for example
`{"weight": "ready", "size": "documented"}`). The stage can't be marked done until every row is met.
The rows show their marks live (✔ ◐ ~ ✗), from `readiness()`, so you can see what's still in the
way.

**The first four stages, reworked** (keys kept, so no robot's notes break, and still 16 stages):

| # | Stage (was) | To do | Sim readiness at the end |
|---|---|---|---|
| 1 | **Switch on** (Bring-up) | Charged pack or bench supply in, switch on. It powers up: lights, servos holding or limp as its controller starts, nothing hot. **Enter its basic measurements:** its overall height, width and depth, and its weight on a scale. Nothing else: the joints' lengths wait for stage 2, where the body drawing is signed off. Then **"It switches on"**, a button the person presses. | **Its weight** ✔ (weighed). **Its overall size** ✔ (measured). |
| 2 | **Native program control** (Its language) | A probe program in its own language, **built for the link it has**. Its variant's add-ons say which: the Bluetooth module on the RoboNova (ERX/ETX, 4800 baud), a USB cable on an Arduino, the arms' serial. If it doesn't talk back (Stock), a **show-me probe** instead (below). Download it, get the link up, then **lay it down** (its safe position for the probe, below) and probe: every motor and sensor answers. The Program tab records what's on it. | **The body drawing** ✔ (signed off: every joint and sensor answered on the channel the drawing says). Then **Its size** at least ◐: with the drawing signed off, the Measure dialog (0059) takes the joints' lengths, and none is left a guess. |
| 3 | **Power** | Keep the hold-and-move test, then add **a new program that finds the most it can draw**. It goes up slowly to its maximum, a step at a time (one servo held against a load, then more, then all of them, faster, then the biggest moves together) while the readings log the current drawn and the voltage at each step. It stops at the top step, or sooner if the power gives out. What it's powered from is the person's choice. | **Its power** ✔, a new Sim readiness step: the draw at hold and the most it drew (at which step, and the voltage then), written to `robot.json`'s `electrics` (which the physics model reads). |
| 4 | **Zero** | Zero-check program: each joint to its zero (or homed), left against right, trims saved. | **Its zeros** ✔ (Zero and ranges split in two: zeros here, ranges at 12 Finds its limits). |
| 5 | **Calibrate** | As now. | **Its size** ✔ (lengths checked against how it really moves), **Its sensors placed** ✔. |

### Zero and Calibrate: kept separate

**Kept as separate stages** (the maintainer, 2026-11-26), for these reasons:

- **They leave different things.** Zero sets each joint's centre. Calibrate measures how it really
  moves against its model. Calibrate's numbers only mean something once the zeros are right.
- **Zero gets redone and Calibrate shouldn't have to be.** A re-seated horn or a swapped servo
  needs a five-minute re-zero. Joined together, every re-zero would reopen a session of filming
  and measuring.
- **Joining them renumbers stages 5 to 16.** The docs, decisions and robots' notes cite those
  numbers (Map is 10, Finds its limits 12, ROS 2 is 15 and 16).
- **Together on the page, still:** Zero's step ends with "next: Calibrate", and Calibrate's to-do
  list starts by checking that the zeros are still right.

### Switch on is the person's word

The **"It switches on"** button is the only way stage 1 passes. Pressing it marks stage 1
robot-tested on this variant, with the date. The person has switched it on and seen it, so the
status word stays exact. The button stays greyed until Its weight and Its size reach their states
(its title says which is missing). Nothing is downloaded and nothing moves at this stage. For
every robot from now on, this is the first thing it can tick.

### Native program control: from the link it has

The probe program is **made for the variant's link**, not fixed. `make_probe.py`, or each kind's
maker, gets the link from the variant's add-ons: transport, port and baud (the plug-in links of
0041 when built). On the RoboNova, Current has the Bluetooth module, so Probe.bas talks over it.
**Stock has no link a program can answer on.** roboBASIC's download cable is only for downloading,
and Probe.bas answers only on ERX/ETX. So Stock gets a **show-me probe** in place of the probe
(next section).

### Talks back, throughout

Whether the robot can talk back to the PC while it runs (the maintainer, 2026-11-26) changes
every stage of Get it working, not just the probe. So it's **one switch for the robot, used
throughout**: **Talks back**, on or off (the maintainer's name, 2026-11-26).

**Its mouse-over says what it means** (the maintainer: a good explanation on hover), for example:

> **Talks back:** can this robot send to the PC while its program runs? On: it has a link
> (here, the Bluetooth module), so the probe reads each motor and sensor, the readings show
> its power, and the PC can steer it. Off: the program runs on the robot alone, so you check
> what it does by eye and on film, and tick it here. Set from its add-ons; turn it off for a
> session if the link isn't connected today.

- **Where it comes from:** worked out from the variant's add-ons. A link add-on (the RoboNova's
  Bluetooth module, an Arduino's USB, the arms' serial) turns it on; none leaves it off. It's shown
  on the robot's project page. The person can turn it **off** for a session (the module isn't
  paired today), but can't turn it on with no link add-on.
- **Each Get it working stage has two to-do lists:** its `actions` (when it talks back) and
  its `"actions_without"` (without). Where they're the same, there's no second list. The project
  page shows the one that fits, and says which.
- **Without it, the robot shows and the film proves.** Nothing reads back, so every check is
  something the robot does that the person sees, filmed with sound, and ticked on the page. A
  stage done this way is robot-tested on the person's tick, with the film named, as Switch on is.

| Stage | Talks back | Doesn't talk back (Stock) |
|---|---|---|
| 1 Switch on | The same | The same |
| 2 Native program control | The probe over the link: every motor and sensor answers | **The show-me probe:** a program that, for each channel in turn, **beeps its number** (3 beeps for channel 3), pauses, moves that joint a little, slowly, and back. Filmed with sound, lying down. On the page the person ticks each joint: *moved*, *the joint the drawing says*, *the way the drawing says*. A sensor is checked by a beep when it's triggered |
| 3 Power | Its draw and voltage in the readings at each step of the ramp | The watt meter filmed (as `Mission/Power-Test.md` does now). The ramp runs its steps on a timer, beeping each step's number, and the most it drew is read off the film |
| 4 Zero | Each joint's trim set from the page | Zero-Check.bas's stance checked by eye and filmed, the trims typed in |
| 5 Calibrate | As now | As now: Calibrate measures from the film already |

**The show-me probe is the stage 2 program, made for no link:** the same list of channels as
the probe, from the body drawing, and generated the same way (`make_probe.py`, or each kind's
maker). On the RoboNova, roboBASIC's `BEEP` (or `SOUND`) does the counting. The body drawing is
signed off from the ticks (✔), exactly as from the probe's replies.

**Beyond Get it working**, the stages that need the PC during the run (Map, Find, Runs in ROS 2)
say *needs Talks back*. A variant without it shows them greyed with that reason, rather
than failing. **Matches its simulation (7) passes on film alone** when it doesn't talk back (the
maintainer, 2026-11-26). Where it ended, its heading and how long it took are measured from the
film, and each must land inside the 30 runs' range, under the same ceilings as when it
talks back. The joints' read-back (`joint_deg`) is left out, and the step says so (*on film:
no joint read-back*). The stage's `"match"` in `stages.json` gains this, and Decision 0041 (the
match rule) is read first. A note in it, or a new record, says film alone counts.

### The probe with the robot lying down

The probe is the first time the software moves the robot's joints. A jog can go the wrong way
(hazard M9), a joint can jump at power-up (M1), or a channel can be wrong. Stood up, any of these
can make it fall. Lying down, it can't (the maintainer, 2026-11-26). So stage 2's to-do list puts
the robot in **its kind's safe position for the probe** before anything is jogged:

| Kind | Safe position |
|---|---|
| Humanoid | On its back on a mat or towel, arms and legs clear of the table edge (face down would trap the arms under it) |
| Hexapod | On its back, or on a stand with its legs off the ground |
| Car | On a stand, wheels off the ground |
| Arm | Already fixed: the table clear, a hand on the power switch, small jogs first (M9) |
| Quadcopter | Propellers off |

The safe position goes in each kind's file (its demo robot's), not in the stage. The probe's page
shows it as a line to tick before the first jog. Lying down, gravity loads each joint
differently from standing, so readings taken there (a servo's position under load) are marked
as taken lying down. Joints that need gravity the standing way are checked again at Zero (4),
stood up.

### Finding the most it can draw

Power is the person's choice (the maintainer, 2026-11-26): a pack or a bench supply, which one,
and how it's set. The stage doesn't say. Its job is to find **the most the robot can draw**,
by going up slowly to its maximum:

- **A ramp of steps, each a little more load than the last:** holding still, one servo held
  against a load, then two, then more, then all of them. Then faster, then the biggest moves the
  robot has, together. The top step is the most its program can ask of it.
- **Each step lasts a few seconds**, and the program waits between steps so the draw settles and
  each step's reading is its own.
- **It stops at the top step, or as soon as the power gives out:** the voltage falling away, or
  the controller resetting. That's the limit found, not a failure: the step it got to is the
  result.
- **The result:** the draw at each step, the most it drew, the step it was at, and the voltage
  then. Written to `robot.json`'s `electrics`, which the physics model and the warnings read.

It's still new load on the robot, so the ramp's program goes through the Hazard Log first: **P6**
(a stalled or overloaded servo) and **P8** (a brown-out mid-move drops it), and probably a new
entry, *"a power ramp heats a servo or drops the robot"*. The single-servo steps are done
lying down, as the probe is, and a hand stays on the switch.

On the RoboNova the voltage can only be read once the AD6 divider is fitted
(`Addons/Voltage-Monitor/`). Until then it doesn't talk back about power, so the watt meter is
filmed, as `Mission/Power-Test.md` does. That step is the maintainer's.

## The design

Worked out 2026-11-26 (the work's first step), on what's there: the stages' actions
(`Software/stages.json`, `Software/robots.py` `ACTIONS`), the project page's step and its status
editor (`js/project.js`, saving through `serve.py`'s `/api/save?kind=stages`), Sim readiness
(`js/readiness.js`), the body drawing's `"measured"` and `"documented"` (`Software/body.py`,
0059) and the add-ons' impact (`Software/addons.py`).

### What a stage leaves: `"leaves"`

Each Get it working stage in `stages.json` gets `"leaves"`, the Sim readiness steps it's for and
the state each must reach: `"ready"` (✔) or `"documented"` (◐).

| Stage | `"leaves"` |
|---|---|
| 1 Switch on | `{"overall": "ready", "weight": "ready"}` |
| 2 Native program control | `{"body": "ready", "size": "documented"}` |
| 3 Power | `{"power": "ready"}` |
| 4 Zero | `{"zeros": "ready"}` |
| 5 Calibrate | `{"size": "ready", "sensors": "ready"}` |

Stages 6 and 7 already have their Sim readiness steps (Its moves as keyframes, Matches its
simulation), which pass on the stage itself, so they need no `"leaves"`.

**When a row is met: one rule, from the values themselves.** Sim readiness counts a value as
measured once its stage is robot-tested, so it can't be what lets that stage pass. Instead, a row
is met when **every value the step needs is recorded in the body drawing's `"measured"`** (for
✔), **or in its `"measured"` or `"documented"`** (for ◐). Those are the maps 0059's Measure dialog
already writes. A value with neither is a guess, and holds the stage back. The values each step
needs, all in the variant's `body.json`:

| Step | Its values | New? |
|---|---|---|
| **Its overall size** | `size_mm`: `[height, width, depth]`, the whole robot | New: beside `mass_g` |
| Its weight | `mass_g`, the whole robot (or every part's) | As now (0059) |
| The body drawing | `"measured": {"channels": "probe, 2026-11-27"}`, the sign-off: every joint and sensor answered (the probe), or ticked on film (the show-me probe, naming the film) | New: the sign-off |
| Its size | each joint's `length_mm` | As now |
| **Its power** | `power`: `{"hold_a", "max_a", "max_step", "volts_at_max"}`, with the ramp's steps | New |
| **Its zeros** | each joint's `zero`, the servo value that puts it at its zero | New |
| **Its ranges** | each joint's `range_deg` (stage 12, Finds its limits) | Split from Zero and ranges |
| Its sensors placed | each sensor's `points` | As now |

`Software/body.py` checks the new fields (`problems()`), as it does the others. The physics model
reads `power` from the drawing when it's there, ahead of `robot.json`'s `electrics` estimates.

**Said once:** the gate's rule lives in `js/readiness.js` (`gate(body, leaves)`: each row's step,
the state wanted, the state its values give, met or not, and what's missing), beside
`readiness()`. The project page and the check both use it. The new steps (*Its overall size*,
*Its power*, *Its zeros*, *Its ranges*) join `readiness()`'s list in stage order, and
`READINESS_STAGES` gains `language`.

### Two new actions: `measure` and `confirm`

- **`{"do": "measure", "step": "overall"}`** opens 0059's Measure dialog on that Sim readiness
  step's values. It gains rows for the overall size (three boxes, mm), the power (the ramp's
  results, typed off the film if the robot doesn't talk back) and the zeros (each joint's value,
  typed from Zero-Check.bas's stance). `ACTION_FIELDS` gains `step`.
- **`{"do": "confirm", "say": "It switches on"}`** is the stage's done button, the last on each Get
  it working stage's to-do list (*It switches on*, *Every joint and sensor answers*, *Its power
  found*, *Every joint at its zero*, *Calibrated*). It's greyed until every `"leaves"` row is
  met, and its mouse-over lists what's missing. Pressed, it asks *Robot-tested today?* with the
  date and an optional note, and saves the variant's note on the stage as robot-tested. That's the
  same save as the ✎ status editor, through the same `/api/save?kind=stages`. The hosted copy,
  which can't save, doesn't show it.

**The ✎ status editor stays,** for corrections. **`check_all.py` catches a robot-tested Get it
working stage whose rows aren't met**, so the editor can't quietly skip the gate. This is a node
test, `test_leaves.mjs`, run by `check_all.py` like the others, over every robot's variants, using
`gate()`. The demo robots are left out (Decision 0035: their stages are robot-tested as they are).

### Talks back

**Worked out, not typed per variant:** a variant talks back if its **controller does**
(`robot.json`'s new `"talks_back"`: true for the arms' boards and an Arduino over USB, false for
the RoboNova's MR-C3024, whose download cable a program can't answer on) **or one of its add-ons
does** (a new impact key, `"talks_back": true`: the RoboNova's Bluetooth module, the generic link,
the ESP32 head). It sits in `Software/robots.py` (`talks_back(robot, variant)`, with the add-on
that gives it) and in the page's `readRobot()`, which gets it from `/api/robot`. It's not a field
anyone fills in.

- **On the project page:** **Talks back: on / off** beside the variant's name, with the mouse-over
  above. It names the link that gives it, or says the controller can't, and which add-on would.
  **Turning it off** lasts only while the page is open, and nothing is saved. It can't be turned
  on without a link.
- **`"actions_without"`** in a stage: its to-do list when it doesn't talk back. `fill_actions()`
  (and the page's copy of it) picks the list. The variant's note fills `{program}` as now, so
  Stock's note on stage 2 names the show-me probe and Current's names `Probe.bas`.
- **`"needs": "talks_back"`** on Map, Find and Runs in ROS 2: greyed with *needs Talks back*.
- **Stage 7's `"match"`** gains `"joints_need": "talks_back"`: without it, the joints' read-back
  is left out and the match is on film (end, heading, time).
- `check_all.py` (`action_problems()`) checks `actions_without`, `needs`, `leaves` and `step` as it
  checks `actions` now.

### The show-me probe and the power ramp: each robot's program

Both are programs in the robot's own language, so each is a proposal in the robot's folder, made
by that robot's generator from its body drawing. The RoboNova's are `Show-Me.bas` (made by
`make_probe.py --show-me`, the same channel list as `Probe.bas`) and `Power-Ramp.bas`. Both move
the robot and load its power, so the Hazard Log is reviewed first: P6, P8, M1 and M9, and new
entries for the ramp. The shared side here is only the stage's to-do list naming `{program}`.

## Why it's worth it

- **A first tick on day one:** switching on and measuring needs no program, no cable and no driver.
- **A stage is only done when its numbers are**, so Sim readiness fills in, step by step, from the
  stages that measure it. "Good simulations" stops being a surprise at stage 7.
- **The probe at stage 2, on the link the robot has,** is the same program and the same page as
  now, just in the stage whose job it already was (its own language).
- **Power found, not only measured:** the physics model and the warnings get real limits.

## What it would change

- **`Software/stages.json`:** stage 1's name and test (*Switch on*: it switches on, the person says
  so; its weight and basic size entered), stage 2's name and test (*Native program control*: the
  probe moves here from 1), stage 3's test (the ramp to the most it can draw), a `"leaves"` on each Get it working stage, an `"actions_without"`
  where a stage differs when it doesn't talk back, a `"needs": "talks_back"` on Map,
  Find and Runs in ROS 2, and stage 7's `"match"` saying that without it the joints' read-back is
  left out. Talks back itself is worked out from the add-ons (`Software/Addons/`: each link
  add-on says it gives it), not typed per robot.
  The keys stay `bringup`, `language`, `power`, `zero` and `calibrate`. Decision 0033, and
  proposals 0043 and 0048 (the stages), are read first. This is probably a decision record
  (*a stage passes only when its Sim readiness does*), since someone might want to reverse it.
- **`body.json`:** the robot's overall size, `size_mm` (height, width, depth), beside its whole
  `mass_g` (0059), with `"measured"` or `"documented"` saying where it came from (`Software/body.py`
  checks it).
- **`js/readiness.js`:** a new **Its overall size** step (stage 1), measured once stage 1 is
  robot-tested. The kind's outline is drawn to it until the joints' lengths are in. A new **Its power** step. **Zero and ranges** split into **Its zeros**
  (stage 4) and **Its ranges** (stage 12). Its weight is measured at 1, not 3. Its size (the
  joints' lengths) is measured at 2 and 5. The body drawing's becomes 2. `READINESS_STAGES` gains
  `language`.
- **The project page (`js/project.js`):** the step shows its to-do list and its *leaves* rows. A
  new action kind, `confirm` (the "It switches on" button), sets the stage's status. Another,
  `measure`, opens 0059's dialog.
- **`check_all.py`:** a stage's `"leaves"` names real Sim readiness steps and states.
- **Each robot's notes** (`variants.json`): the RoboNova's `bringup` note becomes how it switches
  on, and its `program` (Probe.bas) moves to `language`. The arms' and the car's notes are
  checked the same way.
- **A new program per robot** for the power ramp. The RoboNova's would be `Power-Ramp.bas`,
  generated like the others and kept in `Programs/` if 0060 is accepted. That's a RoboNova
  proposal of its own (its `Proposals/`), linked from here.
- **Proposals touched:** 0049 (its size step moves to stage 1), 0054 (the Sim readiness list),
  0055 (the probe's page, now at stage 2), 0059 (the Measure dialog, opened by stage 1), 0060
  (where the programs live).
- **The Glossary** (Switch on, Native program control, *leaves*), `Product/Features.md` once built,
  and the Getting Started guide's first steps.

## How we'd know it works

`check_all.py` passes, and `test_readiness.mjs` and the project page's tests cover the new
steps, the `leaves` gate and the `confirm` button. On the PC (PC-tested), a demo robot's stage 1
can't pass until its overall size and weight are entered, then passes on the button. On the RoboNova (the
maintainer's): Current switched on, weighed and measured, and stage 1 ticked. The probe over
Bluetooth at stage 2 on Current, and the show-me probe filmed on Stock. The power ramp filmed with the meter in frame (or its readings, once it talks back about power).

## Other ways

- **Join Zero and Calibrate:** one fewer stage, but see above. Not chosen (the maintainer,
  2026-11-26).
- **Leave Bring-up as it is and add a stage 0, Switch on:** nothing renamed, but the stages'
  numbering starts at 1 everywhere (Decision 0033's list), and Its language would still repeat the
  download.
- **Sim readiness as advice only, not a gate:** simpler, but then a stage can pass on guesses, which
  is the problem.

## Open questions

- ~~Basic dimensions~~ **The overall size and the weight only** (the maintainer, 2026-11-26): the
  body drawing isn't signed off until stage 2, so the joints' lengths come after it.
- ~~The names~~ **Switch on** and **Native program control**, kept (the maintainer, 2026-11-26).
- ~~The power ramp's limit~~ **The power is the person's choice**, and the stage finds the most
  it can draw by going up slowly to its maximum (the maintainer, 2026-11-26).
- **The ramp's steps for each kind:** what counts as "a little more" for a humanoid, a car (wheels
  off the ground, then up to full throttle), an arm (each joint, then all, then with its load).
  This is worked out in each robot's proposal for its program.
- ~~Stock RoboNova~~ **The show-me probe**, beeps then a move, filmed and ticked (the maintainer,
  2026-11-26), under one **Talks back** switch used throughout.
- ~~Matches its simulation when it doesn't talk back~~ **Film alone is enough** (the
  maintainer, 2026-11-26): end, heading and time, with no joint read-back.
- ~~The switch's name~~ **Talks back**, with a full explanation on mouse-over (the maintainer,
  2026-11-26).
- ~~The demo robots~~ **Fine as they are** (the maintainer, 2026-11-26): their stages are
  robot-tested (Decision 0035), so their *leaves* rows show ready, with nothing marked.

## Discussion

- 2026-11-26, the maintainer: Get it working reworked. 1 Bring it up is switching on, a manual step
  the person confirms with a button, with basic dimensions, measurements and weight entered before
  it passes. 2 Native program control: a probe program built from what's available (Bluetooth on
  the RoboNova). 3 Power: a new program that pushes the power. 4 Zero and calibration: separate
  or together? Each step has a to-do list, and Sim readiness set to a given state by its end.
- 2026-11-26, the maintainer: the probe maybe done with the robot lying down, for safety. Added:
  each kind's safe position for the probe, ticked before the first jog.
- 2026-11-26, the maintainer: Zero and Calibrate stay separate stages.
- 2026-11-26, the maintainer: stage 1's basic dimensions are the overall size and the weight only,
  since the body drawing isn't signed off until stage 2. Claude: so the joints' lengths are taken
  at stage 2, once the drawing is signed off (◐ at least by its end, ✔ by Calibrate).
- 2026-11-26, the maintainer: Stock has no active communication, so its probe program plays
  moves after beeps, and needs filming to confirm. Maybe an active communication switch
  throughout all of this? Claude: added. One switch per robot, worked out from its add-ons, and
  a second to-do list for each stage without it. Map, Find and Runs in ROS 2 say they need it.
- 2026-11-26, the maintainer: call the switch *Talks back*, with a good explanation on mouse-over.
- 2026-11-26, the maintainer: film alone is enough for stage 7 (Matches its simulation) without
  active communication.
- 2026-11-26, the maintainer: power is the user's choice, don't get into it. The power step
  should find the most it can draw to test the limits, perhaps going up slowly to the maximum.
  Claude: the push is now a ramp up to the top step, stopping sooner if the power gives out.
- 2026-11-26, the maintainer: keep the names; the demo robots are fine as they are.
- 2026-11-26, Claude: drafted. Recommends keeping Zero and Calibrate separate (they leave
  different things, a re-zero shouldn't reopen calibration, and joining renumbers 5 to 16).

## The work

Marked 2026-11-26. A step touching a status word (robot-tested), power or movement is never
settled, so the gate, the done button and both programs stay with the lead.

- [x] **The design** (above) and its decision record, [0042](../Decisions/0042-a-stage-passes-when-its-sim-readiness-does.md).
- [x] **The body drawing's new fields:** `size_mm`, `power`, each joint's `zero`, and the sign-off
  `"measured": {"channels": ...}`, each checked by `body.problems()` (a list of three positive mm;
  `power`'s four numbers; `zero` inside `servo.values`; the sign-off a string with a date).
  *Settled.* Touches: `Software/body.py`, `Software/test_body.py`. Done when: `check_all.py`
  passes, and `test_body.py` has a good and a bad case for each field. Done 2026-11-26 (the settled-step
  agent, checked): `power` also takes an optional `steps` list, the ramp's readings. `problems()`
  takes the servo model's values (`servo_values`) to check each `zero` against, but nothing passes
  them yet: the `stages.json` step makes `check_all.py` pass `robot.json`'s `servo.values`.
- [x] **Talks back, worked out:** `robot.json`'s `"talks_back"` (false on the RoboNova, true on
  the arms and the demo robots; false on the Baja King until its ESP32 is built), the add-on impact key `"talks_back"` (in
  `IMPACT_KEYS` and the docstring; true on the RoboNova's Bluetooth, the generic `link.json`, the
  ESP32 head), and `talks_back(robot, variant)` in `Software/robots.py`, returning
  `(bool, why)` (the controller, or the add-on's name). *Settled.* Touches: `Software/addons.py`,
  `Software/robots.py`, `Software/test_robots.py`, `Software/Addons/link.json`,
  `Humanoid/RoboNova1/Addons/Bluetooth/addon.json`, `Humanoid/RoboNova1/Addons/Controller-Upgrade-ESP32/addon.json`, each robot's
  `robot.json`. Done when: `check_all.py` passes, and `test_robots.py` checks the RoboNova's Stock
  is off (the controller), Current is on (the Bluetooth module), and the Moveo's Stock is on. Done
  2026-11-26 (the settled-step agent, checked): the real Spider (`Hexapod/Spider/`) and the Baja King (an RC receiver, its ESP32 not built) are off until
  each has a link; the page's `readRobot()` and `/api/robot` get it at the project page's step.
- [x] **Sim readiness's new steps and the gate:** *Its overall size*, *Its power*, *Its zeros*,
  *Its ranges* in `readiness()`; `gate(body, leaves)`; `READINESS_STAGES` with `language`.
  *Needs judgement* (the gate decides robot-tested). Touches: `js/readiness.js`,
  `test_readiness.mjs`. Done 2026-11-26: the values each step needs said once (`VALUES`), used by
  both; `gateOpen(rows)`. Choices made while building: until they're entered, the overall size
  and the power show as guesses (the outline the drawing's lengths give; `robot.json`'s
  estimates), not missing, so a demo robot stays good; a joint with no `zero` is at its servo's
  centre (a guess); Its ranges sits beside Its zeros in the list, though its stage is 12.
- [x] **`stages.json`:** the new names and tests, `"leaves"`, `"actions_without"`, `"needs"`,
  the `confirm` and `measure` actions, stage 7's `"joints_need"`; `ACTIONS`, `ACTION_FIELDS`,
  `fill_actions()` and `action_problems()` in `robots.py`; `test_leaves.mjs` in `check_all.py`.
  *Needs judgement* (status words). Done 2026-11-26: Switch on and Native program control named,
  each of the five with its `"leaves"` and its done button last (`check_all.py` requires one
  where a stage leaves anything); `actions_without` on stages 2 to 5 (Switch on's list is the same
  either way); `fill_actions()` picks the list by `talks_back()`, and `/api/robot` says which,
  with `talks_back` and its why. `check_all.py` passes `robot.json`'s `servo.values` to
  `body.problems()`. `test_leaves.mjs` checks every real variant; `test_home.mjs` accepts a stage
  ending on its done button once filmed. Left for the page's step: the hosted copy (no server)
  still shows the list for a robot that talks back. Left for the notes' step: the robots' own
  docs still say Bring-up (the RoboNova's README, Mission and Getting Started).
- [x] **The project page:** Talks back with its mouse-over and its off-for-now switch; the to-do
  list that fits; the *leaves* rows with live marks; the done button and its gate; Map, Find and
  ROS 2 greyed without Talks back. *Needs judgement* (a page's design). Done 2026-11-26, checked
  in the browser on the RoboNova's Current (on, then off for now): `/api/robot` sends both lists
  and `talks_back` with its why; the done button asks *Robot-tested?* with today's date, and a
  note the variant only kept from its parent starts from what it kept, so its program isn't lost.
  The hosted copy reads only `robot.json`'s `talks_back` (not the add-ons), and can't save.
- [x] **The Measure dialog's new rows:** the overall size, the power, the zeros. *Needs judgement.* Done
  2026-11-26, a review (nothing written) tried in the browser on the RoboNova's Current: every value
  on one page in the stages' order; the overall size one row typed as height × width × depth; the
  power four rows sent as one change (figures not typed kept from the drawing); a zero one row per
  joint, never mirrored or copied to another variant. `serve.py` keeps the whole robot's values and
  both source maps on one line of the drawing (`_whole_line`), so `"measured"` is never typed
  twice, and checks each zero against the servo's values.
- [x] **The robots' notes:** the probe moved from stage 1 to stage 2; each robot's Switch on note;
  Stock's stage 2 naming the show-me probe. *Needs judgement.* Done 2026-11-26: every robot's
  Switch on note is power in and switched on, its overall size and weight measured. On the
  RoboNova, Stage 1 is not started now (its PC-tested was the probe's, which moved to stage 2);
  Stock's stage 2 is the show-me probe, with no program named until it's written; Current has its
  own stage 2 note, `Probe.bas` over the Bluetooth module (PC-tested); the ESP32 LiDAR variant
  a probe over its head's wireless, still to write. Power's note says its PC-tested is
  `Power-Test.bas`, the ramp still to write. The arms' and the car's probe moved to stage 2; the
  car's says it doesn't talk back until its ESP32 is built. The RoboNova's Mission README and
  README use the new names.
- [x] **The sign-off checklist** on the project page's stage 2: the drawing's joints and sensors, each
  ticked (*it moved*, *the joint the drawing says*, *the way it says*) against the probe's answers
  or the show-me film, then the sign-off written (`"measured": {"channels": ...}`) through
  `/api/body`. Found missing while writing 0076: nothing writes the sign-off yet, so stage 2 can't
  pass. *Needs judgement* (a page's design, and a status word). Done 2026-11-26 (`js/signoff.js`,
  `test_signoff.mjs`; `serve.py` takes `"channels"`, measured only, with a dated source): every
  joint ticked three times and every sensor twice, against the probe (the default where it talks
  back) or the show-me film (named before it can be signed off); *Tick all* asks first; the ticks
  aren't saved, only the sign-off, after a review and Accept. Tried in the browser on the
  RoboNova's Current and Stock up to the review (nothing written).
- [x] **The RoboNova's show-me probe and power ramp:** proposals written 2026-11-26,
  [0076](../../Humanoid/RoboNova1/Proposals/0076-show-me-probe.md) and
  [0077](../../Humanoid/RoboNova1/Proposals/0077-power-ramp.md) (Discussing), each with the Hazard
  Log reviewed first. *The maintainer's* to run. Handed to them 2026-12-01: they're the RoboNova's
  work, in phase 6 of `NEXT-STEPS.md`.
- [x] **Done:** Features, Glossary (Switch on, Native program control, Talks back, *leaves*), the
  guide, Site map if a dialog is added, the changelog, this proposal. Done 2026-12-01: the Glossary's
  Stage, Talks back and Leaves; Features' project page and Measure what's guessed; the Control Room's
  README.
- 2026-12-02: proposal [0107](0107-get-it-working-over-the-link.md) (Discussing) would change this: for a robot that talks back, stages 2 and 3 done over the link, stage 2 marking itself. Nothing here changes until it's accepted.
- 2026-12-03: proposal [0109](0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) would change this: one to-do list a stage, with no second list (`actions_without`) for a robot that doesn't talk back. Nothing here changes until it's accepted.
