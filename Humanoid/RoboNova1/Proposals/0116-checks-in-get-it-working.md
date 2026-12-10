# 0116: The four short checks inside Get-It-Working.bas

| | |
|---|---|
| **Status** | Discussing |
| **Opened** | 2026-12-10 |
| **Robots** | The RoboNova's variants that talk back (Current, gyros-head); Stock keeps its own programs |
| **Area** | The RoboNova's programs (`Software/roboBasic/make_probe.py`, the check templates), its filmed checks (`Mission/Checks.md`), and a small part of the Control Room's Probe |
| **Issue** | (none yet) |

## The problem

The maintainer works from `Get-It-Working.bas`, the program the Control Room drives over Bluetooth
(proposal [0107](../../../Development/Proposals/0107-get-it-working-over-the-link.md)). The filmed checks are
still four separate programs: `Power-Test.bas`, `Zero-Check.bas`, `Speed-Test.bas` (added 2026-12-10) and
`Calibration-Simple.bas`. Running one means downloading it over `Get-It-Working.bas`, and downloading it again
afterwards to get the link back. Each download replaces the program on the robot and starts it at once. Each check
is also a second copy of things `Get-It-Working.bas` already has: the step announcements, the battery reading and
the wait for a key.

## The idea

One download for everything before the full calibration. `Get-It-Working.bas` gains a command that runs one of the
four checks from start to end:

| Command | Check | Its steps (unchanged) |
|---|---|---|
| `& 1` | The battery check (stage 3) | As `Power-Test.bas`, on its back |
| `& 2` | The zero-point check (stage 4) | As `Zero-Check.bas` |
| `& 3` | The speed test (stage 5) | As `Speed-Test.bas`, on its back |
| `& 4` | The simple calibration (stage 5) | As `Calibration-Simple.bas` |

- **The same steps and announcements**: `STEP n` on the LCD, the beeps, and `N <n>` over the link. The camera
  page's filming sessions (`Mission/sessions.json`) stay as they are and follow a check run this way too.
- **Its pauses wait for the PC:** the Probe's **Next** sends one letter, and the IR remote still works. `Z`, or the
  remote's Power key, ends the check at its next pause, with every servo off.
- **Armed first,** like every other command that moves more than one servo (`Y`). It is refused (`X`) when the
  robot isn't armed.
- **At the end** every servo is off and it is back in the command loop, answering `D`. It does not stop at
  "Done: switch off".
- **One copy of each check:** each check's template keeps its steps between two markers, and `make_probe.py`
  takes them from there into `Get-It-Working.bas`. Its labels get a prefix (`c2_` for the zero check), and its
  `wait_key` becomes the link's wait. Stock's standalone programs are still made from the same templates, so a
  change to a check reaches both.
- **The Probe gets a row of four buttons** (one for each check), with **Next** and **Stop**.

**For Current and gyros-head**, the four standalone programs go: `robot.json`'s `for_variants` lists them for Stock
only, so `Programs/current/` and `Programs/gyros-head/` no longer have them. **Stock** keeps all four, because it has
no Bluetooth module. **`Calibration.bas`** (the full routine, about 25 minutes, with camera moves and sensor steps)
stays a program of its own for every variant.

## Why it's worth it

Stages 3 to 5 run with one download, and the robot is never left running a program that the Control Room can't
talk to. It follows 0107's plan: one program for a robot that talks back, with Stock keeping today's lists.

## What it would change

- **The robot's:** `make_probe.py` (protocol version 7, the `&` command), the four check templates (markers
  around their steps), `test_probe.py`, `robot.json` (`for_variants`), `Mission/Checks.md`, `Programs/README.md`,
  `Software/roboBasic/README.md`, and `Mission/README.md`'s stage rows.
- **Shared:** the Probe page (`Software/Control-Room/Robot-Probe/`) and the probe dialect
  (`Software/Links/dialects/probe.py`), for the `&` command and Next. That part is small, but by the project's
  rule it may want its own proposal in `Development/Proposals/` (open question 3).
- **Overlaps:** 0107's step B2a drops the battery check for a variant that talks back once the power ramp is built.
  Until then, the battery check lives here as `& 1`, and B2a then takes it out of `Get-It-Working.bas` instead.
  Proposal [0110](../../../Development/Proposals/0110-calibrate-after-the-link.md) changes how the simple
  calibration opens, and `& 4` follows its template, whichever is built first.
- **Size:** `Get-It-Working.obj` is 19 KB today. The four checks add roughly 8 to 10 KB.
  `Owner-Safe-Start.obj` (32 KB) already compiles and runs, so this should fit, but the first compile confirms it.
- **Safety:** no new moves or hardware. The same moves run in the same order, only started from the link and
  only once the robot is armed. A check can't run a dart move (hazard G1, already checked for automatic programs).
  A step that changes movement is never *Settled*.

## How we'd know it works

- **PC-tested:** `test_probe.py` runs each `&` check in the roboBASIC reader. Each one must announce the same steps
  as its standalone program, use each Next once, refuse to run unless armed, and end with every servo off and
  back in the command loop. `test_robot_program.py` keeps testing Stock's standalone programs.
- **Robot-tested:** each check run once from the Probe on the robot, and filmed with the camera page.

## Other ways

- **Keep separate programs** (today): one download for each check, and the link is lost while a check runs.
- **The Control Room drives every step itself** (0110's way for stage 5): the PC sends each move as it's
  needed. This is better in the end, but it rewrites the checks rather than moving them. This proposal is the
  step before that, and 0110 can still replace the checks one at a time later.
- **All five checks in one program** (the full calibration too): turned down by the maintainer (2026-12-10). It
  makes the program too large, and the full routine has its own camera moves and sensor steps.

## Open questions

1. **Which letter means Next?** Any byte would also take the Bluetooth module's own `CONNECT` and `DISCONNECT`
   lines as a key press (proposal 0097). A single letter (`N`), with everything else ignored, is safer.
2. **The battery check:** should it go into `Get-It-Working.bas` at all, or wait for 0107's power ramp and skip
   straight to that?
3. **The Probe's buttons:** a part of this proposal, or a proposal of their own in `Development/Proposals/`?

## The work

- [ ] **Settle the protocol:** version 7, the `&` command, Next and Stop, and the answers, written into
  `make_probe.py`'s description. *Needs judgement* (open questions 1 and 2).
- [ ] **Markers in the check templates** around each check's steps, with Stock's standalone programs made exactly as
  today. *Needs judgement* (where each check's start and end sit, and their shared routines).
- [ ] **`make_probe.py` takes the four checks in,** with prefixed labels and the link's wait; `test_probe.py` tests
  each one. *Needs judgement* (it moves the robot).
- [ ] **The four standalone programs for Stock only:** `robot.json`'s `for_variants`, regenerated, and the docs
  (`Mission/Checks.md`, `Mission/README.md`, `Programs/README.md`, `Software/roboBasic/README.md`).
  *Settled.* Touches: those files and the regenerated `Programs/`. Done when: `check_all.py` passes and
  `Programs/current/` has no `Zero-Check.bas`, `Speed-Test.bas`, `Power-Test.bas` or `Calibration-Simple.bas`.
- [ ] **The Probe's row of checks,** with Next and Stop. *Needs judgement* (open question 3).
- [ ] **Compile `Get-It-Working.bas` in roboBASIC** and note its size. *The maintainer's.*
- [ ] **Each check run once from the Probe on the robot, and filmed.** *The maintainer's.*

## Discussion

- 2026-12-10, the maintainer: put the checks into `Get-It-Working.bas` and remove the individual programs; the four
  short ones only (the full calibration stays a program of its own); Stock keeps its separate programs; write it as
  a proposal first.
