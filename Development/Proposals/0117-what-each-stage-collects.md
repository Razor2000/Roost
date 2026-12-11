# 0117: What each stage collects, and whose it is

| | |
|---|---|
| **Status** | Accepted (the maintainer, 2026-12-11: "Yes, build them": the tables, information inherited never stage statuses, every status worked out with no done buttons); built 2026-12-11 except step 3 (the new checks), PC-tested |
| **Opened** | 2026-12-10 |
| **Robots** | Any (the RoboNova first: a second one, built from spare parts) |
| **Area** | `Software/stages.json` (the stages, their checks, what they leave), the Model tab's Sim readiness (`Software/Control-Room/js/readiness.js`), proposal 0115 |
| **Issue** | |

## The problem

Proposal 0115 makes a folder for every variant, so a second RoboNova can go through the stages as Stock without
touching the first one's records. Its first draft carried **stage statuses** from one variant to the next. The
maintainer (2026-12-10): *it's not the steps that are inherited, it's the information* (the move library, the servo
setup, the sensors available, the power it draws). Before the folders are built, the stages need one agreed list:
what each one checks, what **information about the robot** it collects (what its simulations are made from, signed
off on the Model tab's Sim readiness), and whether that information is the **design's** (the same on every robot of
the kind as fitted, so a new variant inherits it) or **this robot's own** (each physical robot measures its own).

Today that's spread over `stages.json` (each stage's test, actions and `"leaves"`), `readiness.js` (the Sim
readiness list, which stage measures each item) and the robot's files. Some information has no stage at all (which
moves a variant can run is worked out, never signed off), and some is collected late: a joint's range waits for
stage 13, Finds its limits, though the simulations use it from the start.

## The idea

**Stages aren't inherited, information is.** Every variant has its own stage statuses. Its information comes from
the nearest variant up its `from` line that has it, then from the robot's own files. One rule settles how much an
inherited item can be trusted:

- **The design's information** (the body drawing, the move library, the add-ons and the sensors they give): a
  variant made from another has it as it is, **ready** wherever the other one's was. Re-measuring it on a second
  robot only checks it.
- **A robot's own information** (its zeros, its ranges as built, what it draws, its calibration, its weight, what's
  on its controller): another robot's figures are a good first guess, so a variant that's **another robot** has
  them as **documented** ("from RoboNova-1, not yet measured on this one"), the same state as a maker's figure,
  until its own stage measures them. A variant that's the **same robot** with an add-on (Current from Stock) keeps
  them **ready**, unless its add-on changes them (the add-on's `redo`, as today).

So a variant says which robot it is (`"unit"` in proposal 0115's `variant.json`), and every item of information
below says whether it's the design's or the robot's own.

### A stage's status comes from its information, not a done button

The maintainer (2026-12-10): *maybe stage statuses should be defined by the robot information available, and not
need signing off each stage.* So a stage has no status of its own to set. It's **worked out** each time it's shown,
from the items it collects (the tables below) and the records its checks leave:

- **Robot-tested, with a date:** every item the stage collects is measured **on this robot** (its records good),
  the date the latest one's. The project's status words stay exact: it's robot-tested because something was
  measured on the robot, and the record says when and how.
- **In progress:** some are, some aren't.
- **Documented:** every item is there but some only from another robot or a maker's document (a second robot's
  power, from the first). It isn't robot-tested until it's measured here.
- **Not started:** none.

A stage that collects no new information (Dance, Route, Map, Find, Handles and Launches things, Runs in ROS 2)
collects **its run**: a record of the run on the robot (what was run, the date, what happened: it ended where it
should, didn't fall, hit its target), from the Control Room where it ran it, or typed against the film. A check
judged by eye (stands true, the film shows the meter) is a record too: what was judged, by whom, when.

This settles inheritance as well: a variant of the **same robot** has its parent's information as measured, so the
stages it collects are robot-tested on it too, except where an add-on changes them; a variant of **another robot**
has them documented, so they show as Documented until its own run measures them. No stage status is ever copied.
PC-tested and simulated stay what they are: the status of a program or a move tried on the PC or in the simulator
before the robot, worked out the same way from their records.

### The 18 stages: the check, and what each one collects

*Today* is what `stages.json` and `readiness.js` do now. **New** marks what this proposal adds. *Whose*: **D**
the design's, inherited ready; **R** the robot's own, inherited as documented by another robot.

| # | Stage | Its check (today) | Information it collects (where it lives) | Whose | Sim readiness it signs off |
|---|---|---|---|---|---|
| 1 | Switch on | It switches on; the person says so | Overall size (`body.size_mm`), weight (`body.mass_g`). **New:** the battery's volts at rest with nothing on, and which pack it is (its add-on) | R | Its overall size, its weight |
| 2 | Native program control | The probe program runs; every servo found, in its start layout, nudged; every sensor read; ALL OFF proved | The body drawing signed off: each joint's channel (`body` joints' `channel`), which way it turns, each sensor's port. **New:** the servo setup as its own item: each channel's servo type and direction, compared with the variant's and flagged where this robot is wired differently | D, checked per robot | The body drawing; **new:** its servo setup |
| 3 | Power | The power ramp: more held each step, rocked; volts and amps typed in; stops on a sag. **New (2026-12-10):** the right leg, a harder rock three times over, a brown-out (the controller resetting) caught and recorded at its step, the AD ports read at each step | What it draws held still and at most, at which step, the volts then (`body.power`). **New:** the step it browned out at, if it did; the robot's own voltage reading next to the meter's | R | Its power |
| 4 | Zero | **New (2026-12-10):** the range check, each joint moved by hand to both ends, servos off. Then the zero pose, the position checks, the standing test | Each joint's zero (`zero`). **New:** each joint's two ends in the controller's units, made into its range in degrees once its zero is known (`range_deg`, today a guess until stage 13). Each joint's length (`length_mm`) | R (zeros); D, checked per robot (ranges, lengths) | Its zeros; **new:** its ranges (from stage 4, no longer waiting for stage 13); its size |
| 5 | Calibrate | Its steps and turns, filmed and measured against its model | Each move's step length, turn and veer (`calibration`); each sensor's placement (where it points) | R (moves' numbers); D (sensor placement) | Its size, its sensors placed |
| 6 | Its moves | Every move checked (balance, self-collision) and run on the robot without a fall | **New:** which moves this variant can run: those whose `needs` its add-ons give, signed off once each is run (today worked out, never recorded) | D | **New:** its moves |
| 7 | Matches its simulation | One script on the robot lands inside the range of 30 simulated runs | The differences, fed back into the model (`physics` results) | R | Its sensors simulated, the physics model, Matches its simulation |
| 8 | Talks to the Control Room | Connects; joints read back; round trip and dropouts | **New:** the link's round trip and dropout rate, recorded (today on film only) | R | (none today) |
| 9 | Dance | A routine of its moves without a fall | Nothing new | – | – |
| 10 | Route | A set route, there and back | Nothing new: it uses stage 5's numbers | – | – |
| 11 | Map | Explores, maps, gets home | Nothing new | – | – |
| 12 | Find | Finds the finish and back | Nothing new | – | – |
| 13 | Finds its limits | Top speed, sharpest turn, furthest lean, heaviest load, how far each joint really goes | Its limits, the spec Advanced moves work within. Each joint's range now comes from stage 4: this stage finds how far it can go **under load and moving** | R | Its ranges (under load) |
| 14 | Advanced moves | Faster, longer moves within its limits, without a fall | New moves in the library | D | – |
| 15 | Handles things | Grips, carries, places | Nothing new | – | – |
| 16 | Launches things | Aims and hits | Nothing new | – | – |
| 17 | Described in ROS 2 | The model loads in RViz; the launch test passes | Made from all the above (generated) | – | Described in ROS 2 |
| 18 | Runs in ROS 2 | Driven through ROS 2; a map with slam_toolbox | Nothing new | – | Runs in ROS 2 |

### The information, item by item: where it lives once 0115 is built

| Information | File (in the variant's folder, else up the `from` line, else the robot's) | Whose | Collected at |
|---|---|---|---|
| The body drawing: joints, channels, lengths, parents | `body.json` | D | 2 (signed off), 4 (lengths) |
| The servo setup: each channel's servo, direction, group | `body.json` (joints) and `robot.json` (`controller`) | D, checked per robot | 2 |
| The add-ons fitted, the sensors they give and their ports | `variant.json` (`addons`) | D (the variant's) | 2 (ports read) |
| The move library, and which moves need which add-ons | the robot's `Moves/` (one library, each move's `needs`) | D | 6 |
| Overall size, weight | `body.json` (`size_mm`, `mass_g`) | R | 1 |
| Power: held, most, the step, the volts, any brown-out | `body.json` (`power`) | R | 3 |
| Zeros | `zeros.json` | R | 4 |
| Ranges: each joint's two ends | `body.json` (`range_deg`), its source the range check | D, checked per robot | 4, then 13 under load |
| Calibration: step length, turn, veer | `calibration.json` | R | 5 |
| Sensors placed (where each points) | `body.json` (each sensor's `points`) | D | 5 |
| What's compiled and on its controller | `compiled.json` | R | each download |
| The link: address, speed, round trip | `link.json` | R | 2, 8 |
| The battery pack | the add-on, and `robot.json` `electrics` | R | 1, 3 |

**One item, one place:** an engine asks for an item by name and variant (proposal 0115's `rb.path(name, variant)`)
and gets it with its state (ready, documented with where from, guessed, missing), so the Model tab's Sim readiness
says, for a second robot, "power: documented, from RoboNova-1 on 2026-12-10, not yet measured on this one".

## Why it's worth it

- The second RoboNova starts with the first one's information as its best guess, marked as a guess from another
  robot, and its stages replace it one by one, without touching the first robot's records.
- Every item of information has one stage that collects it and one place it lives: what's missing is plain to see.
- The joints' ranges, which every simulation uses, are measured at stage 4, not waited for until stage 13.
- The power problems the RoboNova may have show up as a recorded brown-out, at a step, not as a stalled ramp.

## What it would change

- **`Software/stages.json`:** each stage's `"leaves"` names the new items (servo setup at 2, ranges at 4, moves
  at 6); a list of the information items, each with whose it is (`"information": {key: {whose, stage}}`).
- **`Software/Control-Room/js/readiness.js`:** reads that list, not its own; a documented-from-another-robot
  state's words.
- **Proposal 0115:** stage statuses never inherited; information inherited by this list's rule; `per_robot`
  stages replaced by `unit` on a variant and `whose` on each item.
- **The new checks:** the range check (stage 4) is built, PC-tested, 2026-12-10. The servo setup's comparison
  (2), the moves signed off (6), the battery at rest (1), and the link's figures (8) are this proposal's work.
- **The done buttons go:** each stage's `confirm` action and the status editor's status are replaced by its status
  worked out (`Software/robots.py`, and `js/stages.js` showing it); the stages' notes keep how each is done and
  their records, not a status. The stages that collect only their run get a record of it.
- **Decisions:** 0042 (a Get it working stage passes only when its Sim readiness does, marked by the person) is
  replaced by a new one: every stage's status is worked out from its information and records, never set; an item
  from another robot is never more than documented. 0035 (the demo robots marked robot-tested) needs a word: their
  records say so instead.

## How we'd know it works

- PC-tested: a variant of another robot shows every R item as documented, from the robot it was made from, and
  every D item as that one shows it; a variant of the same robot shows both as its parent does; `check_all.py`
  passes.
- Robot-tested is the maintainer's: the second RoboNova through stage 1 as its own robot, the first's statuses
  unchanged.

## Other ways

- **Carry stage statuses, and mark some stages each robot's own** (0115's first draft). Simpler, but a stage
  collects several items of both sorts (stage 4: zeros are the robot's, ranges the design's), so the mark is on the
  wrong thing.
- **Inherit nothing between robots:** the second robot starts every item as guessed. Safe, but its simulations
  are worse than they need be.

## Open questions

1. **The table:** are these the right checks and items for each stage? Any stage that should collect something
   it doesn't?
2. **The ranges at stage 4:** the range check by hand gives each joint's ends as built (unloaded). Stage 13 then
   finds how far each can go under load. Is that the split you want, or should stage 4's ranges stay
   documented until 13?
3. **Whose is each item?** Especially the servo setup and the ranges, marked the design's but checked on every
   robot: a second robot wired differently changes its own servo setup, not the first one's.
4. **The servo setup as its own Sim readiness item** (stage 2), or left inside the body drawing as today?
5. **No done buttons at all?** Every status worked out from information and records (recommended, as the
   maintainer suggested), or keep a done button for the stages judged by eye only? And the statuses written today
   by hand (in each `variants.json`): each turned into a record once, with its date, so no robot loses a
   robot-tested it has.

## The work

Accepted 2026-12-11, its open questions as recommended: the tables as written; the ranges from stage 4, under load
at 13; the servo setup the design's, checked on each robot, and its own Sim readiness item; no done buttons, the
hand-set statuses turned into records once. In order:

- [x] **The list in `stages.json`:** the information items, whose each is, the stage that collects each;
  `"leaves"` updated. *Needs judgement.*
- [x] **`readiness.js` reads the list;** an item from another robot shown as documented, with where from.
  *Needs judgement.*
- [ ] **The new checks:** servo setup (2), moves signed off (6), battery at rest (1), the link's figures (8).
  *Needs judgement.*
- [x] **Statuses worked out:** `robots.py` gives each stage's status from its items and records; the done
  buttons and the status editor's status go; today's hand-set statuses turned into records once, checked to give
  every robot the same statuses as before. *Needs judgement.*
- [x] **Proposal 0115 built on it.** *Needs judgement.*

## Discussion

- 2026-12-10, the maintainer: the power stage to do more (the RoboNova may have power problems); a min and max
  servo position check before the zero; the variant folders now; it's not the steps that are inherited, it's the
  information (move library, servo setup, sensors available, power usage); first agree the full list of stages,
  the checks for each, and the Sim readiness collected and signed off at each.
- 2026-12-10, the maintainer: maybe stage statuses should be defined by the robot information available, and not
  need signing off each stage. Written in as "A stage's status comes from its information".
