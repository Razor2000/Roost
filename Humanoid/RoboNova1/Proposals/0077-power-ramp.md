# 0077: The power ramp: stage 3, the most the RoboNova can draw

| | |
|---|---|
| **Status** | Parked (2026-12-11: proposal [0109](../../../Development/Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md), accepted, assumes a link from stage 2, and the Stock variant is held there until it has one; it comes back with a real robot that can't be given a link) |
| **Opened** | 2026-11-26 |
| **Robots** | Humanoid/RoboNova1 (every variant) |
| **Area** | Its programs (`Software/roboBasic/`), stage 3 (Power); the shared side is proposal 0061; `Mission/Power-Test.md` |
| **Issue** | (none yet) |

## The problem

Stage 3 (Power) now finds **the most the robot can draw** by going up slowly to its maximum, a
step at a time (proposal 0061, the maintainer, 2026-11-26). It records what it draws holding still,
the most it drew, at which step, and the voltage then. `Power-Test.bas` measures what a set of
moves draws, but doesn't climb to a maximum. The physics model's current figures
(`robot.json`'s `electrics`) are still estimates. What it's powered from, a pack or a bench
supply, is the person's choice, and the program doesn't assume either.

## The idea

**`Power-Ramp.bas`: a ladder of steps, each a little more load than the last.** It's built from a
template the way `Power-Test.bas` is (`gen_bas.py --into`, the library's moves), and announces each
step the same way: its number in beeps (low C for tens, G for units), "STEP n" on the LCD where
there is one, and "N n" over Bluetooth where it talks back. Each step lasts a few seconds, with a
pause between, so each reading settles and is its own.

| Step | Load | Where |
|---|---|---|
| 1 | Every servo off: the controller alone | Standing in its stand, or lying |
| 2 | Every servo on, holding its standing pose | On the mat |
| 3 | Holding a deep crouch (knees bent further) | On the mat |
| 4 | Arms raised slowly, and down | On the mat |
| 5 | Arms raised fast, and down | On the mat |
| 6 | A slow squat, up and down | On the mat |
| 7 | A fast squat | On the mat |
| 8 | Arms and squat together, fast | On the mat |
| 9 | A get-up from its back (its biggest load, `Power-Test.md`) | Lying, on the mat |
| 10 | Two get-ups back to back | Lying, on the mat |

**It stops at step 10, or sooner if the power gives out.** Without a voltage reading (Stock, and
every variant until the AD6 divider of `Addons/Voltage-Monitor/` is fitted), giving out shows as
the controller resetting mid-step. So **the program waits for a key** (any IR remote key, or a
byte over Bluetooth) before step 1. A reset brings it back to that wait, not into the ramp again.
With the divider fitted, it reads the voltage after each step and stops by itself under a test
limit, which it says in beeps and over Bluetooth.

**What it records:** the person reads the watt meter off the film (or the readings, where it
talks back) and types the four figures into stage 3's Measure rows. Those are what it draws
holding still (step 2), the most it drew, the step it was at, and the voltage then. They go into
the body drawing's `power`, which the physics model reads ahead of `robot.json`'s estimates.

**No walking:** like `Power-Test.bas`, every move is on the spot, in 50 × 50 cm. It starts and ends
in the factory crouch, and switches every servo off at the end. The dart launcher is off (hazard
G1), and the program never moves channel 16.

## Why it's worth it

- The physics model gets the robot's real peak current, and the battery warnings get a real
  limit, not the estimates in `electrics`.
- It finds out whether the pack or the supply is the limit before a long run (mapping) finds out
  by dropping the robot.
- Each variant runs the same ladder, so adding an add-on that draws power (proposal 0048's rule:
  *draws power → Power*) shows what it costs.

## What it would change

- **`Software/roboBasic/Power-Ramp.template.bas`**, and `Power-Ramp.bas` generated from it with
  the library's moves. It's never hand-edited, and `regenerate_all.py` makes it with the rest.
- **`test_robot_program.py`:** the ramp's steps are in order, each announced, with the wait before
  step 1, every servo off at the end, never channel 16, and `GETMOTORSET` before `MOTOR`.
- **`Mission/Power-Test.md`** becomes the ramp's guide (or gains it): setting up the film, the
  meter close up, and what to type in afterwards.
- **`variants.json`:** each variant's stage 3 note names `Power-Ramp.bas` as its `program`.
  `Power-Test.bas` is kept until the ramp is robot-tested, then retired or kept as the ramp's
  lower steps (an open question).
- **Hazard Log, reviewed first:**
  - **P6**, a stalled or overloaded servo: steps of a few seconds, the 10 A fuse, and the meter
    watched.
  - **P8**, a brown-out mid-move: the standing steps on the mat, and the wait before step 1.
  - **P5**, the bench supply: its existing controls, whatever the person chooses.
  - **A new row for the ramp itself:** *"the power ramp's top steps draw the most the robot can:
    a servo heats, or the supply sags and the robot drops."* Its controls: the step order,
    stopping when the power gives out, a hand on the switch, and time between runs for the servos
    to cool.

## How we'd know it works

PC-tested: the template's tests pass, and `Power-Ramp.bas` compiles in roboBASIC. On the robot (the
maintainer's): Current runs it on the mat with the meter filmed, from whatever power is chosen. The
four figures are typed into stage 3's Measure rows, and stage 3 is robot-tested.

## Other ways

- **Keep `Power-Test.bas` as stage 3's program:** it's measured, but its loads are set moves, not
  a climb, so the most it shows is the most those moves draw.
- **Stall a servo on purpose to find the peak:** the highest reading, but it's hard on the
  HSR-8498HB servos (discontinued: hazard log severity High).
- **Step on current, not moves** (hold a servo against a growing load): needs a rig to load it.
  Moves already load the whole robot.

## Open questions

- **The ladder:** are these ten steps right, and is two get-ups in a row too much for a 20-year-old
  NiMH pack?
- **The test limit with the AD6 divider:** the pack's `warn_v`, or lower on a bench supply?
- **`Power-Test.bas` afterwards:** retired, or kept as the ramp's lower steps?

## Discussion

- 2026-11-26, the maintainer (proposal 0061): power is the user's choice. The power step should
  find the most it can draw to test the limits, maybe going up slowly to the maximum.
- 2026-11-26, Claude: drafted from `Power-Test.bas`'s announcing and its on-the-spot moves, with a
  wait before step 1 so a brown-out can't start the ramp again.

## The work

Not marked yet: it loads the power and moves the robot, so no step will be settled.

- [ ] The Hazard Log reviewed, and the new row added.
- [ ] The template, its tests, `Power-Ramp.bas` generated.
- [ ] Compiled in roboBASIC (the maintainer's).
- [ ] Run on Current, filmed with the meter; the figures typed in (the maintainer's).
- [ ] The guide, the notes, the changelog, this proposal.
- 2026-12-02: the shared proposal [0107](../../../Development/Proposals/0107-get-it-working-over-the-link.md) (Discussing) touches this: stages 2 and 3 over the link for a variant that talks back, one program for both. Nothing here changes until it's accepted.
- 2026-12-03: the shared proposal [0109](../../../Development/Proposals/0109-the-link-from-stage-2-and-how-a-robot-is-driven.md) (Discussing) touches this: a link assumed from stage 2 for every robot, so this program for a variant with no link would be parked. Nothing here changes until it's accepted.
